# AI调用日志模型

from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, BigInteger, Integer, DateTime, Enum as SQLEnum, Text, DECIMAL, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

from app.database import Base


class AICallLog(Base):
    __tablename__ = "ai_call_logs"
    __table_args__ = {"comment": "AI调用日志表"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="用户ID")
    history_id: Mapped[Optional[int]] = mapped_column(BigInteger, comment="关联的历史记录ID")
    provider: Mapped[str] = mapped_column(String(50), index=True, comment="AI提供商: qwen, ernie, openai")
    model: Mapped[str] = mapped_column(String(50), index=True, comment="模型名称")
    function_name: Mapped[Optional[str]] = mapped_column(String(100), comment="功能名称")
    prompt_tokens: Mapped[Optional[int]] = mapped_column(Integer, comment="Prompt token数")
    completion_tokens: Mapped[Optional[int]] = mapped_column(Integer, comment="完成token数")
    total_tokens: Mapped[Optional[int]] = mapped_column(Integer, comment="总token数")
    cost: Mapped[Optional[Decimal]] = mapped_column(DECIMAL(10, 6), comment="成本(元)")
    latency: Mapped[Optional[int]] = mapped_column(Integer, comment="响应时间(毫秒)")
    status: Mapped[str] = mapped_column(
        SQLEnum("success", "failed", "timeout", name="ai_status_enum"),
        index=True,
        comment="状态"
    )
    error_code: Mapped[Optional[str]] = mapped_column(String(50), comment="错误码")
    error_message: Mapped[Optional[str]] = mapped_column(Text, comment="错误信息")
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), comment="用户IP")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True, comment="创建时间")

    # 关系
    user: Mapped[Optional["User"]] = relationship("User", back_populates="ai_call_logs")

