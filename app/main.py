# FastAPI 应用入口

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.config import settings
from app.database import engine, Base
from app.middleware.logging import LoggingMiddleware
from app.middleware.rate_limit import RateLimitMiddleware

# 导入 API 路由
from app.api.v1 import (
    auth,
    email,
    resume,
    summary,
    history,
    user,
    system,
    verification,
    chat,
    vip,
    forum,
    writing_assistant,
    ai_media, # <-- 添加 ai_media 路由
)


# ==================== 生命周期事件 ====================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用启动和关闭时的生命周期事件
    """
    # 启动时执行
    logger.info("🚀 Starting Smart Text Assistant...")
    logger.info(f"📌 Environment: {settings.APP_ENV}")
    logger.info(f"📌 Debug Mode: {settings.DEBUG}")
    
    # AI 提供者配置从环境变量或配置文件读取
    logger.info(f"[DEBUG] AI_PROVIDER configured as: {settings.AI_PROVIDER}")
    
    # 创建数据库表（开发环境）
    if settings.APP_ENV == "development":
        logger.info("🗄️  Creating database tables...")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("✅ Database tables created")
    
    # AI 服务实例将在需要时通过 get_ai_service() 懒加载创建
    
    logger.info("✅ Application started successfully")
    
    yield  # 应用运行期间
    
    # 关闭时执行
    logger.info("🛑 Shutting down Smart Text Assistant...")
    await engine.dispose()
    logger.info("✅ Application stopped")


# ==================== 创建 FastAPI 应用 ====================
app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "智能文本处理工具 - AI 驱动的简历优化、邮件生成、文档摘要助手\n\n"
        "## 核心功能\n"
        "- 📝 **简历优化**: JD 解析、匹配度分析、内容智能改写\n"
        "- ✉️ **邮件生成**: 20+ 场景模板、语气风格调节\n"
        "- 📄 **文档摘要**: 智能摘要、重点提取、关键词分析\n\n"
        "## 技术栈\n"
        "- FastAPI + SQLAlchemy + Redis\n"
        "- 阿里云通义千问 AI\n"
        "- JWT 认证\n"
    ),
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    debug=settings.DEBUG,
    lifespan=lifespan,
)


# ==================== 中间件配置 ====================

# 1. CORS 中间件（跨域资源共享）
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.cors_methods_list,
    allow_headers=settings.cors_headers_list,
)

# 2. GZip 压缩中间件
app.add_middleware(GZipMiddleware, minimum_size=1000)

# 3. 日志中间件
app.add_middleware(LoggingMiddleware)

# 4. 限流中间件（如果启用）
if settings.RATE_LIMIT_ENABLED:
    app.add_middleware(RateLimitMiddleware)


# ==================== 异常处理 ====================

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, 
    exc: RequestValidationError
) -> JSONResponse:
    """
    处理请求验证错误
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        })
    
    logger.warning(f"Validation error: {errors}")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "message": "请求参数验证失败",
            "details": errors,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request, 
    exc: Exception
) -> JSONResponse:
    """
    处理通用异常
    """
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    if settings.DEBUG:
        # 开发环境返回详细错误信息
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Internal Server Error",
                "message": str(exc),
                "type": type(exc).__name__,
            },
        )
    else:
        # 生产环境返回通用错误信息
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Internal Server Error",
                "message": "服务器内部错误，请稍后重试",
            },
        )


# ==================== 根路由 ====================

@app.get("/", tags=["Root"])
async def root() -> dict[str, Any]:
    """
    根路径 - 返回 API 基本信息
    """
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "environment": settings.APP_ENV,
        "docs": "/docs",
        "redoc": "/redoc",
        "message": "欢迎使用智能文本处理工具 API！请访问 /docs 查看完整文档。",
    }


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, Any]:
    """
    健康检查端点
    """
    return {
        "status": "ok",
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
    }


@app.get("/ping", tags=["Health"])
async def ping() -> dict[str, str]:
    """
    简单的 ping 端点
    """
    return {"message": "pong"}


# ==================== API 路由注册 ====================

# 注册 v1 版本的所有路由
app.include_router(
    auth.router,
    prefix=f"{settings.API_V1_PREFIX}/auth",
    tags=["认证"],
)

app.include_router(
    user.router,
    prefix=f"{settings.API_V1_PREFIX}/user",
    tags=["用户管理"],
)

app.include_router(
    email.router,
    prefix=f"{settings.API_V1_PREFIX}/email",
    tags=["邮件生成"],
)

app.include_router(
    resume.router,
    prefix=f"{settings.API_V1_PREFIX}/resume",
    tags=["简历优化"],
)

app.include_router(
    summary.router,
    prefix=f"{settings.API_V1_PREFIX}/summary",
    tags=["文档摘要"],
)

app.include_router(
    history.router,
    prefix=f"{settings.API_V1_PREFIX}/history",
    tags=["历史记录"],
)

app.include_router(
    system.router,
    prefix=f"{settings.API_V1_PREFIX}/system",
    tags=["系统配置"],
)

app.include_router(
    verification.router,
    prefix=f"{settings.API_V1_PREFIX}/verification",
    tags=["验证码"],
)

app.include_router(
    chat.router,
    prefix=f"{settings.API_V1_PREFIX}/chat",
    tags=["AI 对话"],
)

app.include_router(
    vip.router,
    prefix=f"{settings.API_V1_PREFIX}/vip",
    tags=["VIP会员"],
)

app.include_router(
    forum.router,
    prefix=f"{settings.API_V1_PREFIX}/forum",
    tags=["论坛"],
)

app.include_router(
    writing_assistant.router,
    prefix=f"{settings.API_V1_PREFIX}/writing-assistant",
    tags=["写作助手"],
)

app.include_router(
    ai_media.router,
    prefix=f"{settings.API_V1_PREFIX}/ai-media",
    tags=["AI 媒体生成"],
)

# 后台管理路由
from app.api.v1.admin import admin_user, admin_system

app.include_router(
    admin_user.router,
    prefix=f"{settings.API_V1_PREFIX}/admin/user",
    tags=["后台-用户管理"],
)

app.include_router(
    admin_system.router,
    prefix=f"{settings.API_V1_PREFIX}/admin/system",
    tags=["后台-系统管理"],
)


# ==================== 启动配置 ====================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD,
        log_level=settings.LOG_LEVEL.lower(),
    )

