# 数据库连接

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    AsyncEngine,
    create_async_engine,
    async_sessionmaker,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from app.config import settings


# ==================== 数据库引擎配置 ====================

# 创建异步数据库引擎
# 注意：异步引擎会自动使用 AsyncAdaptedQueuePool，不需要手动指定 poolclass
if settings.APP_ENV == "testing":
    # 测试环境使用 NullPool，每次都创建新连接
    engine: AsyncEngine = create_async_engine(
        settings.database_url,
        echo=settings.DB_ECHO,
        poolclass=NullPool,
        pool_pre_ping=True,
        future=True,
    )
else:
    # 生产/开发环境让 SQLAlchemy 自动选择异步连接池
    engine: AsyncEngine = create_async_engine(
        settings.database_url,
        echo=settings.DB_ECHO,  # 是否打印 SQL 语句
        pool_size=settings.DB_POOL_SIZE,
        max_overflow=settings.DB_MAX_OVERFLOW,
        pool_timeout=settings.DB_POOL_TIMEOUT,
        pool_recycle=settings.DB_POOL_RECYCLE,  # 连接回收时间，防止 MySQL "gone away"
        pool_pre_ping=True,  # 连接前先 ping，确保连接可用
        future=True,  # 使用 SQLAlchemy 2.0 风格
    )


# 创建异步会话工厂
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # 提交后不过期对象，避免再次查询
    autocommit=False,
    autoflush=False,
)


# ==================== 数据库基类 ====================

class Base(DeclarativeBase):
    """
    所有数据库模型的基类
    """
    pass


# ==================== 数据库会话依赖 ====================

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    获取数据库会话的依赖注入函数
    
    使用方式：
    ```python
    @app.get("/items")
    async def read_items(db: AsyncSession = Depends(get_db)):
        result = await db.execute(select(Item))
        return result.scalars().all()
    ```
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()  # 自动提交
        except Exception:
            await session.rollback()  # 发生异常时回滚
            raise
        finally:
            await session.close()


# ==================== 数据库工具函数 ====================

async def init_db() -> None:
    """
    初始化数据库
    创建所有表（仅用于开发/测试环境）
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_db() -> None:
    """
    删除所有表（仅用于测试环境）
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def check_db_connection() -> bool:
    """
    检查数据库连接是否正常
    
    Returns:
        bool: 连接正常返回 True，否则返回 False
    """
    try:
        async with engine.connect() as conn:
            await conn.execute("SELECT 1")
        return True
    except Exception as e:
        print(f"数据库连接失败: {e}")
        return False


# ==================== 数据库上下文管理器 ====================

class DatabaseSession:
    """
    数据库会话上下文管理器
    用于在非 FastAPI 环境中使用数据库会话
    
    使用方式：
    ```python
    async with DatabaseSession() as db:
        result = await db.execute(select(User))
        users = result.scalars().all()
    ```
    """
    
    def __init__(self):
        self.session: AsyncSession | None = None
    
    async def __aenter__(self) -> AsyncSession:
        self.session = AsyncSessionLocal()
        return self.session
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.session.rollback()
        else:
            await self.session.commit()
        await self.session.close()

