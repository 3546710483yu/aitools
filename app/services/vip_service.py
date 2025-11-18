from datetime import datetime, timedelta
from typing import Optional, List
from sqlalchemy import select, func, and_, or_, extract
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger
import uuid

from app.models.user import User
from app.models.vip_package import VIPPackage
from app.models.user_vip_subscription import UserVIPSubscription
from app.models.usage_stats import UsageStats


class VIPService:
    
    @staticmethod
    async def get_packages(db: AsyncSession, is_active_only: bool = True) -> List[VIPPackage]:
        stmt = select(VIPPackage).order_by(VIPPackage.sort_order)
        if is_active_only:
            stmt = stmt.where(VIPPackage.is_active == True)
        result = await db.execute(stmt)
        return result.scalars().all()
    
    @staticmethod
    async def get_package_by_id(db: AsyncSession, package_id: int) -> Optional[VIPPackage]:
        stmt = select(VIPPackage).where(VIPPackage.id == package_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()
    
    @staticmethod
    async def create_order(
        db: AsyncSession,
        user_id: int,
        package_id: int
    ) -> UserVIPSubscription:
        package = await VIPService.get_package_by_id(db, package_id)
        if not package:
            raise ValueError("套餐不存在")
        
        if not package.is_active:
            raise ValueError("套餐已下架")
        
        order_no = f"VIP{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:8].upper()}"
        
        subscription = UserVIPSubscription(
            user_id=user_id,
            package_id=package_id,
            order_no=order_no,
            payment_amount=float(package.current_price),
            status="pending"
        )
        
        db.add(subscription)
        await db.commit()
        await db.refresh(subscription)
        
        logger.info(f"Created VIP order: {order_no} for user {user_id}")
        return subscription
    
    @staticmethod
    async def pay_order(
        db: AsyncSession,
        order_no: str,
        payment_method: str
    ) -> UserVIPSubscription:
        stmt = select(UserVIPSubscription).where(
            UserVIPSubscription.order_no == order_no,
            UserVIPSubscription.status == "pending"
        )
        result = await db.execute(stmt)
        subscription = result.scalar_one_or_none()
        
        if not subscription:
            raise ValueError("订单不存在或已支付")
        
        package = await VIPService.get_package_by_id(db, subscription.package_id)
        if not package:
            raise ValueError("套餐不存在")
        
        now = datetime.now()
        user = await db.get(User, subscription.user_id)
        
        if user.vip_expire_at and user.vip_expire_at > now:
            start_time = user.vip_expire_at
        else:
            start_time = now
        
        expire_time = start_time + timedelta(days=package.duration_days)
        
        subscription.status = "active"
        subscription.payment_method = payment_method
        subscription.payment_time = now
        subscription.start_time = start_time
        subscription.expire_time = expire_time
        
        user.user_type = "premium"
        user.vip_expire_at = expire_time
        
        await db.commit()
        await db.refresh(subscription)
        
        logger.info(f"Paid VIP order: {order_no}, expire at {expire_time}")
        return subscription
    
    @staticmethod
    async def get_user_vip_status(db: AsyncSession, user_id: int) -> dict:
        user = await db.get(User, user_id)
        if not user:
            raise ValueError("用户不存在")
        
        now = datetime.now()
        is_vip = False
        days_remaining = None
        daily_limit = 50
        monthly_limit = 1000
        
        if user.vip_expire_at and user.vip_expire_at > now:
            is_vip = True
            days_remaining = (user.vip_expire_at - now).days
            daily_limit = 200
            monthly_limit = 5000
        
        today = now.date()
        first_day_of_month = today.replace(day=1)
        
        daily_stmt = select(func.sum(UsageStats.count)).where(
            and_(
                UsageStats.user_id == user_id,
                UsageStats.stat_date == today
            )
        )
        daily_result = await db.execute(daily_stmt)
        daily_used = daily_result.scalar() or 0
        
        monthly_stmt = select(func.sum(UsageStats.count)).where(
            and_(
                UsageStats.user_id == user_id,
                UsageStats.stat_date >= first_day_of_month
            )
        )
        monthly_result = await db.execute(monthly_stmt)
        monthly_used = monthly_result.scalar() or 0
        
        return {
            "is_vip": is_vip,
            "user_type": user.user_type,
            "vip_expire_at": user.vip_expire_at,
            "days_remaining": days_remaining,
            "daily_limit": daily_limit,
            "monthly_limit": monthly_limit,
            "daily_used": int(daily_used),
            "monthly_used": int(monthly_used)
        }
    
    @staticmethod
    async def get_user_subscriptions(
        db: AsyncSession,
        user_id: int,
        limit: int = 20
    ) -> List[UserVIPSubscription]:
        stmt = (
            select(UserVIPSubscription)
            .where(UserVIPSubscription.user_id == user_id)
            .order_by(UserVIPSubscription.created_at.desc())
            .limit(limit)
        )
        result = await db.execute(stmt)
        return result.scalars().all()
    
    @staticmethod
    async def cancel_order(db: AsyncSession, order_no: str, user_id: int) -> bool:
        stmt = select(UserVIPSubscription).where(
            and_(
                UserVIPSubscription.order_no == order_no,
                UserVIPSubscription.user_id == user_id,
                UserVIPSubscription.status == "pending"
            )
        )
        result = await db.execute(stmt)
        subscription = result.scalar_one_or_none()
        
        if not subscription:
            return False
        
        subscription.status = "cancelled"
        await db.commit()
        
        logger.info(f"Cancelled VIP order: {order_no}")
        return True
    
    @staticmethod
    async def check_and_expire_vip(db: AsyncSession):
        now = datetime.now()
        
        stmt = select(User).where(
            and_(
                User.user_type == "premium",
                User.vip_expire_at < now
            )
        )
        result = await db.execute(stmt)
        expired_users = result.scalars().all()
        
        for user in expired_users:
            user.user_type = "free"
            logger.info(f"User {user.id} VIP expired")
        
        stmt = select(UserVIPSubscription).where(
            and_(
                UserVIPSubscription.status == "active",
                UserVIPSubscription.expire_time < now
            )
        )
        result = await db.execute(stmt)
        expired_subscriptions = result.scalars().all()
        
        for sub in expired_subscriptions:
            sub.status = "expired"
        
        if expired_users or expired_subscriptions:
            await db.commit()
            logger.info(f"Expired {len(expired_users)} users and {len(expired_subscriptions)} subscriptions")


vip_service = VIPService()

