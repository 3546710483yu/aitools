from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Text, Enum as SQLEnum, JSON, DECIMAL
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List, Dict, Any

from app.database import Base


class AIImageGeneration(Base):
    __tablename__ = "ai_image_generations"
    __table_args__ = {"comment": "AI图片生成记录表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    user_id: Mapped[int] = mapped_column(Integer, index=True, comment="用户ID")
    prompt: Mapped[str] = mapped_column(Text, comment="生成图片的用户提示词")
    negative_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="负面提示词（可选）")
    style: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="图片风格（例如：卡通、写实、油画等）")
    aspect_ratio: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, comment="图片宽高比（例如：1:1, 16:9, 9:16）")
    resolution: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, comment="图片分辨率（例如：512x512, 1024x1024）")
    num_images: Mapped[int] = mapped_column(Integer, default=1, comment="生成图片数量")
    model_used: Mapped[str] = mapped_column(String(100), comment="使用的AI模型名称")
    status: Mapped[str] = mapped_column(
        SQLEnum('pending', 'processing', 'completed', 'failed', name='image_generation_status_enum'),
        default='pending',
        comment="生成状态"
    )
    output_urls: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True, comment="生成的图片URL列表（JSON数组）")
    cost_tokens: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="消耗的Token数量")
    cost_amount: Mapped[Optional[float]] = mapped_column(DECIMAL(10, 4), nullable=True, comment="生成消耗的费用")
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="错误信息")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    # user: Mapped["User"] = relationship("User", back_populates="image_generations")
