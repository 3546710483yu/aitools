from datetime import datetime
from sqlalchemy import String, Integer, BigInteger, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

from app.database import Base


class UserGlossary(Base):
    __tablename__ = "user_glossary"
    __table_args__ = {"comment": "用户词汇表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="用户ID")
    word: Mapped[str] = mapped_column(String(100), index=True, comment="词汇")
    translation: Mapped[Optional[str]] = mapped_column(String(255), comment="翻译/释义")
    category: Mapped[Optional[str]] = mapped_column(String(50), index=True, comment="分类")
    example: Mapped[Optional[str]] = mapped_column(Text, comment="例句")
    note: Mapped[Optional[str]] = mapped_column(Text, comment="笔记")
    use_count: Mapped[int] = mapped_column(Integer, default=0, comment="使用次数")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

    user: Mapped["User"] = relationship("User", back_populates="glossary")

