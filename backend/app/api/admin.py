from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.knowledge import KnowledgeDocumentResponse
from app.schemas.user import UserResponse
from app.models.knowledge import KnowledgeDocument
from app.models.user import User
from app.api.dependencies import get_current_admin_user
from app.core.vector_store import vector_store_service
from app.utils.data_processor import data_processor
from langchain.docstore.document import Document
import os
import json
import logging
import asyncio

router = APIRouter()
logger = logging.getLogger(__name__)


# ========== 管理员认证 ==========
@router.post("/auth/login")
def admin_login(login_data: dict, db: Session = Depends(get_db)):
    """管理员登录"""
    from app.api.auth_service import AuthService
    from app.schemas.user import UserLogin

    login = UserLogin(**login_data)
    token_data = AuthService.authenticate_user(db, login)

    user = db.query(User).filter(User.username == login.username).first()
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="需要管理员权限")

    return token_data


@router.get("/auth/me", response_model=UserResponse)
def get_admin_me(current_user=Depends(get_current_admin_user)):
    """获取当前管理员信息"""
    return current_user


# ========== 知识库管理 ==========
@router.get("/knowledge/categories")
def get_knowledge_categories(
    current_user=Depends(get_current_admin_user)
):
    """获取文档分类列表"""
    categories = [
        {"key": "basic", "name": "基础知识", "group": "智能问答"},
        {"key": "policy", "name": "政策法规", "group": "智能问答"},
        {"key": "investment", "name": "投资理财", "group": "智能问答"},
        {"key": "risk", "name": "风险防范", "group": "智能问答"},
        {"key": "knowledge_graph", "name": "知识图谱", "group": "概念辨析"},
    ]
    return {"categories": categories}


@router.put("/knowledge/{doc_id}/category")
def update_knowledge_category(
    doc_id: int,
    category: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin_user)
):
    """更新文档分类"""
    doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")

    valid_categories = ["basic", "policy", "investment", "risk", "knowledge_graph"]
    if category not in valid_categories:
        raise HTTPException(status_code=400, detail=f"无效分类，有效值: {valid_categories}")

    doc.category = category
    db.commit()
    return {"message": "分类更新成功", "document_id": doc_id, "category": category}


