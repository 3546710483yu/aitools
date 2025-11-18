#!/usr/bin/env python3
"""
测试设置加载
"""

try:
    print("🔍 测试配置加载...")
    
    from app.config import settings
    
    print("✅ 配置加载成功!")
    print(f"AI_PROVIDER: {settings.AI_PROVIDER}")
    print(f"DEBUG: {settings.DEBUG}")
    print(f"DB_HOST: {settings.DB_HOST}")
    print(f"CORS_ORIGINS: {settings.CORS_ORIGINS}")
    
    # 测试AI服务
    from app.services.ai_service import get_ai_service
    ai_service = get_ai_service()
    print(f"AI服务提供商: {ai_service.provider}")
    
    print("\n🎉 所有配置测试通过!")
    
except Exception as e:
    print(f"❌ 配置加载失败: {e}")
    import traceback
    traceback.print_exc()
