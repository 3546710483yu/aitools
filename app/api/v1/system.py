# 阶段0：系统配置

from fastapi import APIRouter, status
from sqlalchemy import select
from typing import Any, Dict
from datetime import datetime
from loguru import logger

from app.config import settings, get_settings
from app.database import get_db
from app.utils.dependencies import get_current_user
from app.models.user import User
from app.services.ai_service import get_ai_service
from app.schemas.common import APIResponse

router = APIRouter()


def _get_current_model() -> str:
    """获取当前使用的模型名称"""
    if settings.AI_PROVIDER == "dashscope":
        return settings.DASHSCOPE_MODEL
    elif settings.AI_PROVIDER == "chatglm":
        return settings.CHATGLM_MODEL
    elif settings.AI_PROVIDER == "openai":
        return settings.OPENAI_MODEL
    return "unknown"


@router.get("/info", summary="获取系统信息")
async def get_system_info():
    """
    获取系统基本信息
    """
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "debug": settings.DEBUG,
    }


@router.get("/config", summary="获取系统配置")
async def get_system_config():
    """
    获取系统配置信息（不包含敏感信息）
    """
    return {
        "features": {
            "user_registration": settings.FEATURE_USER_REGISTRATION,
            "email_verification": settings.FEATURE_EMAIL_VERIFICATION,
            "share_link": settings.FEATURE_SHARE_LINK,
        },
        "limits": {
            "rate_limit_per_minute": settings.RATE_LIMIT_PER_MINUTE,
            "rate_limit_per_day": settings.RATE_LIMIT_PER_DAY,
            "upload_max_size": settings.UPLOAD_MAX_SIZE,
        },
        "ai": {
            "model": settings.DASHSCOPE_MODEL,
            "temperature": settings.AI_TEMPERATURE,
            "max_tokens": settings.AI_MAX_TOKENS,
        }
    }


@router.get("/health/detailed", summary="详细健康检查")
async def detailed_health_check():
    """
    详细的健康检查，包含数据库连接状态
    """
    # 检查数据库连接
    db_status = "healthy"
    try:
        async with engine.connect() as conn:
            await conn.execute(select(1))
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
    
    return {
        "status": "ok" if db_status == "healthy" else "degraded",
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "checks": {
            "database": db_status,
            "api": "healthy",
        }
    }


@router.get("/stats", summary="获取基础系统统计")
async def get_system_stats():
    """
    获取基础系统统计信息（公开接口）
    """
    try:
        # 这里返回基础统计信息，不包含敏感数据
        # 详细统计请使用后台管理API
        return {
            "app_version": settings.APP_VERSION,
            "environment": settings.APP_ENV,
            "features_enabled": {
                "user_registration": settings.FEATURE_USER_REGISTRATION,
                "email_verification": settings.FEATURE_EMAIL_VERIFICATION,
                "ai_services": True,
                "forum": True,
                "vip_system": True
            },
            "note": "详细统计信息请使用后台管理API"
        }
    except Exception as e:
        logger.error(f"Get system stats error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"获取统计失败: {str(e)}",
            data=None
        )


@router.get("/ai/health", response_model=APIResponse[Dict[str, Any]], summary="AI服务健康检查")
async def ai_health_check():
    """
    检查 AI 服务状态
    """
    try:
        from app.services.ai_service import get_ai_service
        ai_service = get_ai_service()
        health_status = await ai_service.health_check()
        
        return APIResponse(
            code=0,
            message="success",
            data=health_status
        )
    
    except Exception as e:
        logger.error(f"AI health check error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"AI服务检查失败: {str(e)}",
            data=None
        )


@router.post("/ai/test", response_model=APIResponse[Dict[str, Any]], summary="测试AI服务")
async def test_ai_service():
    """
    测试 AI 服务是否正常工作
    """
    try:
        test_prompt = "你好，请用一句话介绍你自己。"

        from app.services.ai_service import get_ai_service
        ai_service = get_ai_service()
        logger.info("Testing AI service with simple prompt...")
        response = await ai_service.simple_chat(test_prompt)
        
        return APIResponse(
            code=0,
            message="AI服务测试成功",
            data={
                "provider": settings.AI_PROVIDER,
                "model": _get_current_model(),
                "prompt": test_prompt,
                "response": response,
                "response_length": len(response)
            }
        )
    
    except Exception as e:
        logger.error(f"AI service test error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"AI服务测试失败: {str(e)}",
            data=None
        )


@router.post("/reload-config", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_200_OK)
async def reload_config():
    """
    重新加载配置
    用于在不重启服务器的情况下更新配置
    """
    try:
        # 重新加载配置
        global settings
        settings = get_settings()
        
        # 强制更新AI服务配置
        ai_service = get_ai_service()
        ai_service.update_provider()
        
        logger.info(f"Configuration reloaded. AI Provider: {settings.AI_PROVIDER}")
        
        return APIResponse(
            code=0,
            message="配置重载成功",
            data={
                "ai_provider": settings.AI_PROVIDER,
                "ai_model": _get_current_model(),
                "reload_time": str(datetime.now())
            }
        )
    
    except Exception as e:
        logger.error(f"Config reload error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"配置重载失败: {str(e)}",
            data=None
        )

