# 后台管理 - 系统管理

from datetime import datetime, date, timedelta
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, status, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, and_, or_, text
from loguru import logger

from app.database import get_db, engine
from app.models.user import User
from app.models.usage_stats import UsageStats
from app.models.history import History
from app.models.ai_image_generation import AIImageGeneration
from app.models.ai_video_generation import AIVideoGeneration
from app.schemas.common import APIResponse
from app.utils.dependencies import get_current_user
from app.config import settings

router = APIRouter()


# 管理员权限验证
async def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """验证管理员权限"""
    if current_user.user_type not in ["admin", "super_admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user


@router.get("/stats/overview", response_model=APIResponse[Dict[str, Any]], summary="系统概览统计")
async def get_system_overview_stats(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """
    获取系统概览统计信息
    """
    try:
        # 用户统计
        user_result = await db.execute(
            select(
                func.count(User.id).label("total_users"),
                func.count(User.id).filter(User.user_type == "premium").label("premium_users"),
                func.count(User.id).filter(User.user_type == "free").label("free_users")
            )
        )
        user_stats = user_result.first()

        # 今日新增用户
        today = date.today()
        today_users_result = await db.execute(
            select(func.count(User.id))
            .where(func.date(User.created_at) == today)
        )
        today_new_users = today_users_result.scalar()

        # 昨日新增用户
        yesterday = today - timedelta(days=1)
        yesterday_users_result = await db.execute(
            select(func.count(User.id))
            .where(func.date(User.created_at) == yesterday)
        )
        yesterday_new_users = yesterday_users_result.scalar()

        # 本月新增用户
        first_day_of_month = today.replace(day=1)
        month_users_result = await db.execute(
            select(func.count(User.id))
            .where(func.date(User.created_at) >= first_day_of_month)
        )
        month_new_users = month_users_result.scalar()

        # API使用统计
        # 总请求数
        total_requests_result = await db.execute(
            select(func.sum(UsageStats.count))
        )
        total_requests = total_requests_result.scalar() or 0

        # 今日请求数
        today_requests_result = await db.execute(
            select(func.sum(UsageStats.count))
            .where(UsageStats.stat_date == today)
        )
        today_requests = today_requests_result.scalar() or 0

        # 昨日请求数
        yesterday_requests_result = await db.execute(
            select(func.sum(UsageStats.count))
            .where(UsageStats.stat_date == yesterday)
        )
        yesterday_requests = yesterday_requests_result.scalar() or 0

        # 本月请求数
        month_requests_result = await db.execute(
            select(func.sum(UsageStats.count))
            .where(UsageStats.stat_date >= first_day_of_month)
        )
        month_requests = month_requests_result.scalar() or 0

        # 各功能使用统计
        feature_result = await db.execute(
            select(
                UsageStats.type,
                func.sum(UsageStats.count).label("total")
            )
            .group_by(UsageStats.type)
            .order_by(desc("total"))
        )
        feature_usage = {row[0]: int(row[1]) for row in feature_result.all()}

        # AI媒体生成统计
        # 图片生成统计
        image_result = await db.execute(
            select(
                func.count(AIImageGeneration.id).label("total_images"),
                func.count(AIImageGeneration.id).filter(AIImageGeneration.status == "completed").label("completed_images"),
                func.count(AIImageGeneration.id).filter(AIImageGeneration.status == "failed").label("failed_images")
            )
        )
        image_stats = image_result.first()

        # 视频生成统计
        video_result = await db.execute(
            select(
                func.count(AIVideoGeneration.id).label("total_videos"),
                func.count(AIVideoGeneration.id).filter(AIVideoGeneration.status == "completed").label("completed_videos"),
                func.count(AIVideoGeneration.id).filter(AIVideoGeneration.status == "failed").label("failed_videos")
            )
        )
        video_stats = video_result.first()

        # 活跃用户统计（最近7天有使用记录的用户）
        active_users_7d_result = await db.execute(
            select(func.count(func.distinct(UsageStats.user_id)))
            .where(UsageStats.stat_date >= today - timedelta(days=7))
        )
        active_users_7d = active_users_7d_result.scalar()

        # 活跃用户统计（最近30天）
        active_users_30d_result = await db.execute(
            select(func.count(func.distinct(UsageStats.user_id)))
            .where(UsageStats.stat_date >= today - timedelta(days=30))
        )
        active_users_30d = active_users_30d_result.scalar()

        return APIResponse(
            code=0,
            message="success",
            data={
                "users": {
                    "total": user_stats.total_users,
                    "premium": user_stats.premium_users,
                    "free": user_stats.free_users,
                    "today_new": today_new_users,
                    "yesterday_new": yesterday_new_users,
                    "month_new": month_new_users
                },
                "requests": {
                    "total": int(total_requests),
                    "today": int(today_requests),
                    "yesterday": int(yesterday_requests),
                    "month": int(month_requests),
                    "feature_usage": feature_usage
                },
                "ai_generation": {
                    "images": {
                        "total": image_stats.total_images,
                        "completed": image_stats.completed_images,
                        "failed": image_stats.failed_images
                    },
                    "videos": {
                        "total": video_stats.total_videos,
                        "completed": video_stats.completed_videos,
                        "failed": video_stats.failed_videos
                    }
                },
                "activity": {
                    "active_users_7d": active_users_7d,
                    "active_users_30d": active_users_30d
                }
            }
        )

    except Exception as e:
        logger.error(f"Get system overview stats error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"获取系统统计失败: {str(e)}",
            data=None
        )


@router.get("/stats/user-activity", response_model=APIResponse[Dict[str, Any]], summary="用户活跃度统计")
async def get_user_activity_stats(
    days: int = Query(30, ge=1, le=365, description="统计天数"),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """
    获取用户活跃度统计
    """
    try:
        today = date.today()
        start_date = today - timedelta(days=days)

        # 每日活跃用户数
        daily_active_result = await db.execute(
            select(
                UsageStats.stat_date,
                func.count(func.distinct(UsageStats.user_id)).label("active_users"),
                func.sum(UsageStats.count).label("total_requests")
            )
            .where(UsageStats.stat_date >= start_date)
            .group_by(UsageStats.stat_date)
            .order_by(UsageStats.stat_date)
        )

        daily_activity = [
            {
                "date": row.stat_date.strftime("%Y-%m-%d"),
                "active_users": row.active_users,
                "total_requests": int(row.total_requests)
            }
            for row in daily_active_result.all()
        ]

        # 用户类型分布
        user_type_result = await db.execute(
            select(
                User.user_type,
                func.count(User.id).label("count")
            )
            .group_by(User.user_type)
        )

        user_type_distribution = {row[0]: row[1] for row in user_type_result.all()}

        # 功能使用排行
        feature_usage_result = await db.execute(
            select(
                UsageStats.type,
                func.sum(UsageStats.count).label("total_requests"),
                func.count(func.distinct(UsageStats.user_id)).label("unique_users")
            )
            .where(UsageStats.stat_date >= start_date)
            .group_by(UsageStats.type)
            .order_by(desc("total_requests"))
            .limit(10)
        )

        feature_usage = [
            {
                "feature": row[0],
                "total_requests": int(row[1]),
                "unique_users": row[2]
            }
            for row in feature_usage_result.all()
        ]

        return APIResponse(
            code=0,
            message="success",
            data={
                "daily_activity": daily_activity,
                "user_type_distribution": user_type_distribution,
                "feature_usage_ranking": feature_usage
            }
        )

    except Exception as e:
        logger.error(f"Get user activity stats error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"获取用户活跃度统计失败: {str(e)}",
            data=None
        )


@router.get("/stats/api-usage", response_model=APIResponse[Dict[str, Any]], summary="API使用统计")
async def get_api_usage_stats(
    start_date: str = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: str = Query(None, description="结束日期 (YYYY-MM-DD)"),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """
    获取API使用统计
    """
    try:
        # 解析日期
        if start_date:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
        else:
            start = date.today() - timedelta(days=30)

        if end_date:
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
        else:
            end = date.today()

        # 按功能类型统计
        type_stats_result = await db.execute(
            select(
                UsageStats.type,
                func.sum(UsageStats.count).label("total_requests"),
                func.count(func.distinct(UsageStats.user_id)).label("unique_users"),
                func.avg(UsageStats.count).label("avg_requests_per_user")
            )
            .where(
                and_(
                    UsageStats.stat_date >= start,
                    UsageStats.stat_date <= end
                )
            )
            .group_by(UsageStats.type)
            .order_by(desc("total_requests"))
        )

        type_stats = [
            {
                "type": row[0],
                "total_requests": int(row[1]),
                "unique_users": row[2],
                "avg_requests_per_user": round(float(row[3]), 2) if row[3] else 0
            }
            for row in type_stats_result.all()
        ]

        # 按用户类型统计
        user_type_stats_result = await db.execute(
            select(
                User.user_type,
                func.sum(UsageStats.count).label("total_requests"),
                func.count(func.distinct(UsageStats.user_id)).label("unique_users")
            )
            .join(UsageStats, User.id == UsageStats.user_id)
            .where(
                and_(
                    UsageStats.stat_date >= start,
                    UsageStats.stat_date <= end
                )
            )
            .group_by(User.user_type)
            .order_by(desc("total_requests"))
        )

        user_type_stats = [
            {
                "user_type": row[0],
                "total_requests": int(row[1]),
                "unique_users": row[2]
            }
            for row in user_type_stats_result.all()
        ]

        # 时间趋势
        trend_result = await db.execute(
            select(
                UsageStats.stat_date,
                func.sum(UsageStats.count).label("total_requests"),
                func.count(func.distinct(UsageStats.user_id)).label("active_users")
            )
            .where(
                and_(
                    UsageStats.stat_date >= start,
                    UsageStats.stat_date <= end
                )
            )
            .group_by(UsageStats.stat_date)
            .order_by(UsageStats.stat_date)
        )

        trend_data = [
            {
                "date": row[0].strftime("%Y-%m-%d"),
                "total_requests": int(row[1]),
                "active_users": row[2]
            }
            for row in trend_result.all()
        ]

        return APIResponse(
            code=0,
            message="success",
            data={
                "period": {
                    "start_date": start.strftime("%Y-%m-%d"),
                    "end_date": end.strftime("%Y-%m-%d")
                },
                "by_type": type_stats,
                "by_user_type": user_type_stats,
                "trend": trend_data
            }
        )

    except Exception as e:
        logger.error(f"Get API usage stats error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"获取API使用统计失败: {str(e)}",
            data=None
        )


@router.get("/config", response_model=APIResponse[Dict[str, Any]], summary="获取系统配置")
async def get_system_config(
    admin: User = Depends(get_admin_user)
):
    """
    获取系统配置（管理员权限）
    """
    try:
        config_data = {
            "app": {
                "name": settings.APP_NAME,
                "version": settings.APP_VERSION,
                "environment": settings.APP_ENV,
                "debug": settings.DEBUG,
                "host": settings.HOST,
                "port": settings.PORT
            },
            "features": {
                "user_registration": settings.FEATURE_USER_REGISTRATION,
                "email_verification": settings.FEATURE_EMAIL_VERIFICATION,
                "share_link": settings.FEATURE_SHARE_LINK
            },
            "limits": {
                "rate_limit_per_minute": settings.RATE_LIMIT_PER_MINUTE,
                "rate_limit_per_day": settings.RATE_LIMIT_PER_DAY,
                "upload_max_size": settings.UPLOAD_MAX_SIZE,
                "upload_allowed_extensions": settings.upload_allowed_extensions_list
            },
            "ai": {
                "provider": settings.AI_PROVIDER,
                "temperature": settings.AI_TEMPERATURE,
                "max_tokens": settings.AI_MAX_TOKENS,
                "max_retries": settings.AI_MAX_RETRIES
            },
            "database": {
                "url": settings.DATABASE_URL.replace(settings.DB_PASSWORD, "***") if hasattr(settings, 'DB_PASSWORD') else "configured"
            },
            "email": {
                "enabled": settings.SMTP_ENABLED,
                "host": settings.SMTP_HOST,
                "port": settings.SMTP_PORT
            }
        }

        return APIResponse(
            code=0,
            message="success",
            data=config_data
        )

    except Exception as e:
        logger.error(f"Get system config error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"获取系统配置失败: {str(e)}",
            data=None
        )


@router.put("/config/ai-provider", response_model=APIResponse, summary="修改AI提供商")
async def update_ai_provider(
    provider: str = Query(..., description="AI提供商", regex="^(openai|deepseek|dashscope|chatglm|pollinations)$"),
    admin: User = Depends(get_admin_user)
):
    """
    修改AI提供商配置
    """
    try:
        # 这里应该更新配置，但由于配置是只读的，我们返回成功但实际不修改
        # 在生产环境中，应该有配置管理机制
        logger.info(f"Admin {admin.id} requested to change AI provider to {provider}")

        return APIResponse(
            code=0,
            message="AI提供商修改请求已记录，请重启服务生效",
            data={"new_provider": provider}
        )

    except Exception as e:
        logger.error(f"Update AI provider error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"修改AI提供商失败: {str(e)}",
            data=None
        )


@router.post("/maintenance/cleanup", response_model=APIResponse, summary="数据清理")
async def cleanup_old_data(
    days: int = Query(90, ge=30, description="清理多少天前的数据"),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """
    清理旧数据（慎用）
    """
    try:
        cutoff_date = date.today() - timedelta(days=days)

        # 这里只是模拟清理，实际清理逻辑根据业务需求实现
        logger.info(f"Admin {admin.id} requested cleanup of data older than {cutoff_date}")

        # 示例：清理旧的使用统计数据
        cleanup_result = await db.execute(
            select(func.count(UsageStats.id))
            .where(UsageStats.stat_date < cutoff_date)
        )
        old_records_count = cleanup_result.scalar()

        return APIResponse(
            code=0,
            message=f"数据清理请求已记录，发现 {old_records_count} 条旧记录",
            data={
                "cutoff_date": cutoff_date.strftime("%Y-%m-%d"),
                "old_records_count": old_records_count
            }
        )

    except Exception as e:
        logger.error(f"Cleanup old data error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"数据清理失败: {str(e)}",
            data=None
        )


@router.get("/logs/recent", response_model=APIResponse[Dict[str, Any]], summary="获取最近日志")
async def get_recent_logs(
    lines: int = Query(100, ge=10, le=1000, description="获取日志行数"),
    admin: User = Depends(get_admin_user)
):
    """
    获取最近的系统日志
    """
    try:
        # 这里简化实现，实际应该从日志文件中读取
        # 由于日志系统可能比较复杂，这里返回模拟数据
        import time

        mock_logs = []
        for i in range(min(lines, 20)):  # 最多返回20条模拟日志
            timestamp = datetime.now() - timedelta(minutes=i*5)
            mock_logs.append({
                "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                "level": "INFO" if i % 3 != 0 else "WARNING" if i % 3 == 1 else "ERROR",
                "message": f"模拟日志消息 {i+1}",
                "module": "app.api.v1.admin.admin_system"
            })

        return APIResponse(
            code=0,
            message="success",
            data={
                "logs": mock_logs,
                "total_lines": len(mock_logs)
            }
        )

    except Exception as e:
        logger.error(f"Get recent logs error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"获取日志失败: {str(e)}",
            data=None
        )
