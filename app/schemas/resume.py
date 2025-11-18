# 简历优化相关的 Pydantic 模型

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


# ==================== JD 解析 ====================

class JDParseRequest(BaseModel):
    """JD解析请求"""
    jd_text: str = Field(..., description="JD文本内容", min_length=50, max_length=10000)
    job_title: Optional[str] = Field(default=None, description="岗位名称（可选）", max_length=100)
    company: Optional[str] = Field(default=None, description="公司名称（可选）", max_length=100)


class RequirementItem(BaseModel):
    """要求项"""
    text: str = Field(..., description="要求文本")
    category: str = Field(..., description="分类: tech/soft/other")
    importance: str = Field(..., description="重要性: high/medium/low")


class JobInfo(BaseModel):
    """岗位信息"""
    title: str = Field(..., description="岗位名称")
    company: Optional[str] = Field(default="未知公司", description="公司名称")
    location: Optional[str] = Field(default=None, description="工作地点")
    salary: Optional[str] = Field(default=None, description="薪资范围")


class Requirements(BaseModel):
    """要求"""
    must_have: List[RequirementItem] = Field(..., description="必备要求")
    nice_to_have: List[RequirementItem] = Field(..., description="加分项")
    education: List[str] = Field(..., description="学历要求")
    experience: List[str] = Field(..., description="经验要求")


class Skills(BaseModel):
    """技能"""
    technical: List[str] = Field(..., description="技术技能")
    soft: List[str] = Field(..., description="软技能")


class JDStatistics(BaseModel):
    """JD统计"""
    must_have_count: int = Field(..., description="必备要求数量")
    nice_to_have_count: int = Field(..., description="加分项数量")
    total_keywords: int = Field(..., description="总关键词数")


class JDParseResponse(BaseModel):
    """JD解析响应"""
    jd_id: int = Field(..., description="JD ID")
    job_info: JobInfo = Field(..., description="岗位信息")
    requirements: Requirements = Field(..., description="要求")
    skills: Skills = Field(..., description="技能")
    responsibilities: List[str] = Field(..., description="岗位职责")
    suggestions: List[str] = Field(..., description="简历优化建议")
    statistics: JDStatistics = Field(..., description="统计信息")


# ==================== JD 列表 ====================

class JDListItem(BaseModel):
    """JD列表项"""
    jd_id: int = Field(..., description="JD ID")
    job_title: str = Field(..., description="岗位名称")
    company: str = Field(..., description="公司名称")
    must_have_count: int = Field(..., description="必备要求数量")
    nice_to_have_count: int = Field(..., description="加分项数量")
    use_count: int = Field(..., description="使用次数")
    created_at: str = Field(..., description="创建时间")


class JDListResponse(BaseModel):
    """JD列表响应"""
    total: int = Field(..., description="总数")
    items: List[JDListItem] = Field(..., description="JD列表")


# ==================== 简历匹配 ====================

class ResumeMatchRequest(BaseModel):
    """简历匹配请求"""
    jd_id: int = Field(..., description="JD ID")
    resume_text: str = Field(..., description="简历文本", min_length=20, max_length=20000)
    resume_sections: Optional[Dict[str, str]] = Field(default=None, description="结构化简历")


class MatchLocation(BaseModel):
    """匹配位置"""
    section: str = Field(..., description="章节")
    text: str = Field(..., description="匹配文本")
    line: int = Field(..., description="行号")


class MatchedItem(BaseModel):
    """已匹配项"""
    requirement: str = Field(..., description="要求")
    matched: bool = Field(..., description="是否匹配")
    locations: List[MatchLocation] = Field(..., description="匹配位置")
    count: int = Field(..., description="匹配次数")


class MissingItem(BaseModel):
    """缺失项"""
    requirement: str = Field(..., description="要求")
    importance: str = Field(..., description="重要性")
    suggestion: str = Field(..., description="建议")


