from datetime import datetime, date
from sqlalchemy import Integer, BigInteger, Date, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class WritingStatistics(Base):
    __tablename__ = "writing_statistics"
    __table_args__ = {"comment": "写作统计表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), comment="用户ID")
    stat_date: Mapped[date] = mapped_column(Date, index=True, comment="统计日期")
    task_type: Mapped[str] = mapped_column(
        SQLEnum("paper", "summary", "rewrite", "expand", "continue", "remove_ai", "reduce_similarity", "custom", name="writing_stats_type_enum"),
        comment="任务类型"
    )
    task_count: Mapped[int] = mapped_column(Integer, default=0, comment="任务数量")
    success_count: Mapped[int] = mapped_column(Integer, default=0, comment="成功数量")
    failed_count: Mapped[int] = mapped_column(Integer, default=0, comment="失败数量")
    total_words: Mapped[int] = mapped_column(Integer, default=0, comment="总字数")
    total_tokens: Mapped[int] = mapped_column(Integer, default=0, comment="总token数")
    total_time: Mapped[int] = mapped_column(Integer, default=0, comment="总耗时(毫秒)")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

    user: Mapped["User"] = relationship("User", back_populates="writing_statistics")

