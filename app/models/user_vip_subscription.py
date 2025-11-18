from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Numeric, Enum as SQLEnum, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

from app.database import Base


class UserVIPSubscription(Base):
    __tablename__ = "user_vip_subscriptions"
    __table_args__ = {"comment": "用户VIP订阅表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="用户ID")
    package_id: Mapped[int] = mapped_column(Integer, ForeignKey("vip_packages.id"), comment="套餐ID")
    order_no: Mapped[str] = mapped_column(String(50), unique=True, index=True, comment="订单号")
    payment_method: Mapped[Optional[str]] = mapped_column(
        SQLEnum("alipay", "wechat", "bank", "other", name="payment_method_enum"),
        comment="支付方式"
    )
    payment_amount: Mapped[float] = mapped_column(Numeric(10, 2), comment="支付金额")
    status: Mapped[str] = mapped_column(
        SQLEnum("pending", "paid", "active", "expired", "cancelled", "refunded", name="vip_status_enum"),
        default="pending",
        index=True,
        comment="状态"
    )
    start_time: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="生效时间")
    expire_time: Mapped[Optional[datetime]] = mapped_column(DateTime, index=True, comment="过期时间")
    payment_time: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="支付时间")
    remark: Mapped[Optional[str]] = mapped_column(Text, comment="备注")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

    user: Mapped["User"] = relationship("User", back_populates="vip_subscriptions")
    package: Mapped["VIPPackage"] = relationship("VIPPackage", back_populates="subscriptions")

