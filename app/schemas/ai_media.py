from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# --- 图片生成 Schema ---
class ImageGenerationRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=500, description="生成图片的提示词")
    negative_prompt: Optional[str] = Field(None, max_length=500, description="负面提示词")
    style: Optional[str] = Field(None, description="图片风格（例如：卡通、写实）")
    aspect_ratio: Optional[str] = Field("1:1", description="图片宽高比（例如：1:1, 16:9, 9:16）")
    resolution: Optional[str] = Field("1024x1024", description="图片分辨率（例如：512x512, 1024x1024）")
    num_images: int = Field(1, ge=1, le=4, description="生成图片数量")
    model: Optional[str] = Field(None, description="指定使用的AI模型")


class ImageGenerationResponse(BaseModel):
    id: int = Field(..., description="图片生成任务ID")
    user_id: int = Field(..., description="用户ID")
    prompt: str = Field(..., description="提示词")
    status: str = Field(..., description="任务状态")
    output_urls: Optional[List[str]] = Field(None, description="生成的图片URL列表")
    error_message: Optional[str] = Field(None, description="错误信息")
    created_at: datetime = Field(..., description="创建时间")


class ImageGenerationStatusResponse(BaseModel):
    id: int = Field(..., description="图片生成任务ID")
    status: str = Field(..., description="任务状态")
    output_urls: Optional[List[str]] = Field(None, description="生成的图片URL列表")
    error_message: Optional[str] = Field(None, description="错误信息")


# --- 视频生成 Schema ---
class VideoGenerationRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=500, description="生成视频的提示词")
    style: Optional[str] = Field(None, description="视频风格（例如：动画、真实）")
    duration_seconds: Optional[int] = Field(None, ge=1, le=60, description="视频时长（秒）")
    frame_rate: Optional[int] = Field(None, ge=15, le=60, description="帧率")
    model: Optional[str] = Field(None, description="指定使用的AI模型")


class VideoGenerationResponse(BaseModel):
    id: int = Field(..., description="视频生成任务ID")
    user_id: int = Field(..., description="用户ID")
    prompt: str = Field(..., description="提示词")
    status: str = Field(..., description="任务状态")
    output_url: Optional[str] = Field(None, description="生成的视频URL")
    preview_image_url: Optional[str] = Field(None, description="视频预览图URL")
    error_message: Optional[str] = Field(None, description="错误信息")
    created_at: datetime = Field(..., description="创建时间")


class VideoGenerationStatusResponse(BaseModel):
    id: int = Field(..., description="视频生成任务ID")
    status: str = Field(..., description="任务状态")
    output_url: Optional[str] = Field(None, description="生成的视频URL")
    preview_image_url: Optional[str] = Field(None, description="视频预览图URL")
    error_message: Optional[str] = Field(None, description="错误信息")
