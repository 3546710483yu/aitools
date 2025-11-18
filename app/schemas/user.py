# 用户相关模型

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr


class UserBase(BaseModel):
    """
    用户基础信息
    """
    id: int = Field(..., description="用户ID")
    phone: Optional[str] = Field(None, description="手机号")
    email: Optional[EmailStr] = Field(None, description="邮箱")
    nickname: Optional[str] = Field(None, description="昵称")
    avatar_url: Optional[str] = Field(None, description="头像URL")
    user_type: str = Field(..., description="用户类型: free, premium")
    status: bool = Field(..., description="账号状态")
    created_at: datetime = Field(..., description="创建时间")

    class Config:
        from_attributes = True


class UserResponse(UserBase):
    """
    用户响应信息（不包含敏感信息）
    """
    last_login_at: Optional[datetime] = Field(None, description="最后登录时间")


class QuotaInfo(BaseModel):
    """
    用户配额信息
    """
    daily_limit: int = Field(..., description="每日限额")
    daily_used: int = Field(..., description="今日已用")
    monthly_limit: int = Field(..., description="每月限额")
    monthly_used: int = Field(..., description="本月已用")


class UserProfileResponse(BaseModel):
    """
    用户个人资料响应
    """
    id: int = Field(..., description="用户ID")
    phone: Optional[str] = Field(None, description="手机号（脱敏）")
    email: Optional[str] = Field(None, description="邮箱（脱敏）")
    nickname: Optional[str] = Field(None, description="昵称")
    avatar_url: Optional[str] = Field(None, description="头像URL")
    user_type: str = Field(..., description="用户类型")
    created_at: str = Field(..., description="创建时间")
    quota: QuotaInfo = Field(..., description="配额信息")


class UpdateProfileRequest(BaseModel):
    """
    更新个人资料请求
    """
    nickname: Optional[str] = Field(None, description="昵称", max_length=50)
    avatar_url: Optional[str] = Field(None, description="头像URL", max_length=255)


class ChangePasswordRequest(BaseModel):
    """
    修改密码请求
    """
    old_password: str = Field(..., description="原密码", min_length=8)
    new_password: str = Field(..., description="新密码", min_length=8)


class UploadAvatarResponse(BaseModel):
    """
    上传头像响应
    """
    avatar_url: str = Field(..., description="头像URL")


class UserStatsResponse(BaseModel):
    """
    用户统计响应
    """
    total_requests: int = Field(..., description="总请求数")
    today_requests: int = Field(..., description="今日请求数")
    this_month_requests: int = Field(..., description="本月请求数")
    most_used_feature: Optional[str] = Field(None, description="最常用功能")
    feature_usage: dict = Field(default_factory=dict, description="各功能使用次数")
    recent_activity: list = Field(default_factory=list, description="最近活动")


class QuotaResponse(BaseModel):
    """
    配额响应
    """
    quota: QuotaInfo = Field(..., description="配额信息")
    tips: str = Field(..., description="配额提示")
