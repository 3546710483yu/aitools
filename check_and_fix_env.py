#!/usr/bin/env python3
"""
检查和修复环境变量配置
"""

import os
import sys
from pathlib import Path

def check_and_fix_env():
    """检查和修复环境变量"""
    
    print("🔍 检查当前环境变量...")
    
    # 检查当前的AI_PROVIDER设置
    current_provider = os.getenv('AI_PROVIDER', 'not_set')
    print(f"当前 AI_PROVIDER: {current_provider}")
    
    # 如果是pollinations，说明需要修复
    if current_provider == 'pollinations':
        print("❌ 检测到不支持的AI提供商: pollinations")
        
        # 读取.env文件
        env_file = Path('.env')
        if env_file.exists():
            print("📝 修复 .env 文件...")
            
            # 读取文件内容
            with open(env_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 替换AI_PROVIDER
            if 'AI_PROVIDER=pollinations' in content:
                content = content.replace('AI_PROVIDER=pollinations', 'AI_PROVIDER=deepseek')
                print("🔄 将 AI_PROVIDER 从 pollinations 改为 deepseek")
                
                # 写回文件
                with open(env_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                print("✅ .env 文件已更新")
                print("⚠️  请重启应用服务器以使配置生效")
                
                return True
            else:
                print("⚠️  在 .env 文件中未找到 AI_PROVIDER=pollinations")
        else:
            print("❌ .env 文件不存在")
    
    elif current_provider in ['dashscope', 'chatglm', 'openai', 'deepseek']:
        print(f"✅ AI提供商配置正确: {current_provider}")
        
        # 检查对应的API Key
        if current_provider == 'deepseek':
            api_key = os.getenv('DEEPSEEK_API_KEY', '')
            if api_key and api_key.startswith('sk-'):
                print("✅ DeepSeek API Key 已配置")
            else:
                print("⚠️  DeepSeek API Key 未配置或无效")
        
        return True
    
    else:
        print(f"❌ 未知的AI提供商: {current_provider}")
        print("支持的提供商: dashscope, chatglm, openai, deepseek")
    
    return False

def main():
    """主函数"""
    try:
        # 加载.env文件（如果存在）
        env_file = Path('.env')
        if env_file.exists():
            from dotenv import load_dotenv
            load_dotenv()
        
        success = check_and_fix_env()
        
        if success:
            print("\n🎉 检查完成！")
        else:
            print("\n❌ 需要手动修复配置")
            sys.exit(1)
            
    except Exception as e:
        print(f"❌ 检查失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
