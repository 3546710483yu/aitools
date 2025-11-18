# 认证相关模型

from typing import Optional
from pydantic import BaseModel, Field, EmailStr, field_validator, model_validator
import re


class RegisterRequest(BaseModel):
    """
    用户注册请求
    """
    phone: Optional[str] = Field(None, description="手机号", min_length=11, max_length=11)
    email: Optional[EmailStr] = Field(None, description="邮箱")
    password: str = Field(..., description="密码（8位以上，支持任意长度）", min_length=8)
    nickname: Optional[str] = Field(None, description="昵称", max_length=50)
    verification_code: str = Field(..., description="验证码", min_length=4, max_length=6)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """验证手机号格式"""
        if v and not re.match(r"^1[3-9]\d{9}$", v):
            raise ValueError("手机号格式不正确")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """
        验证密码强度（宽松版本，提高自由度）
        
        最低要求：
        - 至少 8 位
        - 包含字母和数字
        """
        # 检查是否包含字母
        if not re.search(r"[a-zA-Z]", v):
            raise ValueError("密码必须包含至少一个字母")
        
        # 检查是否包含数字
        if not re.search(r"\d", v):
            raise ValueError("密码必须包含至少一个数字")
        
        return v

    @model_validator(mode="after")
    def check_phone_or_email(self):
        """验证 phone 和 email 至少提供一个"""
        if not self.phone and not self.email:
            raise ValueError("手机号和邮箱至少提供一个")
        return self


class LoginRequest(BaseModel):
    """
    用户登录请求
    """
    account: str = Field(..., description="账号（手机号或邮箱）")
    password: str = Field(..., description="密码")
    remember_me: bool = Field(False, description="记住登录")


class TokenResponse(BaseModel):
    """
    Token 响应信息
    """
    access_token: str = Field(..., description="访问令牌")
    token_type: str = Field("Bearer", description="令牌类型")
    expires_in: int = Field(..., description="过期时间（秒）")
    refresh_token: Optional[str] = Field(None, description="刷新令牌")


class RegisterResponse(TokenResponse):
    """
    注册响应
    """
    user_id: int = Field(..., description="用户ID")


class LoginResponse(TokenResponse):
    """
    登录响应
    """
    user_id: int = Field(..., description="用户ID")
    nickname: Optional[str] = Field(None, description="昵称")
    avatar_url: Optional[str] = Field(None, description="头像URL")
    user_type: str = Field(..., description="用户类型")

