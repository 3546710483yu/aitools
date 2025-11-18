from datetime import datetime
from sqlalchemy import String, Integer, BigInteger, DateTime, Enum as SQLEnum, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List

from app.database import Base


class ForumComment(Base):
    __tablename__ = "forum_comments"
    __table_args__ = {"comment": "论坛评论表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    post_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("forum_posts.id", ondelete="CASCADE"), index=True, comment="帖子ID")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="评论者ID")
    parent_id: Mapped[Optional[int]] = mapped_column(BigInteger, index=True, comment="父评论ID(回复)")
    root_id: Mapped[Optional[int]] = mapped_column(BigInteger, index=True, comment="根评论ID")
    reply_to_user_id: Mapped[Optional[int]] = mapped_column(Integer, comment="回复的用户ID")
    content: Mapped[str] = mapped_column(Text, comment="评论内容")
    like_count: Mapped[int] = mapped_column(Integer, default=0, comment="点赞数")
    reply_count: Mapped[int] = mapped_column(Integer, default=0, comment="回复数")
    status: Mapped[str] = mapped_column(
        SQLEnum("published", "deleted", "banned", name="comment_status_enum"),
        default="published",
        comment="状态"
    )
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), comment="评论IP")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="删除时间")

    post: Mapped["ForumPost"] = relationship("ForumPost", back_populates="comments")
    user: Mapped["User"] = relationship("User", back_populates="forum_comments")

