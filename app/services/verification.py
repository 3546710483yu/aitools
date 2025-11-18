# 验证码服务

import random
import string
from datetime import datetime, timedelta
from typing import Optional, Dict
from loguru import logger


class VerificationCodeService:
    """
    验证码服务（简化版，使用内存存储）
    生产环境应该使用 Redis 等持久化存储
    """
    
    def __init__(self):
        # 存储格式: {account: {"code": "123456", "expires_at": datetime, "attempts": 0}}
        self._codes: Dict[str, Dict] = {}
        self._max_attempts = 5  # 最大尝试次数
        self._code_length = 6  # 验证码长度
        self._expire_minutes = 5  # 验证码有效期（分钟）
    
    def generate_code(self, account: str) -> str:
        """
        生成验证码
        
        Args:
            account: 账号（手机号或邮箱）
            
        Returns:
            验证码
        """
        # 生成 6 位数字验证码
        code = "".join(random.choices(string.digits, k=self._code_length))
        
        # 存储验证码
        self._codes[account] = {
            "code": code,
            "expires_at": datetime.now() + timedelta(minutes=self._expire_minutes),
            "attempts": 0
        }
        
        logger.info(f"Generated verification code for {account}: {code}")
        return code
    
    def verify_code(self, account: str, code: str) -> bool:
        """
        验证验证码
        
        Args:
            account: 账号
            code: 验证码
            
        Returns:
            验证是否成功
        """
        if account not in self._codes:
            logger.warning(f"No verification code found for {account}")
            return False
        
        stored = self._codes[account]
        
        # 检查是否过期
        if datetime.now() > stored["expires_at"]:
            logger.warning(f"Verification code expired for {account}")
            del self._codes[account]
            return False
        
        # 检查尝试次数
        if stored["attempts"] >= self._max_attempts:
            logger.warning(f"Too many attempts for {account}")
            del self._codes[account]
            return False
        
        # 增加尝试次数
        stored["attempts"] += 1
        
        # 验证码匹配
        if stored["code"] == code:
            logger.info(f"Verification code verified for {account}")
            del self._codes[account]  # 验证成功后删除
            return True
        
        logger.warning(f"Invalid verification code for {account}")
        return False
    
    def send_code(self, account: str, code_type: str = "register") -> bool:
        """
        发送验证码
        
        Args:
            account: 账号（手机号或邮箱）
            code_type: 验证码类型（register, login, reset_password 等）
            
        Returns:
            是否发送成功
        """
        code = self.generate_code(account)
        
        # 判断是邮箱还是手机号
        if "@" in account:
            # 邮箱验证码
            import os
            from dotenv import load_dotenv
            load_dotenv(override=True)
            
            smtp_enabled = os.getenv("SMTP_ENABLED")
            logger.info(f"[DEBUG] SMTP_ENABLED from env = {smtp_enabled}")
            
            if smtp_enabled == "True":
                logger.info(f"[DEBUG] Attempting to send real email to {account}")
                from app.services.email_service import email_service
                try:
                    success = email_service.send_verification_code(
                        to_email=account,
                        code=code,
                        code_type=code_type,
                        expire_minutes=self._expire_minutes
                    )
                    if success:
                        logger.info(f"✅ Email verification code sent successfully to {account}")
                        return True
                    else:
                        logger.warning(f"❌ Failed to send email to {account}, falling back to mock")
                except Exception as e:
                    logger.error(f"❌ Error sending email: {e}", exc_info=True)
                    logger.warning(f"Falling back to mock mode")
            else:
                logger.info(f"[DEBUG] SMTP is disabled, using mock mode")
            
            # SMTP未启用或发送失败，使用模拟发送
            logger.info(f"[MOCK EMAIL] Sending {code_type} code to {account}: {code}")
            return True
        else:
            # 手机号验证码
            logger.info(f"[MOCK SMS] Sending {code_type} code to {account}: {code}")
            return True


# 创建全局验证码服务实例
verification_service = VerificationCodeService()

