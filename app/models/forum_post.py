from datetime import datetime
from sqlalchemy import String, Integer, BigInteger, DateTime, Boolean, Enum as SQLEnum, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List

from app.database import Base


class ForumPost(Base):
    __tablename__ = "forum_posts"
    __table_args__ = {"comment": "论坛帖子表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="作者ID")
    category_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("forum_categories.id", ondelete="SET NULL"), index=True, comment="分类ID")
    title: Mapped[str] = mapped_column(String(200), comment="标题")
    content: Mapped[str] = mapped_column(Text, comment="内容")
    content_type: Mapped[str] = mapped_column(
        SQLEnum("article", "image", "video", "mixed", name="content_type_enum"),
        default="article",
        comment="内容类型"
    )
    cover_image: Mapped[Optional[str]] = mapped_column(String(255), comment="封面图")
    tags: Mapped[Optional[str]] = mapped_column(String(255), comment="标签(逗号分隔)")
    view_count: Mapped[int] = mapped_column(Integer, default=0, comment="浏览次数")
    like_count: Mapped[int] = mapped_column(Integer, default=0, index=True, comment="点赞数")
    comment_count: Mapped[int] = mapped_column(Integer, default=0, comment="评论数")
    share_count: Mapped[int] = mapped_column(Integer, default=0, comment="分享数")
    is_top: Mapped[bool] = mapped_column(Boolean, default=False, index=True, comment="是否置顶")
    is_essence: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否精华")
    is_hot: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否热门")
    status: Mapped[str] = mapped_column(
        SQLEnum("published", "draft", "deleted", "banned", name="post_status_enum"),
        default="published",
        index=True,
        comment="状态"
    )
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), comment="发布IP")
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime, index=True, comment="发布时间")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="删除时间")

    user: Mapped["User"] = relationship("User", back_populates="forum_posts")
    category: Mapped[Optional["ForumCategory"]] = relationship("ForumCategory", back_populates="posts")
    media: Mapped[List["ForumPostMedia"]] = relationship("ForumPostMedia", back_populates="post", cascade="all, delete-orphan")
    comments: Mapped[List["ForumComment"]] = relationship("ForumComment", back_populates="post", cascade="all, delete-orphan")
    favorites: Mapped[List["ForumFavorite"]] = relationship("ForumFavorite", back_populates="post", cascade="all, delete-orphan")

