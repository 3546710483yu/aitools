#!/usr/bin/env python3
"""
修复.env文件编码问题
"""

import os
import shutil
from pathlib import Path

def fix_env_encoding():
    """修复.env文件编码问题"""
    
    env_file = Path('.env')
    backup_file = Path('.env.backup')
    
    print("🔧 修复.env文件编码问题...")
    
    if not env_file.exists():
        print("❌ .env文件不存在")
        return False
    
    # 备份原文件
    print("📋 备份原.env文件...")
    shutil.copy2(env_file, backup_file)
    
    try:
        # 尝试用不同编码读取文件
        content = None
        encodings = ['utf-8', 'gbk', 'gb2312', 'latin1', 'cp1252']
        
        for encoding in encodings:
            try:
                print(f"🔍 尝试使用 {encoding} 编码读取...")
                with open(env_file, 'r', encoding=encoding) as f:
                    content = f.read()
                print(f"✅ 成功使用 {encoding} 编码读取")
                break
            except UnicodeDecodeError:
                continue
        
        if content is None:
            print("❌ 无法读取.env文件，所有编码都失败")
            return False
        
        # 清理内容，移除非ASCII字符和可疑内容
        print("🧹 清理文件内容...")
        lines = content.split('\n')
        clean_lines = []
        
        for line in lines:
            # 跳过包含韩文或其他非英文字符的行
            if any(ord(char) > 127 for char in line):
                print(f"⚠️  跳过包含非ASCII字符的行: {line[:50]}...")
                continue
            
            # 跳过明显不是配置的行
            if line.strip() and not line.strip().startswith('#') and '=' not in line:
                print(f"⚠️  跳过非配置行: {line[:50]}...")
                continue
            
            clean_lines.append(line)
        
        # 确保有正确的AI_PROVIDER配置
        has_ai_provider = any('AI_PROVIDER=' in line for line in clean_lines)
        if not has_ai_provider:
            print("➕ 添加AI_PROVIDER配置")
            clean_lines.append('')
            clean_lines.append('# AI服务配置')
            clean_lines.append('AI_PROVIDER=deepseek')
        else:
            # 修复AI_PROVIDER配置
            for i, line in enumerate(clean_lines):
                if 'AI_PROVIDER=' in line and 'pollinations' in line:
                    clean_lines[i] = 'AI_PROVIDER=deepseek'
                    print("🔄 修复AI_PROVIDER配置")
        
        # 写入清理后的内容
        print("💾 写入清理后的内容...")
        clean_content = '\n'.join(clean_lines)
        
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write(clean_content)
        
        print("✅ .env文件编码问题已修复")
        print(f"📁 原文件已备份为: {backup_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        # 恢复备份
        if backup_file.exists():
            shutil.copy2(backup_file, env_file)
            print("🔄 已恢复原文件")
        return False

def create_clean_env():
    """创建一个干净的.env文件"""
    
    print("🆕 创建干净的.env文件...")
    
    env_content = """# 应用配置
APP_NAME=Smart Text Assistant
APP_VERSION=1.0.0
APP_ENV=development
DEBUG=True
SECRET_KEY=your-secret-key-change-in-production

# 数据库配置
DB_TYPE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_NAME=smart_text_assistant
DB_USER=root
DB_PASSWORD=123456


# OpenAI配置（备用）

# ChatGLM配置（备用）
CHATGLM_API_KEY=
CHATGLM_MODEL=glm-4

# 其他配置
JWT_SECRET_KEY=your-jwt-secret-key
CORS_ORIGINS=http://localhost:3000
SMTP_ENABLED=False
"""
    
    env_file = Path('.env')
    backup_file = Path('.env.corrupted')
    
    # 备份损坏的文件
    if env_file.exists():
        shutil.copy2(env_file, backup_file)
        print(f"📁 损坏的文件已备份为: {backup_file}")
    
    # 写入新的干净内容
    with open(env_file, 'w', encoding='utf-8') as f:
        f.write(env_content)
    
    print("✅ 干净的.env文件已创建")

def main():
    """主函数"""
    
    print("🔧 .env文件编码修复工具")
    print("=" * 40)
    
    # 首先尝试修复现有文件
    if fix_env_encoding():
        print("\n🎉 修复成功！")
    else:
        print("\n⚠️  修复失败，创建新的干净文件...")
        create_clean_env()
        print("\n🎉 新文件创建成功！")
    
    print("\n📝 接下来的步骤:")
    print("1. 重启应用服务器")
    print("2. 测试AI功能是否正常")

if __name__ == "__main__":
    main()
