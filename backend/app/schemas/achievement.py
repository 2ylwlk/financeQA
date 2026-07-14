"""
成就系统数据模型
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.achievement import AchievementType


class AchievementBase(BaseModel):
    name: str
    description: Optional[str] = None
    type: AchievementType
    icon: Optional[str] = None
    requirement: int
    points: int = 10
    badge_color: str = "primary"


class AchievementResponse(AchievementBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserAchievementResponse(BaseModel):
    id: int
    user_id: int
    achievement_id: int
    unlocked_at: datetime
    is_viewed: bool
    achievement: AchievementResponse

    class Config:
        from_attributes = True


class LearningStreakResponse(BaseModel):
    current_streak: int
    longest_streak: int
    last_activity_date: Optional[datetime] = None

    class Config:
        from_attributes = True
