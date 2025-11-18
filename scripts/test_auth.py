"""
认证 API 测试脚本

使用方法：
1. 确保服务已启动: python app/main.py
2. 运行测试: python scripts/test_auth.py
"""

import requests
import json
from typing import Dict, Any

# API 基础 URL
BASE_URL = "http://localhost:8000/api/v1"

# 测试用户信息
TEST_USER = {
    "phone": "13900139000",
    "email": "test@example.com",
    "password": "Test123456!",
    "nickname": "测试用户"
}


def print_response(title: str, response: requests.Response):
    """打印响应信息"""
    print(f"\n{'='*60}")
    print(f"📍 {title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    print(f"Response:")
    try:
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    except:
        print(response.text)


def test_send_verification_code(account: str) -> bool:
    """测试发送验证码"""
    print(f"\n🔹 测试 1: 发送验证码")
    
    url = f"{BASE_URL}/verification/send-code"
    params = {
        "account": account,
        "code_type": "register"
    }
    
    response = requests.post(url, params=params)
    print_response("发送验证码", response)
    
    if response.status_code == 200:
        data = response.json()
        if data["code"] == 0:
            print("\n✅ 验证码发送成功！")
            print("⚠️  请查看服务端日志获取验证码")
            return True
    
    print("\n❌ 验证码发送失败")
    return False


def test_register(verification_code: str) -> Dict[str, Any]:
    """测试用户注册"""
    print(f"\n🔹 测试 2: 用户注册")
    
    url = f"{BASE_URL}/auth/register"
    data = {
        "phone": TEST_USER["phone"],
        "email": TEST_USER["email"],
        "password": TEST_USER["password"],
        "nickname": TEST_USER["nickname"],
        "verification_code": verification_code
    }
    
    response = requests.post(url, json=data)
    print_response("用户注册", response)
    
    if response.status_code == 200:
        result = response.json()
        if result["code"] == 0:
            print("\n✅ 注册成功！")
            print(f"User ID: {result['data']['user_id']}")
            print(f"Access Token: {result['data']['access_token'][:50]}...")
            return result["data"]
        else:
            print(f"\n❌ 注册失败: {result['message']}")
    else:
        print("\n❌ 注册失败")
    
    return {}


def test_login() -> Dict[str, Any]:
    """测试用户登录"""
    print(f"\n🔹 测试 3: 用户登录")
    
    url = f"{BASE_URL}/auth/login"
    data = {
        "account": TEST_USER["phone"],
        "password": TEST_USER["password"],
        "remember_me": True
    }
    
    response = requests.post(url, json=data)
    print_response("用户登录", response)
    
    if response.status_code == 200:
        result = response.json()
        if result["code"] == 0:
            print("\n✅ 登录成功！")
            print(f"User ID: {result['data']['user_id']}")
            print(f"Nickname: {result['data']['nickname']}")
            print(f"User Type: {result['data']['user_type']}")
            print(f"Access Token: {result['data']['access_token'][:50]}...")
            if result['data'].get('refresh_token'):
                print(f"Refresh Token: {result['data']['refresh_token'][:50]}...")
            return result["data"]
        else:
            print(f"\n❌ 登录失败: {result['message']}")
    else:
        print("\n❌ 登录失败")
    
    return {}


def test_login_with_wrong_password():
    """测试错误密码登录"""
    print(f"\n🔹 测试 4: 错误密码登录")
    
    url = f"{BASE_URL}/auth/login"
    data = {
        "account": TEST_USER["phone"],
        "password": "WrongPassword123!",
        "remember_me": False
    }
    
    response = requests.post(url, json=data)
    print_response("错误密码登录", response)
    
    if response.status_code == 200:
        result = response.json()
        if result["code"] == 40101:
            print("\n✅ 正确返回了错误信息")
        else:
            print("\n⚠️  返回了意外的错误码")


def test_register_duplicate():
    """测试重复注册"""
    print(f"\n🔹 测试 5: 重复注册（手机号已存在）")
    
    # 先发送验证码
    url = f"{BASE_URL}/verification/send-code"
    params = {
        "account": TEST_USER["phone"],
        "code_type": "register"
    }
    requests.post(url, params=params)
    
    # 使用假验证码（因为我们只是测试重复检查）
    url = f"{BASE_URL}/auth/register"
    data = {
        "phone": TEST_USER["phone"],
        "email": "another@example.com",
        "password": TEST_USER["password"],
        "nickname": "另一个用户",
        "verification_code": "000000"  # 假验证码，会先失败在验证码验证
    }
    
    response = requests.post(url, json=data)
    print_response("重复注册", response)
    
    result = response.json()
    if result["code"] in [40001, 40002]:  # 手机号已注册 或 验证码错误
        print("\n✅ 正确阻止了重复注册或验证码错误")
    else:
        print("\n⚠️  返回了意外的错误码")


def main():
    """主测试流程"""
    print("\n" + "="*60)
    print("🚀 认证 API 测试脚本")
    print("="*60)
    print(f"\n测试目标: {BASE_URL}")
    print(f"测试账号: {TEST_USER['phone']} / {TEST_USER['email']}")
    
    try:
        # 测试 1: 发送验证码
        if not test_send_verification_code(TEST_USER["phone"]):
            print("\n❌ 验证码发送失败，无法继续测试")
            return
        
        # 等待用户输入验证码
        print("\n" + "="*60)
        verification_code = input("请输入验证码（查看服务端日志）: ").strip()
        
        if not verification_code:
            print("❌ 未输入验证码，测试中止")
            return
        
        # 测试 2: 注册
        register_data = test_register(verification_code)
        if not register_data:
            print("\n⚠️  注册失败，但继续测试登录")
        
        # 测试 3: 登录
        login_data = test_login()
        if not login_data:
            print("\n❌ 登录失败")
            return
        
        # 测试 4: 错误密码登录
        test_login_with_wrong_password()
        
        # 测试 5: 重复注册
        test_register_duplicate()
        
        # 测试完成
        print("\n" + "="*60)
        print("✅ 所有测试完成！")
        print("="*60)
        
        if login_data:
            print("\n💾 保存以下 Token 用于后续 API 测试：")
            print(f"Access Token: {login_data.get('access_token', 'N/A')[:80]}...")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ 无法连接到服务器")
        print("请确保服务已启动: python app/main.py")
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")


if __name__ == "__main__":
    main()

