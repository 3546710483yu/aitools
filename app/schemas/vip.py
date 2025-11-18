from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class VIPPackageBase(BaseModel):
    name: str
    duration_days: int
    original_price: float
    current_price: float
    daily_limit: int = 200
    monthly_limit: int = 5000
    features: Optional[str] = None
    sort_order: int = 0
    is_active: bool = True


class VIPPackageResponse(VIPPackageBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class VIPSubscriptionBase(BaseModel):
    package_id: int
    payment_method: Optional[str] = None
    payment_amount: float


class VIPSubscriptionCreate(VIPSubscriptionBase):
    pass


class VIPSubscriptionResponse(VIPSubscriptionBase):
    id: int
    user_id: int
    order_no: str
    status: str
    start_time: Optional[datetime] = None
    expire_time: Optional[datetime] = None
    payment_time: Optional[datetime] = None
    remark: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class VIPStatusResponse(BaseModel):
    is_vip: bool
    user_type: str
    vip_expire_at: Optional[datetime] = None
    days_remaining: Optional[int] = None
    daily_limit: int
    monthly_limit: int
    daily_used: int = 0
    monthly_used: int = 0


class CreateOrderRequest(BaseModel):
    package_id: int


class CreateOrderResponse(BaseModel):
    order_no: str
    package_id: int
    package_name: str
    amount: float
    status: str
    created_at: datetime


class PayOrderRequest(BaseModel):
    order_no: str
    payment_method: str = Field(..., pattern="^(alipay|wechat|bank|other)$")


class PayOrderResponse(BaseModel):
    order_no: str
    status: str
    start_time: datetime
    expire_time: datetime
    message: str

