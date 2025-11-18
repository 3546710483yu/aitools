# 聊天消息模型

from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, Dict, Any

from app.database import Base


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    __table_args__ = {"comment": "AI聊天消息表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    session_id: Mapped[int] = mapped_column(Integer, ForeignKey("chat_sessions.id", ondelete="CASCADE"), index=True, comment="会话ID")
    role: Mapped[str] = mapped_column(String(20), comment="角色: system/user/assistant")
    content: Mapped[str] = mapped_column(Text, comment="消息内容")
    tokens: Mapped[Optional[int]] = mapped_column(Integer, comment="token消耗")
    processing_time: Mapped[Optional[int]] = mapped_column(Integer, comment="处理耗时(毫秒)")
    metadata_json: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, comment="元数据")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True, comment="创建时间")

    # 关系
    session: Mapped["ChatSession"] = relationship("ChatSession", back_populates="messages")

