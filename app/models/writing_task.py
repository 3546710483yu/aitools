from datetime import datetime
from sqlalchemy import String, Integer, BigInteger, DateTime, Enum as SQLEnum, ForeignKey, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, Dict, Any

from app.database import Base


class WritingTask(Base):
    __tablename__ = "writing_tasks"
    __table_args__ = {"comment": "写作任务表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="用户ID")
    template_id: Mapped[str] = mapped_column(String(50), comment="模板ID")
    task_type: Mapped[str] = mapped_column(
        SQLEnum("paper", "summary", "rewrite", "expand", "continue", "remove_ai", "reduce_similarity", "custom", name="task_type_enum"),
        index=True,
        comment="任务类型"
    )
    title: Mapped[Optional[str]] = mapped_column(String(200), comment="任务标题")
    input_text: Mapped[str] = mapped_column(Text, comment="输入内容")
    output_text: Mapped[Optional[str]] = mapped_column(Text, comment="输出内容")
    parameters: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, comment="任务参数")
    status: Mapped[str] = mapped_column(
        SQLEnum("pending", "processing", "completed", "failed", name="task_status_enum"),
        default="pending",
        index=True,
        comment="状态"
    )
    ai_model: Mapped[Optional[str]] = mapped_column(String(50), comment="AI模型")
    tokens_used: Mapped[Optional[int]] = mapped_column(Integer, comment="消耗token数")
    processing_time: Mapped[Optional[int]] = mapped_column(Integer, comment="处理耗时(毫秒)")
    error_message: Mapped[Optional[str]] = mapped_column(Text, comment="错误信息")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

    user: Mapped["User"] = relationship("User", back_populates="writing_tasks")

