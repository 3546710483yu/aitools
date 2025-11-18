from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.schemas.ai_media import (
    ImageGenerationRequest, ImageGenerationResponse, ImageGenerationStatusResponse,
    VideoGenerationRequest, VideoGenerationResponse, VideoGenerationStatusResponse
)
from app.schemas.common import APIResponse
from app.services.ai_media_service import ai_media_service
from app.services.usage_stats_service import usage_stats_service
from app.utils.dependencies import get_current_user
from app.models.user import User

router = APIRouter()

# --- 图片生成 API ---
@router.post("/images/generate", response_model=APIResponse[ImageGenerationResponse])
async def generate_image(
    request: ImageGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        response_data = await ai_media_service.create_image_generation_task(db, current_user.id, request)
        
        # 记录使用统计
        await usage_stats_service.record_usage(
            db=db,
            user_id=current_user.id,
            usage_type="ai_media",
            sub_type="image_generation",
            word_count=len(request.prompt) if hasattr(request, 'prompt') else 0,
            processing_time=0
        )
        
        return APIResponse(code=200, message="图片生成任务已提交", data=response_data)
    except NotImplementedError as e:
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"图片生成失败: {e}")

@router.get("/images/{task_id}", response_model=APIResponse[ImageGenerationStatusResponse])
async def get_image_generation_status(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    task = await ai_media_service.get_image_generation_status(db, current_user.id, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="图片生成任务未找到")
    
    return APIResponse(
        code=200,
        message="图片生成任务状态",
        data=ImageGenerationStatusResponse(
            id=task.id,
            status=task.status,
            output_urls=task.output_urls,
            error_message=task.error_message
        )
    )

# --- 视频生成 API ---
@router.post("/videos/generate", response_model=APIResponse[VideoGenerationResponse])
async def generate_video(
    request: VideoGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        response_data = await ai_media_service.create_video_generation_task(db, current_user.id, request)
        
        # 记录使用统计
        await usage_stats_service.record_usage(
            db=db,
            user_id=current_user.id,
            usage_type="ai_media",
            sub_type="video_generation",
            word_count=len(request.prompt) if hasattr(request, 'prompt') else 0,
            processing_time=0
        )
        
        return APIResponse(code=200, message="视频生成任务已提交", data=response_data)
    except NotImplementedError as e:
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"视频生成失败: {e}")

@router.get("/videos/{task_id}", response_model=APIResponse[VideoGenerationStatusResponse])
async def get_video_generation_status(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    task = await ai_media_service.get_video_generation_status(db, current_user.id, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="视频生成任务未找到")
    
    return APIResponse(
        code=200,
        message="视频生成任务状态",
        data=VideoGenerationStatusResponse(
            id=task.id,
            status=task.status,
            output_url=task.output_url,
            preview_image_url=task.preview_image_url,
            error_message=task.error_message
        )
    )
