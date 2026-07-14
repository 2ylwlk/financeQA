from sqlalchemy import Column, Integer, String, Text, DateTime, Enum
from datetime import datetime
from app.database import Base
import enum


class DocumentType(str, enum.Enum):
    ARTICLE = "article"
    PDF = "pdf"
    VIDEO = "video"
    OTHER = "other"


class DocumentCategory(str, enum.Enum):
    """文档分类"""
    BASIC = "basic"  # 基础知识
    POLICY = "policy"  # 政策法规
    INVESTMENT = "investment"  # 投资理财
    RISK = "risk"  # 风险防范
    KNOWLEDGE_GRAPH = "knowledge_graph"  # 知识图谱


class DocumentStatus(str, enum.Enum):
    PENDING = "pending"  # 未切片
    SLICED = "sliced"  # 已切片
    VECTORIZED = "vectorized"  # 已向量化


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    source = Column(String(500))  # 来源文件名
    doc_type = Column(Enum(DocumentType), nullable=False)
    category = Column(String(50), default="other")  # 文档分类
    status = Column(String(20), default="pending")  # 文档状态：pending, sliced, vectorized
    content = Column(Text)  # 原始内容（完整文本）
    meta_data = Column(Text)  # 额外元数据（JSON）
    chunk_count = Column(Integer, default=0)  # 切片数量
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
