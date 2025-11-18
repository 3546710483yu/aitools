# 阶段1：邮件生成

import time
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, status, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from loguru import logger

from app.database import get_db
from app.config import settings
from app.schemas.common import APIResponse
from app.schemas.email import (
    EmailScenesResponse,
    EmailSceneListItem,
    EmailSceneCategory,
    EmailSceneDetail,
    EmailSceneField,
    EmailSceneExample,
    EmailGenerationRequest,
    EmailGenerationResponse,
    EmailOptimizationRequest,
    EmailOptimizationResponse,
    EmailOptimizationStatistics,
    EmailAdjustToneRequest,
    EmailAdjustToneResponse
)
# ai_service 将在需要时导入
from app.utils.prompts import prompts
from app.utils.dependencies import get_current_user, get_current_user_optional
from app.services.usage_stats_service import usage_stats_service
from app.models.user import User
from app.models.email_scene import EmailScene
from app.models.history import History

router = APIRouter()


def _get_current_model() -> str:
    """获取当前使用的模型名称"""
    if settings.AI_PROVIDER == "dashscope":
        return settings.DASHSCOPE_MODEL
    elif settings.AI_PROVIDER == "chatglm":
        return settings.CHATGLM_MODEL
    elif settings.AI_PROVIDER == "openai":
        return settings.OPENAI_MODEL
    return "unknown"


@router.get("/scenes", response_model=APIResponse[EmailScenesResponse], status_code=status.HTTP_200_OK)
async def get_email_scenes(
    category: Optional[str] = Query(default=None, description="分类筛选"),
    keyword: Optional[str] = Query(default=None, description="关键词搜索"),
    db: AsyncSession = Depends(get_db)
):
    """获取场景列表"""
    try:
        # 构建查询
        query = select(EmailScene).where(EmailScene.status == True)
        
        if category:
            query = query.where(EmailScene.category == category)
        
        if keyword:
            query = query.where(
                (EmailScene.name.contains(keyword)) | 
                (EmailScene.description.contains(keyword))
            )
        
        query = query.order_by(EmailScene.sort_order.desc(), EmailScene.use_count.desc())
        
        result = await db.execute(query)
        scenes = result.scalars().all()
        
        # 构建场景列表
        scene_list = [
            EmailSceneListItem(
                scene_id=scene.scene_id,
                name=scene.name,
                description=scene.description,
                category=scene.category,
                icon=scene.icon,
                use_count=scene.use_count,
                default_tone=scene.default_tone,
                default_style=scene.default_style
            )
            for scene in scenes
        ]
        
        # 统计分类
        category_query = select(
            EmailScene.category,
            func.count(EmailScene.id).label('count')
        ).where(EmailScene.status == True).group_by(EmailScene.category)
        
        category_result = await db.execute(category_query)
        categories_data = category_result.all()
        
        category_labels = {
            "job": "求职场景",
            "work": "日常办公",
            "academic": "学术场景",
            "daily": "沟通协调"
        }
        
        categories = [
            EmailSceneCategory(
                key=cat,
                label=category_labels.get(cat, cat),
                count=count
            )
            for cat, count in categories_data
        ]
        
        return APIResponse(
            code=0,
            message="success",
            data=EmailScenesResponse(
                total=len(scene_list),
                scenes=scene_list,
                categories=categories
            )
        )
    
    except Exception as e:
        logger.error(f"Get email scenes error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"获取场景列表失败: {str(e)}",
            data=None
        )


