# 用户模型

from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Boolean, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List

from app.database import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"comment": "用户表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    phone: Mapped[Optional[str]] = mapped_column(String(20), unique=True, index=True, comment="手机号")
    email: Mapped[Optional[str]] = mapped_column(String(100), unique=True, index=True, comment="邮箱")
    nickname: Mapped[Optional[str]] = mapped_column(String(50), comment="昵称")
    password_hash: Mapped[Optional[str]] = mapped_column(String(255), comment="密码哈希值")
    avatar_url: Mapped[Optional[str]] = mapped_column(String(255), comment="头像URL")
    user_type: Mapped[str] = mapped_column(
        SQLEnum("free", "premium", name="user_type_enum"),
        default="free",
        comment="用户类型"
    )
    vip_expire_at: Mapped[Optional[datetime]] = mapped_column(DateTime, index=True, comment="VIP过期时间")
    status: Mapped[bool] = mapped_column(Boolean, default=True, index=True, comment="状态: 0-禁用, 1-正常")
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="最后登录时间")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="软删除时间")

    # 关系
    histories: Mapped[List["History"]] = relationship("History", back_populates="user", cascade="all, delete-orphan")
    jd_analyses: Mapped[List["JDAnalysis"]] = relationship("JDAnalysis", back_populates="user", cascade="all, delete-orphan")
    feedbacks: Mapped[List["Feedback"]] = relationship("Feedback", back_populates="user", cascade="all, delete-orphan")
    usage_stats: Mapped[List["UsageStats"]] = relationship("UsageStats", back_populates="user", cascade="all, delete-orphan")
    ai_call_logs: Mapped[List["AICallLog"]] = relationship("AICallLog", back_populates="user", cascade="all, delete-orphan")
    share_links: Mapped[List["ShareLink"]] = relationship("ShareLink", back_populates="user", cascade="all, delete-orphan")
    user_tags: Mapped[List["UserTag"]] = relationship("UserTag", back_populates="user", cascade="all, delete-orphan")
    chat_sessions: Mapped[List["ChatSession"]] = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")
    vip_subscriptions: Mapped[List["UserVIPSubscription"]] = relationship("UserVIPSubscription", back_populates="user", cascade="all, delete-orphan")
    forum_posts: Mapped[List["ForumPost"]] = relationship("ForumPost", back_populates="user", cascade="all, delete-orphan")
    forum_comments: Mapped[List["ForumComment"]] = relationship("ForumComment", back_populates="user", cascade="all, delete-orphan")
    forum_likes: Mapped[List["ForumLike"]] = relationship("ForumLike", back_populates="user", cascade="all, delete-orphan")
    forum_favorites: Mapped[List["ForumFavorite"]] = relationship("ForumFavorite", back_populates="user", cascade="all, delete-orphan")
    writing_tasks: Mapped[List["WritingTask"]] = relationship("WritingTask", back_populates="user", cascade="all, delete-orphan")
    glossary: Mapped[List["UserGlossary"]] = relationship("UserGlossary", back_populates="user", cascade="all, delete-orphan")
    writing_statistics: Mapped[List["WritingStatistics"]] = relationship("WritingStatistics", back_populates="user", cascade="all, delete-orphan")

