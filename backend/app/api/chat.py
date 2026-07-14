from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from typing import List
import json
from app.database import get_db
from app.schemas.chat import ChatRequest, ChatResponse, ConversationResponse, ExportRequest, ExportResponse
from app.api.chat_service import ChatService
from app.api.dependencies import get_current_user
from app.utils.export_utils import ExportUtils
import os

router = APIRouter(prefix="/chat")


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    发送聊天消息
    
    参数:
    - message: 用户消息
    - conversation_id: 对话ID（可选，不传则创建新对话）
    - type: 对话类型
        - qa: 问答（支持两种模式）
        - concept: 概念辨析（建议使用RAG模式）
        - analysis: 政策分析（建议使用RAG模式）
    - output_mode: 输出模式（仅用于concept类型）
        - text: 纯文本
        - visual: 可视化图表（单概念）
        - table: 对比表格（多概念）
    - use_rag: 是否使用RAG模式
        - true: RAG模式 - 检索知识库，返回完整响应（非流式），包含知识来源
        - false: 快速模式 - 直接调用LLM，流式输出，响应更快但无知识来源
    
    返回:
    - use_rag=true: 返回完整JSON响应
    - use_rag=false: 返回Server-Sent Events流式响应
    """
    if request.use_rag:
        # RAG模式：检索知识库，返回完整响应
        result = ChatService.process_chat(
            db=db,
            user=current_user,
            message=request.message,
            conversation_id=request.conversation_id,
            chat_type=request.type,
            output_mode=request.output_mode
        )
        
        # 确保返回的数据符合ChatResponse模型
        print(f"[DEBUG] Chat API 返回前检查: {type(result)}")
        if isinstance(result, dict) and 'chart_data' in result:
            print(f"[DEBUG] Chat API chart_data类型: {type(result['chart_data'])}")
            print(f"[DEBUG] Chat API chart_data: {result['chart_data']}")
        
        return ChatResponse(**result)
    else:
        # 快速模式：流式输出
        async def generate():
            try:
                async for chunk in ChatService.process_chat_stream(
                    db=db,
                    user=current_user,
                    message=request.message,
                    conversation_id=request.conversation_id,
                    chat_type=request.type
                ):
                    yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
            except Exception as e:
                error_data = {
                    "type": "error",
                    "message": f"处理失败: {str(e)}"
                }
                yield f"data: {json.dumps(error_data, ensure_ascii=False)}\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )


@router.post("/export", response_model=ExportResponse)
def export_report(
    request: ExportRequest,
    current_user = Depends(get_current_user)
):
    """
    导出报告
    
    参数:
    - data: 要导出的数据（table_data或chart_data）
    - export_type: 导出类型（excel/html）
    - filename: 文件名（可选）
    """
    try:
        if request.export_type == "excel":
            filepath = ExportUtils.export_table_to_excel(
                data=request.data,
                filename=request.filename
            )
        elif request.export_type == "html":
            filepath = ExportUtils.export_visual_to_html(
                data=request.data,
                filename=request.filename
            )
        else:
            raise HTTPException(status_code=400, detail="不支持的导出类型")
        
        filename = os.path.basename(filepath)
        download_url = f"http://localhost:8000/api/user/chat/download/{filename}"
        
        return ExportResponse(
            success=True,
            filepath=filepath,
            download_url=download_url,
            message="导出成功"
        )
    except Exception as e:
        return ExportResponse(
            success=False,
            message=f"导出失败：{str(e)}"
        )


@router.get("/download/{filename}")
def download_file(filename: str):
    """
    下载导出的文件
    """
    filepath = os.path.join("exports", filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="文件不存在")
    
    if filename.endswith('.xlsx'):
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    elif filename.endswith('.html'):
        media_type = "text/html"
    else:
        media_type = "application/octet-stream"
    
    return FileResponse(
        path=filepath,
        filename=filename,
        media_type=media_type
    )


@router.get("/conversations", response_model=List[ConversationResponse])
def get_conversations(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取用户的所有对话"""
    conversations = ChatService.get_user_conversations(db, current_user)
    return conversations


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """获取特定对话详情"""
    conversation = ChatService.get_conversation(db, conversation_id, current_user)
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    return conversation


@router.put("/conversations/{conversation_id}/title")
def update_conversation_title(
    conversation_id: int,
    title: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """更新对话标题"""
    conversation = ChatService.get_conversation(db, conversation_id, current_user)
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")

    conversation.title = title
    db.commit()
    db.refresh(conversation)
    return {"message": "标题更新成功", "conversation_id": conversation_id, "title": title}


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """删除对话"""
    conversation = ChatService.get_conversation(db, conversation_id, current_user)
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")

    ChatService.delete_conversation(db, conversation_id)
    return {"message": "对话已删除", "conversation_id": conversation_id}

@router.get("/test-chart-data")
def test_chart_data():
    """测试chart_data序列化"""
    test_data = {
        "conceptName": "测试概念",
        "category": "测试分类", 
        "definition": "这是一个测试定义",
        "coreFeatures": [
            {"title": "特征1", "description": "描述1"},
            {"title": "特征2", "description": "描述2"}
        ],
        "characteristics": [
            {"title": "特性1", "description": "特性描述1"}
        ],
        "applications": [
            {"scenario": "场景1", "description": "场景描述1"}
        ],
        "risks": [
            {"type": "风险1", "level": "medium", "description": "风险描述1", "mitigation": "缓解措施1"}
        ],
        "examples": [
            {"title": "案例1", "description": "案例描述1", "insight": "案例启示1"}
        ]
    }
    
    return {
        "conversation_id": 999,
        "message": "测试消息",
        "sources": [],
        "metadata": {"type": "concept", "mode": "visual"},
        "output_mode": "visual", 
        "concept_type": "single",
        "chart_data": test_data,
        "status": "success"
    }