from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Numeric, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List

from app.database import Base


class VIPPackage(Base):
    __tablename__ = "vip_packages"
    __table_args__ = {"comment": "VIP套餐表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    name: Mapped[str] = mapped_column(String(50), comment="套餐名称")
    duration_days: Mapped[int] = mapped_column(Integer, comment="时长(天)")
    original_price: Mapped[float] = mapped_column(Numeric(10, 2), comment="原价")
    current_price: Mapped[float] = mapped_column(Numeric(10, 2), comment="现价")
    daily_limit: Mapped[int] = mapped_column(Integer, default=200, comment="每日请求限额")
    monthly_limit: Mapped[int] = mapped_column(Integer, default=5000, comment="每月请求限额")
    features: Mapped[Optional[str]] = mapped_column(Text, comment="特权描述(JSON)")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, comment="排序")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

    subscriptions: Mapped[List["UserVIPSubscription"]] = relationship(
        "UserVIPSubscription", 
        back_populates="package"
    )

