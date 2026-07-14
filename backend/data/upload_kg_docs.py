"""
一次性脚本：将 concepts.md 中的知识图谱文档上传到数据库和向量库。
等价于在管理端选择"概念辨析 > 知识图谱"分类上传文档。

用法：
    cd backend
    python -m data.upload_kg_docs

运行一次即可，之后可删除此脚本。
"""
import sys
import os

# 清除代理 - 必须在任何网络库导入前
os.environ.pop('HTTP_PROXY', None)
os.environ.pop('HTTPS_PROXY', None)
os.environ.pop('http_proxy', None)
os.environ.pop('https_proxy', None)
os.environ['NO_PROXY'] = '*'

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.knowledge import KnowledgeDocument
from app.core.vector_store import vector_store_service
from app.utils.data_processor import data_processor
from langchain.docstore.document import Document

CONCEPTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knowledge_graph", "concepts.md")


def main():
    if not os.path.exists(CONCEPTS_FILE):
        print(f"[ERROR] 文件不存在: {CONCEPTS_FILE}")
        return

    db = SessionLocal()

    try:
        # 检查是否已经上传过
        existing = db.query(KnowledgeDocument).filter(
            KnowledgeDocument.category == "knowledge_graph"
        ).count()

        if existing > 0:
            print(f"[INFO] 已有 {existing} 篇知识图谱文档，跳过数据库写入。")
        else:
            # 读取文件
            with open(CONCEPTS_FILE, 'r', encoding='utf-8') as f:
                raw_text = f.read()

            print(f"[INFO] 读取 concepts.md: {len(raw_text)} 字符")

            # 按 ## 分割成各个概念，每个概念作为一篇独立文档入库
            sections = raw_text.split("\n## ")
            docs_created = 0

            for section in sections[1:]:  # 跳过文件标题
                lines = section.strip().split("\n")
                if not lines:
                    continue

                title = lines[0].strip()
                content = "\n".join(lines[1:]).strip()
                if not content:
                    continue

                # 存入数据库
                doc_record = KnowledgeDocument(
                    title=f"知识图谱-{title}",
                    source="concepts.md",
                    doc_type="article",
                    category="knowledge_graph",
                    status="vectorized",
                    content=content,
                    chunk_count=1
                )
                db.add(doc_record)
                docs_created += 1

            db.commit()
            print(f"[OK] 已创建 {docs_created} 篇知识图谱文档到数据库")

        # 重建向量索引（跟管理端上传后的逻辑一样）
        print("[INFO] 重建向量索引...")
        all_documents = db.query(KnowledgeDocument).filter(
            KnowledgeDocument.status == "vectorized"
        ).all()

        docs_to_index = []
        for doc in all_documents:
            if doc.content:
                langchain_doc = Document(
                    page_content=doc.content,
                    metadata={
                        "doc_id": doc.id,
                        "title": doc.title,
                        "source": doc.source or "",
                        "category": doc.category or "basic"
                    }
                )
                docs_to_index.append(langchain_doc)

        chunk_count = vector_store_service.rebuild_index_from_documents(docs_to_index)
        print(f"[OK] 向量索引重建完成，共 {chunk_count} 个 chunks，{len(docs_to_index)} 篇文档")

    finally:
        db.close()


if __name__ == "__main__":
    main()
