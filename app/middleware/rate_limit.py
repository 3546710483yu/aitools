# 限流中间件

import time
from typing import Callable
from collections import defaultdict

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from loguru import logger

from app.config import settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    简单的内存限流中间件
    基于 IP 地址限流
    
    注意：这是一个简化版本，仅用于开发环境
    生产环境建议使用 Redis 实现分布式限流
    """
    
    def __init__(self, app):
        super().__init__(app)
        # 存储每个 IP 的请求记录
        # 格式: {ip: [(timestamp, count), ...]}
        self.requests: defaultdict = defaultdict(list)
        # 清理间隔（秒）
        self.cleanup_interval = 60
        self.last_cleanup = time.time()
    
    def _cleanup_old_records(self):
        """清理过期的请求记录"""
        current_time = time.time()
        if current_time - self.last_cleanup > self.cleanup_interval:
            # 清理超过1小时的记录
            cutoff_time = current_time - 3600
            for ip in list(self.requests.keys()):
                self.requests[ip] = [
                    (ts, count) for ts, count in self.requests[ip]
                    if ts > cutoff_time
                ]
                # 如果该 IP 没有记录了，删除该 IP
                if not self.requests[ip]:
                    del self.requests[ip]
            
            self.last_cleanup = current_time
    
    def _get_client_ip(self, request: Request) -> str:
        """获取客户端 IP 地址"""
        # 优先从 X-Forwarded-For 获取真实 IP
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        
        # 从 X-Real-IP 获取
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # 最后使用直接连接的 IP
        return request.client.host if request.client else "unknown"
    
    def _is_rate_limited(self, ip: str) -> tuple[bool, int, int]:
        """
        检查是否超过限流
        
        Returns:
            (是否限流, 当前分钟请求数, 今日请求数)
        """
        current_time = time.time()
        
        # 获取该 IP 的请求记录
        records = self.requests[ip]
        
        # 计算最近1分钟的请求数
        minute_ago = current_time - 60
        minute_requests = sum(
            count for ts, count in records
            if ts > minute_ago
        )
        
        # 计算今天的请求数
        today_start = time.time() - (time.time() % 86400)  # 今天0点的时间戳
        daily_requests = sum(
            count for ts, count in records
            if ts > today_start
        )
        
        # 检查是否超过限制
        if minute_requests >= settings.RATE_LIMIT_PER_MINUTE:
            return True, minute_requests, daily_requests
        
        if daily_requests >= settings.RATE_LIMIT_PER_DAY:
            return True, minute_requests, daily_requests
        
        return False, minute_requests, daily_requests
    
    def _record_request(self, ip: str):
        """记录请求"""
        current_time = time.time()
        
        # 查找是否已有当前时间窗口的记录（精确到秒）
        records = self.requests[ip]
        found = False
        
        for i, (ts, count) in enumerate(records):
            if abs(ts - current_time) < 1:  # 在同一秒内
                records[i] = (ts, count + 1)
                found = True
                break
        
        if not found:
            records.append((current_time, 1))
    
    async def dispatch(
        self, 
        request: Request, 
        call_next: Callable
    ) -> Response:
        """
        处理请求并检查限流
        """
        # 定期清理过期记录
        self._cleanup_old_records()
        
        # 获取客户端 IP
        client_ip = self._get_client_ip(request)
        
        # 跳过某些路径的限流检查
        skip_paths = [
            "/",
            "/health",
            "/ping",
            "/docs",
            "/redoc",
            "/openapi.json",
        ]
        
        if request.url.path in skip_paths:
            return await call_next(request)
        
        # 检查是否超过限流
        is_limited, minute_requests, daily_requests = self._is_rate_limited(client_ip)
        
        if is_limited:
            logger.warning(
                f"Rate limit exceeded | "
                f"IP: {client_ip} | "
                f"Path: {request.url.path} | "
                f"Minute: {minute_requests}/{settings.RATE_LIMIT_PER_MINUTE} | "
                f"Daily: {daily_requests}/{settings.RATE_LIMIT_PER_DAY}"
            )
            
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": "Too Many Requests",
                    "message": "请求过于频繁，请稍后再试",
                    "details": {
                        "minute_limit": settings.RATE_LIMIT_PER_MINUTE,
                        "daily_limit": settings.RATE_LIMIT_PER_DAY,
                        "current_minute": minute_requests,
                        "current_daily": daily_requests,
                    }
                },
                headers={
                    "X-RateLimit-Limit-Minute": str(settings.RATE_LIMIT_PER_MINUTE),
                    "X-RateLimit-Limit-Daily": str(settings.RATE_LIMIT_PER_DAY),
                    "X-RateLimit-Remaining-Minute": str(
                        max(0, settings.RATE_LIMIT_PER_MINUTE - minute_requests)
                    ),
                    "X-RateLimit-Remaining-Daily": str(
                        max(0, settings.RATE_LIMIT_PER_DAY - daily_requests)
                    ),
                    "Retry-After": "60",  # 建议60秒后重试
                }
            )
        
        # 记录本次请求
        self._record_request(client_ip)
        
        # 继续处理请求
        response = await call_next(request)
        
        # 添加限流信息到响应头
        response.headers["X-RateLimit-Limit-Minute"] = str(settings.RATE_LIMIT_PER_MINUTE)
        response.headers["X-RateLimit-Limit-Daily"] = str(settings.RATE_LIMIT_PER_DAY)
        response.headers["X-RateLimit-Remaining-Minute"] = str(
            max(0, settings.RATE_LIMIT_PER_MINUTE - minute_requests - 1)
        )
        response.headers["X-RateLimit-Remaining-Daily"] = str(
            max(0, settings.RATE_LIMIT_PER_DAY - daily_requests - 1)
        )
        
        return response

