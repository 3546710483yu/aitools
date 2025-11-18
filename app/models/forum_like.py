from datetime import datetime
from sqlalchemy import Integer, BigInteger, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

from app.database import Base


class ForumLike(Base):
    __tablename__ = "forum_likes"
    __table_args__ = {"comment": "点赞表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="用户ID")
    target_type: Mapped[str] = mapped_column(
        SQLEnum("post", "comment", name="like_target_type_enum"),
        index=True,
        comment="目标类型"
    )
    target_id: Mapped[int] = mapped_column(BigInteger, index=True, comment="目标ID")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")

    user: Mapped["User"] = relationship("User", back_populates="forum_likes")

