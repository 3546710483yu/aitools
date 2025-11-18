# 后台管理 - 用户管理

from datetime import datetime, date
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, status, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, and_, or_
from loguru import logger

from app.database import get_db
from app.models.user import User
from app.models.usage_stats import UsageStats
from app.models.history import History
from app.schemas.common import APIResponse
from app.schemas.user import QuotaInfo
from app.utils.dependencies import get_current_user

router = APIRouter()


# 管理员权限验证（简化实现）
async def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """验证管理员权限"""
    if current_user.user_type not in ["admin", "super_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user


@router.get("/list", response_model=APIResponse[Dict[str, Any]], summary="获取用户列表")
async def get_user_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词（手机号/邮箱/昵称）"),
    user_type: Optional[str] = Query(None, description="用户类型筛选"),
    status_filter: Optional[str] = Query(None, description="状态筛选"),
    sort_by: str = Query("created_at", description="排序字段"),
    sort_order: str = Query("desc", description="排序顺序"),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """
    获取用户列表（分页、筛选、排序）
    """
    try:
        # 构建基础查询
        query = select(User)

        # 搜索条件
        if search:
            search_filter = or_(
                User.phone.contains(search),
                User.email.contains(search),
                User.nickname.contains(search)
            )
            query = query.where(search_filter)

        # 用户类型筛选
        if user_type:
            query = query.where(User.user_type == user_type)

        # 状态筛选（如果有状态字段）
        # if status_filter:
        #     query = query.where(User.status == status_filter)

        # 排序
        order_column = getattr(User, sort_by, User.created_at)
        if sort_order == "desc":
            query = query.order_by(desc(order_column))
        else:
            query = query.order_by(order_column)

        # 分页
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)

        # 执行查询
        result = await db.execute(query)
        users = result.scalars().all()

        # 获取总数
        count_query = select(func.count(User.id))
        if search:
            count_query = count_query.where(search_filter)
        if user_type:
            count_query = count_query.where(User.user_type == user_type)

        count_result = await db.execute(count_query)
        total_count = count_result.scalar()

        # 构建用户列表数据
        user_list = []
        for user in users:
            # 获取用户配额信息
            quota = await get_user_quota(db, user.id, user.user_type)

            user_data = {
                "id": user.id,
                "phone": user.phone,
                "email": user.email,
                "nickname": user.nickname,
                "avatar_url": user.avatar_url,
                "user_type": user.user_type,
                "created_at": user.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "last_login": user.last_login.strftime("%Y-%m-%d %H:%M:%S") if user.last_login else None,
                "quota": quota.dict() if quota else None
            }
            user_list.append(user_data)

        return APIResponse(
            code=0,
            message="success",
            data={
                "users": user_list,
                "pagination": {
                    "page": page,
                    "page_size": page_size,
                    "total_count": total_count,
                    "total_pages": (total_count + page_size - 1) // page_size
                }
            }
        )

    except Exception as e:
        logger.error(f"Get user list error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"获取用户列表失败: {str(e)}",
            data=None
        )


