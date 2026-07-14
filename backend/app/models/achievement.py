"""
学习成就系统模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import enum


class AchievementType(str, enum.Enum):
    """成就类型"""
    LEARNING_HOURS = "learning_hours"  # 学习时长
    QUESTIONS_COUNT = "questions_count"  # 提问次数
    CONCEPTS_MASTERED = "concepts_mastered"  # 掌握概念
    FAVORITES_COUNT = "favorites_count"  # 收藏数量
    STREAK_DAYS = "streak_days"  # 连续学习天数
    SPECIAL = "special"  # 特殊成就


class Achievement(Base):
    """成就定义表"""
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)  # 成就名称
    description = Column(Text)  # 成就描述
    type = Column(Enum(AchievementType), nullable=False)  # 成就类型
    icon = Column(String(100))  # 图标名称
    requirement = Column(Integer, nullable=False)  # 达成要求（数值）
    points = Column(Integer, default=10)  # 成就积分
    badge_color = Column(String(50), default="primary")  # 徽章颜色
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    user_achievements = relationship("UserAchievement", back_populates="achievement")


class UserAchievement(Base):
    """用户成就表"""
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    achievement_id = Column(Integer, ForeignKey("achievements.id"), nullable=False)
    unlocked_at = Column(DateTime, default=datetime.utcnow)  # 解锁时间
    is_viewed = Column(Boolean, default=False)  # 是否已查看

    # 关系
    user = relationship("User", back_populates="achievements")
    achievement = relationship("Achievement", back_populates="user_achievements")


class LearningStreak(Base):
    """学习连续天数记录"""
    __tablename__ = "learning_streaks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    current_streak = Column(Integer, default=0)  # 当前连续天数
    longest_streak = Column(Integer, default=0)  # 最长连续天数
    last_activity_date = Column(DateTime)  # 最后活动日期
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="learning_streak", uselist=False)
