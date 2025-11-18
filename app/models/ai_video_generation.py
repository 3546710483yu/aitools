from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Text, Enum as SQLEnum, DECIMAL
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

from app.database import Base


class AIVideoGeneration(Base):
    __tablename__ = "ai_video_generations"
    __table_args__ = {"comment": "AI视频生成记录表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    user_id: Mapped[int] = mapped_column(Integer, index=True, comment="用户ID")
    prompt: Mapped[str] = mapped_column(Text, comment="生成视频的用户提示词")
    style: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="视频风格（例如：动画、真实、Vlog）")
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="视频时长（秒）")
    frame_rate: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="帧率")
    model_used: Mapped[str] = mapped_column(String(100), comment="使用的AI模型名称")
    status: Mapped[str] = mapped_column(
        SQLEnum('pending', 'processing', 'completed', 'failed', name='video_generation_status_enum'),
        default='pending',
        comment="生成状态"
    )
    output_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="生成的视频URL")
    preview_image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="视频预览图URL")
    cost_tokens: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="消耗的Token数量")
    cost_amount: Mapped[Optional[float]] = mapped_column(DECIMAL(10, 4), nullable=True, comment="生成消耗的费用")
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="错误信息")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    # user: Mapped["User"] = relationship("User", back_populates="video_generations")
