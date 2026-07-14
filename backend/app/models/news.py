from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import enum


class NewsCategory(str, enum.Enum):
    MACRO = "macro"  # 宏观政策
    MARKET = "market"  # 市场趋势
    BANKING = "banking"  # 银行
    PERSONAL = "personal"  # 个人金融
    POLICY = "policy"  # 政策法规
    SECURITIES = "securities"  # 证券业
    INTERNATIONAL = "international"  # 国际金融
    OTHER = "other"  # 其他


class News(Base):
    """新闻表"""
    __tablename__ = "news"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    summary = Column(Text)  # 摘要
    source = Column(String(200))  # 来源
    source_url = Column(String(1000))  # 原文链接
    image_url = Column(String(1000))  # 图片链接
    category = Column(Enum(NewsCategory), default=NewsCategory.OTHER)
    tags = Column(String(500))  # 标签，JSON字符串
    published_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 新增字段
    is_analyzed = Column(Boolean, default=False)  # 是否已分析
    view_count = Column(Integer, default=0)  # 浏览次数

    # 关系
    analyses = relationship("NewsAnalysis", back_populates="news", cascade="all, delete-orphan")
    favorites = relationship("NewsFavorite", back_populates="news", cascade="all, delete-orphan")
    shares = relationship("NewsShare", back_populates="news", cascade="all, delete-orphan")


class NewsAnalysis(Base):
    """新闻AI分析表"""
    __tablename__ = "news_analyses"

    id = Column(Integer, primary_key=True, index=True)
    news_id = Column(Integer, ForeignKey("news.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # AI分析结果
    summary = Column(Text)  # 摘要
    concepts = Column(Text)  # 涉及概念，JSON数组
    policy_goal = Column(Text)  # 政策目标
    market_impact = Column(Text)  # 市场影响
    personal_impact = Column(Text)  # 个人影响
    risk_warning = Column(Text)  # 风险提示
    investment_advice = Column(Text)  # 投资建议
    
    # 新增分析字段
    sentiment_score = Column(String(20))  # 情感分析：positive/negative/neutral
    importance_level = Column(String(20))  # 重要程度：high/medium/low
    time_sensitivity = Column(String(20))  # 时效性：urgent/normal/low

    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    news = relationship("News", back_populates="analyses")
    user = relationship("User", back_populates="news_analyses")


class NewsFavorite(Base):
    """新闻收藏"""
    __tablename__ = "news_favorites"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    news_id = Column(Integer, ForeignKey("news.id"), nullable=True)  # 本地新闻ID，可为空
    external_news_id = Column(String(200), nullable=True)  # 外部新闻ID
    news_title = Column(String(500), nullable=True)  # 新闻标题（用于外部新闻）
    news_content = Column(Text, nullable=True)  # 新闻内容（用于外部新闻）
    news_source = Column(String(200), nullable=True)  # 新闻来源（用于外部新闻）
    news_url = Column(String(1000), nullable=True)  # 新闻链接（用于外部新闻）
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关联
    user = relationship("User")
    news = relationship("News", back_populates="favorites")


class NewsShare(Base):
    """新闻分享记录"""
    __tablename__ = "news_shares"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    news_id = Column(Integer, ForeignKey("news.id"), nullable=True)  # 本地新闻ID，可为空
    external_news_id = Column(String(200), nullable=True)  # 外部新闻ID
    share_type = Column(String(50))  # 分享类型：link/pdf/image
    share_url = Column(String(1000))  # 分享链接
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关联
    user = relationship("User")
    news = relationship("News", back_populates="shares")