@router.get("/scenes/{scene_id}", response_model=APIResponse[EmailSceneDetail], status_code=status.HTTP_200_OK)
async def get_email_scene_detail(
    scene_id: str,
    db: AsyncSession = Depends(get_db)
):
    """获取场景详情"""
    try:
        result = await db.execute(
            select(EmailScene).where(
                EmailScene.scene_id == scene_id,
                EmailScene.status == True
            )
        )
        scene = result.scalar_one_or_none()
        
        if not scene:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="场景不存在"
            )
        
        # 构建字段列表
        fields = []
        if scene.fields and isinstance(scene.fields, list):
            for field_data in scene.fields:
                fields.append(EmailSceneField(**field_data))
        
        # 构建详情
        detail = EmailSceneDetail(
            scene_id=scene.scene_id,
            name=scene.name,
            description=scene.description,
            category=scene.category,
            fields=fields,
            tone_options=["formal", "casual", "friendly", "urgent"],
            style_options=["concise", "detailed", "sincere"],
            default_tone=scene.default_tone,
            default_style=scene.default_style,
            example=None  # 可以从数据库或配置中加载示例
        )
        
        return APIResponse(
            code=0,
            message="success",
            data=detail
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get scene detail error: {e}", exc_info=True)
        return APIResponse(
            code=500,
            message=f"获取场景详情失败: {str(e)}",
            data=None
        )


@router.post("/generate", response_model=APIResponse[EmailGenerationResponse], status_code=status.HTTP_200_OK)
async def generate_email(
    request: EmailGenerationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """生成邮件"""
    start_time = time.time()
    
    try:
        # 查询场景
        result = await db.execute(
            select(EmailScene).where(
                EmailScene.scene_id == request.scene_id,
                EmailScene.status == True
            )
        )
        scene = result.scalar_one_or_none()
        
        if not scene:
            return APIResponse(
                code=40002,
                message=f"场景不存在: {request.scene_id}",
                data=None
            )
        
        # 使用场景默认值或用户指定值
        tone = request.tone or scene.default_tone
        style = request.style or scene.default_style
        
        # 构建提示词
        fields_text = "\n".join([f"{k}: {v}" for k, v in request.fields.items()])
        
        user_prompt = f"""请根据以下信息生成一封{scene.name}邮件：

场景：{scene.name}
语气：{tone}
风格：{style}

字段信息：
{fields_text}

{f'额外要求：{request.custom_requirements}' if request.custom_requirements else ''}

请生成包含主题和正文的完整邮件内容。
"""
        
        # 调用 AI 生成
        logger.info(f"Generating email for scene: {request.scene_id}, user: {current_user.id if current_user else 'guest'}")

        from app.services.ai_service import get_ai_service
        ai_service = get_ai_service()
        content = await ai_service.simple_chat(
            prompt=user_prompt,
            system_prompt=prompts.EMAIL_GENERATION_SYSTEM
        )
        
        # 提取主题（如果AI返回了主题行）
        subject = scene.name
        email_content = content
        if content.startswith("主题：") or content.startswith("Subject:"):
            lines = content.split("\n", 1)
            if len(lines) > 1:
                subject = lines[0].replace("主题：", "").replace("Subject:", "").strip()
                email_content = lines[1].strip()
        
        processing_time = int((time.time() - start_time) * 1000)
        word_count = len(email_content)
        
        # 保存历史记录
        history = History(
            user_id=current_user.id if current_user else None,
            type="email",
            sub_type=request.scene_id,
            title=f"{scene.name} - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            input_text=str(request.fields),
            output_text=email_content,
            metadata_json={
                "scene_id": request.scene_id,
                "tone": tone,
                "style": style,
                "ai_provider": settings.AI_PROVIDER,
                "model": _get_current_model()
            },
            word_count=word_count,
            processing_time=processing_time
        )
        
        db.add(history)
        
        # 更新场景使用次数
        scene.use_count += 1
        
        await db.commit()
        await db.refresh(history)
        
        # 记录使用统计（仅对登录用户）
        if current_user:
            await usage_stats_service.record_usage(
                db=db,
                user_id=current_user.id,
                usage_type="email",
                sub_type=request.scene_id,
                word_count=word_count,
                processing_time=processing_time
            )
        
        logger.info(f"Email generated successfully, history_id: {history.id}")
        
        return APIResponse(
            code=0,
            message="success",
            data=EmailGenerationResponse(
                history_id=history.id,
                subject=subject,
                content=email_content,
                word_count=word_count,
                processing_time=processing_time,
                metadata={
                    "tone": tone,
                    "style": style,
                    "scene": request.scene_id,
                    "ai_provider": settings.AI_PROVIDER,
                    "model": _get_current_model()
                },
                suggestions=None
            )
        )
    
    except TimeoutError as e:
        logger.error(f"Email generation timeout: {e}")
        await db.rollback()
        return APIResponse(
            code=50002,
            message=str(e),
            data=None
        )
    
    except ConnectionError as e:
        logger.error(f"Email generation connection error: {e}")
        await db.rollback()
        return APIResponse(
            code=50003,
            message=str(e),
            data=None
        )
    
    except Exception as e:
        logger.error(f"Email generation error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"AI服务调用失败: {str(e)}",
            data=None
        )


@router.post("/optimize", response_model=APIResponse[EmailOptimizationResponse], status_code=status.HTTP_200_OK)
async def optimize_email(
    request: EmailOptimizationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """优化邮件"""
    start_time = time.time()
    
    try:
        operation_map = {
            "simplify": "精简",
            "expand": "扩写",
            "polish": "润色"
        }
        
        operation_desc = operation_map.get(request.operation, request.operation)
        
        user_prompt = f"""请对以下邮件内容进行{operation_desc}：

原邮件内容：
{request.content}

{f'目标字数：约{request.target_length}字' if request.target_length else ''}

要求：
- {operation_desc}邮件内容
- 保持邮件的基本信息和意图
- 确保语言流畅自然

请直接输出优化后的邮件内容，不要输出其他说明。
"""
        
        logger.info(f"User {current_user.id} optimizing email: {request.operation}")

        from app.services.ai_service import get_ai_service
        ai_service = get_ai_service()
        optimized = await ai_service.simple_chat(
            prompt=user_prompt,
            system_prompt=prompts.EMAIL_OPTIMIZATION_SYSTEM
        )
        
        processing_time = int((time.time() - start_time) * 1000)
        
        # 计算统计信息
        original_length = len(request.content)
        optimized_length = len(optimized)
        
        compression_rate = None
        if request.operation == "simplify" and original_length > 0:
            rate = (1 - optimized_length / original_length) * 100
            compression_rate = f"{rate:.1f}%"
        
        # 保存历史记录
        history = History(
            user_id=current_user.id,
            type="email",
            sub_type=f"optimize_{request.operation}",
            title=f"邮件{operation_desc} - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            input_text=request.content,
            output_text=optimized,
            metadata_json={
                "operation": request.operation,
                "target_length": request.target_length,
                "ai_provider": settings.AI_PROVIDER
            },
            word_count=optimized_length,
            processing_time=processing_time
        )
        
        db.add(history)
        await db.commit()
        await db.refresh(history)
        
        # 记录使用统计
        await usage_stats_service.record_usage(
            db=db,
            user_id=current_user.id,
            usage_type="email",
            sub_type=f"optimize_{request.operation}",
            word_count=optimized_length,
            processing_time=processing_time
        )
        
        logger.info(f"Email optimized successfully, history_id: {history.id}")
        
        return APIResponse(
            code=0,
            message="success",
            data=EmailOptimizationResponse(
                history_id=history.id,
                original=request.content,
                optimized=optimized,
                changes=None,  # 可以通过 diff 算法生成
                statistics=EmailOptimizationStatistics(
                    original_length=original_length,
                    optimized_length=optimized_length,
                    compression_rate=compression_rate,
                    time_saved="约10秒" if request.operation == "simplify" else None
                )
            )
        )
    
    except Exception as e:
        logger.error(f"Email optimization error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=500,
            message=f"邮件优化失败: {str(e)}",
            data=None
        )


@router.post("/adjust-tone", response_model=APIResponse[EmailAdjustToneResponse], status_code=status.HTTP_200_OK)
async def adjust_tone(
    request: EmailAdjustToneRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """调整语气和风格"""
    start_time = time.time()
    
    try:
        tone_desc = {
            "formal": "正式严肃",
            "casual": "轻松随意",
            "friendly": "友好亲切",
            "urgent": "紧急重要"
        }
        
        style_desc = {
            "concise": "简洁明了",
            "detailed": "详细充实",
            "sincere": "真诚恳切"
        }
        
        user_prompt = f"""请调整以下邮件的语气和风格：

原邮件内容：
{request.content}

目标语气：{tone_desc.get(request.tone, request.tone)}
目标风格：{style_desc.get(request.style, request.style)}

要求：
- 保持邮件的核心信息和意图
- 调整表达方式和用词以匹配目标语气和风格
- 确保语言自然流畅

请直接输出调整后的邮件内容，不要输出其他说明。
"""
        
        logger.info(f"User {current_user.id} adjusting tone: {request.tone}/{request.style}")

        from app.services.ai_service import get_ai_service
        ai_service = get_ai_service()
        adjusted = await ai_service.simple_chat(
            prompt=user_prompt,
            system_prompt=prompts.EMAIL_OPTIMIZATION_SYSTEM
        )
        
        processing_time = int((time.time() - start_time) * 1000)
        
        # 保存历史记录
        history = History(
            user_id=current_user.id,
            type="email",
            sub_type="adjust_tone",
            title=f"调整语气 - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            input_text=request.content,
            output_text=adjusted,
            metadata_json={
                "tone": request.tone,
                "style": request.style,
                "ai_provider": settings.AI_PROVIDER
            },
            word_count=len(adjusted),
            processing_time=processing_time
        )
        
        db.add(history)
        await db.commit()
        await db.refresh(history)
        
        # 记录使用统计
        await usage_stats_service.record_usage(
            db=db,
            user_id=current_user.id,
            usage_type="email",
            sub_type="adjust_tone",
            word_count=len(adjusted),
            processing_time=processing_time
        )
        
        logger.info(f"Tone adjusted successfully, history_id: {history.id}")
        
        return APIResponse(
            code=0,
            message="success",
            data=EmailAdjustToneResponse(
                history_id=history.id,
                original=request.content,
                adjusted=adjusted,
                tone=request.tone,
                style=request.style
            )
        )
    
    except Exception as e:
        logger.error(f"Adjust tone error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=500,
            message=f"调整语气失败: {str(e)}",
            data=None
        )

