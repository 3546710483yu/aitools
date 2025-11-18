import time
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, and_
from sqlalchemy.orm import selectinload

from app.models.ai_image_generation import AIImageGeneration
from app.models.ai_video_generation import AIVideoGeneration
from app.models.history import History
from app.schemas.ai_media import ImageGenerationRequest, VideoGenerationRequest, ImageGenerationResponse, VideoGenerationResponse
# ai_service 将在需要时导入
from loguru import logger

class AIMediaService:
    def __init__(self):
        pass

    async def create_image_generation_task(
        self,
        db: AsyncSession,
        user_id: int,
        request_data: ImageGenerationRequest
    ) -> ImageGenerationResponse:
        """
        创建图片生成任务并调用AI服务
        """
        new_task = AIImageGeneration(
            user_id=user_id,
            prompt=request_data.prompt,
            negative_prompt=request_data.negative_prompt,
            style=request_data.style,
            aspect_ratio=request_data.aspect_ratio,
            resolution=request_data.resolution,
            num_images=request_data.num_images,
            model_used=request_data.model if request_data.model else "default-image-model", # 需要从config或默认值获取
            status='pending',
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.add(new_task)
        await db.commit()
        await db.refresh(new_task)

        # 异步调用AI服务（实际应用中可能需要后台任务队列）
        from app.services.ai_service import get_ai_service
        try:
            ai_service = get_ai_service()
            output_urls = await ai_service.generate_image(
                prompt=request_data.prompt,
                negative_prompt=request_data.negative_prompt,
                style=request_data.style,
                aspect_ratio=request_data.aspect_ratio,
                resolution=request_data.resolution,
                num_images=request_data.num_images,
                model=request_data.model
            )
            new_task.output_urls = output_urls
            new_task.status = 'completed'
        except Exception as e:
            logger.error(f"Image generation failed for task {new_task.id}: {e}")
            new_task.status = 'failed'
            new_task.error_message = str(e)
        finally:
            new_task.updated_at = datetime.now()
            await self._record_history(db, user_id, "image_generation", new_task.prompt, {"task_id": new_task.id, "output_urls": new_task.output_urls})
            await db.commit()
            await db.refresh(new_task)

        return ImageGenerationResponse(
            id=new_task.id,
            user_id=new_task.user_id,
            prompt=new_task.prompt,
            status=new_task.status,
            output_urls=new_task.output_urls,
            error_message=new_task.error_message,
            created_at=new_task.created_at
        )

    async def get_image_generation_status(
        self, db: AsyncSession, user_id: int, task_id: int
    ) -> Optional[AIImageGeneration]:
        """
        获取图片生成任务状态
        """
        stmt = select(AIImageGeneration).where(
            and_(AIImageGeneration.id == task_id, AIImageGeneration.user_id == user_id)
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_video_generation_task(
        self,
        db: AsyncSession,
        user_id: int,
        request_data: VideoGenerationRequest
    ) -> VideoGenerationResponse:
        """
        创建视频生成任务并调用AI服务（简化版：只存储任务，不记录历史）
        """
        # 创建任务记录（不立即提交）
        new_task = AIVideoGeneration(
            user_id=user_id,
            prompt=request_data.prompt,
            style=request_data.style,
            duration_seconds=request_data.duration_seconds,
            frame_rate=request_data.frame_rate,
            model_used=request_data.model if request_data.model else "pollinations",
            status='pending',
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.add(new_task)

        try:
            # 异步调用AI服务
            from app.services.ai_service import get_ai_service
            ai_service = get_ai_service()
            logger.info(f"Starting video generation for task (temp id)")

            output_url = await ai_service.generate_video(
                prompt=request_data.prompt,
                style=request_data.style,
                duration_seconds=request_data.duration_seconds,
                frame_rate=request_data.frame_rate,
                model=request_data.model
            )

            logger.info(f"Video generation completed, URL: {output_url}")

            # 更新任务状态
            new_task.output_url = output_url
            new_task.status = 'completed'
            new_task.preview_image_url = output_url  # 使用相同的URL作为预览图
            new_task.updated_at = datetime.now()

            # 提交到数据库
            await db.commit()
            await db.refresh(new_task)

            return VideoGenerationResponse(
                id=new_task.id,
                user_id=new_task.user_id,
                prompt=new_task.prompt,
                status=new_task.status,
                output_url=new_task.output_url,
                preview_image_url=new_task.preview_image_url,
                error_message=None,
                created_at=new_task.created_at
            )

        except Exception as e:
            logger.error(f"Video generation failed: {e}")
            # 标记任务失败
            new_task.status = 'failed'
            new_task.error_message = str(e)
            new_task.updated_at = datetime.now()

            # 提交失败状态到数据库
            await db.commit()
            await db.refresh(new_task)

            return VideoGenerationResponse(
                id=new_task.id,
                user_id=new_task.user_id,
                prompt=new_task.prompt,
                status=new_task.status,
                output_url=None,
                preview_image_url=None,
                error_message=str(e),
                created_at=new_task.created_at
            )

    async def get_video_generation_status(
        self, db: AsyncSession, user_id: int, task_id: int
    ) -> Optional[AIVideoGeneration]:
        """
        获取视频生成任务状态
        """
        stmt = select(AIVideoGeneration).where(
            and_(AIVideoGeneration.id == task_id, AIVideoGeneration.user_id == user_id)
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def _record_history(
        self, db: AsyncSession, user_id: int, task_type: str, input_text: str, output_data: Dict[str, Any]
    ):
        """记录到历史表中（不提交事务，由调用者控制）"""
        history_entry = History(
            user_id=user_id,
            type=task_type,
            title=f"AI {task_type.replace('_', ' ').title()}",
            input_text=input_text,
            output_text=str(output_data),  # 将字典转换为字符串存储
            metadata_json=output_data,  # 存储原始字典数据
            word_count=len(input_text),
            created_at=datetime.now()
        )
        db.add(history_entry)
        # 不在这里提交，由调用者控制事务


ai_media_service = AIMediaService()
