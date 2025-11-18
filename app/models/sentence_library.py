from datetime import datetime
from sqlalchemy import String, Integer, BigInteger, DateTime, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional

from app.database import Base


class SentenceLibrary(Base):
    __tablename__ = "sentence_library"
    __table_args__ = {"comment": "句子库表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    category: Mapped[str] = mapped_column(String(50), index=True, comment="分类")
    scene: Mapped[Optional[str]] = mapped_column(String(50), index=True, comment="使用场景")
    sentence: Mapped[str] = mapped_column(Text, comment="句子内容")
    translation: Mapped[Optional[str]] = mapped_column(Text, comment="翻译")
    keywords: Mapped[Optional[str]] = mapped_column(String(255), comment="关键词(逗号分隔)")
    use_count: Mapped[int] = mapped_column(Integer, default=0, comment="使用次数")
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否VIP专属")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")

