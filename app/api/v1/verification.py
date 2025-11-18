# 验证码接口

from fastapi import APIRouter, status
from loguru import logger

from app.schemas.common import APIResponse
from app.services.verification import verification_service

router = APIRouter()


@router.post(
    "/send-code",
    summary="发送验证码",
    response_model=APIResponse[dict],
    status_code=status.HTTP_200_OK,
)
async def send_verification_code(
    account: str,
    code_type: str = "register"
):
    """
    发送验证码（用于注册、登录、重置密码等）
    
    - **account**: 账号（手机号或邮箱）
    - **code_type**: 验证码类型（register, login, reset_password）
    """
    try:
        success = verification_service.send_code(account, code_type)
        
        if success:
            return APIResponse(
                code=0,
                message="验证码发送成功",
                data={"account": account}
            )
        else:
            return APIResponse(
                code=50001,
                message="验证码发送失败",
                data=None
            )
            
    except Exception as e:
        logger.error(f"Send verification code error: {e}", exc_info=True)
        return APIResponse(
            code=50000,
            message=f"发送失败: {str(e)}",
            data=None
        )

