from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional


# ==================== Learning Record Schemas ====================
class LearningRecordBase(BaseModel):
    type: str  # Changed from LearningType enum to str
    title: str
    content: Optional[str] = None
    source_id: Optional[int] = None
    source_type: Optional[str] = None


class LearningRecordCreate(LearningRecordBase):
    pass


class LearningRecordResponse(LearningRecordBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== Study List Schemas ====================
class StudyListBase(BaseModel):
    content_id: int
    content_type: str
    title: str
    status: str = "pending"  # Changed from StudyListStatus enum to str
    progress: float = 0.0


class StudyListCreate(StudyListBase):
    pass


class StudyListUpdate(BaseModel):
    status: Optional[str] = None  # Changed from StudyListStatus enum to str
    progress: Optional[float] = None


class StudyListResponse(StudyListBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== Favorite Schemas ====================
class FavoriteBase(BaseModel):
    content_id: int
    content_type: str  # Changed from FavoriteType enum to str
    title: str
    content: Optional[str] = None


class FavoriteCreate(FavoriteBase):
    pass


class FavoriteResponse(FavoriteBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== User Stats Schemas ====================
class WeeklyActivity(BaseModel):
    day: str
    hours: float


class ConceptMastery(BaseModel):
    category: str
    score: float


class UserStatsBase(BaseModel):
    questions_count: int = 0
    rag_usage_count: int = 0
    concept_analysis_count: int = 0
    news_analysis_count: int = 0
    study_hours: float = 0.0
    concepts_mastered: int = 0
    favorites_count: int = 0
    weekly_activity: Optional[List[WeeklyActivity]] = None
    concept_mastery: Optional[List[ConceptMastery]] = None


class UserStatsResponse(UserStatsBase):
    id: int
    user_id: int
    updated_at: datetime

    class Config:
        from_attributes = True


class UserDashboardStats(BaseModel):
    questions_count: int
    study_hours: float
    concepts_mastered: int
    favorites_count: int
    weekly_activity: List[WeeklyActivity]
    concept_mastery: List[ConceptMastery]
