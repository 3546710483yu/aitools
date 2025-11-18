# 邮件发送服务

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from typing import Optional
from loguru import logger

from app.config import settings


class EmailService:
    """
    邮件发送服务
    """
    
    def __init__(self):
        # 直接从环境变量读取配置，避免 settings 对象缓存问题
        import os
        from dotenv import load_dotenv
        load_dotenv(override=True)
        
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.qq.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "465"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.smtp_from_name = os.getenv("SMTP_FROM_NAME", "Smart Text Assistant")
        self.smtp_use_tls = os.getenv("SMTP_USE_TLS", "False") == "True"
        
        # 调试日志
        logger.info(f"[EmailService] Initialized with SMTP_USER={self.smtp_user}, SMTP_HOST={self.smtp_host}:{self.smtp_port}")
    
    def _create_smtp_connection(self):
        """创建 SMTP 连接"""
        try:
            if self.smtp_use_tls:
                # 使用 TLS 加密连接（端口 587）
                logger.info(f"Connecting to SMTP server {self.smtp_host}:{self.smtp_port} with TLS")
                server = smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=30)
                server.ehlo()
                server.starttls()
                server.ehlo()
            else:
                # 使用 SSL 加密连接（端口 465）
                logger.info(f"Connecting to SMTP server {self.smtp_host}:{self.smtp_port} with SSL")
                import ssl
                context = ssl.create_default_context()
                server = smtplib.SMTP_SSL(
                    self.smtp_host, 
                    self.smtp_port,
                    timeout=30,
                    context=context
                )
                server.ehlo()
            
            logger.info(f"Logging in as {self.smtp_user}")
            server.login(self.smtp_user, self.smtp_password)
            logger.info("SMTP login successful")
            return server
        except Exception as e:
            logger.error(f"Failed to connect to SMTP server: {e}", exc_info=True)
            raise
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: Optional[str] = None,
        text_content: Optional[str] = None
    ) -> bool:
        """
        发送邮件
        
        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            html_content: HTML 内容
            text_content: 纯文本内容
            
        Returns:
            是否发送成功
        """
        try:
            # 创建邮件
            message = MIMEMultipart('alternative')
            message['From'] = f"{self.smtp_from_name} <{self.smtp_user}>"
            message['To'] = to_email
            message['Subject'] = Header(subject, 'utf-8')
            
            # 添加文本内容
            if text_content:
                text_part = MIMEText(text_content, 'plain', 'utf-8')
                message.attach(text_part)
            
            # 添加 HTML 内容
            if html_content:
                html_part = MIMEText(html_content, 'html', 'utf-8')
                message.attach(html_part)
            
            # 发送邮件
            server = self._create_smtp_connection()
            server.sendmail(self.smtp_user, to_email, message.as_string())
            server.quit()
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}", exc_info=True)
            return False
    
    def send_verification_code(
        self,
        to_email: str,
        code: str,
        code_type: str = "register",
        expire_minutes: int = 5
    ) -> bool:
        """
        发送验证码邮件
        
        Args:
            to_email: 收件人邮箱
            code: 验证码
            code_type: 验证码类型
            expire_minutes: 过期时间（分钟）
            
        Returns:
            是否发送成功
        """
        # 根据类型设置标题和内容
        type_names = {
            "register": "注册",
            "login": "登录",
            "reset_password": "重置密码",
            "change_email": "更换邮箱",
        }
        
        type_name = type_names.get(code_type, "验证")
        subject = f"【智能文本助手】{type_name}验证码"
        
        # HTML 邮件模板
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>验证码</title>
</head>
<body style="margin: 0; padding: 0; font-family: Arial, 'Microsoft YaHei', sans-serif; background-color: #f5f5f5;">
    <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f5f5f5; padding: 40px 0;">
        <tr>
            <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                    <!-- Header -->
                    <tr>
                        <td style="padding: 40px 40px 20px 40px; text-align: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 8px 8px 0 0;">
                            <h1 style="margin: 0; color: #ffffff; font-size: 28px; font-weight: bold;">智能文本助手</h1>
                            <p style="margin: 10px 0 0 0; color: #ffffff; font-size: 14px; opacity: 0.9;">Smart Text Assistant</p>
                        </td>
                    </tr>
                    
                    <!-- Content -->
                    <tr>
                        <td style="padding: 40px;">
                            <h2 style="margin: 0 0 20px 0; color: #333333; font-size: 20px;">您的{type_name}验证码</h2>
                            <p style="margin: 0 0 30px 0; color: #666666; font-size: 15px; line-height: 1.6;">
                                您好！您正在进行<strong>{type_name}</strong>操作，请使用以下验证码完成验证：
                            </p>
                            
                            <!-- Verification Code -->
                            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 8px; padding: 30px; text-align: center; margin: 30px 0;">
                                <div style="font-size: 36px; font-weight: bold; color: #ffffff; letter-spacing: 8px; font-family: 'Courier New', monospace;">
                                    {code}
                                </div>
                            </div>
                            
                            <!-- Info -->
                            <div style="background-color: #f8f9fa; border-left: 4px solid #667eea; padding: 15px 20px; margin: 30px 0; border-radius: 4px;">
                                <p style="margin: 0; color: #666666; font-size: 14px; line-height: 1.6;">
                                    <strong>⏰ 有效期：</strong>{expire_minutes} 分钟<br>
                                    <strong>🔒 安全提示：</strong>请勿将验证码告知他人
                                </p>
                            </div>
                            
                            <p style="margin: 20px 0 0 0; color: #999999; font-size: 13px; line-height: 1.6;">
                                如果这不是您本人的操作，请忽略此邮件。您的账户仍然是安全的。
                            </p>
                        </td>
                    </tr>
                    
                    <!-- Footer -->
                    <tr>
                        <td style="padding: 30px 40px; background-color: #f8f9fa; border-radius: 0 0 8px 8px; text-align: center;">
                            <p style="margin: 0 0 10px 0; color: #999999; font-size: 13px;">
                                此邮件由系统自动发送，请勿直接回复
                            </p>
                            <p style="margin: 0; color: #999999; font-size: 12px;">
                                © 2024 Smart Text Assistant. All rights reserved.
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
        """
        
        # 纯文本内容（用于不支持 HTML 的邮件客户端）
        text_content = f"""
