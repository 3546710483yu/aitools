# 阶段0：用户管理

from datetime import date, datetime
from typing import Dict, Any
from fastapi import APIRouter, Depends, status, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from loguru import logger

from app.database import get_db
from app.models.user import User
from app.models.usage_stats import UsageStats
from app.models.history import History
from app.schemas.common import APIResponse
from app.schemas.user import (
    UserProfileResponse,
    QuotaInfo,
    UpdateProfileRequest,
    ChangePasswordRequest,
    UploadAvatarResponse,
    UserStatsResponse,
    QuotaResponse
)
from app.utils.dependencies import get_current_user
from app.utils.security import verify_password, hash_password

router = APIRouter()


def mask_phone(phone: str) -> str:
    """脱敏处理手机号: 138****8001"""
    if not phone or len(phone) < 11:
        return phone
    return f"{phone[:3]}****{phone[-4:]}"


def mask_email(email: str) -> str:
    """脱敏处理邮箱: u***@example.com"""
    if not email or "@" not in email:
        return email
    local, domain = email.split("@", 1)
    if len(local) <= 1:
        return f"{local}***@{domain}"
    return f"{local[0]}***@{domain}"


async def get_user_quota(db: AsyncSession, user_id: int, user_type: str) -> QuotaInfo:
    """
    获取用户配额信息
    """
    # 根据用户类型设置限额
    if user_type == "premium":
        daily_limit = 200
        monthly_limit = 5000
    else:  # free
        daily_limit = 50
        monthly_limit = 1000
    
    # 查询今日使用量
    today = date.today()
    result = await db.execute(
        select(func.sum(UsageStats.count))
        .where(
            UsageStats.user_id == user_id,
            UsageStats.stat_date == today
        )
    )
    daily_used = result.scalar() or 0
    
    # 查询本月使用量
    first_day_of_month = today.replace(day=1)
    result = await db.execute(
        select(func.sum(UsageStats.count))
        .where(
            UsageStats.user_id == user_id,
            UsageStats.stat_date >= first_day_of_month
        )
    )
    monthly_used = result.scalar() or 0
    
    return QuotaInfo(
        daily_limit=daily_limit,
        daily_used=int(daily_used),
        monthly_limit=monthly_limit,
        monthly_used=int(monthly_used)
    )


@router.get("/profile", response_model=APIResponse[UserProfileResponse], status_code=status.HTTP_200_OK)
async def get_user_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前用户个人资料
    
    需要 JWT 认证
    """
    try:
        # 获取配额信息
        quota = await get_user_quota(db, current_user.id, current_user.user_type)
        
        # 构建响应数据
        profile = UserProfileResponse(
            id=current_user.id,
            phone=mask_phone(current_user.phone) if current_user.phone else None,
            email=mask_email(current_user.email) if current_user.email else None,
            nickname=current_user.nickname,
            avatar_url=current_user.avatar_url,
            user_type=current_user.user_type,
            created_at=current_user.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            quota=quota
        )
        
        return APIResponse(
            code=0,
            message="success",
            data=profile
        )
    
    except Exception as e:
        logger.error(f"Get user profile error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"获取用户资料失败: {str(e)}",
            data=None
        )


@router.put("/profile", response_model=APIResponse[UserProfileResponse], status_code=status.HTTP_200_OK)
async def update_profile(
    request: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    更新个人资料（昵称、头像）
    """
    try:
        # 更新昵称
        if request.nickname is not None:
            current_user.nickname = request.nickname
        
        # 更新头像
        if request.avatar_url is not None:
            current_user.avatar_url = request.avatar_url
        
        await db.commit()
        await db.refresh(current_user)
        
        logger.info(f"User {current_user.id} updated profile")
        
        # 获取配额信息
        quota = await get_user_quota(db, current_user.id, current_user.user_type)
        
        # 构建响应
        profile = UserProfileResponse(
            id=current_user.id,
            phone=mask_phone(current_user.phone) if current_user.phone else None,
            email=mask_email(current_user.email) if current_user.email else None,
            nickname=current_user.nickname,
            avatar_url=current_user.avatar_url,
            user_type=current_user.user_type,
            created_at=current_user.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            quota=quota
        )
        
        return APIResponse(
            code=0,
            message="更新成功",
            data=profile
        )
    
    except Exception as e:
        logger.error(f"Update profile error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"更新失败: {str(e)}",
            data=None
        )


