 # 认证接口

from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.database import get_db
from app.models.user import User
from app.schemas.auth import (
    RegisterRequest,
    RegisterResponse,
    LoginRequest,
    LoginResponse,
)
from app.schemas.common import APIResponse
from app.utils.security import hash_password, verify_password
from app.utils.jwt import create_access_token, create_refresh_token
from app.services.verification import verification_service
from app.config import settings

router = APIRouter()


@router.post(
    "/register",
    summary="用户注册",
    response_model=APIResponse[RegisterResponse],
    status_code=status.HTTP_200_OK,
)
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    用户注册
    
    - **phone**: 手机号（可选，与 email 至少提供一个）
    - **email**: 邮箱（可选，与 phone 至少提供一个）
    - **password**: 密码（8-32位，必须包含大小写字母和数字）
    - **nickname**: 昵称（可选）
    - **verification_code**: 验证码（必填）
    """
    try:
        # 1. 验证验证码
        account = request.phone or request.email
        if not verification_service.verify_code(account, request.verification_code):
            return APIResponse(
                code=40002,
                message="验证码错误或已过期",
                data=None
            )
        
        # 2. 检查用户是否已存在
        stmt = select(User).where(
            or_(
                User.phone == request.phone if request.phone else False,
                User.email == request.email if request.email else False
            )
        )
        result = await db.execute(stmt)
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            if existing_user.phone == request.phone:
                return APIResponse(
                    code=40001,
                    message="手机号已注册",
                    data=None
                )
            else:
                return APIResponse(
                    code=40003,
                    message="邮箱已注册",
                    data=None
                )
        
        # 3. 创建新用户
        new_user = User(
            phone=request.phone,
            email=request.email,
            nickname=request.nickname or (request.phone or request.email),
            password_hash=hash_password(request.password),
            user_type="free",
            status=True,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        
        logger.info(f"New user registered: {new_user.id}")
        
        # 4. 生成 token
        access_token = create_access_token({"user_id": new_user.id})
        
        # 5. 返回响应
        return APIResponse(
            code=0,
            message="注册成功",
            data=RegisterResponse(
                user_id=new_user.id,
                access_token=access_token,
                token_type="Bearer",
                expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_SECONDS,
            )
        )
        
    except Exception as e:
        logger.error(f"Register error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50000,
            message=f"注册失败: {str(e)}",
            data=None
        )


@router.post(
    "/login",
    summary="用户登录",
    response_model=APIResponse[LoginResponse],
    status_code=status.HTTP_200_OK,
)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    用户登录
    
    - **account**: 账号（手机号或邮箱）
    - **password**: 密码
    - **remember_me**: 是否记住登录（延长 token 有效期）
    """
    try:
        # 1. 查找用户
        stmt = select(User).where(
            or_(
                User.phone == request.account,
                User.email == request.account
            )
        )
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            return APIResponse(
                code=40101,
                message="账号或密码错误",
                data=None
            )
        
        # 2. 验证密码
        if not verify_password(request.password, user.password_hash):
            return APIResponse(
                code=40101,
                message="账号或密码错误",
                data=None
            )
        
        # 3. 检查账号状态
        if not user.status:
            return APIResponse(
                code=40102,
                message="账号已被禁用",
                data=None
            )
        
        # 4. 更新最后登录时间
        user.last_login_at = datetime.now()
        await db.commit()
        
        logger.info(f"User logged in: {user.id}")
        
        # 5. 生成 token
        token_data = {"user_id": user.id}
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data) if request.remember_me else None
        
        # 6. 返回响应
        return APIResponse(
            code=0,
            message="登录成功",
            data=LoginResponse(
                user_id=user.id,
                nickname=user.nickname,
                avatar_url=user.avatar_url,
                user_type=user.user_type,
                access_token=access_token,
                refresh_token=refresh_token,
                token_type="Bearer",
                expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_SECONDS,
            )
        )
        
    except Exception as e:
        logger.error(f"Login error: {e}", exc_info=True)
        return APIResponse(
            code=50000,
            message=f"登录失败: {str(e)}",
            data=None
        )


@router.post("/refresh", summary="刷新令牌")
async def refresh_token():
    """
    刷新访问令牌

    """
    return {"message": "令牌刷新功能待实现"}


@router.post("/logout", summary="用户登出")
async def logout():
    """
    用户登出

    """
    return {"message": "登出功能待实现"}

