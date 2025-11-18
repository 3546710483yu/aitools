# 用户标签模型

from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List

from app.database import Base


class UserTag(Base):
    __tablename__ = "user_tags"
    __table_args__ = {"comment": "用户标签表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="用户ID")
    tag_name: Mapped[str] = mapped_column(String(50), comment="标签名称")
    tag_color: Mapped[str] = mapped_column(String(20), default="#1890ff", comment="标签颜色")
    use_count: Mapped[int] = mapped_column(Integer, default=0, comment="使用次数")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

    # 关系
    user: Mapped["User"] = relationship("User", back_populates="user_tags")
    history_tags: Mapped[List["HistoryTag"]] = relationship("HistoryTag", back_populates="tag", cascade="all, delete-orphan")

