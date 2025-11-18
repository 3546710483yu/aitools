#!/usr/bin/env python3
"""
测试AI配置
"""

import sys
import os
sys.path.append('.')

from app.config import settings
from app.services.ai_service import get_ai_service

def test_ai_config():
    """测试AI配置"""
    
    print("🔍 当前AI配置:")
    print(f"AI_PROVIDER: {settings.AI_PROVIDER}")
    print(f"AI_TIMEOUT: {settings.AI_TIMEOUT}")
    print(f"AI_TEMPERATURE: {settings.AI_TEMPERATURE}")
    print(f"AI_MAX_TOKENS: {settings.AI_MAX_TOKENS}")
    
    # 测试AI服务
    print("\n🤖 测试AI服务:")
    try:
        ai_service = get_ai_service()
        print(f"AI服务提供商: {ai_service.provider}")
        
        if ai_service.provider == 'deepseek':
            print(f"DeepSeek API Key: {settings.DEEPSEEK_API_KEY[:10]}..." if settings.DEEPSEEK_API_KEY else "未配置")
            print(f"DeepSeek Model: {settings.DEEPSEEK_MODEL}")
        elif ai_service.provider == 'chatglm':
            print(f"ChatGLM API Key: {settings.CHATGLM_API_KEY[:10]}..." if settings.CHATGLM_API_KEY else "未配置")
            print(f"ChatGLM Model: {settings.CHATGLM_MODEL}")
        elif ai_service.provider == 'openai':
            print(f"OpenAI API Key: {settings.OPENAI_API_KEY[:10]}..." if settings.OPENAI_API_KEY else "未配置")
            print(f"OpenAI Model: {settings.OPENAI_MODEL}")
        elif ai_service.provider == 'dashscope':
            print(f"DashScope API Key: {settings.DASHSCOPE_API_KEY[:10]}..." if settings.DASHSCOPE_API_KEY else "未配置")
            print(f"DashScope Model: {settings.DASHSCOPE_MODEL}")
        
        print("✅ AI服务配置正常")
        
    except Exception as e:
        print(f"❌ AI服务配置错误: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_ai_config()
