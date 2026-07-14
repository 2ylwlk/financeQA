from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.knowledge import DocumentType


class KnowledgeDocumentCreate(BaseModel):
    title: str
    source: Optional[str] = None
    doc_type: str  # 改为字符串
    category: Optional[str] = "other"  # 文档分类
    content: Optional[str] = None
    metadata: Optional[dict] = None


class KnowledgeDocumentResponse(BaseModel):
    id: int
    title: str
    source: Optional[str] = None
    doc_type: str  # 改为字符串
    category: Optional[str] = "other"  # 文档分类
    status: str
    content: Optional[str] = None  # 原始文本
    chunk_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
