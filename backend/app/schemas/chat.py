from pydantic import BaseModel
from typing import Optional, List, Literal, Union
from datetime import datetime


class CoreFeature(BaseModel):
    title: str
    description: str


class Characteristic(BaseModel):
    dimension: str
    score: int
    explanation: str


class RelatedConcept(BaseModel):
    name: str
    relationship: str


class ComparisonItem(BaseModel):
    dimension: str
    values: List[str]


class TableData(BaseModel):
    concepts: List[str]
    comparison: List[ComparisonItem]
    summary: str


class ChartData(BaseModel):
    conceptName: str
    category: str
    definition: str
    coreFeatures: List[CoreFeature]
    characteristics: List[Characteristic]
    prosAndCons: Optional[dict] = None
    relatedConcepts: List[RelatedConcept]


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[int] = None
    type: str = "qa"
    output_mode: Optional[Literal["text", "table", "visual", "graph"]] = "text"
    use_rag: bool = True


class ChatResponse(BaseModel):
    conversation_id: int
    message: str
    sources: Optional[List[dict]] = None
    metadata: Optional[dict] = None
    output_mode: Optional[str] = None
    concept_type: Optional[str] = None
    chart_data: Optional[dict] = None  # 改为dict，不验证结构
    table_data: Optional[dict] = None  # 改为dict，不验证结构
    graph_data: Optional[dict] = None  # 知识图谱数据
    status: Optional[str] = "success"
    validation: Optional[dict] = None
    suggestion: Optional[str] = None


class StreamChunk(BaseModel):
    type: str
    content: Optional[str] = None
    conversation_id: Optional[int] = None
    message: Optional[str] = None
    sources: Optional[List[dict]] = None
    metadata: Optional[dict] = None
    output_mode: Optional[str] = None
    status: Optional[str] = None


class ExportRequest(BaseModel):
    data: Union[TableData, ChartData]
    export_type: Literal["excel", "html"]
    filename: Optional[str] = None


class ExportResponse(BaseModel):
    success: bool
    filepath: Optional[str] = None
    download_url: Optional[str] = None
    message: Optional[str] = None


class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ConversationResponse(BaseModel):
    id: int
    title: str
    type: str
    created_at: datetime
    messages: List[MessageResponse] = []
    
    class Config:
        from_attributes = True
