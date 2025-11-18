#!/usr/bin/env python3
"""
设置AI提供商为deepseek
"""

import os
import sys

# 设置环境变量
os.environ['AI_PROVIDER'] = 'deepseek'

# 验证设置
print(f"AI_PROVIDER 已设置为: {os.environ.get('AI_PROVIDER')}")

# 导入配置
sys.path.append('.')
from app.config import settings

print(f"Settings中的AI_PROVIDER: {settings.AI_PROVIDER}")

# 测试AI服务
from app.services.ai_service import get_ai_service

ai_service = get_ai_service()
print(f"AI服务提供商: {ai_service.provider}")

print("✅ AI提供商配置完成")
