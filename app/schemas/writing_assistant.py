from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class PaperAssistantRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=200)
    requirements: Optional[str] = Field(default=None, max_length=2000)
    word_count: Optional[int] = Field(default=3000, ge=500, le=50000)


class RemoveAITracesRequest(BaseModel):
    content: str = Field(..., min_length=10, max_length=50000)
    strength: Optional[str] = Field(default="medium")


class ArticleRewriteRequest(BaseModel):
    content: str = Field(..., min_length=10, max_length=50000)
    similarity_threshold: Optional[float] = Field(default=0.3, ge=0.1, le=0.9)


class FindWordsRequest(BaseModel):
    keyword: str = Field(..., min_length=1, max_length=50)
    context_type: Optional[str] = Field(default="general")
    limit: Optional[int] = Field(default=20, ge=5, le=100)


class ElaborationRequest(BaseModel):
    content: str = Field(..., min_length=10, max_length=10000)
    target_length: Optional[int] = Field(default=None, ge=100, le=50000)
    style: Optional[str] = Field(default="professional")


class WorkSummaryRequest(BaseModel):
    work_content: str = Field(..., min_length=10, max_length=10000)
    time_period: Optional[str] = Field(default=None, max_length=100)
    highlights: Optional[List[str]] = Field(default=None)


class ContinueWritingRequest(BaseModel):
    existing_content: str = Field(..., min_length=10, max_length=10000)
    direction: Optional[str] = Field(default=None, max_length=500)
    target_length: Optional[int] = Field(default=500, ge=100, le=5000)


class CustomSummaryRequest(BaseModel):
    content: str = Field(..., min_length=10, max_length=50000)
    summary_type: Optional[str] = Field(default="general")
    max_length: Optional[int] = Field(default=500, ge=50, le=2000)


class WritingResponse(BaseModel):
    task_id: int
    result: str
    word_count: int
    processing_time: int
    history_id: int


class TemplateListResponse(BaseModel):
    total: int
    items: List[Dict[str, Any]]


class TemplateDetailResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    category: str
    template_content: str
    variables: Optional[Dict[str, Any]]
    usage_count: int
    is_active: bool


class SentenceSearchResponse(BaseModel):
    total: int
    items: List[Dict[str, Any]]


class GlossaryListResponse(BaseModel):
    total: int
    items: List[Dict[str, Any]]


class GlossaryCreateRequest(BaseModel):
    word: str = Field(..., min_length=1, max_length=100)
    translation: str = Field(..., min_length=1, max_length=255)
    category: Optional[str] = Field(default=None, max_length=50)
    example: Optional[str] = Field(default=None)
    note: Optional[str] = Field(default=None)


class GlossaryUpdateRequest(BaseModel):
    translation: Optional[str] = Field(default=None, max_length=255)
    category: Optional[str] = Field(default=None, max_length=50)
    example: Optional[str] = Field(default=None)
    note: Optional[str] = Field(default=None)


class StatisticsResponse(BaseModel):
    total_tasks: int
    total_words: int
    total_time: int
    feature_stats: Dict[str, Any]
    daily_stats: List[Dict[str, Any]]


class RewriteConfigResponse(BaseModel):
    id: int
    similarity_threshold: float
    preserve_keywords: bool
    style_transfer: Optional[str]
    custom_rules: Optional[Dict[str, Any]]

