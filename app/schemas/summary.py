# 文档摘要相关的 Pydantic 模型

from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional, Dict, Any


# ==================== 文档解析 ====================

class ParseDocumentTextRequest(BaseModel):
    """文档解析请求（文本方式）"""
    input_type: str = Field(..., description="输入类型: text/url")
    content: Optional[str] = Field(default=None, description="文本内容")
    url: Optional[HttpUrl] = Field(default=None, description="URL地址")


class DocumentStatistics(BaseModel):
    """文档统计信息"""
    total_chars: int = Field(..., description="总字符数")
    total_words: int = Field(..., description="总词数")
    total_paragraphs: int = Field(..., description="总段落数")
    language: str = Field(..., description="语言")
    estimated_read_time: int = Field(..., description="预计阅读时间（秒）")


class ParseDocumentResponse(BaseModel):
    """文档解析响应"""
    document_id: str = Field(..., description="文档ID")
    content: str = Field(..., description="解析后的文本")
    statistics: DocumentStatistics = Field(..., description="统计信息")
    detected_type: str = Field(..., description="文档类型")
    preview: str = Field(..., description="预览（前500字）")


# ==================== 摘要生成 ====================

class SummaryGenerationRequest(BaseModel):
    """摘要生成请求"""
    document_id: Optional[str] = Field(default=None, description="文档ID")
    content: Optional[str] = Field(default=None, description="直接传入内容", max_length=50000)
    length: str = Field(default="medium", description="摘要长度: brief/medium/detailed")
    focus: str = Field(default="general", description="侧重点: general/conclusion/method/data")
    document_type: str = Field(default="auto", description="文档类型")


class SummaryContent(BaseModel):
    """摘要内容"""
    brief: str = Field(..., description="简短摘要")
    medium: Optional[str] = Field(default=None, description="中等摘要")
    detailed: Optional[str] = Field(default=None, description="详细摘要")


class SummaryStatistics(BaseModel):
    """摘要统计"""
    original_length: int = Field(..., description="原文长度")
    summary_length: int = Field(..., description="摘要长度")
    compression_rate: str = Field(..., description="压缩率")
    time_saved: str = Field(..., description="节省时间")


class SummaryGenerationResponse(BaseModel):
    """摘要生成响应"""
    history_id: int = Field(..., description="历史记录ID")
    summary: SummaryContent = Field(..., description="摘要内容")
    key_data: Optional[List[str]] = Field(default=None, description="核心数据")
    key_conclusions: Optional[List[str]] = Field(default=None, description="核心结论")
    document_type: str = Field(..., description="文档类型")
    statistics: SummaryStatistics = Field(..., description="统计信息")
    processing_time: int = Field(..., description="处理时间（毫秒）")


# ==================== 重点句提取 ====================

class ExtractSentencesRequest(BaseModel):
    """重点句提取请求"""
    document_id: Optional[str] = Field(default=None, description="文档ID")
    content: Optional[str] = Field(default=None, description="直接传入内容", max_length=50000)
    count: int = Field(default=5, description="提取数量", ge=3, le=10)
    filter_types: Optional[List[str]] = Field(default=None, description="筛选类型")


class SentenceLocation(BaseModel):
    """句子位置"""
    paragraph: int = Field(..., description="段落号")
    line: int = Field(..., description="行号")
    section: str = Field(..., description="章节")


class SentenceContext(BaseModel):
    """句子上下文"""
    before: Optional[str] = Field(default=None, description="前一句")
    after: Optional[str] = Field(default=None, description="后一句")


class ExtractedSentence(BaseModel):
    """提取的句子"""
    index: int = Field(..., description="序号")
    type: str = Field(..., description="类型")
    type_label: str = Field(..., description="类型标签")
    text: str = Field(..., description="句子文本")
    location: SentenceLocation = Field(..., description="位置")
    importance: float = Field(..., description="重要性评分")
    context: Optional[SentenceContext] = Field(default=None, description="上下文")


class ExtractSentencesResponse(BaseModel):
    """重点句提取响应"""
    history_id: int = Field(..., description="历史记录ID")
    total_count: int = Field(..., description="总数")
    sentences: List[ExtractedSentence] = Field(..., description="句子列表")
    type_distribution: Dict[str, int] = Field(..., description="类型分布")


# ==================== 关键词提取 ====================

class ExtractKeywordsRequest(BaseModel):
    """关键词提取请求"""
    document_id: Optional[str] = Field(default=None, description="文档ID")
    content: Optional[str] = Field(default=None, description="直接传入内容", max_length=50000)
    count: int = Field(default=15, description="提取数量", ge=5, le=30)
    include_phrases: bool = Field(default=True, description="是否包含短语")


class ExtractedKeyword(BaseModel):
    """提取的关键词"""
    text: str = Field(..., description="关键词文本")
    category: str = Field(..., description="分类")
    category_label: str = Field(..., description="分类标签")
    frequency: int = Field(..., description="出现频率")
    importance: float = Field(..., description="重要性")
    locations: Optional[List[int]] = Field(default=None, description="位置列表")


class WordCloudWord(BaseModel):
    """词云单词"""
    text: str = Field(..., description="文本")
    size: int = Field(..., description="大小")
    color: str = Field(..., description="颜色")


class WordCloudData(BaseModel):
    """词云数据"""
    words: List[WordCloudWord] = Field(..., description="单词列表")


class ExtractKeywordsResponse(BaseModel):
    """关键词提取响应"""
    history_id: int = Field(..., description="历史记录ID")
    total_count: int = Field(..., description="总数")
    keywords: List[ExtractedKeyword] = Field(..., description="关键词列表")
    category_distribution: Dict[str, int] = Field(..., description="分类分布")
    wordcloud_data: WordCloudData = Field(..., description="词云数据")


# ==================== URL抓取 ====================

class FetchUrlRequest(BaseModel):
    """URL抓取请求"""
    url: HttpUrl = Field(..., description="URL地址")
    extract_mode: str = Field(default="article", description="提取模式: article/full")


class FetchUrlResponse(BaseModel):
    """URL抓取响应"""
    document_id: str = Field(..., description="文档ID")
    url: str = Field(..., description="URL地址")
    title: str = Field(..., description="标题")
    author: Optional[str] = Field(default=None, description="作者")
    publish_date: Optional[str] = Field(default=None, description="发布日期")
    content: str = Field(..., description="内容")
    statistics: DocumentStatistics = Field(..., description="统计信息")