【智能文本助手】{type_name}验证码

您好！

您正在进行{type_name}操作，验证码为：

{code}

有效期：{expire_minutes} 分钟
请勿将验证码告知他人。

如果这不是您本人的操作，请忽略此邮件。

---
此邮件由系统自动发送，请勿直接回复。
© 2024 Smart Text Assistant
        """
        
        return self.send_email(to_email, subject, html_content, text_content)
    
    def send_welcome_email(self, to_email: str, nickname: str) -> bool:
        """
        发送欢迎邮件
        
        Args:
            to_email: 收件人邮箱
            nickname: 用户昵称
            
        Returns:
            是否发送成功
        """
        subject = "欢迎加入智能文本助手！"
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>欢迎加入</title>
</head>
<body style="margin: 0; padding: 0; font-family: Arial, 'Microsoft YaHei', sans-serif; background-color: #f5f5f5;">
    <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f5f5f5; padding: 40px 0;">
        <tr>
            <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                    <tr>
                        <td style="padding: 40px 40px 20px 40px; text-align: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 8px 8px 0 0;">
                            <h1 style="margin: 0; color: #ffffff; font-size: 28px; font-weight: bold;">🎉 欢迎加入！</h1>
                        </td>
                    </tr>
                    <tr>
                        <td style="padding: 40px;">
                            <h2 style="margin: 0 0 20px 0; color: #333333; font-size: 20px;">Hi {nickname}，</h2>
                            <p style="margin: 0 0 20px 0; color: #666666; font-size: 15px; line-height: 1.8;">
                                欢迎加入<strong>智能文本助手</strong>！我们很高兴您选择我们的服务。
                            </p>
                            <p style="margin: 0 0 30px 0; color: #666666; font-size: 15px; line-height: 1.8;">
                                智能文本助手是一款 AI 驱动的文本处理工具，可以帮助您：
                            </p>
                            <ul style="color: #666666; font-size: 15px; line-height: 2;">
                                <li>📝 <strong>简历优化</strong> - JD 解析、匹配度分析、内容智能改写</li>
                                <li>✉️ <strong>邮件生成</strong> - 20+ 场景模板、语气风格调节</li>
                                <li>📄 <strong>文档摘要</strong> - 智能摘要、重点提取、关键词分析</li>
                            </ul>
                            <div style="text-align: center; margin: 40px 0;">
                                <a href="http://localhost:8000/docs" style="display: inline-block; padding: 15px 40px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #ffffff; text-decoration: none; border-radius: 6px; font-size: 16px; font-weight: bold;">
                                    开始使用
                                </a>
                            </div>
                        </td>
                    </tr>
                    <tr>
                        <td style="padding: 30px 40px; background-color: #f8f9fa; border-radius: 0 0 8px 8px; text-align: center;">
                            <p style="margin: 0; color: #999999; font-size: 12px;">
                                © 2024 Smart Text Assistant. All rights reserved.
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
        """
        
        text_content = f"""
Hi {nickname}，

欢迎加入智能文本助手！

智能文本助手可以帮助您：
- 简历优化
- 邮件生成  
- 文档摘要

开始使用：http://localhost:8000/docs

© 2024 Smart Text Assistant
        """
        
        return self.send_email(to_email, subject, html_content, text_content)


# 创建全局邮件服务实例
email_service = EmailService()
