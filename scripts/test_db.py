#!/usr/bin/env python3
"""
测试数据库连接脚本
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from app.database import check_db_connection, engine, init_db
from loguru import logger


async def test_connection():
    """测试数据库连接"""
    logger.info("=" * 60)
    logger.info("🔍 数据库连接测试")
    logger.info("=" * 60)
    
    # 显示配置信息
    logger.info(f"📌 数据库类型: {settings.DB_TYPE}")
    logger.info(f"📌 数据库地址: {settings.DB_HOST}:{settings.DB_PORT}")
    logger.info(f"📌 数据库名称: {settings.DB_NAME}")
    logger.info(f"📌 数据库用户: {settings.DB_USER}")
    logger.info(f"📌 连接 URL: {settings.database_url}")
    logger.info("")
    
    # 测试连接
    logger.info("🔌 正在测试数据库连接...")
    connected = await check_db_connection()
    
    if connected:
        logger.success("✅ 数据库连接成功！")
        logger.info("")
        
        # 显示连接池信息
        logger.info("📊 连接池信息:")
        logger.info(f"   - 连接池大小: {settings.DB_POOL_SIZE}")
        logger.info(f"   - 最大溢出: {settings.DB_MAX_OVERFLOW}")
        logger.info(f"   - 超时时间: {settings.DB_POOL_TIMEOUT}秒")
        logger.info(f"   - 回收时间: {settings.DB_POOL_RECYCLE}秒")
        
        return True
    else:
        logger.error("❌ 数据库连接失败！")
        logger.error("")
        logger.error("请检查：")
        logger.error("  1. 数据库服务是否已启动")
        logger.error("  2. 连接信息是否正确（主机、端口、用户名、密码）")
        logger.error("  3. 数据库是否已创建")
        logger.error("  4. 用户是否有访问权限")
        
        return False


async def create_tables():
    """创建数据库表"""
    logger.info("")
    logger.info("=" * 60)
    logger.info("🗄️  创建数据库表")
    logger.info("=" * 60)
    
    try:
        await init_db()
        logger.success("✅ 数据库表创建成功！")
        return True
    except Exception as e:
        logger.error(f"❌ 数据库表创建失败: {e}")
        return False


async def show_tables():
    """显示所有表"""
    logger.info("")
    logger.info("=" * 60)
    logger.info("📋 数据库表列表")
    logger.info("=" * 60)
    
    try:
        async with engine.connect() as conn:
            if settings.DB_TYPE == "mysql":
                result = await conn.execute("SHOW TABLES")
            elif settings.DB_TYPE == "postgresql":
                result = await conn.execute(
                    "SELECT tablename FROM pg_tables WHERE schemaname='public'"
                )
            elif settings.DB_TYPE == "sqlite":
                result = await conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            else:
                logger.warning("暂不支持显示该数据库类型的表")
                return
            
            tables = result.fetchall()
            
            if tables:
                logger.info(f"找到 {len(tables)} 个表:")
                for i, (table_name,) in enumerate(tables, 1):
                    logger.info(f"  {i}. {table_name}")
            else:
                logger.warning("数据库中没有表")
    
    except Exception as e:
        logger.error(f"❌ 查询表列表失败: {e}")


async def main():
    """主函数"""
    try:
        # 测试连接
        connected = await test_connection()
        
        if not connected:
            logger.error("")
            logger.error("💡 提示: 如果使用 MySQL，请先创建数据库:")
            logger.error(f"   mysql -u root -p")
            logger.error(f"   CREATE DATABASE {settings.DB_NAME};")
            sys.exit(1)
        
        # 询问是否创建表
        logger.info("")
        logger.info("=" * 60)
        response = input("是否创建数据库表？(y/n): ").strip().lower()
        
        if response == 'y':
            created = await create_tables()
            if created:
                await show_tables()
        else:
            # 只显示现有表
            await show_tables()
        
        logger.info("")
        logger.info("=" * 60)
        logger.success("✅ 测试完成！")
        logger.info("=" * 60)
        
    except KeyboardInterrupt:
        logger.warning("\n用户中断测试")
        sys.exit(0)
    except Exception as e:
        logger.error(f"发生错误: {e}")
        sys.exit(1)
    finally:
        # 关闭数据库连接
        await engine.dispose()


if __name__ == "__main__":
    # 配置 loguru
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        level="INFO",
    )
    
    # 运行主函数
    asyncio.run(main())