@router.post("/knowledge/upload")
async def upload_knowledge(
    file: UploadFile = File(...),
    title: str = Form(None),
    category: str = Form(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin_user),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    上传知识文档

    支持格式：txt, pdf, docx
    流程：提取文本 → 存数据库 → 分块 → 存FAISS
    """
    try:
        # 1. 保存文件到临时目录（使用唯一文件名避免冲突）
        import uuid
        os.makedirs("./data/raw", exist_ok=True)
        unique_filename = f"{uuid.uuid4().hex}_{file.filename}"
        temp_path = f"./data/raw/{unique_filename}"

        content = await file.read()
        with open(temp_path, "wb") as f:
            f.write(content)

        print(f"[上传] 开始处理文件: {file.filename}")

        # 2. 提取文本并分块
        chunks, raw_text = data_processor.process_file(temp_path, {"source": file.filename})
        print(f"[上传] 文本提取完成，原始长度: {len(raw_text)} 字符，chunks: {len(chunks)}")

        # 3. 保存到数据库（存完整原始文本）
        doc_record = KnowledgeDocument(
            title=title or file.filename,
            source=file.filename,
            doc_type="article",  # 简化：统一用 article
            category=category or "basic",  # 文档分类，默认基础知识
            status="vectorized",
            content=raw_text,  # 存完整原始文本
            chunk_count=len(chunks)
        )
        db.add(doc_record)
        db.commit()
        db.refresh(doc_record)
        print(f"[上传] 数据库记录已保存，doc_id: {doc_record.id}")

        # 4. 添加到 FAISS 向量库（后台执行，避免阻塞响应）
        # 每次上传后重建整个索引（确保一致性）
        background_tasks.add_task(_rebuild_vector_index_task)

        # 5. 删除临时文件（忽略删除失败，Windows可能有文件锁定）
        try:
            os.remove(temp_path)
        except PermissionError:
            print(f"[上传] 临时文件删除失败（可能已被占用）: {temp_path}")

        return {
            "message": "上传成功",
            "document_id": doc_record.id,
            "title": doc_record.title,
            "chunks": len(chunks),
            "raw_length": len(raw_text),
            "status": "success"
        }

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"[上传] 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


def _rebuild_vector_index_task():
    """后台任务：从数据库所有文档重建 FAISS 索引"""
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        print("[索引] 开始重建向量索引...")

        # 获取所有已向量化的文档
        documents = db.query(KnowledgeDocument).filter(
            KnowledgeDocument.status == "vectorized"
        ).all()

        if not documents:
            print("[索引] 没有文档，清空向量库")
            vector_store_service.delete_all_and_rebuild()
            return

        # 构建文档列表
        docs_to_index = []
        for doc in documents:
            if doc.content:
                langchain_doc = Document(
                    page_content=doc.content,
                    metadata={
                        "doc_id": doc.id,
                        "title": doc.title,
                        "source": doc.source or "",
                        "category": doc.category or "other"
                    }
                )
                docs_to_index.append(langchain_doc)

        # 重建索引
        chunk_count = vector_store_service.rebuild_index_from_documents(docs_to_index)
        print(f"[索引] 重建完成，共 {chunk_count} 个 chunks，{len(docs_to_index)} 篇文档")
    finally:
        db.close()


@router.get("/knowledge", response_model=List[KnowledgeDocumentResponse])
def list_knowledge(
    skip: int = 0,
    limit: int = 500,
    category: str = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin_user)
):
    """
    获取知识库列表（支持分页和分类过滤）

    用于检查上传/删除是否成功
    """
    query = db.query(KnowledgeDocument)
    if category and category != "all":
        query = query.filter(KnowledgeDocument.category == category)
    documents = query.offset(skip).limit(limit).all()
    return documents


@router.get("/knowledge/stats")
def get_knowledge_stats(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin_user)
):
    """获取知识库统计信息"""
    total_docs = db.query(KnowledgeDocument).count()

    # 获取 FAISS 状态
    vector_stats = vector_store_service.get_retrieval_stats()

    return {
        "total_documents": total_docs,
        "vector_index": vector_stats
    }


@router.get("/knowledge/search")
def search_knowledge(
    q: str,
    k: int = 4,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin_user)
):
    """测试搜索知识库"""
    try:
        results = vector_store_service.similarity_search(q, k=k)
        return {
            "query": q,
            "results": [
                {
                    "content": doc.page_content[:500] + "..." if len(doc.page_content) > 500 else doc.page_content,
                    "metadata": doc.metadata,
                }
                for doc in results
            ]
        }
    except Exception as e:
        logger.error(f"搜索失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


@router.get("/knowledge/{doc_id}", response_model=KnowledgeDocumentResponse)
def get_knowledge(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin_user)
):
    """获取单个文档详情"""
    doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    return doc


@router.delete("/knowledge/{doc_id}")
async def delete_knowledge(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin_user),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    删除知识文档

    流程：从数据库删除 → 重建 FAISS 索引
    """
    doc = db.query(KnowledgeDocument).filter(KnowledgeDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")

    doc_title = doc.title

    # 1. 从数据库删除
    db.delete(doc)
    db.commit()
    print(f"[删除] 数据库记录已删除: doc_id={doc_id}, title={doc_title}")

    # 2. 重建 FAISS 索引（后台执行，避免阻塞响应）
    background_tasks.add_task(_rebuild_vector_index_task)

    return {
        "message": "删除成功",
        "document_id": doc_id,
        "title": doc_title
    }


# ========== 用户管理 ==========
@router.get("/users", response_model=List[UserResponse])
def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin_user)
):
    """获取用户列表"""
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@router.put("/users/{user_id}/status")
def update_user_status(
    user_id: int,
    is_active: bool,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin_user)
):
    """修改用户状态"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    user.is_active = is_active
    db.commit()
    return {"message": "状态更新成功", "user_id": user_id, "is_active": is_active}


# ========== 系统统计 ==========
@router.get("/stats")
def get_stats(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_admin_user)
):
    """获取系统统计信息"""
    from app.models.conversation import Conversation

    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    total_conversations = db.query(Conversation).count()
    total_documents = db.query(KnowledgeDocument).count()

    return {
        "users": {
            "total": total_users,
            "active": active_users
        },
        "conversations": total_conversations,
        "knowledge_documents": total_documents
    }
