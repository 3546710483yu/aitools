# 文档摘要 API

import json
import time
import re
from datetime import datetime
from typing import Optional
from collections import Counter

from fastapi import APIRouter, Depends, status, HTTPException, File, UploadFile, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from loguru import logger

from app.database import get_db
from app.models.user import User
from app.models.history import History
from app.schemas.common import APIResponse
from app.schemas.summary import (
    ParseDocumentTextRequest,
    ParseDocumentResponse,
    DocumentStatistics,
    SummaryGenerationRequest,
    SummaryGenerationResponse,
    SummaryContent,
    SummaryStatistics,
    ExtractSentencesRequest,
    ExtractSentencesResponse,
    ExtractedSentence,
    SentenceLocation,
    SentenceContext,
    ExtractKeywordsRequest,
    ExtractKeywordsResponse,
    ExtractedKeyword,
    WordCloudData,
    WordCloudWord,
    FetchUrlRequest,
    FetchUrlResponse
)
from app.utils.dependencies import get_current_user_optional
from app.services.ai_service import AIService
from app.services.document_service import document_service
from app.services.usage_stats_service import usage_stats_service


router = APIRouter()
ai_service = AIService()


@router.post("/parse-document", response_model=APIResponse[ParseDocumentResponse], status_code=status.HTTP_200_OK)
async def parse_document(
    request: ParseDocumentTextRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    解析文档（支持文本和URL）
    """
    try:
        if request.input_type == "text":
            # 文本方式
            if not request.content:
                return APIResponse(
                    code=40001,
                    message="content字段不能为空",
                    data=None
                )
            
            # 解析文本
            doc_id, doc_info = document_service.parse_text(request.content)
            
            return APIResponse(
                code=0,
                message="解析成功",
                data=ParseDocumentResponse(
                    document_id=doc_info['document_id'],
                    content=doc_info['content'],
                    statistics=DocumentStatistics(**doc_info['statistics']),
                    detected_type=doc_info['detected_type'],
                    preview=doc_info['preview']
                )
            )
        
        elif request.input_type == "url":
            # URL方式
            if not request.url:
                return APIResponse(
                    code=40001,
                    message="url字段不能为空",
                    data=None
                )
            
            # 抓取URL内容
            doc_info = await document_service.fetch_url_content(str(request.url), "article")
            
            return APIResponse(
                code=0,
                message="解析成功",
                data=ParseDocumentResponse(
                    document_id=doc_info['document_id'],
                    content=doc_info['content'],
                    statistics=DocumentStatistics(**doc_info['statistics']),
                    detected_type=doc_info['detected_type'],
                    preview=doc_info['preview']
                )
            )
        
        else:
            return APIResponse(
                code=40001,
                message="不支持的input_type，仅支持 text 或 url",
                data=None
            )
    
    except ValueError as e:
        logger.error(f"Parse document error: {e}")
        return APIResponse(
            code=40003,
            message=str(e),
            data=None
        )
    
    except Exception as e:
        logger.error(f"Parse document error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"文档解析失败: {str(e)}",
            data=None
        )


@router.post("/generate", response_model=APIResponse[SummaryGenerationResponse], status_code=status.HTTP_200_OK)
async def generate_summary(
    request: SummaryGenerationRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    生成摘要
    """
    start_time = time.time()
    
    try:
        # 获取文档内容
        if request.document_id:
            doc_info = document_service.get_document(request.document_id)
            content = doc_info['content']
            document_type = doc_info['detected_type']
        elif request.content:
            content = request.content
            document_type = document_service.detect_document_type(content)
        else:
            return APIResponse(
                code=40001,
                message="必须提供 document_id 或 content",
                data=None
            )
        
        # 自动检测文档类型
        if request.document_type == "auto":
            request.document_type = document_type
        
        # 构建AI提示词
        length_instructions = {
            "brief": "100字以内的简短摘要",
            "medium": "200-300字的中等摘要",
            "detailed": "500字左右的详细摘要"
        }
        
        focus_instructions = {
            "general": "全面概括文档内容",
            "conclusion": "重点关注结论和发现",
            "method": "重点关注方法和过程",
            "data": "重点关注数据和证据"
        }
        
        system_prompt = f"""你是一个专业的文档摘要助手。
你的任务是根据用户要求生成高质量的文档摘要。

文档类型：{request.document_type}
摘要长度：{length_instructions.get(request.length, '中等')}
侧重点：{focus_instructions.get(request.focus, '全面概括')}

请以 JSON 格式返回，包含以下字段：
{{
  "brief": "简短摘要（必需）",
  "medium": "中等摘要（可选）",
  "detailed": "详细摘要（可选）",
  "key_data": ["数据1", "数据2"],
  "key_conclusions": ["结论1", "结论2"]
}}"""
        
        user_prompt = f"""请对以下文档生成摘要：

{content}

要求：
1. 生成{length_instructions.get(request.length, '中等')}
2. {focus_instructions.get(request.focus, '全面概括')}
3. 提取核心数据和结论
4. 以JSON格式返回"""
        
        # 调用AI生成摘要
        response_text = await ai_service.simple_chat(
            prompt=user_prompt,
            system_prompt=system_prompt
        )
        
        # 解析JSON响应
        try:
            result = json.loads(response_text)
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse AI response as JSON: {response_text[:200]}")
            # 如果解析失败，用简单摘要
            result = {
                "brief": response_text[:100],
                "medium": response_text if len(response_text) <= 300 else response_text[:300],
                "key_data": [],
                "key_conclusions": []
            }
        
        # 构建响应
        summary = SummaryContent(
            brief=result.get("brief", ""),
            medium=result.get("medium") if request.length in ["medium", "detailed"] else None,
            detailed=result.get("detailed") if request.length == "detailed" else None
        )
        
        # 计算统计信息
        original_length = len(content)
        summary_length = len(summary.brief)
        if summary.medium:
            summary_length = len(summary.medium)
        if summary.detailed:
            summary_length = len(summary.detailed)
        
        compression_rate = f"{((1 - summary_length / original_length) * 100):.1f}%"
        time_saved_minutes = int((original_length - summary_length) / 400)  # 按400字/分钟计算
        time_saved = f"约{time_saved_minutes}分钟" if time_saved_minutes > 0 else "少于1分钟"
        
        statistics = SummaryStatistics(
            original_length=original_length,
            summary_length=summary_length,
            compression_rate=compression_rate,
            time_saved=time_saved
        )
        
        # 保存历史记录
        processing_time = int((time.time() - start_time) * 1000)
        history = History(
            user_id=current_user.id if current_user else None,
            type="summary",
            sub_type="generate",
            title=f"文档摘要 - {request.length}",
            input_text=content[:1000],
            output_text=summary.brief,
            word_count=summary_length,
            processing_time=processing_time
        )
        db.add(history)
        await db.commit()
        await db.refresh(history)
        
        # 记录使用统计（仅对登录用户）
        if current_user:
            await usage_stats_service.record_usage(
                db=db,
                user_id=current_user.id,
                usage_type="summary",
                sub_type="generate",
                word_count=summary_length,
                processing_time=processing_time
            )
        
        return APIResponse(
            code=0,
            message="success",
            data=SummaryGenerationResponse(
                history_id=history.id,
                summary=summary,
                key_data=result.get("key_data", []),
                key_conclusions=result.get("key_conclusions", []),
                document_type=request.document_type,
                statistics=statistics,
                processing_time=processing_time
            )
        )
    
    except ValueError as e:
        logger.error(f"Summary generation error: {e}")
        await db.rollback()
        return APIResponse(
            code=40003,
            message=str(e),
            data=None
        )
    
    except Exception as e:
        logger.error(f"Summary generation error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"摘要生成失败: {str(e)}",
            data=None
        )


@router.post("/extract-sentences", response_model=APIResponse[ExtractSentencesResponse], status_code=status.HTTP_200_OK)
async def extract_sentences(
    request: ExtractSentencesRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    提取重点句
    """
    try:
        # 获取文档内容
        if request.document_id:
            doc_info = document_service.get_document(request.document_id)
            content = doc_info['content']
        elif request.content:
            content = request.content
        else:
            return APIResponse(
                code=40001,
                message="必须提供 document_id 或 content",
                data=None
            )
        
        # 构建AI提示词
        system_prompt = """你是一个专业的文本分析助手。
你的任务是从文档中提取最重要的句子。

请以 JSON 格式返回，每个句子包含：
{
  "sentences": [
    {
      "type": "conclusion/data/innovation/problem",
      "text": "句子内容",
      "importance": 0.95,
      "paragraph": 1,
      "line": 10
    }
  ]
}"""
        
        user_prompt = f"""请从以下文档中提取 {request.count} 个最重要的句子：

{content}

要求：
1. 提取 {request.count} 个最重要的句子
2. 标注句子类型（conclusion/data/innovation/problem）
3. 给出重要性评分（0-1）
4. 标注句子位置（段落号和行号）
5. 以JSON格式返回"""
        
        # 调用AI提取重点句
        response_text = await ai_service.simple_chat(
            prompt=user_prompt,
            system_prompt=system_prompt
        )
        
        # 解析JSON响应
        try:
            result = json.loads(response_text)
            sentences_data = result.get("sentences", [])
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse AI response as JSON: {response_text[:200]}")
            # 简单拆分
            lines = [line.strip() for line in content.split('。') if len(line.strip()) > 20]
            sentences_data = [
                {
                    "type": "general",
                    "text": line,
                    "importance": 0.8,
                    "paragraph": i + 1,
                    "line": i + 1
                }
                for i, line in enumerate(lines[:request.count])
            ]
        
        # 构建响应
        type_labels = {
            "conclusion": "结论句",
            "data": "数据句",
            "innovation": "创新点",
            "problem": "问题句",
            "general": "一般句"
        }
        
        sentences = []
        type_distribution = {}
        
        for idx, sent_data in enumerate(sentences_data[:request.count], 1):
            sent_type = sent_data.get("type", "general")
            type_distribution[sent_type] = type_distribution.get(sent_type, 0) + 1
            
            sentences.append(ExtractedSentence(
                index=idx,
                type=sent_type,
                type_label=type_labels.get(sent_type, "一般句"),
                text=sent_data.get("text", ""),
                location=SentenceLocation(
                    paragraph=sent_data.get("paragraph", 1),
                    line=sent_data.get("line", 1),
                    section="正文"
                ),
                importance=sent_data.get("importance", 0.8),
                context=SentenceContext(before=None, after=None)
            ))
        
        # 保存历史记录
        history = History(
            user_id=current_user.id if current_user else None,
            type="summary",
            sub_type="extract_sentences",
            title=f"重点句提取 - {request.count}句",
            input_text=content[:1000],
            output_text=json.dumps([s.text for s in sentences], ensure_ascii=False),
            word_count=len(sentences),
            processing_time=0
        )
        db.add(history)
        await db.commit()
        await db.refresh(history)
        
        return APIResponse(
            code=0,
            message="success",
            data=ExtractSentencesResponse(
                history_id=history.id,
                total_count=len(sentences),
                sentences=sentences,
                type_distribution=type_distribution
            )
        )
    
    except ValueError as e:
        logger.error(f"Extract sentences error: {e}")
        await db.rollback()
        return APIResponse(
            code=40003,
            message=str(e),
            data=None
        )
    
    except Exception as e:
        logger.error(f"Extract sentences error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"重点句提取失败: {str(e)}",
            data=None
        )


@router.post("/extract-keywords", response_model=APIResponse[ExtractKeywordsResponse], status_code=status.HTTP_200_OK)
async def extract_keywords(
    request: ExtractKeywordsRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    提取关键词
    """
    try:
        # 获取文档内容
        if request.document_id:
            doc_info = document_service.get_document(request.document_id)
            content = doc_info['content']
        elif request.content:
            content = request.content
        else:
            return APIResponse(
                code=40001,
                message="必须提供 document_id 或 content",
                data=None
            )
        
        # 构建AI提示词
        system_prompt = """你是一个专业的关键词提取助手。
你的任务是从文档中提取最重要的关键词和短语。

请以 JSON 格式返回：
{
  "keywords": [
    {
      "text": "关键词",
      "category": "concept/technology/tool/metric/other",
      "frequency": 10,
      "importance": 0.95
    }
  ]
}"""
        
        phrases_note = "包含单词和短语" if request.include_phrases else "仅包含单词"
        
        user_prompt = f"""请从以下文档中提取 {request.count} 个最重要的关键词（{phrases_note}）：

{content}

要求：
1. 提取 {request.count} 个关键词
2. 标注分类（concept/technology/tool/metric/other）
3. 统计出现频率
4. 给出重要性评分（0-1）
5. 以JSON格式返回"""
        
        # 调用AI提取关键词
        response_text = await ai_service.simple_chat(
            prompt=user_prompt,
            system_prompt=system_prompt
        )
        
        # 解析JSON响应
        try:
            result = json.loads(response_text)
            keywords_data = result.get("keywords", [])
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse AI response as JSON: {response_text[:200]}")
            # 简单提取（基于词频）
            words = re.findall(r'[\u4e00-\u9fff]+', content)
            word_freq = Counter(words)
            keywords_data = [
                {
                    "text": word,
                    "category": "other",
                    "frequency": freq,
                    "importance": 0.7
                }
                for word, freq in word_freq.most_common(request.count)
                if len(word) >= 2
            ]
        
        # 构建响应
        category_labels = {
            "concept": "核心概念",
            "technology": "技术术语",
            "tool": "方法工具",
            "metric": "数据指标",
            "other": "其他"
        }
        
        keywords = []
        category_distribution = {}
        
        # 词云颜色
        colors = ["#1890ff", "#52c41a", "#faad14", "#f5222d", "#722ed1", "#13c2c2"]
        
        for idx, kw_data in enumerate(keywords_data[:request.count]):
            category = kw_data.get("category", "other")
            category_distribution[category] = category_distribution.get(category, 0) + 1
            
            keywords.append(ExtractedKeyword(
                text=kw_data.get("text", ""),
                category=category,
                category_label=category_labels.get(category, "其他"),
                frequency=kw_data.get("frequency", 1),
                importance=kw_data.get("importance", 0.7),
                locations=None
            ))
        
        # 生成词云数据
        wordcloud_words = [
            WordCloudWord(
                text=kw.text,
                size=kw.frequency,
                color=colors[idx % len(colors)]
            )
            for idx, kw in enumerate(keywords)
        ]
        
        wordcloud_data = WordCloudData(words=wordcloud_words)
        
        # 保存历史记录
        history = History(
            user_id=current_user.id if current_user else None,
            type="summary",
            sub_type="extract_keywords",
            title=f"关键词提取 - {request.count}个",
            input_text=content[:1000],
            output_text=json.dumps([k.text for k in keywords], ensure_ascii=False),
            word_count=len(keywords),
            processing_time=0
        )
        db.add(history)
        await db.commit()
        await db.refresh(history)
        
        return APIResponse(
            code=0,
            message="success",
            data=ExtractKeywordsResponse(
                history_id=history.id,
                total_count=len(keywords),
                keywords=keywords,
                category_distribution=category_distribution,
                wordcloud_data=wordcloud_data
            )
        )
    
    except ValueError as e:
        logger.error(f"Extract keywords error: {e}")
        await db.rollback()
        return APIResponse(
            code=40003,
            message=str(e),
            data=None
        )
    
    except Exception as e:
        logger.error(f"Extract keywords error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"关键词提取失败: {str(e)}",
            data=None
        )


@router.post("/fetch-url", response_model=APIResponse[FetchUrlResponse], status_code=status.HTTP_200_OK)
async def fetch_url(
    request: FetchUrlRequest,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    """
    抓取网页内容
    """
    try:
        # 抓取URL内容
        doc_info = await document_service.fetch_url_content(str(request.url), request.extract_mode)
        
        return APIResponse(
            code=0,
            message="success",
            data=FetchUrlResponse(
                document_id=doc_info['document_id'],
                url=doc_info.get('url', str(request.url)),
                title=doc_info.get('title', '无标题'),
                author=doc_info.get('author'),
                publish_date=doc_info.get('publish_date'),
                content=doc_info['content'],
                statistics=DocumentStatistics(**doc_info['statistics'])
            )
        )
    
    except ValueError as e:
        logger.error(f"Fetch URL error: {e}")
        return APIResponse(
            code=40003,
            message=str(e),
            data=None
        )
    
    except Exception as e:
        logger.error(f"Fetch URL error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"URL抓取失败: {str(e)}",
            data=None
        )
