# 分享链接模型

from datetime import datetime
from sqlalchemy import String, Integer, BigInteger, DateTime, Enum as SQLEnum, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

from app.database import Base


class ShareLink(Base):
    __tablename__ = "share_links"
    __table_args__ = {"comment": "分享链接表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    share_id: Mapped[str] = mapped_column(String(64), unique=True, comment="分享ID(UUID)")
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="创建用户ID")
    history_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("history.id", ondelete="CASCADE"), comment="关联的历史记录ID")
    type: Mapped[str] = mapped_column(
        SQLEnum("resume", "email", "summary", name="share_type_enum"),
        comment="内容类型"
    )
    content: Mapped[str] = mapped_column(Text, comment="分享内容")
    password: Mapped[Optional[str]] = mapped_column(String(20), comment="访问密码")
    view_count: Mapped[int] = mapped_column(Integer, default=0, comment="查看次数")
    max_views: Mapped[Optional[int]] = mapped_column(Integer, comment="最大查看次数")
    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True, comment="过期时间")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True, comment="创建时间")

    # 关系
    user: Mapped[Optional["User"]] = relationship("User", back_populates="share_links")
    history: Mapped[Optional["History"]] = relationship("History", back_populates="share_links")

