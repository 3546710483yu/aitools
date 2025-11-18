from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Boolean, Enum as SQLEnum, Text
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional

from app.database import Base


class WritingPrompt(Base):
    __tablename__ = "writing_prompts"
    __table_args__ = {"comment": "写作提示词表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    prompt_key: Mapped[str] = mapped_column(String(50), unique=True, comment="提示词标识")
    name: Mapped[str] = mapped_column(String(100), comment="名称")
    prompt_type: Mapped[str] = mapped_column(
        SQLEnum("paper", "summary", "rewrite", "expand", "continue", "remove_ai", "reduce_similarity", "custom", name="prompt_type_enum"),
        index=True,
        comment="类型"
    )
    system_prompt: Mapped[Optional[str]] = mapped_column(Text, comment="系统提示词")
    user_prompt_template: Mapped[str] = mapped_column(Text, comment="用户提示词模板")
    parameters: Mapped[Optional[str]] = mapped_column(Text, comment="参数配置(JSON)")
    version: Mapped[str] = mapped_column(String(20), default="v1.0", comment="版本")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

