# 邮件场景模型

from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Boolean, Enum as SQLEnum, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional, Dict, Any

from app.database import Base


class EmailScene(Base):
    __tablename__ = "email_scenes"
    __table_args__ = {"comment": "邮件场景表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    scene_id: Mapped[str] = mapped_column(String(50), unique=True, comment="场景唯一标识")
    name: Mapped[str] = mapped_column(String(100), comment="场景名称")
    description: Mapped[Optional[str]] = mapped_column(String(255), comment="场景描述")
    category: Mapped[str] = mapped_column(
        SQLEnum("job", "work", "academic", "daily", name="email_category_enum"),
        index=True,
        comment="分类"
    )
    icon: Mapped[Optional[str]] = mapped_column(String(50), comment="图标名称")
    fields: Mapped[Dict[str, Any]] = mapped_column(JSON, comment="表单字段配置")
    default_tone: Mapped[str] = mapped_column(
        SQLEnum("formal", "casual", "friendly", "urgent", name="email_tone_enum"),
        default="formal",
        comment="默认语气"
    )
    default_style: Mapped[str] = mapped_column(
        SQLEnum("concise", "detailed", "sincere", name="email_style_enum"),
        default="concise",
        comment="默认风格"
    )
    prompt_template: Mapped[str] = mapped_column(Text, comment="Prompt模板")
    use_count: Mapped[int] = mapped_column(Integer, default=0, index=True, comment="使用次数")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, index=True, comment="排序顺序")
    status: Mapped[bool] = mapped_column(Boolean, default=True, comment="状态: 0-禁用, 1-启用")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

