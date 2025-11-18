# JD分析模型

from datetime import datetime
from sqlalchemy import String, Integer, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, Dict, Any

from app.database import Base


class JDAnalysis(Base):
    __tablename__ = "jd_analysis"
    __table_args__ = {"comment": "JD解析结果表"}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, comment="用户ID")
    job_title: Mapped[str] = mapped_column(String(100), index=True, comment="岗位名称")
    company: Mapped[Optional[str]] = mapped_column(String(100), index=True, comment="公司名称")
    jd_text: Mapped[str] = mapped_column(Text, comment="原始JD文本")
    analysis_result: Mapped[Dict[str, Any]] = mapped_column(JSON, comment="解析结果")
    keywords: Mapped[Optional[str]] = mapped_column(Text, comment="关键词(逗号分隔)")
    must_have_count: Mapped[int] = mapped_column(Integer, default=0, comment="必须项数量")
    nice_to_have_count: Mapped[int] = mapped_column(Integer, default=0, comment="加分项数量")
    use_count: Mapped[int] = mapped_column(Integer, default=0, comment="使用次数")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, index=True, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

    # 关系
    user: Mapped[Optional["User"]] = relationship("User", back_populates="jd_analyses")

