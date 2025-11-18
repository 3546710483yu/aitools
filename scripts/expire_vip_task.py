import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import AsyncSessionLocal
from app.services.vip_service import vip_service
from loguru import logger


async def expire_vip_task():
    logger.info("Starting VIP expiration check...")
    
    async with AsyncSessionLocal() as db:
        try:
            await vip_service.check_and_expire_vip(db)
            logger.info("VIP expiration check completed")
        except Exception as e:
            logger.error(f"VIP expiration check failed: {e}", exc_info=True)


if __name__ == "__main__":
    asyncio.run(expire_vip_task())

