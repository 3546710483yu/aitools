# 聊天会话模型

from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List, Dict, Any

from app.database import Base


class ChatSession(Base):
    __tablename__ = "chat_sessions"
    __table_args__ = {"comment": "AI聊天会话表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="用户ID")
    title: Mapped[str] = mapped_column(String(200), default="新对话", comment="会话标题")
    ai_model: Mapped[str] = mapped_column(String(50), default="deepseek-chat", comment="使用的AI模型")
    ai_provider: Mapped[str] = mapped_column(String(50), default="deepseek", comment="AI提供者")
    message_count: Mapped[int] = mapped_column(Integer, default=0, comment="消息数量")
    total_tokens: Mapped[int] = mapped_column(Integer, default=0, comment="总token消耗")
    metadata_json: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, comment="元数据")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="软删除时间")

    # 关系
    user: Mapped[Optional["User"]] = relationship("User", back_populates="chat_sessions")
    messages: Mapped[List["ChatMessage"]] = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")

