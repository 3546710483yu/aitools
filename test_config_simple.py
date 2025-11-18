#!/usr/bin/env python3
"""
简单测试配置
"""

import os
from pathlib import Path

# 检查.env文件
env_file = Path('.env')
if env_file.exists():
    print("✅ .env文件存在")
    
    # 读取文件内容
    try:
        with open(env_file, 'r', encoding='utf-8') as f:
            content = f.read()
        print("✅ .env文件可以正常读取")
        
        # 检查AI_PROVIDER配置
        if 'AI_PROVIDER=deepseek' in content:
            print("✅ AI_PROVIDER配置正确")
        else:
            print("❌ AI_PROVIDER配置不正确")
            
    except Exception as e:
        print(f"❌ 读取.env文件失败: {e}")
else:
    print("❌ .env文件不存在")

# 测试导入
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ dotenv加载成功")
    
    ai_provider = os.getenv('AI_PROVIDER')
    print(f"AI_PROVIDER环境变量: {ai_provider}")
    
except Exception as e:
    print(f"❌ dotenv加载失败: {e}")

print("\n🎯 现在可以尝试启动应用了！")
