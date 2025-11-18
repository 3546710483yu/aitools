# 使用统计服务

from datetime import date, datetime
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from loguru import logger

from app.models.usage_stats import UsageStats


class UsageStatsService:
    """使用统计服务"""
    
    async def record_usage(
        self,
        db: AsyncSession,
        user_id: int,
        usage_type: str,
        sub_type: Optional[str] = None,
        word_count: int = 0,
        processing_time: int = 0
    ) -> bool:
        """
        记录使用统计
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            usage_type: 使用类型 (resume/email/summary/chat)
            sub_type: 子类型 (可选)
            word_count: 字数
            processing_time: 处理时间(毫秒)
        
        Returns:
            bool: 是否记录成功
        """
        try:
            today = date.today()
            processing_seconds = processing_time // 1000  # 转换为秒
            
            # 查找今日是否已有记录
            stmt = select(UsageStats).where(
                UsageStats.user_id == user_id,
                UsageStats.stat_date == today,
                UsageStats.type == usage_type,
                UsageStats.sub_type == sub_type
            )
            result = await db.execute(stmt)
            existing_stat = result.scalar_one_or_none()
            
            if existing_stat:
                # 更新现有记录
                update_stmt = update(UsageStats).where(
                    UsageStats.id == existing_stat.id
                ).values(
                    count=UsageStats.count + 1,
                    total_words=UsageStats.total_words + word_count,
                    total_time=UsageStats.total_time + processing_seconds,
                    updated_at=datetime.now()
                )
                await db.execute(update_stmt)
                logger.info(f"Updated usage stats for user {user_id}, type {usage_type}")
            else:
                # 创建新记录
                new_stat = UsageStats(
                    user_id=user_id,
                    stat_date=today,
                    type=usage_type,
                    sub_type=sub_type,
                    count=1,
                    total_words=word_count,
                    total_time=processing_seconds
                )
                db.add(new_stat)
                logger.info(f"Created new usage stats for user {user_id}, type {usage_type}")
            
            await db.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to record usage stats: {e}", exc_info=True)
            await db.rollback()
            return False
    
    async def get_user_daily_usage(
        self,
        db: AsyncSession,
        user_id: int,
        usage_type: Optional[str] = None,
        target_date: Optional[date] = None
    ) -> int:
        """
        获取用户指定日期的使用次数
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            usage_type: 使用类型 (可选，不指定则统计所有类型)
            target_date: 目标日期 (可选，默认今天)
        
        Returns:
            int: 使用次数
        """
        try:
            if target_date is None:
                target_date = date.today()
            
            stmt = select(UsageStats).where(
                UsageStats.user_id == user_id,
                UsageStats.stat_date == target_date
            )
            
            if usage_type:
                stmt = stmt.where(UsageStats.type == usage_type)
            
            result = await db.execute(stmt)
            stats = result.scalars().all()
            
            return sum(stat.count for stat in stats)
            
        except Exception as e:
            logger.error(f"Failed to get user daily usage: {e}", exc_info=True)
            return 0
    
    async def check_usage_limit(
        self,
        db: AsyncSession,
        user_id: int,
        user_type: str,
        usage_type: str
    ) -> tuple[bool, int, int]:
        """
        检查用户是否超出使用限制
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            user_type: 用户类型 (free/premium)
            usage_type: 使用类型
        
        Returns:
            tuple[bool, int, int]: (是否可以使用, 今日已用次数, 今日限制次数)
        """
        try:
            # 根据用户类型设置限制
            if user_type == "premium":
                daily_limit = 200
            else:  # free
                daily_limit = 50
            
            # 获取今日使用次数
            today_usage = await self.get_user_daily_usage(db, user_id, usage_type)
            
            can_use = today_usage < daily_limit
            return can_use, today_usage, daily_limit
            
        except Exception as e:
            logger.error(f"Failed to check usage limit: {e}", exc_info=True)
            return False, 0, 0


# 创建全局实例
usage_stats_service = UsageStatsService()
