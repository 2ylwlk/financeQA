from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import enum


class LearningType(str, enum.Enum):
    QA = "qa"  # 问答
    CONCEPT = "concept"  # 概念解析
    NEWS = "news"  # 新闻解读


class LearningRecord(Base):
    """学习记录表"""
    __tablename__ = "learning_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    type = Column(String(20), nullable=False)  # Changed from Enum to String
    title = Column(String(500), nullable=False)
    content = Column(Text)  # 内容摘要
    source_id = Column(Integer)  # 来源ID（如conversation_id）
    source_type = Column(String(50))  # 来源类型
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="learning_records")


class StudyListStatus(str, enum.Enum):
    PENDING = "pending"  # 待学习
    IN_PROGRESS = "in_progress"  # 学习中
    COMPLETED = "completed"  # 已完成


class StudyList(Base):
    """学习清单表"""
    __tablename__ = "study_list"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content_id = Column(Integer, nullable=False)  # 内容ID
    content_type = Column(String(50), nullable=False)  # 内容类型：concept, news, course
    title = Column(String(500), nullable=False)
    status = Column(String(20), default="pending")  # Changed from Enum to String
    progress = Column(Float, default=0.0)  # 学习进度 0-100
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="study_list")


# FavoriteType enum for backward compatibility
class FavoriteType(str, enum.Enum):
    QA = "qa"
    CONCEPT = "concept"
    NEWS = "news"


class Favorite(Base):
    """收藏表"""
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content_id = Column(Integer, nullable=False)  # 内容ID
    content_type = Column(String(20), nullable=False)  # Changed from Enum to String
    title = Column(String(500), nullable=False)
    content = Column(Text)  # 收藏内容摘要
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="favorites")


class UserStats(Base):
    """用户学习统计表"""
    __tablename__ = "user_stats"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)

    # 统计数据
    questions_count = Column(Integer, default=0)  # 提问次数
    rag_usage_count = Column(Integer, default=0)  # RAG使用次数
    concept_analysis_count = Column(Integer, default=0)  # 概念解析次数
    news_analysis_count = Column(Integer, default=0)  # 新闻解读次数
    study_hours = Column(Float, default=0.0)  # 学习时长（小时）
    concepts_mastered = Column(Integer, default=0)  # 掌握概念数
    favorites_count = Column(Integer, default=0)  # 收藏数量
    weekly_activity = Column(Text)  # 周活跃度，JSON格式
    concept_mastery = Column(Text)  # 概念掌握度雷达图数据，JSON格式

    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="stats", uselist=False)
