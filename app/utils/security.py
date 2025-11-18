# 安全相关工具函数

import hashlib
import bcrypt


def _normalize_password(password: str) -> bytes:
    """
    标准化密码：对于超过 72 字节的密码，使用 SHA256 预哈希
    
    这样可以支持任意长度的密码，同时保持安全性
    bcrypt 限制为 72 字节，所以长密码需要预处理
    
    Args:
        password: 原始密码
        
    Returns:
        标准化后的密码字节（如果超过 72 字节，返回 SHA256 哈希）
    """
    # 将密码编码为字节
    password_bytes = password.encode('utf-8')
    
    # 如果密码超过 72 字节，使用 SHA256 预哈希
    if len(password_bytes) > 72:
        # 使用 SHA256 哈希（返回32字节）
        return hashlib.sha256(password_bytes).digest()
    
    return password_bytes


def hash_password(password: str) -> str:
    """
    对密码进行哈希加密
    
    支持任意长度的密码：
    - 72 字节以内：直接使用 bcrypt
    - 超过 72 字节：先用 SHA256 预哈希，再用 bcrypt
    
    Args:
        password: 明文密码（支持任意长度）
        
    Returns:
        加密后的密码哈希值（字符串格式）
    """
    normalized = _normalize_password(password)
    # bcrypt.hashpw 返回 bytes，需要转换为 str
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(normalized, salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码是否正确
    
    自动处理长密码的验证
    
    Args:
        plain_password: 明文密码
        hashed_password: 加密后的密码哈希值
        
    Returns:
        密码是否匹配
    """
    normalized = _normalize_password(plain_password)
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(normalized, hashed_bytes)
