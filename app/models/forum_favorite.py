from datetime import datetime
from sqlalchemy import Integer, BigInteger, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ForumFavorite(Base):
    __tablename__ = "forum_favorites"
    __table_args__ = {"comment": "用户收藏表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="用户ID")
    post_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("forum_posts.id", ondelete="CASCADE"), index=True, comment="帖子ID")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")

    user: Mapped["User"] = relationship("User", back_populates="forum_favorites")
    post: Mapped["ForumPost"] = relationship("ForumPost", back_populates="favorites")

