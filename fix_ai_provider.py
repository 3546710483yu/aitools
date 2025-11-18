#!/usr/bin/env python3
"""
AI提供商配置修复脚本
用于快速修复AI提供商配置问题
"""

import os
import sys
from pathlib import Path

def fix_ai_provider():
    """修复AI提供商配置"""
    
    # 检查.env文件是否存在
    env_file = Path(".env")
    env_example_file = Path(".env.example")
    
    print("🔧 AI提供商配置修复工具")
    print("=" * 50)
    
    # 如果.env文件不存在，从.env.example创建
    if not env_file.exists() and env_example_file.exists():
        print("📋 .env文件不存在，从.env.example创建...")
        with open(env_example_file, 'r', encoding='utf-8') as f:
            content = f.read()
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write(content)
        print("✅ .env文件已创建")
    
    # 读取.env文件
    if env_file.exists():
        print("📖 读取.env文件...")
        with open(env_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # 查找AI_PROVIDER配置
        ai_provider_found = False
        new_lines = []
        
        for line in lines:
            if line.strip().startswith('AI_PROVIDER='):
                current_provider = line.strip().split('=')[1]
                print(f"🔍 当前AI提供商: {current_provider}")
                
                if current_provider == 'pollinations':
                    print("❌ 检测到不支持的提供商: pollinations")
                    print("🔄 修改为: deepseek")
                    new_lines.append('AI_PROVIDER=deepseek\n')
                    ai_provider_found = True
                else:
                    new_lines.append(line)
                    ai_provider_found = True
            else:
                new_lines.append(line)
        
        # 如果没有找到AI_PROVIDER配置，添加它
        if not ai_provider_found:
            print("➕ 添加AI_PROVIDER配置")
            new_lines.append('\n# AI服务配置\n')
            new_lines.append('AI_PROVIDER=deepseek\n')
        
        # 写回文件
        with open(env_file, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
        
        print("✅ .env文件已更新")
    else:
        print("❌ .env文件不存在，请手动创建")
        return False
    
    # 检查DeepSeek API Key
    print("\n🔑 检查DeepSeek API Key...")
    deepseek_key_found = False
    
    with open(env_file, 'r', encoding='utf-8') as f:
        content = f.read()
        if 'DEEPSEEK_API_KEY=' in content and 'sk-' in content:
            deepseek_key_found = True
    
    if deepseek_key_found:
        print("✅ DeepSeek API Key 已配置")
    else:
        print("⚠️  DeepSeek API Key 未配置，请在.env文件中设置DEEPSEEK_API_KEY")
    
    print("\n🎯 修复完成！")
    print("📝 接下来的步骤:")
    print("1. 重启应用服务器")
    print("2. 或者调用 POST /api/v1/system/reload-config 重载配置")
    print("3. 测试AI功能是否正常工作")
    
    return True

def main():
    """主函数"""
    try:
        fix_ai_provider()
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
