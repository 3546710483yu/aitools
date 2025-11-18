# 历史记录相关的 Pydantic 模型

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


# ==================== 历史记录列表 ====================

class HistoryListItem(BaseModel):
    """历史记录列表项"""
    id: int = Field(..., description="记录ID")
    type: str = Field(..., description="类型: resume/email/summary")
    sub_type: Optional[str] = Field(default=None, description="子类型")
    title: str = Field(..., description="标题")
    preview: str = Field(..., description="预览内容（前100字）")
    is_starred: bool = Field(default=False, description="是否收藏")
    view_count: int = Field(default=0, description="查看次数")
    word_count: int = Field(default=0, description="字数")
    tags: List[str] = Field(default=[], description="标签列表")
    created_at: str = Field(..., description="创建时间")
    updated_at: str = Field(..., description="更新时间")


class HistoryListResponse(BaseModel):
    """历史记录列表响应"""
    total: int = Field(..., description="总数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    total_pages: int = Field(..., description="总页数")
    items: List[HistoryListItem] = Field(..., description="记录列表")


# ==================== 历史记录详情 ====================

class HistoryDetailResponse(BaseModel):
    """历史记录详情响应"""
    id: int = Field(..., description="记录ID")
    type: str = Field(..., description="类型")
    sub_type: Optional[str] = Field(default=None, description="子类型")
    title: str = Field(..., description="标题")
    input_text: Optional[str] = Field(default=None, description="输入内容")
    output_text: Optional[str] = Field(default=None, description="输出内容")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="元数据")
    is_starred: bool = Field(default=False, description="是否收藏")
    view_count: int = Field(default=0, description="查看次数")
    word_count: int = Field(default=0, description="字数")
    processing_time: Optional[int] = Field(default=None, description="处理时间（毫秒）")
    tags: List[str] = Field(default=[], description="标签列表")
    created_at: str = Field(..., description="创建时间")
    updated_at: str = Field(..., description="更新时间")


# ==================== 收藏操作 ====================

class StarRequest(BaseModel):
    """收藏请求"""
    is_starred: bool = Field(..., description="是否收藏")


class StarResponse(BaseModel):
    """收藏响应"""
    id: int = Field(..., description="记录ID")
    is_starred: bool = Field(..., description="是否收藏")


# ==================== 搜索 ====================

class HistorySearchItem(BaseModel):
    """搜索结果项"""
    id: int = Field(..., description="记录ID")
    type: str = Field(..., description="类型")
    title: str = Field(..., description="标题")
    preview: str = Field(..., description="预览内容（关键词高亮）")
    relevance: float = Field(..., description="相关度评分 0-1")
    created_at: str = Field(..., description="创建时间")


class HistorySearchResponse(BaseModel):
    """搜索响应"""
    total: int = Field(..., description="总数")
    keyword: str = Field(..., description="搜索关键词")
    items: List[HistorySearchItem] = Field(..., description="搜索结果")


# ==================== 导出 ====================

class ExportRequest(BaseModel):
    """导出请求"""
    format: str = Field(..., description="导出格式: txt/md/pdf/docx")


class ExportResponse(BaseModel):
    """导出响应"""
    download_url: str = Field(..., description="下载链接")
    expires_at: str = Field(..., description="链接过期时间")
    file_size: int = Field(..., description="文件大小（字节）")


# ==================== 批量删除 ====================

class BatchDeleteRequest(BaseModel):
    """批量删除请求"""
    history_ids: List[int] = Field(..., description="要删除的记录ID列表", min_length=1)


class BatchDeleteResponse(BaseModel):
    """批量删除响应"""
    deleted_count: int = Field(..., description="删除数量")
    failed_ids: List[int] = Field(default=[], description="删除失败的ID列表")

