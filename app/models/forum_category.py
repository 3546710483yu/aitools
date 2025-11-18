from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List

from app.database import Base


class ForumCategory(Base):
    __tablename__ = "forum_categories"
    __table_args__ = {"comment": "论坛分类表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    name: Mapped[str] = mapped_column(String(50), comment="分类名称")
    description: Mapped[Optional[str]] = mapped_column(String(255), comment="分类描述")
    icon: Mapped[Optional[str]] = mapped_column(String(100), comment="图标")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, comment="排序")
    post_count: Mapped[int] = mapped_column(Integer, default=0, comment="帖子数")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

    posts: Mapped[List["ForumPost"]] = relationship("ForumPost", back_populates="category")

