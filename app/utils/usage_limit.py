# 使用限制检查装饰器

from functools import wraps
from typing import Callable, Any
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.services.usage_stats_service import usage_stats_service
from app.models.user import User


def check_usage_limit(usage_type: str, sub_type: str = None):
    """
    检查用户使用限制的装饰器
    
    Args:
        usage_type: 使用类型 (resume/email/summary/chat/writing/ai_media)
        sub_type: 子类型 (可选)
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            # 从参数中提取 current_user 和 db
            current_user = None
            db = None
            
            # 查找 current_user 和 db 参数
            for arg in args:
                if isinstance(arg, User):
                    current_user = arg
                elif isinstance(arg, AsyncSession):
                    db = arg
            
            # 从 kwargs 中查找
            if not current_user:
                current_user = kwargs.get('current_user')
            if not db:
                db = kwargs.get('db')
            
            # 如果没有用户信息，跳过检查（可能是游客用户）
            if not current_user or not db:
                return await func(*args, **kwargs)
            
            try:
                # 检查使用限制
                can_use, today_usage, daily_limit = await usage_stats_service.check_usage_limit(
                    db=db,
                    user_id=current_user.id,
                    user_type=current_user.user_type,
                    usage_type=usage_type
                )
                
                if not can_use:
                    logger.warning(f"User {current_user.id} exceeded daily limit for {usage_type}: {today_usage}/{daily_limit}")
                    
                    # 根据用户类型给出不同的提示
                    if current_user.user_type == "free":
                        message = f"今日{usage_type}使用次数已达上限({daily_limit}次)，请明天再试或升级为Premium用户"
                    else:
                        message = f"今日{usage_type}使用次数已达上限({daily_limit}次)，请明天再试"
                    
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail={
                            "code": 42901,
                            "message": message,
                            "data": {
                                "usage_type": usage_type,
                                "today_usage": today_usage,
                                "daily_limit": daily_limit,
                                "user_type": current_user.user_type
                            }
                        }
                    )
                
                # 执行原函数
                return await func(*args, **kwargs)
                
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Usage limit check error: {e}", exc_info=True)
                # 如果检查失败，允许继续执行（避免影响正常功能）
                return await func(*args, **kwargs)
        
        return wrapper
    return decorator


def get_usage_tips(user_type: str, today_usage: int, daily_limit: int) -> str:
    """
    获取使用提示信息
    
    Args:
        user_type: 用户类型
        today_usage: 今日已用次数
        daily_limit: 今日限制次数
    
    Returns:
        str: 提示信息
    """
    remaining = daily_limit - today_usage
    
    if remaining <= 0:
        if user_type == "free":
            return "今日配额已用完，请明天再试或升级为Premium用户"
        else:
            return "今日配额已用完，请明天再试"
    elif remaining <= 5:
        return f"今日剩余{remaining}次使用机会，请合理安排"
    elif remaining <= 10 and user_type == "free":
        return f"今日剩余{remaining}次使用机会，升级Premium可享受更多配额"
    else:
        return f"今日剩余{remaining}次使用机会"
