from datetime import datetime
from sqlalchemy import String, Integer, BigInteger, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

from app.database import Base


class ForumPostMedia(Base):
    __tablename__ = "forum_post_media"
    __table_args__ = {"comment": "帖子媒体文件表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    post_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("forum_posts.id", ondelete="CASCADE"), index=True, comment="帖子ID")
    media_type: Mapped[str] = mapped_column(
        SQLEnum("image", "video", name="media_type_enum"),
        comment="媒体类型"
    )
    url: Mapped[str] = mapped_column(String(500), comment="文件URL")
    thumbnail_url: Mapped[Optional[str]] = mapped_column(String(500), comment="缩略图URL")
    file_size: Mapped[Optional[int]] = mapped_column(BigInteger, comment="文件大小(字节)")
    width: Mapped[Optional[int]] = mapped_column(Integer, comment="宽度")
    height: Mapped[Optional[int]] = mapped_column(Integer, comment="高度")
    duration: Mapped[Optional[int]] = mapped_column(Integer, comment="时长(秒)")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, comment="排序")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")

    post: Mapped["ForumPost"] = relationship("ForumPost", back_populates="media")

