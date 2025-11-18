from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.database import get_db
from app.schemas.common import APIResponse
from app.schemas.vip import (
    VIPPackageResponse,
    VIPStatusResponse,
    VIPSubscriptionResponse,
    CreateOrderRequest,
    CreateOrderResponse,
    PayOrderRequest,
    PayOrderResponse
)
from app.services.vip_service import vip_service
from app.utils.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/packages", response_model=APIResponse[List[VIPPackageResponse]])
async def get_vip_packages(db: AsyncSession = Depends(get_db)):
    try:
        packages = await vip_service.get_packages(db, is_active_only=True)
        return APIResponse(
            code=0,
            message="获取成功",
            data=[VIPPackageResponse.from_orm(p) for p in packages]
        )
    except Exception as e:
        logger.error(f"Get VIP packages error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"获取失败: {str(e)}", data=None)


@router.get("/status", response_model=APIResponse[VIPStatusResponse])
async def get_vip_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        status_info = await vip_service.get_user_vip_status(db, current_user.id)
        return APIResponse(
            code=0,
            message="获取成功",
            data=VIPStatusResponse(**status_info)
        )
    except Exception as e:
        logger.error(f"Get VIP status error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"获取失败: {str(e)}", data=None)


@router.post("/orders", response_model=APIResponse[CreateOrderResponse])
async def create_vip_order(
    request: CreateOrderRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        subscription = await vip_service.create_order(
            db=db,
            user_id=current_user.id,
            package_id=request.package_id
        )
        
        package = await vip_service.get_package_by_id(db, request.package_id)
        
        return APIResponse(
            code=0,
            message="订单创建成功",
            data=CreateOrderResponse(
                order_no=subscription.order_no,
                package_id=subscription.package_id,
                package_name=package.name,
                amount=subscription.payment_amount,
                status=subscription.status,
                created_at=subscription.created_at
            )
        )
    except ValueError as e:
        return APIResponse(code=40001, message=str(e), data=None)
    except Exception as e:
        logger.error(f"Create VIP order error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"创建订单失败: {str(e)}", data=None)


@router.post("/orders/{order_no}/pay", response_model=APIResponse[PayOrderResponse])
async def pay_vip_order(
    order_no: str,
    request: PayOrderRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        subscription = await vip_service.pay_order(
            db=db,
            order_no=request.order_no,
            payment_method=request.payment_method
        )
        
        return APIResponse(
            code=0,
            message="支付成功",
            data=PayOrderResponse(
                order_no=subscription.order_no,
                status=subscription.status,
                start_time=subscription.start_time,
                expire_time=subscription.expire_time,
                message="VIP已开通"
            )
        )
    except ValueError as e:
        return APIResponse(code=40002, message=str(e), data=None)
    except Exception as e:
        logger.error(f"Pay VIP order error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"支付失败: {str(e)}", data=None)


@router.get("/subscriptions", response_model=APIResponse[List[VIPSubscriptionResponse]])
async def get_user_subscriptions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        subscriptions = await vip_service.get_user_subscriptions(db, current_user.id)
        return APIResponse(
            code=0,
            message="获取成功",
            data=[VIPSubscriptionResponse.from_orm(s) for s in subscriptions]
        )
    except Exception as e:
        logger.error(f"Get user subscriptions error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"获取失败: {str(e)}", data=None)


@router.post("/orders/{order_no}/cancel", response_model=APIResponse[dict])
async def cancel_vip_order(
    order_no: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        success = await vip_service.cancel_order(db, order_no, current_user.id)
        if success:
            return APIResponse(code=0, message="订单已取消", data={"order_no": order_no})
        else:
            return APIResponse(code=40003, message="订单不存在或无法取消", data=None)
    except Exception as e:
        logger.error(f"Cancel VIP order error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"取消失败: {str(e)}", data=None)

