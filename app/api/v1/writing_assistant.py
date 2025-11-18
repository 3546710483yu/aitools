from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List, Dict, Any
from loguru import logger

from app.database import get_db
from app.models.user import User
from app.utils.dependencies import get_current_user
from app.schemas.common import APIResponse
from app.services.usage_stats_service import usage_stats_service
from app.schemas.writing_assistant import (
    PaperAssistantRequest,
    RemoveAITracesRequest,
    ArticleRewriteRequest,
    FindWordsRequest,
    ElaborationRequest,
    WorkSummaryRequest,
    ContinueWritingRequest,
    CustomSummaryRequest,
    WritingResponse,
    TemplateListResponse,
    TemplateDetailResponse,
    SentenceSearchResponse,
    GlossaryListResponse,
    GlossaryCreateRequest,
    GlossaryUpdateRequest,
    StatisticsResponse,
    RewriteConfigResponse
)
from app.services import writing_assistant_service

router = APIRouter()


@router.post("/paper-assistant", response_model=APIResponse[WritingResponse])
async def paper_assistant(
    request: PaperAssistantRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.paper_assistant(
            db=db,
            user_id=current_user.id,
            topic=request.topic,
            requirements=request.requirements,
            word_count=request.word_count
        )
        return APIResponse(code=0, message="处理成功", data=result)
    except Exception as e:
        logger.error(f"Paper assistant error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"论文助手处理失败: {str(e)}", data=None)


@router.post("/remove-ai-traces", response_model=APIResponse[WritingResponse])
async def remove_ai_traces(
    request: RemoveAITracesRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.remove_ai_traces(
            db=db,
            user_id=current_user.id,
            content=request.content,
            strength=request.strength
        )
        return APIResponse(code=0, message="处理成功", data=result)
    except Exception as e:
        logger.error(f"Remove AI traces error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"去AI痕迹处理失败: {str(e)}", data=None)


@router.post("/article-rewrite", response_model=APIResponse[WritingResponse])
async def article_rewrite(
    request: ArticleRewriteRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.article_rewrite(
            db=db,
            user_id=current_user.id,
            content=request.content,
            similarity_threshold=request.similarity_threshold
        )
        return APIResponse(code=0, message="处理成功", data=result)
    except Exception as e:
        logger.error(f"Article rewrite error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"文章降重处理失败: {str(e)}", data=None)


@router.post("/find-words", response_model=APIResponse[Dict[str, Any]])
async def find_words(
    request: FindWordsRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.find_words(
            db=db,
            user_id=current_user.id,
            keyword=request.keyword,
            context_type=request.context_type,
            limit=request.limit
        )
        return APIResponse(code=0, message="处理成功", data=result)
    except Exception as e:
        logger.error(f"Find words error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"找词找句处理失败: {str(e)}", data=None)


@router.post("/elaboration", response_model=APIResponse[WritingResponse])
async def elaboration(
    request: ElaborationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.elaboration(
            db=db,
            user_id=current_user.id,
            content=request.content,
            target_length=request.target_length,
            style=request.style
        )
        return APIResponse(code=0, message="处理成功", data=result)
    except Exception as e:
        logger.error(f"Elaboration error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"扩写处理失败: {str(e)}", data=None)


@router.post("/work-summary", response_model=APIResponse[WritingResponse])
async def work_summary(
    request: WorkSummaryRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.work_summary(
            db=db,
            user_id=current_user.id,
            work_content=request.work_content,
            time_period=request.time_period,
            highlights=request.highlights
        )
        return APIResponse(code=0, message="处理成功", data=result)
    except Exception as e:
        logger.error(f"Work summary error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"工作总结处理失败: {str(e)}", data=None)


@router.post("/continue-writing", response_model=APIResponse[WritingResponse])
async def continue_writing(
    request: ContinueWritingRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.continue_writing(
            db=db,
            user_id=current_user.id,
            existing_content=request.existing_content,
            direction=request.direction,
            target_length=request.target_length
        )
        return APIResponse(code=0, message="处理成功", data=result)
    except Exception as e:
        logger.error(f"Continue writing error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"续写处理失败: {str(e)}", data=None)


@router.post("/custom-summary", response_model=APIResponse[WritingResponse])
async def custom_summary(
    request: CustomSummaryRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.custom_summary(
            db=db,
            user_id=current_user.id,
            content=request.content,
            summary_type=request.summary_type,
            max_length=request.max_length
        )
        return APIResponse(code=0, message="处理成功", data=result)
    except Exception as e:
        logger.error(f"Custom summary error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"自定义摘要处理失败: {str(e)}", data=None)


@router.get("/templates", response_model=APIResponse[TemplateListResponse])
async def get_templates(
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.get_templates(
            db=db,
            category=category,
            skip=skip,
            limit=limit
        )
        return APIResponse(code=0, message="获取成功", data=result)
    except Exception as e:
        logger.error(f"Get templates error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"获取模板列表失败: {str(e)}", data=None)


@router.get("/templates/{template_id}", response_model=APIResponse[TemplateDetailResponse])
async def get_template_detail(
    template_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.get_template_detail(
            db=db,
            template_id=template_id
        )
        if not result:
            return APIResponse(code=404, message="模板不存在", data=None)
        return APIResponse(code=0, message="获取成功", data=result)
    except Exception as e:
        logger.error(f"Get template detail error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"获取模板详情失败: {str(e)}", data=None)


@router.get("/glossary", response_model=APIResponse[GlossaryListResponse])
async def get_glossary(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.get_user_glossary(
            db=db,
            user_id=current_user.id,
            skip=skip,
            limit=limit
        )
        return APIResponse(code=0, message="获取成功", data=result)
    except Exception as e:
        logger.error(f"Get glossary error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"获取术语库失败: {str(e)}", data=None)


@router.post("/glossary", response_model=APIResponse[Dict[str, Any]])
async def create_glossary(
    request: GlossaryCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.create_glossary(
            db=db,
            user_id=current_user.id,
            word=request.word,
            translation=request.translation,
            category=request.category,
            example=request.example,
            note=request.note
        )
        return APIResponse(code=0, message="创建成功", data=result)
    except Exception as e:
        logger.error(f"Create glossary error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"创建术语失败: {str(e)}", data=None)


@router.put("/glossary/{glossary_id}", response_model=APIResponse[Dict[str, Any]])
async def update_glossary(
    glossary_id: int,
    request: GlossaryUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.update_glossary(
            db=db,
            user_id=current_user.id,
            glossary_id=glossary_id,
            translation=request.translation,
            category=request.category,
            example=request.example,
            note=request.note
        )
        if not result:
            return APIResponse(code=404, message="术语不存在或无权限", data=None)
        return APIResponse(code=0, message="更新成功", data=result)
    except Exception as e:
        logger.error(f"Update glossary error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"更新术语失败: {str(e)}", data=None)


@router.delete("/glossary/{glossary_id}", response_model=APIResponse[None])
async def delete_glossary(
    glossary_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        success = await writing_assistant_service.delete_glossary(
            db=db,
            user_id=current_user.id,
            glossary_id=glossary_id
        )
        if not success:
            return APIResponse(code=404, message="术语不存在或无权限", data=None)
        return APIResponse(code=0, message="删除成功", data=None)
    except Exception as e:
        logger.error(f"Delete glossary error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"删除术语失败: {str(e)}", data=None)


@router.get("/statistics", response_model=APIResponse[StatisticsResponse])
async def get_statistics(
    days: int = 30,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.get_statistics(
            db=db,
            user_id=current_user.id,
            days=days
        )
        return APIResponse(code=0, message="获取成功", data=result)
    except Exception as e:
        logger.error(f"Get statistics error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"获取统计数据失败: {str(e)}", data=None)


@router.get("/rewrite-config", response_model=APIResponse[RewriteConfigResponse])
async def get_rewrite_config(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.get_rewrite_config(
            db=db,
            user_id=current_user.id
        )
        if not result:
            return APIResponse(code=404, message="配置不存在", data=None)
        return APIResponse(code=0, message="获取成功", data=result)
    except Exception as e:
        logger.error(f"Get rewrite config error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"获取配置失败: {str(e)}", data=None)


@router.put("/rewrite-config", response_model=APIResponse[RewriteConfigResponse])
async def update_rewrite_config(
    similarity_threshold: Optional[float] = None,
    preserve_keywords: Optional[bool] = None,
    style_transfer: Optional[str] = None,
    custom_rules: Optional[dict] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await writing_assistant_service.update_rewrite_config(
            db=db,
            user_id=current_user.id,
            similarity_threshold=similarity_threshold,
            preserve_keywords=preserve_keywords,
            style_transfer=style_transfer,
            custom_rules=custom_rules
        )
        return APIResponse(code=0, message="更新成功", data=result)
    except Exception as e:
        logger.error(f"Update rewrite config error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"更新配置失败: {str(e)}", data=None)

