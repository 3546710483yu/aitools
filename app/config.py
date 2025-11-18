# 配置文件

import json
from typing import List, Any
from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    应用配置类
    从环境变量和 .env 文件加载配置
    """
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,  # 改为 True，这样会区分大小写
        extra="ignore",
    )
    
    # ==================== 应用配置 ====================
    APP_NAME: str = Field(default="Smart Text Assistant", description="应用名称")
    APP_VERSION: str = Field(default="1.0.0", description="应用版本")
    APP_ENV: str = Field(default="development", description="运行环境")
    DEBUG: bool = Field(default=True, description="调试模式")
    SECRET_KEY: str = Field(default="your-secret-key-change-in-production", description="密钥")
    API_V1_PREFIX: str = Field(default="/api/v1", description="API v1 前缀")
    
    # ==================== 服务器配置 ====================
    HOST: str = Field(default="0.0.0.0", description="服务器地址")
    PORT: int = Field(default=8000, description="服务器端口")
    WORKERS: int = Field(default=4, description="工作进程数")
    RELOAD: bool = Field(default=True, description="自动重载")
    
    # ==================== 数据库配置 ====================
    # 默认配置（如果没有 DATABASE_URL，使用这些配置构建）
    DB_TYPE: str = Field(default="mysql", description="数据库类型")
    DB_HOST: str = Field(default="localhost", description="数据库主机")
    DB_PORT: int = Field(default=3306, description="数据库端口")
    DB_NAME: str = Field(default="smart_text_assistant", description="数据库名称")
    DB_USER: str = Field(default="root", description="数据库用户")
    DB_PASSWORD: str = Field(default="123456", description="数据库密码")
    
    # 完整的数据库 URL（优先使用）
    DATABASE_URL: str | None = Field(default=None, description="数据库连接URL")
    
    DB_ECHO: bool = Field(default=False, description="是否打印SQL")
    DB_POOL_SIZE: int = Field(default=20, description="连接池大小")
    DB_MAX_OVERFLOW: int = Field(default=10, description="连接池最大溢出")
    DB_POOL_TIMEOUT: int = Field(default=30, description="连接池超时")
    DB_POOL_RECYCLE: int = Field(default=3600, description="连接回收时间")
    
    @property
    def database_url(self) -> str:
        """
        获取数据库连接 URL
        优先使用 DATABASE_URL，否则根据其他配置构建
        """
        if self.DATABASE_URL:
            return self.DATABASE_URL
        
        # 根据数据库类型构建 URL
        if self.DB_TYPE == "mysql":
            # 使用 pymysql 驱动，支持同步
            # 使用 aiomysql 驱动，支持异步
            return (
                f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}@"
                f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
                f"?charset=utf8mb4"
            )
        elif self.DB_TYPE == "postgresql":
            return (
                f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@"
                f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            )
        elif self.DB_TYPE == "sqlite":
            return f"sqlite+aiosqlite:///./{self.DB_NAME}.db"
        else:
            raise ValueError(f"不支持的数据库类型: {self.DB_TYPE}")
    
    # ==================== Redis 配置 ====================
    REDIS_HOST: str = Field(default="localhost", description="Redis主机")
    REDIS_PORT: int = Field(default=6379, description="Redis端口")
    REDIS_DB: int = Field(default=0, description="Redis数据库")
    REDIS_PASSWORD: str | None = Field(default=None, description="Redis密码")
    REDIS_CACHE_TTL: int = Field(default=3600, description="缓存过期时间")
    
    @property
    def redis_url(self) -> str:
        """获取 Redis 连接 URL"""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    # ==================== JWT 认证配置 ====================
    JWT_SECRET_KEY: str = Field(default="your-jwt-secret-key", description="JWT密钥")
    JWT_ALGORITHM: str = Field(default="HS256", description="JWT算法")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, description="访问令牌过期时间")
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, description="刷新令牌过期时间")
    
    @property
    def JWT_ACCESS_TOKEN_EXPIRE_SECONDS(self) -> int:
        """获取访问令牌过期时间（秒）"""
        return self.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
    
    @property
    def JWT_REFRESH_TOKEN_EXPIRE_SECONDS(self) -> int:
        """获取刷新令牌过期时间（秒）"""
        return self.JWT_REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
    
    # ==================== SMTP 邮件配置 ====================
    SMTP_ENABLED: bool = Field(default=False, description="是否启用SMTP邮件")
    SMTP_HOST: str = Field(default="smtp.qq.com", description="SMTP服务器")
    SMTP_PORT: int = Field(default=465, description="SMTP端口")
    SMTP_USER: str = Field(default="", description="SMTP用户名（邮箱）")
    SMTP_PASSWORD: str = Field(default="", description="SMTP密码（授权码）")
    SMTP_FROM_NAME: str = Field(default="Smart Text Assistant", description="发件人名称")
    SMTP_USE_TLS: bool = Field(default=False, description="是否使用TLS（如果False则使用SSL）")
    
    # ==================== AI 服务配置 ====================
    # AI 提供者选择: "dashscope", "chatglm", "openai", "deepseek"
    AI_PROVIDER: str = Field(default="openai", description="AI服务提供者: dashscope/chatglm/openai/deepseek")
    
    # 通义千问（阿里云 DashScope）
    DASHSCOPE_API_KEY: str = Field(default="", description="通义千问API Key")
    DASHSCOPE_MODEL: str = Field(default="qwen-turbo", description="通义千问模型: qwen-turbo/qwen-plus/qwen-max")
    
    # ChatGLM（智谱AI）
    CHATGLM_API_KEY: str = Field(default="", description="ChatGLM API Key")
    CHATGLM_MODEL: str = Field(default="glm-4", description="ChatGLM模型: glm-4/glm-4-plus/glm-3-turbo")
    
    # OpenAI（可选）
    OPENAI_API_KEY: str | None = Field(default="", description="OpenAI API Key")
    OPENAI_MODEL: str = Field(default="gpt-3.5-turbo", description="OpenAI模型")
    OPENAI_BASE_URL: str | None = Field(default=None, description="OpenAI基础URL")
    
    # DeepSeek
    DEEPSEEK_API_KEY: str = Field(default="", description="DeepSeek API Key")
    DEEPSEEK_MODEL: str = Field(default="deepseek-chat", description="DeepSeek模型: deepseek-chat/deepseek-coder")
    DEEPSEEK_BASE_URL: str = Field(default="https://api.deepseek.com", description="DeepSeek API基础URL")
    
    # OpenAI DALL-E (图像生成)
    DALLE_API_KEY: str = Field(default="", description="DALL-E API Key (与OpenAI API KEY通用)")
    DALLE_MODEL: str = Field(default="dall-e-3", description="DALL-E 模型: dall-e-2/dall-e-3")

    # Stability AI (图像生成)
    STABILITY_AI_API_KEY: str = Field(default="", description="Stability AI API Key")
    STABILITY_AI_MODEL: str = Field(default="stable-diffusion-xl-1024-v1-0", description="Stability AI 模型")

    # RunwayML / Pika Labs (视频生成，示例)
    RUNWAYML_API_KEY: str = Field(default="", description="RunwayML API Key")
    RUNWAYML_MODEL: str = Field(default="gen-2", description="RunwayML 模型")
    RUNWAYML_BASE_URL: str = Field(default="https://api.dev.runwayml.com", description="RunwayML API 基础URL")

    # AI 调用通用配置
    AI_MAX_RETRIES: int = Field(default=3, description="AI调用重试次数")
    AI_TIMEOUT: int = Field(default=120, description="AI调用超时时间(秒)")
    AI_TEMPERATURE: float = Field(default=0.7, description="AI生成温度")
    AI_MAX_TOKENS: int = Field(default=4000, description="AI最大生成长度")
    
    # ==================== 限流配置 ====================
    RATE_LIMIT_ENABLED: bool = Field(default=True, description="是否启用限流")
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, description="每分钟请求限制")
    RATE_LIMIT_PER_DAY: int = Field(default=1000, description="每天请求限制")
    RATE_LIMIT_PER_DAY_VIP: int = Field(default=10000, description="VIP每天请求限制")
    
    # ==================== CORS 配置 ====================
    CORS_ORIGINS: str = Field(default="http://localhost:3000,http://localhost:4000", description="允许的跨域源(逗号分隔)")
    CORS_ALLOW_CREDENTIALS: bool = Field(default=True, description="允许携带凭证")
    CORS_ALLOW_METHODS: str = Field(default="*", description="允许的方法")
    CORS_ALLOW_HEADERS: str = Field(default="*", description="允许的头部")
    
    @property
    def cors_origins_list(self) -> List[str]:
        """获取 CORS 源列表"""
        if isinstance(self.CORS_ORIGINS, str):
            return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
        return self.CORS_ORIGINS if isinstance(self.CORS_ORIGINS, list) else [str(self.CORS_ORIGINS)]
    
    @property
    def cors_methods_list(self) -> List[str]:
        """获取 CORS 方法列表"""
        if self.CORS_ALLOW_METHODS == "*":
            return ["*"]
        return [method.strip() for method in self.CORS_ALLOW_METHODS.split(",") if method.strip()]
    
    @property
    def cors_headers_list(self) -> List[str]:
        """获取 CORS 头部列表"""
        if self.CORS_ALLOW_HEADERS == "*":
            return ["*"]
        return [header.strip() for header in self.CORS_ALLOW_HEADERS.split(",") if header.strip()]
    
    # ==================== 文件上传配置 ====================
    UPLOAD_MAX_SIZE: int = Field(default=10485760, description="最大上传大小(10MB)")
    UPLOAD_ALLOWED_EXTENSIONS: str = Field(
        default=".txt,.pdf,.docx,.md",
        description="允许的文件扩展名（逗号分隔）"
    )
    UPLOAD_DIR: str = Field(default="./uploads", description="上传目录")

    @property
    def upload_allowed_extensions_list(self) -> List[str]:
        """获取允许上传的文件扩展名列表"""
        if isinstance(self.UPLOAD_ALLOWED_EXTENSIONS, str):
            return [ext.strip() for ext in self.UPLOAD_ALLOWED_EXTENSIONS.split(",") if ext.strip()]
        return self.UPLOAD_ALLOWED_EXTENSIONS if isinstance(self.UPLOAD_ALLOWED_EXTENSIONS, list) else []

    # 解析上传扩展名
    @field_validator("UPLOAD_ALLOWED_EXTENSIONS", mode="before")
    @classmethod
    def parse_upload_extensions(cls, v):
        """解析上传扩展名，确保是字符串格式"""
        if isinstance(v, str):
            # 处理空字符串或只包含空白字符的情况
            if not v or not v.strip():
                return ".txt,.pdf,.docx,.md"  # 返回默认值
        elif isinstance(v, list):
            # 如果传入的是列表，转换为逗号分隔的字符串
            return ",".join(v)
        return v

    # 解析 CORS 来源
    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """解析 CORS 来源，支持字符串和列表"""
        if isinstance(v, str):
            # 如果是环境变量中的字符串，尝试解析为JSON
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, TypeError):
                pass
            # 如果不是有效的JSON，直接返回字符串
            return v
        return v

    # 解析 CORS 方法
    @field_validator("CORS_ALLOW_METHODS", mode="before")
    @classmethod
    def parse_cors_methods(cls, v):
        """解析 CORS 方法，支持字符串"""
        if isinstance(v, str):
            # 如果是环境变量中的字符串，直接返回（不尝试JSON解析）
            return v
        return v

    # 解析 CORS 头部
    @field_validator("CORS_ALLOW_HEADERS", mode="before")
    @classmethod
    def parse_cors_headers(cls, v):
        """解析 CORS 头部，支持字符串"""
        if isinstance(v, str):
            # 如果是环境变量中的字符串，直接返回（不尝试JSON解析）
            return v
        return v
    
    # ==================== 日志配置 ====================
    LOG_LEVEL: str = Field(default="DEBUG", description="日志级别")
    LOG_FILE: str = Field(default="./logs/app.log", description="日志文件")
    LOG_ROTATION: str = Field(default="500 MB", description="日志轮转")
    LOG_RETENTION: str = Field(default="30 days", description="日志保留时间")
    
    # ==================== 监控配置 ====================
    ENABLE_METRICS: bool = Field(default=True, description="是否启用监控")
    METRICS_PORT: int = Field(default=9090, description="监控端口")
    
    # ==================== 其他配置 ====================
    TIMEZONE: str = Field(default="Asia/Shanghai", description="时区")
    LANGUAGE: str = Field(default="zh_CN", description="语言")
    PAGINATION_PAGE_SIZE: int = Field(default=20, description="分页大小")
    PAGINATION_MAX_PAGE_SIZE: int = Field(default=100, description="最大分页大小")
    
    # ==================== 功能开关 ====================
    FEATURE_USER_REGISTRATION: bool = Field(default=True, description="用户注册开关")
    FEATURE_EMAIL_VERIFICATION: bool = Field(default=False, description="邮箱验证开关")
    FEATURE_PAYMENT: bool = Field(default=False, description="支付功能开关")
    FEATURE_SHARE_LINK: bool = Field(default=True, description="分享链接开关")


def get_settings() -> Settings:
    """
    获取配置实例
    移除 lru_cache 以支持配置热重载
    """
    return Settings()


# 导出配置实例
settings = get_settings()

# 调试：打印 SMTP 配置
import os
if os.getenv("DEBUG") == "True":
    print(f"[CONFIG DEBUG] SMTP_ENABLED from env: {os.getenv('SMTP_ENABLED')}")
    print(f"[CONFIG DEBUG] SMTP_ENABLED in settings: {settings.SMTP_ENABLED}")

