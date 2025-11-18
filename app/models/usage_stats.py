# 使用统计模型

from datetime import datetime, date
from sqlalchemy import String, BigInteger, Integer, Date, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

from app.database import Base


class UsageStats(Base):
    __tablename__ = "usage_stats"
    __table_args__ = {"comment": "使用统计表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), comment="用户ID")
    stat_date: Mapped[date] = mapped_column(Date, index=True, comment="统计日期")
    type: Mapped[str] = mapped_column(
        SQLEnum("resume", "email", "summary", "chat", "writing", "ai_media", name="stats_type_enum"),
        index=True,
        comment="类型"
    )
    sub_type: Mapped[Optional[str]] = mapped_column(String(50), comment="子类型")
    count: Mapped[int] = mapped_column(Integer, default=0, comment="使用次数")
    total_words: Mapped[int] = mapped_column(Integer, default=0, comment="总字数")
    total_time: Mapped[int] = mapped_column(Integer, default=0, comment="总耗时(秒)")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

    # 关系
    user: Mapped[Optional["User"]] = relationship("User", back_populates="usage_stats")

