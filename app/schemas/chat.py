# AI 聊天相关的 Pydantic 模型

from pydantic import BaseModel, Field
from typing import Optional, List


# ==================== 聊天消息 ====================

class ChatMessageItem(BaseModel):
    """聊天消息项"""
    id: int = Field(..., description="消息ID")
    role: str = Field(..., description="角色: system/user/assistant")
    content: str = Field(..., description="消息内容")
    tokens: Optional[int] = Field(default=None, description="token消耗")
    processing_time: Optional[int] = Field(default=None, description="处理耗时(毫秒)")
    created_at: str = Field(..., description="创建时间")


# ==================== 创建会话 ====================

class CreateSessionRequest(BaseModel):
    """创建会话请求"""
    title: Optional[str] = Field(default="新对话", description="会话标题", max_length=200)
    system_prompt: Optional[str] = Field(default=None, description="系统提示词", max_length=1000)


class CreateSessionResponse(BaseModel):
    """创建会话响应"""
    session_id: int = Field(..., description="会话ID")
    title: str = Field(..., description="会话标题")
    ai_model: str = Field(..., description="AI模型")
    ai_provider: str = Field(..., description="AI提供者")
    created_at: str = Field(..., description="创建时间")


# ==================== 发送消息 ====================

class SendMessageRequest(BaseModel):
    """发送消息请求"""
    content: str = Field(..., description="消息内容", min_length=1, max_length=10000)


class SendMessageResponse(BaseModel):
    """发送消息响应"""
    message_id: int = Field(..., description="消息ID")
    role: str = Field(..., description="角色: assistant")
    content: str = Field(..., description="AI回复内容")
    tokens: Optional[int] = Field(default=None, description="token消耗")
    processing_time: int = Field(..., description="处理耗时(毫秒)")
    created_at: str = Field(..., description="创建时间")


# ==================== 会话列表 ====================

class ChatSessionListItem(BaseModel):
    """会话列表项"""
    session_id: int = Field(..., description="会话ID")
    title: str = Field(..., description="会话标题")
    ai_model: str = Field(..., description="AI模型")
    message_count: int = Field(..., description="消息数量")
    last_message: Optional[str] = Field(default=None, description="最后一条消息预览")
    created_at: str = Field(..., description="创建时间")
    updated_at: str = Field(..., description="更新时间")


class ChatSessionListResponse(BaseModel):
    """会话列表响应"""
    total: int = Field(..., description="总数")
    page: int = Field(..., description="当前页")
    page_size: int = Field(..., description="每页数量")
    total_pages: int = Field(..., description="总页数")
    items: List[ChatSessionListItem] = Field(..., description="会话列表")


# ==================== 会话详情 ====================

class ChatSessionDetailResponse(BaseModel):
    """会话详情响应"""
    session_id: int = Field(..., description="会话ID")
    title: str = Field(..., description="会话标题")
    ai_model: str = Field(..., description="AI模型")
    ai_provider: str = Field(..., description="AI提供者")
    message_count: int = Field(..., description="消息数量")
    total_tokens: int = Field(..., description="总token消耗")
    messages: List[ChatMessageItem] = Field(..., description="消息列表")
    created_at: str = Field(..., description="创建时间")
    updated_at: str = Field(..., description="更新时间")


# ==================== 更新会话 ====================

class UpdateSessionRequest(BaseModel):
    """更新会话请求"""
    title: Optional[str] = Field(default=None, description="会话标题", max_length=200)


# ==================== 清空消息 ====================

class ClearMessagesResponse(BaseModel):
    """清空消息响应"""
    session_id: int = Field(..., description="会话ID")
    deleted_count: int = Field(..., description="删除的消息数量")

