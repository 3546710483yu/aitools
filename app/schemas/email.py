# 邮件生成相关的 Pydantic 模型

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class EmailSceneField(BaseModel):
    """场景字段配置"""
    name: str = Field(..., description="字段名称")
    label: str = Field(..., description="字段标签")
    type: str = Field(..., description="字段类型: text/textarea/select/date/number")
    required: bool = Field(..., description="是否必填")
    placeholder: Optional[str] = Field(default=None, description="占位符")
    default_value: Optional[str] = Field(default=None, description="默认值")
    options: Optional[List[str]] = Field(default=None, description="选项列表（select类型）")


class EmailSceneCategory(BaseModel):
    """场景分类"""
    key: str = Field(..., description="分类key")
    label: str = Field(..., description="分类标签")
    count: int = Field(..., description="该分类下的场景数量")


class EmailSceneListItem(BaseModel):
    """场景列表项"""
    scene_id: str = Field(..., description="场景ID")
    name: str = Field(..., description="场景名称")
    description: Optional[str] = Field(default=None, description="场景描述")
    category: str = Field(..., description="分类")
    icon: Optional[str] = Field(default=None, description="图标")
    use_count: int = Field(..., description="使用次数")
    default_tone: str = Field(..., description="默认语气")
    default_style: str = Field(..., description="默认风格")


class EmailScenesResponse(BaseModel):
    """场景列表响应"""
    total: int = Field(..., description="总数")
    scenes: List[EmailSceneListItem] = Field(..., description="场景列表")
    categories: List[EmailSceneCategory] = Field(..., description="分类统计")


class EmailSceneExample(BaseModel):
    """场景示例"""
    input: Dict[str, Any] = Field(..., description="输入示例")
    output: str = Field(..., description="输出示例")


class EmailSceneDetail(BaseModel):
    """场景详情"""
    scene_id: str = Field(..., description="场景ID")
    name: str = Field(..., description="场景名称")
    description: Optional[str] = Field(default=None, description="场景描述")
    category: str = Field(..., description="分类")
    fields: List[EmailSceneField] = Field(..., description="字段配置")
    tone_options: List[str] = Field(..., description="语气选项")
    style_options: List[str] = Field(..., description="风格选项")
    default_tone: str = Field(..., description="默认语气")
    default_style: str = Field(..., description="默认风格")
    example: Optional[EmailSceneExample] = Field(default=None, description="示例")


class EmailGenerationRequest(BaseModel):
    """邮件生成请求"""
    scene_id: str = Field(..., description="场景ID", min_length=1, max_length=50)
    fields: Dict[str, Any] = Field(..., description="场景字段数据")
    tone: Optional[str] = Field(default=None, description="语气: formal/casual/friendly/urgent")
    style: Optional[str] = Field(default=None, description="风格: concise/detailed/sincere")
    custom_requirements: Optional[str] = Field(default=None, description="自定义要求", max_length=500)


class EmailGenerationResponse(BaseModel):
    """邮件生成响应"""
    history_id: int = Field(..., description="历史记录ID")
    subject: str = Field(..., description="邮件主题")
    content: str = Field(..., description="邮件内容")
    word_count: int = Field(..., description="字数")
    processing_time: int = Field(..., description="处理耗时（毫秒）")
    metadata: Dict[str, Any] = Field(..., description="元数据")
    suggestions: Optional[List[str]] = Field(default=None, description="改进建议")


class EmailOptimizationRequest(BaseModel):
    """邮件优化请求"""
    content: str = Field(..., description="原始邮件内容", min_length=10, max_length=5000)
    operation: str = Field(..., description="操作类型: simplify/expand/polish")
    target_length: Optional[int] = Field(default=None, description="目标字数", ge=10, le=5000)


class EmailChangeItem(BaseModel):
    """修改项"""
    type: str = Field(..., description="修改类型: add/delete/modify")
    text: Optional[str] = Field(default=None, description="文本")
    from_text: Optional[str] = Field(default=None, description="原文本（modify）")
    to_text: Optional[str] = Field(default=None, description="新文本（modify）")
    reason: str = Field(..., description="修改原因")


class EmailOptimizationStatistics(BaseModel):
    """优化统计"""
    original_length: int = Field(..., description="原始长度")
    optimized_length: int = Field(..., description="优化后长度")
    compression_rate: Optional[str] = Field(default=None, description="压缩率")
    time_saved: Optional[str] = Field(default=None, description="节省时间")


class EmailOptimizationResponse(BaseModel):
    """邮件优化响应"""
    history_id: int = Field(..., description="历史记录ID")
    original: str = Field(..., description="原始内容")
    optimized: str = Field(..., description="优化后内容")
    changes: Optional[List[EmailChangeItem]] = Field(default=None, description="修改列表")
    statistics: EmailOptimizationStatistics = Field(..., description="统计信息")


class EmailAdjustToneRequest(BaseModel):
    """调整语气请求"""
    content: str = Field(..., description="原始邮件内容", min_length=10, max_length=5000)
    tone: str = Field(..., description="目标语气: formal/casual/friendly/urgent")
    style: str = Field(..., description="目标风格: concise/detailed/sincere")


class EmailAdjustToneResponse(BaseModel):
    """调整语气响应"""
    history_id: int = Field(..., description="历史记录ID")
    original: str = Field(..., description="原始内容")
    adjusted: str = Field(..., description="调整后内容")
    tone: str = Field(..., description="语气")
    style: str = Field(..., description="风格")
