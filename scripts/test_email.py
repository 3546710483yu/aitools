"""
邮件服务测试脚本

使用方法：
1. 配置 .env 文件中的 SMTP 设置
2. 运行测试: python scripts/test_email.py
"""

import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.email_service import email_service
from app.config import settings


def print_smtp_config():
    """打印当前 SMTP 配置"""
    print("\n" + "="*60)
    print("📧 当前 SMTP 配置")
    print("="*60)
    print(f"SMTP 启用状态: {'✅ 已启用' if settings.SMTP_ENABLED else '❌ 未启用（模拟模式）'}")
    print(f"SMTP 服务器: {settings.SMTP_HOST}:{settings.SMTP_PORT}")
    print(f"发件人: {settings.SMTP_USER}")
    print(f"发件人名称: {settings.SMTP_FROM_NAME}")
    print(f"认证方式: {'TLS' if settings.SMTP_USE_TLS else 'SSL'}")
    print(f"密码/授权码: {'***' + settings.SMTP_PASSWORD[-4:] if settings.SMTP_PASSWORD else '未设置'}")
    print("="*60)


def test_verification_code(to_email: str):
    """测试发送验证码邮件"""
    print(f"\n🔹 测试 1: 发送验证码邮件到 {to_email}")
    
    try:
        success = email_service.send_verification_code(
            to_email=to_email,
            code="123456",
            code_type="register",
            expire_minutes=5
        )
        
        if success:
            print("✅ 验证码邮件发送成功！")
            print("📬 请检查邮箱收件箱（可能在垃圾箱中）")
            return True
        else:
            print("❌ 验证码邮件发送失败！")
            return False
            
    except Exception as e:
        print(f"❌ 发送失败: {e}")
        return False


def test_welcome_email(to_email: str, nickname: str = "测试用户"):
    """测试发送欢迎邮件"""
    print(f"\n🔹 测试 2: 发送欢迎邮件到 {to_email}")
    
    try:
        success = email_service.send_welcome_email(
            to_email=to_email,
            nickname=nickname
        )
        
        if success:
            print("✅ 欢迎邮件发送成功！")
            print("📬 请检查邮箱收件箱（可能在垃圾箱中）")
            return True
        else:
            print("❌ 欢迎邮件发送失败！")
            return False
            
    except Exception as e:
        print(f"❌ 发送失败: {e}")
        return False


def test_custom_email(to_email: str):
    """测试发送自定义邮件"""
    print(f"\n🔹 测试 3: 发送自定义邮件到 {to_email}")
    
    html_content = """
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h2 style="color: #667eea;">测试邮件</h2>
            <p>这是一封测试邮件，用于验证 SMTP 配置是否正确。</p>
            <ul>
                <li>如果您能看到这封邮件，说明配置成功！</li>
                <li>这是一封 HTML 格式的邮件</li>
                <li>支持富文本内容</li>
            </ul>
            <p style="color: #999; font-size: 12px;">
                此邮件由 Smart Text Assistant 自动发送
            </p>
        </body>
    </html>
    """
    
    text_content = """
    测试邮件
    
    这是一封测试邮件，用于验证 SMTP 配置是否正确。
    
    - 如果您能看到这封邮件，说明配置成功！
    - 这是纯文本备用内容
    
    此邮件由 Smart Text Assistant 自动发送
    """
    
    try:
        success = email_service.send_email(
            to_email=to_email,
            subject="【测试】SMTP 配置测试",
            html_content=html_content,
            text_content=text_content
        )
        
        if success:
            print("✅ 自定义邮件发送成功！")
            print("📬 请检查邮箱收件箱（可能在垃圾箱中）")
            return True
        else:
            print("❌ 自定义邮件发送失败！")
            return False
            
    except Exception as e:
        print(f"❌ 发送失败: {e}")
        return False


def main():
    """主测试流程"""
    print("\n" + "="*60)
    print("🚀 邮件服务测试脚本")
    print("="*60)
    
    # 打印配置信息
    print_smtp_config()
    
    # 检查是否启用 SMTP
    if not settings.SMTP_ENABLED:
        print("\n⚠️  警告：SMTP 未启用，邮件将不会真正发送")
        print("💡 提示：在 .env 文件中设置 SMTP_ENABLED=true 以启用邮件发送")
        print("\n是否继续测试（将使用模拟模式）？")
        choice = input("输入 y 继续，其他键退出: ").strip().lower()
        if choice != 'y':
            print("测试已取消")
            return
    
    # 检查 SMTP 配置
    if settings.SMTP_ENABLED and not settings.SMTP_USER:
        print("\n❌ 错误：SMTP_USER 未配置")
        print("请在 .env 文件中设置 SMTP_USER（发件人邮箱）")
        return
    
    if settings.SMTP_ENABLED and not settings.SMTP_PASSWORD:
        print("\n❌ 错误：SMTP_PASSWORD 未配置")
        print("请在 .env 文件中设置 SMTP_PASSWORD（SMTP授权码）")
        return
    
    # 获取收件人邮箱
    print("\n请输入测试收件人邮箱地址：")
    to_email = input("邮箱地址: ").strip()
    
    if not to_email or "@" not in to_email:
        print("❌ 邮箱地址格式不正确")
        return
    
    print(f"\n将向 {to_email} 发送测试邮件...")
    print("\n选择测试项目：")
    print("1. 发送验证码邮件")
    print("2. 发送欢迎邮件")
    print("3. 发送自定义邮件")
    print("4. 全部测试")
    
    choice = input("\n请选择 (1-4): ").strip()
    
    results = []
    
    if choice == "1":
        results.append(test_verification_code(to_email))
    elif choice == "2":
        nickname = input("请输入用户昵称（默认：测试用户）: ").strip() or "测试用户"
        results.append(test_welcome_email(to_email, nickname))
    elif choice == "3":
        results.append(test_custom_email(to_email))
    elif choice == "4":
        results.append(test_verification_code(to_email))
        results.append(test_welcome_email(to_email))
        results.append(test_custom_email(to_email))
    else:
        print("❌ 无效的选择")
        return
    
    # 统计结果
    print("\n" + "="*60)
    print("📊 测试结果统计")
    print("="*60)
    success_count = sum(results)
    total_count = len(results)
    print(f"成功: {success_count}/{total_count}")
    print(f"失败: {total_count - success_count}/{total_count}")
    
    if success_count == total_count:
        print("\n✅ 所有测试通过！")
    else:
        print("\n⚠️  部分测试失败，请检查配置和网络连接")
    
    print("\n💡 提示：")
    print("1. 如果邮件未收到，请检查垃圾箱")
    print("2. 首次发送可能需要添加发件人到通讯录")
    print("3. 查看日志文件了解详细错误信息: ./logs/app.log")
    print("4. 参考文档: docs/EMAIL_SETUP.md")
    print("="*60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n测试已中断")
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        import traceback
        traceback.print_exc()

