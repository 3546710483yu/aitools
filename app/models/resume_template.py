# 简历模板模型

from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, Integer, DateTime, Boolean, Enum as SQLEnum, JSON, DECIMAL
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional, Dict, Any

from app.database import Base


class ResumeTemplate(Base):
    __tablename__ = "resume_templates"
    __table_args__ = {"comment": "简历模板表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    template_id: Mapped[str] = mapped_column(String(50), unique=True, comment="模板唯一标识")
    name: Mapped[str] = mapped_column(String(100), comment="模板名称")
    description: Mapped[Optional[str]] = mapped_column(String(255), comment="模板描述")
    category: Mapped[str] = mapped_column(
        SQLEnum("technical", "business", "academic", name="template_category_enum"),
        index=True,
        comment="类型"
    )
    template_data: Mapped[Dict[str, Any]] = mapped_column(JSON, comment="模板配置")
    preview_url: Mapped[Optional[str]] = mapped_column(String(255), comment="预览图URL")
    is_free: Mapped[bool] = mapped_column(Boolean, default=True, index=True, comment="是否免费")
    download_count: Mapped[int] = mapped_column(Integer, default=0, index=True, comment="下载次数")
    rating: Mapped[Optional[Decimal]] = mapped_column(DECIMAL(3, 2), comment="评分(0.00-5.00)")
    status: Mapped[bool] = mapped_column(Boolean, default=True, comment="状态: 0-下架, 1-上架")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