@router.post("/avatar", response_model=APIResponse[UploadAvatarResponse], status_code=status.HTTP_200_OK)
async def upload_avatar(
    file: UploadFile = File(..., description="头像图片文件"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    上传头像（简化实现，返回模拟URL）
    """
    try:
        # 验证文件类型
        if not file.content_type or not file.content_type.startswith("image/"):
            return APIResponse(
                code=40001,
                message="文件类型错误，仅支持图片格式",
                data=None
            )
        
        # 验证文件大小（限制2MB）
        content = await file.read()
        max_size = 2 * 1024 * 1024  # 2MB
        if len(content) > max_size:
            return APIResponse(
                code=40001,
                message=f"文件过大，最大支持2MB（当前：{len(content) / 1024 / 1024:.2f}MB）",
                data=None
            )
        
        # 这里是简化实现，实际应该：
        # 1. 将图片上传到云存储（如OSS）
        # 2. 进行图片压缩和裁剪
        # 3. 返回真实的云存储URL
        
        # 模拟上传
        import time
        file_ext = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
        avatar_url = f"https://cdn.example.com/avatars/user_{current_user.id}_{int(time.time())}.{file_ext}"
        
        # 更新用户头像
        current_user.avatar_url = avatar_url
        await db.commit()
        
        logger.info(f"User {current_user.id} uploaded avatar: {avatar_url}")
        
        return APIResponse(
            code=0,
            message="上传成功",
            data=UploadAvatarResponse(avatar_url=avatar_url)
        )
    
    except Exception as e:
        logger.error(f"Upload avatar error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"上传失败: {str(e)}",
            data=None
        )


@router.get("/stats", response_model=APIResponse[UserStatsResponse], status_code=status.HTTP_200_OK)
async def get_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户使用统计
    """
    try:
        # 统计总请求数
        total_result = await db.execute(
            select(func.sum(UsageStats.count))
            .where(UsageStats.user_id == current_user.id)
        )
        total_requests = total_result.scalar() or 0
        
        # 统计今日请求数
        today = date.today()
        today_result = await db.execute(
            select(func.sum(UsageStats.count))
            .where(
                UsageStats.user_id == current_user.id,
                UsageStats.stat_date == today
            )
        )
        today_requests = today_result.scalar() or 0
        
        # 统计本月请求数
        first_day_of_month = today.replace(day=1)
        month_result = await db.execute(
            select(func.sum(UsageStats.count))
            .where(
                UsageStats.user_id == current_user.id,
                UsageStats.stat_date >= first_day_of_month
            )
        )
        this_month_requests = month_result.scalar() or 0
        
        # 统计各功能使用次数
        feature_result = await db.execute(
            select(
                UsageStats.type,
                func.sum(UsageStats.count).label("total")
            )
            .where(UsageStats.user_id == current_user.id)
            .group_by(UsageStats.type)
            .order_by(desc("total"))
        )
        feature_usage = {row[0]: int(row[1]) for row in feature_result.all()}
        
        # 最常用功能
        most_used_feature = max(feature_usage.items(), key=lambda x: x[1])[0] if feature_usage else None
        
        # 最近活动（最近10条历史记录）
        history_result = await db.execute(
            select(History)
            .where(History.user_id == current_user.id)
            .order_by(desc(History.created_at))
            .limit(10)
        )
        histories = history_result.scalars().all()
        
        recent_activity = [
            {
                "type": history.type,
                "title": history.title or f"{history.type}记录",
                "created_at": history.created_at.strftime("%Y-%m-%d %H:%M:%S")
            }
            for history in histories
        ]
        
        return APIResponse(
            code=0,
            message="success",
            data=UserStatsResponse(
                total_requests=int(total_requests),
                today_requests=int(today_requests),
                this_month_requests=int(this_month_requests),
                most_used_feature=most_used_feature,
                feature_usage=feature_usage,
                recent_activity=recent_activity
            )
        )
    
    except Exception as e:
        logger.error(f"Get user stats error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"获取统计失败: {str(e)}",
            data=None
        )


@router.put("/password", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    修改密码
    """
    try:
        # 验证原密码
        if not current_user.password_hash:
            return APIResponse(
                code=40001,
                message="用户未设置密码",
                data=None
            )
        
        if not verify_password(request.old_password, current_user.password_hash):
            return APIResponse(
                code=40002,
                message="原密码错误",
                data=None
            )
        
        # 更新密码
        current_user.password_hash = hash_password(request.new_password)
        await db.commit()
        
        logger.info(f"User {current_user.id} changed password")
        
        return APIResponse(
            code=0,
            message="密码修改成功",
            data=None
        )
    
    except Exception as e:
        logger.error(f"Change password error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"修改密码失败: {str(e)}",
            data=None
        )


@router.get("/quota", response_model=APIResponse[QuotaResponse], status_code=status.HTTP_200_OK)
async def get_quota(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取配额信息
    """
    try:
        # 获取配额
        quota = await get_user_quota(db, current_user.id, current_user.user_type)
        
        # 生成提示
        daily_remaining = quota.daily_limit - quota.daily_used
        monthly_remaining = quota.monthly_limit - quota.monthly_used
        
        if daily_remaining <= 0:
            tips = "今日配额已用完，请明天再试或升级为 Premium 用户"
        elif daily_remaining <= 10:
            tips = f"今日剩余 {daily_remaining} 次请求，即将用完"
        elif monthly_remaining <= 100:
            tips = f"本月剩余 {monthly_remaining} 次请求，建议升级为 Premium 用户"
        elif current_user.user_type == "free":
            tips = "您当前是免费用户，升级为 Premium 可享受更多配额"
        else:
            tips = "配额充足，感谢使用"
        
        return APIResponse(
            code=0,
            message="success",
            data=QuotaResponse(
                quota=quota,
                tips=tips
            )
        )
    
    except Exception as e:
        logger.error(f"Get quota error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"获取配额失败: {str(e)}",
            data=None
        )