@router.get("/{user_id}", response_model=APIResponse[Dict[str, Any]], summary="获取用户详情")
async def get_user_detail(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """
    获取用户详细信息
    """
    try:
        # 查询用户
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()

        if not user:
            return APIResponse(
                code=404,
                message="用户不存在",
                data=None
            )

        # 获取用户统计信息
        # 总请求数
        total_result = await db.execute(
            select(func.sum(UsageStats.count))
            .where(UsageStats.user_id == user_id)
        )
        total_requests = total_result.scalar() or 0

        # 今日请求数
        today = date.today()
        today_result = await db.execute(
            select(func.sum(UsageStats.count))
            .where(
                UsageStats.user_id == user_id,
                UsageStats.stat_date == today
            )
        )
        today_requests = today_result.scalar() or 0

        # 本月请求数
        first_day_of_month = today.replace(day=1)
        month_result = await db.execute(
            select(func.sum(UsageStats.count))
            .where(
                UsageStats.user_id == user_id,
                UsageStats.stat_date >= first_day_of_month
            )
        )
        this_month_requests = month_result.scalar() or 0

        # 功能使用统计
        feature_result = await db.execute(
            select(
                UsageStats.type,
                func.sum(UsageStats.count).label("total")
            )
            .where(UsageStats.user_id == user_id)
            .group_by(UsageStats.type)
            .order_by(desc("total"))
        )
        feature_usage = {row[0]: int(row[1]) for row in feature_result.all()}

        # 最近活动
        history_result = await db.execute(
            select(History)
            .where(History.user_id == user_id)
            .order_by(desc(History.created_at))
            .limit(20)
        )
        histories = history_result.scalars().all()

        recent_activity = [
            {
                "id": h.id,
                "type": h.type,
                "title": h.title,
                "created_at": h.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "input_text": h.input_text[:100] + "..." if h.input_text and len(h.input_text) > 100 else h.input_text,
                "output_text": h.output_text[:100] + "..." if h.output_text and len(h.output_text) > 100 else h.output_text
            }
            for h in histories
        ]

        # 获取配额信息
        quota = await get_user_quota(db, user.id, user.user_type)

        user_detail = {
            "id": user.id,
            "phone": user.phone,
            "email": user.email,
            "nickname": user.nickname,
            "avatar_url": user.avatar_url,
            "user_type": user.user_type,
            "created_at": user.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "last_login": user.last_login.strftime("%Y-%m-%d %H:%M:%S") if user.last_login else None,
            "stats": {
                "total_requests": int(total_requests),
                "today_requests": int(today_requests),
                "this_month_requests": int(this_month_requests),
                "feature_usage": feature_usage
            },
            "quota": quota.dict() if quota else None,
            "recent_activity": recent_activity
        }

        return APIResponse(
            code=0,
            message="success",
            data=user_detail
        )

    except Exception as e:
        logger.error(f"Get user detail error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"获取用户详情失败: {str(e)}",
            data=None
        )


@router.put("/{user_id}/type", response_model=APIResponse, summary="修改用户类型")
async def update_user_type(
    user_id: int,
    user_type: str = Query(..., description="新用户类型", regex="^(free|premium|admin)$"),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """
    修改用户类型（free/premium/admin）
    """
    try:
        # 查询用户
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()

        if not user:
            return APIResponse(
                code=404,
                message="用户不存在",
                data=None
            )

        # 更新用户类型
        old_type = user.user_type
        user.user_type = user_type
        await db.commit()

        logger.info(f"Admin {admin.id} changed user {user_id} type from {old_type} to {user_type}")

        return APIResponse(
            code=0,
            message="用户类型修改成功",
            data={"user_id": user_id, "new_type": user_type}
        )

    except Exception as e:
        logger.error(f"Update user type error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=500,
            message=f"修改用户类型失败: {str(e)}",
            data=None
        )


@router.post("/{user_id}/reset-password", response_model=APIResponse, summary="重置用户密码")
async def reset_user_password(
    user_id: int,
    new_password: str = Query(..., description="新密码", min_length=6),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """
    重置用户密码
    """
    try:
        # 查询用户
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()

        if not user:
            return APIResponse(
                code=404,
                message="用户不存在",
                data=None
            )

        # 更新密码
        from app.utils.security import hash_password
        user.password_hash = hash_password(new_password)
        await db.commit()

        logger.info(f"Admin {admin.id} reset password for user {user_id}")

        return APIResponse(
            code=0,
            message="密码重置成功",
            data={"user_id": user_id}
        )

    except Exception as e:
        logger.error(f"Reset user password error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=500,
            message=f"重置密码失败: {str(e)}",
            data=None
        )


@router.delete("/{user_id}", response_model=APIResponse, summary="删除用户")
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """
    删除用户（软删除或硬删除，根据业务需求）
    """
    try:
        # 查询用户
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()

        if not user:
            return APIResponse(
                code=404,
                message="用户不存在",
                data=None
            )

        # 这里实现软删除（设置删除时间）
        # 如果需要硬删除，请根据业务需求修改
        from app.models.user import User
        user.deleted_at = datetime.now()
        await db.commit()

        logger.info(f"Admin {admin.id} soft deleted user {user_id}")

        return APIResponse(
            code=0,
            message="用户删除成功",
            data={"user_id": user_id}
        )

    except Exception as e:
        logger.error(f"Delete user error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=500,
            message=f"删除用户失败: {str(e)}",
            data=None
        )


async def get_user_quota(db: AsyncSession, user_id: int, user_type: str) -> QuotaInfo:
    """
    获取用户配额信息（后台管理版本）
    """
    # 根据用户类型设置限额
    if user_type == "premium":
        daily_limit = 200
        monthly_limit = 5000
    elif user_type == "admin":
        daily_limit = 1000
        monthly_limit = 50000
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
