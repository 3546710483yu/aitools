# 历史记录模型

from datetime import datetime
from sqlalchemy import String, Integer, BigInteger, DateTime, Boolean, Enum as SQLEnum, Text, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List, Dict, Any

from app.database import Base


class History(Base):
    __tablename__ = "history"
    __table_args__ = {"comment": "历史记录表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="用户ID")
    type: Mapped[str] = mapped_column(
        SQLEnum("resume", "email", "summary", "writing", "video_generation", "image_generation", name="history_type_enum"),
        index=True,
        comment="类型"
    )
    sub_type: Mapped[Optional[str]] = mapped_column(String(50), index=True, comment="子类型")
    title: Mapped[Optional[str]] = mapped_column(String(200), comment="记录标题")
    input_text: Mapped[str] = mapped_column(Text, comment="用户输入内容")
    output_text: Mapped[str] = mapped_column(Text, comment="AI输出内容")
    metadata_json: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, comment="元数据")
    is_starred: Mapped[bool] = mapped_column(Boolean, default=False, index=True, comment="是否收藏")
    view_count: Mapped[int] = mapped_column(Integer, default=0, comment="查看次数")
    word_count: Mapped[Optional[int]] = mapped_column(Integer, comment="字数统计")
    processing_time: Mapped[Optional[int]] = mapped_column(Integer, comment="处理耗时(毫秒)")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="软删除时间")

    # 关系
    user: Mapped[Optional["User"]] = relationship("User", back_populates="histories")
    feedbacks: Mapped[List["Feedback"]] = relationship("Feedback", back_populates="history")
    share_links: Mapped[List["ShareLink"]] = relationship("ShareLink", back_populates="history", cascade="all, delete-orphan")
    history_tags: Mapped[List["HistoryTag"]] = relationship("HistoryTag", back_populates="history", cascade="all, delete-orphan")

