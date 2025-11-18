# 用户反馈模型

from datetime import datetime
from sqlalchemy import String, BigInteger, Integer, DateTime, Enum as SQLEnum, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

from app.database import Base


class Feedback(Base):
    __tablename__ = "feedback"
    __table_args__ = {"comment": "用户反馈表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="用户ID")
    history_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("history.id", ondelete="SET NULL"), index=True, comment="关联的历史记录ID")
    type: Mapped[str] = mapped_column(
        SQLEnum("resume", "email", "summary", name="feedback_type_enum"),
        index=True,
        comment="功能类型"
    )
    satisfaction: Mapped[str] = mapped_column(
        SQLEnum("satisfied", "unsatisfied", name="satisfaction_enum"),
        index=True,
        comment="满意度"
    )
    reason: Mapped[Optional[str]] = mapped_column(Text, comment="不满意原因")
    suggestion: Mapped[Optional[str]] = mapped_column(Text, comment="改进建议")
    rating: Mapped[Optional[int]] = mapped_column(Integer, comment="评分(1-5)")
    tags: Mapped[Optional[str]] = mapped_column(String(255), comment="标签(逗号分隔)")
    status: Mapped[str] = mapped_column(
        SQLEnum("pending", "processed", name="feedback_status_enum"),
        default="pending",
        index=True,
        comment="状态"
    )
    admin_reply: Mapped[Optional[str]] = mapped_column(Text, comment="管理员回复")
    replied_at: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="回复时间")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True, comment="创建时间")

    # 关系
    user: Mapped[Optional["User"]] = relationship("User", back_populates="feedbacks")
    history: Mapped[Optional["History"]] = relationship("History", back_populates="feedbacks")

