from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Boolean, Enum as SQLEnum, Text
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional

from app.database import Base


class WritingTemplate(Base):
    __tablename__ = "writing_templates"
    __table_args__ = {"comment": "写作模板表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    template_id: Mapped[str] = mapped_column(String(50), unique=True, comment="模板唯一标识")
    name: Mapped[str] = mapped_column(String(100), comment="模板名称")
    category: Mapped[str] = mapped_column(
        SQLEnum("paper", "summary", "rewrite", "expand", "continue", "remove_ai", "reduce_similarity", "custom", name="template_category_enum"),
        comment="模板类型"
    )
    description: Mapped[Optional[str]] = mapped_column(String(255), comment="模板描述")
    icon: Mapped[Optional[str]] = mapped_column(String(50), comment="图标")
    prompt_template: Mapped[str] = mapped_column(Text, comment="Prompt模板")
    fields: Mapped[Optional[str]] = mapped_column(Text, comment="表单字段配置(JSON)")
    examples: Mapped[Optional[str]] = mapped_column(Text, comment="示例(JSON)")
    use_count: Mapped[int] = mapped_column(Integer, default=0, comment="使用次数")
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否VIP专属")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, comment="排序")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

