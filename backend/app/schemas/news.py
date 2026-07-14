from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import List, Optional
from app.models.news import NewsCategory
import json


class NewsBase(BaseModel):
    title: str
    content: str
    summary: Optional[str] = None
    source: Optional[str] = None
    source_url: Optional[str] = None
    image_url: Optional[str] = None
    category: NewsCategory = NewsCategory.OTHER
    tags: Optional[str] = None


class NewsCreate(NewsBase):
    pass


class NewsResponse(NewsBase):
    id: int
    published_at: datetime
    created_at: datetime
    view_count: int = 0
    is_analyzed: bool = False
    tags: Optional[List[str]] = None

    @field_validator('tags', mode='before')
    @classmethod
    def parse_tags(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except:
                return []
        return v

    class Config:
        from_attributes = True


class NewsListResponse(BaseModel):
    id: int
    title: str
    summary: Optional[str] = None
    content: Optional[str] = None
    source: Optional[str] = None
    source_url: Optional[str] = None
    image_url: Optional[str] = None
    category: NewsCategory
    published_at: datetime
    view_count: int = 0
    is_analyzed: bool = False
    tags: Optional[List[str]] = None

    @field_validator('tags', mode='before')
    @classmethod
    def parse_tags(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except:
                return []
        return v

    class Config:
        from_attributes = True


class NewsAnalysisRequest(BaseModel):
    title: str
    content: str
    source: Optional[str] = None
    url: Optional[str] = None


class NewsAnalysisResponse(BaseModel):
    id: int
    news_id: int
    summary: str
    concepts: List[str]
    policy_goal: str
    market_impact: str
    personal_impact: str
    risk_warning: str
    investment_advice: Optional[str] = None
    sentiment_score: Optional[str] = None
    importance_level: Optional[str] = None
    time_sensitivity: Optional[str] = None
    created_at: datetime

    @field_validator('concepts', mode='before')
    @classmethod
    def parse_concepts(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except:
                return []
        return v

    class Config:
        from_attributes = True


class NewsAnalysisCreate(BaseModel):
    news_id: int
    summary: str
    concepts: List[str]
    policy_goal: str
    market_impact: str
    personal_impact: str
    risk_warning: str
    investment_advice: Optional[str] = None
    sentiment_score: Optional[str] = None
    importance_level: Optional[str] = None
    time_sensitivity: Optional[str] = None


class NewsFavoriteResponse(BaseModel):
    id: int
    news_id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class NewsShareRequest(BaseModel):
    share_type: str  # link, pdf, image


class NewsShareResponse(BaseModel):
    id: int
    news_id: int
    user_id: int
    share_type: str
    share_url: str
    created_at: datetime

    class Config:
        from_attributes = True


class NewsSearchResponse(BaseModel):
    id: Optional[int] = None
    title: str
    content: str
    summary: Optional[str] = None
    source: Optional[str] = None
    published_at: datetime
    is_local: bool = True
    url: Optional[str] = None
