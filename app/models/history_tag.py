# 历史记录标签关联模型

from datetime import datetime
from sqlalchemy import BigInteger, Integer, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class HistoryTag(Base):
    __tablename__ = "history_tags"
    __table_args__ = {"comment": "历史记录标签关联表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    history_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("history.id", ondelete="CASCADE"), index=True, comment="历史记录ID")
    tag_id: Mapped[int] = mapped_column(Integer, ForeignKey("user_tags.id", ondelete="CASCADE"), index=True, comment="标签ID")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")

    # 关系
    history: Mapped["History"] = relationship("History", back_populates="history_tags")
    tag: Mapped["UserTag"] = relationship("UserTag", back_populates="history_tags")