class OptimizationSuggestion(BaseModel):
    """优化建议"""
    section: str = Field(..., description="章节")
    line: int = Field(..., description="行号")
    original: str = Field(..., description="原文本")
    suggestion: str = Field(..., description="建议")
    example: str = Field(..., description="示例")


class MatchStatistics(BaseModel):
    """匹配统计"""
    total_requirements: int = Field(..., description="总要求数")
    matched_count: int = Field(..., description="已匹配数")
    missing_count: int = Field(..., description="缺失数")
    match_rate: str = Field(..., description="匹配率")


class ResumeMatchResponse(BaseModel):
    """简历匹配响应"""
    history_id: int = Field(..., description="历史记录ID")
    match_score: int = Field(..., description="匹配分数 0-100")
    level: str = Field(..., description="匹配等级: low/medium/high")
    matched_items: List[MatchedItem] = Field(..., description="已匹配项")
    missing_items: List[MissingItem] = Field(..., description="缺失项")
    optimization_suggestions: List[OptimizationSuggestion] = Field(..., description="优化建议")
    statistics: MatchStatistics = Field(..., description="统计信息")


# ==================== 简历改写 ====================

class ResumeRewriteRequest(BaseModel):
    """简历改写请求"""
    text: str = Field(..., description="原始文本", min_length=10, max_length=2000)
    direction: str = Field(..., description="改写方向")
    jd_id: Optional[int] = Field(default=None, description="关联JD ID")
    custom_requirements: Optional[str] = Field(default=None, description="自定义要求", max_length=500)


class RewriteChange(BaseModel):
    """改写变更"""
    type: str = Field(..., description="类型: verb/add/modify/delete")
    from_text: Optional[str] = Field(default=None, description="原文本")
    to_text: Optional[str] = Field(default=None, description="新文本")
    text: Optional[str] = Field(default=None, description="文本（add类型）")
    reason: str = Field(..., description="原因")


class RewriteStatistics(BaseModel):
    """改写统计"""
    original_length: int = Field(..., description="原始长度")
    rewritten_length: int = Field(..., description="改写后长度")
    improvement_rate: str = Field(..., description="改进率")


class ResumeRewriteResponse(BaseModel):
    """简历改写响应"""
    history_id: int = Field(..., description="历史记录ID")
    original: str = Field(..., description="原始文本")
    rewritten: str = Field(..., description="改写后文本")
    changes: List[RewriteChange] = Field(..., description="变更列表")
    statistics: RewriteStatistics = Field(..., description="统计信息")
    suggestions: List[str] = Field(..., description="进一步建议")


# ==================== 简历导出 ====================

class ExportStyle(BaseModel):
    """导出样式"""
    font_size: int = Field(default=14, description="字体大小")
    primary_color: str = Field(default="#2c3e50", description="主色调")
    layout: str = Field(default="single_column", description="布局")


class ResumeExportRequest(BaseModel):
    """简历导出请求"""
    resume_text: str = Field(..., description="简历文本", min_length=20, max_length=20000)
    template_id: Optional[str] = Field(default="technical_001", description="模板ID")
    sections: Optional[Dict[str, str]] = Field(default=None, description="结构化简历")
    format: str = Field(default="pdf", description="格式: pdf/docx")
    style: Optional[ExportStyle] = Field(default=None, description="自定义样式")


class ResumeExportResponse(BaseModel):
    """简历导出响应"""
    download_url: str = Field(..., description="下载链接")
    expires_at: str = Field(..., description="过期时间")
    file_size: int = Field(..., description="文件大小（字节）")
    preview_url: Optional[str] = Field(default=None, description="预览链接")


# ==================== 文件解析 ====================

class FileParseResponse(BaseModel):
    """文件解析响应"""
    text: str = Field(..., description="解析出的文本内容")
    file_name: str = Field(..., description="文件名")
    file_type: str = Field(..., description="文件类型: pdf/docx")
    page_count: Optional[int] = Field(default=None, description="页数（仅PDF）")
    word_count: int = Field(..., description="字数")
    char_count: int = Field(..., description="字符数")
    parse_time: int = Field(..., description="解析耗时（毫秒）")
