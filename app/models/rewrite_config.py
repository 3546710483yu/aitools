from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Boolean, Enum as SQLEnum, Text
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional

from app.database import Base


class RewriteConfig(Base):
    __tablename__ = "rewrite_configs"
    __table_args__ = {"comment": "AI改写配置表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    config_key: Mapped[str] = mapped_column(String(50), unique=True, comment="配置标识")
    name: Mapped[str] = mapped_column(String(100), comment="配置名称")
    rewrite_type: Mapped[str] = mapped_column(
        SQLEnum("remove_ai", "reduce_similarity", "polish", "formal", "casual", name="rewrite_type_enum"),
        index=True,
        comment="改写类型"
    )
    description: Mapped[Optional[str]] = mapped_column(String(255), comment="描述")
    strategies: Mapped[str] = mapped_column(Text, comment="改写策略(JSON)")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

