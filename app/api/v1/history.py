# 历史记录管理 API

import math
from datetime import datetime, timedelta
from typing import Optional, List

from fastapi import APIRouter, Depends, Query, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, desc, asc, delete
from loguru import logger

from app.database import get_db
from app.models.user import User
from app.models.history import History
from app.models.history_tag import HistoryTag
from app.models.user_tag import UserTag
from app.schemas.common import APIResponse
from app.schemas.history import (
    HistoryListItem,
    HistoryListResponse,
    HistoryDetailResponse,
    StarRequest,
    StarResponse,
    HistorySearchItem,
    HistorySearchResponse,
    ExportRequest,
    ExportResponse,
    BatchDeleteRequest,
    BatchDeleteResponse
)
from app.utils.dependencies import get_current_user


router = APIRouter()


@router.get("", response_model=APIResponse[HistoryListResponse], status_code=status.HTTP_200_OK)
async def get_history_list(
    type: Optional[str] = Query(default=None, description="类型筛选: resume/email/summary"),
    is_starred: Optional[bool] = Query(default=None, description="只看收藏"),
    page: int = Query(default=1, ge=1, description="页码"),
    page_size: int = Query(default=20, ge=1, le=100, description="每页数量"),
    sort: str = Query(default="created_at", description="排序字段"),
    order: str = Query(default="desc", description="排序方向: asc/desc"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取历史记录列表（带筛选、分页、排序）
    """
    try:
        # 构建查询
        query = select(History).where(History.user_id == current_user.id)
        
        # 类型筛选
        if type:
            query = query.where(History.type == type)
        
        # 收藏筛选
        if is_starred is not None:
            query = query.where(History.is_starred == is_starred)
        
        # 排序
        sort_column = getattr(History, sort, History.created_at)
        if order == "asc":
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))
        
        # 统计总数
        count_result = await db.execute(
            select(func.count()).select_from(query.subquery())
        )
        total = count_result.scalar()
        
        # 分页
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await db.execute(query)
        histories = result.scalars().all()
        
        # 构建响应
        items = []
        for history in histories:
            # 生成预览（前100字）
            preview_text = history.output_text or history.input_text or ""
            preview = preview_text[:100] + ("..." if len(preview_text) > 100 else "")
            
            # 获取标签（通过关联查询）
            tags_result = await db.execute(
                select(UserTag.tag_name)
                .join(HistoryTag, UserTag.id == HistoryTag.tag_id)
                .where(HistoryTag.history_id == history.id)
            )
            tags = [tag for tag in tags_result.scalars().all()]
            
            items.append(HistoryListItem(
                id=history.id,
                type=history.type,
                sub_type=history.sub_type,
                title=history.title or f"{history.type}记录",
                preview=preview,
                is_starred=history.is_starred,
                view_count=history.view_count,
                word_count=history.word_count or 0,
                tags=tags,
                created_at=history.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                updated_at=history.updated_at.strftime("%Y-%m-%d %H:%M:%S")
            ))
        
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        
        return APIResponse(
            code=0,
            message="success",
            data=HistoryListResponse(
                total=total,
                page=page,
                page_size=page_size,
                total_pages=total_pages,
                items=items
            )
        )
    
    except Exception as e:
        logger.error(f"Get history list error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"获取历史记录失败: {str(e)}",
            data=None
        )


@router.get("/search", response_model=APIResponse[HistorySearchResponse], status_code=status.HTTP_200_OK)
async def search_history(
    keyword: str = Query(..., description="搜索关键词", min_length=1),
    type: Optional[str] = Query(default=None, description="类型筛选"),
    page: int = Query(default=1, ge=1, description="页码"),
    page_size: int = Query(default=20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    搜索历史记录（支持标题、输入、输出内容搜索）
    """
    try:
        # 构建查询
        query = select(History).where(History.user_id == current_user.id)
        
        # 关键词搜索（标题、输入、输出）
        search_condition = or_(
            History.title.contains(keyword),
            History.input_text.contains(keyword),
            History.output_text.contains(keyword)
        )
        query = query.where(search_condition)
        
        # 类型筛选
        if type:
            query = query.where(History.type == type)
        
        # 按创建时间降序
        query = query.order_by(desc(History.created_at))
        
        # 统计总数
        count_result = await db.execute(
            select(func.count()).select_from(query.subquery())
        )
        total = count_result.scalar()
        
        # 分页
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await db.execute(query)
        histories = result.scalars().all()
        
        # 构建响应
        items = []
        for history in histories:
            # 生成预览，高亮关键词
            preview_text = history.output_text or history.input_text or history.title or ""
            preview = preview_text[:200]
            
            # 简单的关键词高亮（用 <em> 标签）
            preview = preview.replace(keyword, f"<em>{keyword}</em>")
            
            # 计算相关度（简单实现：出现次数）
            full_text = f"{history.title} {history.input_text} {history.output_text}"
            relevance = min(1.0, full_text.count(keyword) * 0.1)
            
            items.append(HistorySearchItem(
                id=history.id,
                type=history.type,
                title=history.title or f"{history.type}记录",
                preview=preview,
                relevance=round(relevance, 2),
                created_at=history.created_at.strftime("%Y-%m-%d %H:%M:%S")
            ))
        
        return APIResponse(
            code=0,
            message="success",
            data=HistorySearchResponse(
                total=total,
                keyword=keyword,
                items=items
            )
        )
    
    except Exception as e:
        logger.error(f"Search history error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"搜索失败: {str(e)}",
            data=None
        )


@router.post("/batch-delete", response_model=APIResponse[BatchDeleteResponse], status_code=status.HTTP_200_OK)
async def batch_delete_history(
    request: BatchDeleteRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    批量删除历史记录
    """
    try:
        # 验证所有记录都属于当前用户
        result = await db.execute(
            select(History.id).where(
                History.id.in_(request.history_ids),
                History.user_id == current_user.id
            )
        )
        valid_ids = [id for id in result.scalars().all()]
        
        # 找出无效的ID
        failed_ids = [id for id in request.history_ids if id not in valid_ids]
        
        # 批量删除
        if valid_ids:
            await db.execute(
                delete(History).where(History.id.in_(valid_ids))
            )
            await db.commit()
        
        deleted_count = len(valid_ids)
        
        logger.info(f"User {current_user.id} batch deleted {deleted_count} histories")
        
        return APIResponse(
            code=0,
            message=f"成功删除 {deleted_count} 条记录",
            data=BatchDeleteResponse(
                deleted_count=deleted_count,
                failed_ids=failed_ids
            )
        )
    
    except Exception as e:
        logger.error(f"Batch delete history error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"批量删除失败: {str(e)}",
            data=None
        )


@router.get("/{history_id}", response_model=APIResponse[HistoryDetailResponse], status_code=status.HTTP_200_OK)
async def get_history_detail(
    history_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取历史记录详情（自动增加查看次数）
    """
    try:
        result = await db.execute(
            select(History).where(
                History.id == history_id,
                History.user_id == current_user.id
            )
        )
        history = result.scalar_one_or_none()
        
        if not history:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="历史记录不存在"
            )
        
        # 增加查看次数
        history.view_count += 1
        await db.commit()
        await db.refresh(history)
        
        # 获取标签（通过关联查询）
        tags_result = await db.execute(
            select(UserTag.tag_name)
            .join(HistoryTag, UserTag.id == HistoryTag.tag_id)
            .where(HistoryTag.history_id == history.id)
        )
        tags = [tag for tag in tags_result.scalars().all()]
        
        return APIResponse(
            code=0,
            message="success",
            data=HistoryDetailResponse(
                id=history.id,
                type=history.type,
                sub_type=history.sub_type,
                title=history.title or f"{history.type}记录",
                input_text=history.input_text,
                output_text=history.output_text,
                metadata=history.metadata_json,
                is_starred=history.is_starred,
                view_count=history.view_count,
                word_count=history.word_count or 0,
                processing_time=history.processing_time,
                tags=tags,
                created_at=history.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                updated_at=history.updated_at.strftime("%Y-%m-%d %H:%M:%S")
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get history detail error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"获取历史记录详情失败: {str(e)}",
            data=None
        )


@router.delete("/{history_id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def delete_history(
    history_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    删除历史记录
    """
    try:
        result = await db.execute(
            select(History).where(
                History.id == history_id,
                History.user_id == current_user.id
            )
        )
        history = result.scalar_one_or_none()
        
        if not history:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="历史记录不存在"
            )
        
        await db.delete(history)
        await db.commit()
        
        logger.info(f"User {current_user.id} deleted history {history_id}")
        
        return APIResponse(
            code=0,
            message="删除成功",
            data=None
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete history error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"删除历史记录失败: {str(e)}",
            data=None
        )


@router.put("/{history_id}/star", response_model=APIResponse[StarResponse], status_code=status.HTTP_200_OK)
async def star_history(
    history_id: int,
    request: StarRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    收藏/取消收藏历史记录
    """
    try:
        result = await db.execute(
            select(History).where(
                History.id == history_id,
                History.user_id == current_user.id
            )
        )
        history = result.scalar_one_or_none()
        
        if not history:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="历史记录不存在"
            )
        
        history.is_starred = request.is_starred
        await db.commit()
        await db.refresh(history)
        
        logger.info(f"User {current_user.id} {'starred' if request.is_starred else 'unstarred'} history {history_id}")
        
        return APIResponse(
            code=0,
            message="操作成功",
            data=StarResponse(
                id=history.id,
                is_starred=history.is_starred
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Star history error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"操作失败: {str(e)}",
            data=None
        )


@router.post("/{history_id}/export", response_model=APIResponse[ExportResponse], status_code=status.HTTP_200_OK)
async def export_history(
    history_id: int,
    request: ExportRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    导出历史记录（简化实现，返回模拟链接）
    """
    try:
        result = await db.execute(
            select(History).where(
                History.id == history_id,
                History.user_id == current_user.id
            )
        )
        history = result.scalar_one_or_none()
        
        if not history:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="历史记录不存在"
            )
        
        # 验证格式
        if request.format not in ['txt', 'md', 'pdf', 'docx']:
            return APIResponse(
                code=40001,
                message="不支持的导出格式，仅支持: txt, md, pdf, docx",
                data=None
            )
        
        # 这里是简化实现，实际应该：
        # 1. 根据格式生成文件
        # 2. 上传到云存储（如OSS）
        # 3. 返回下载链接
        
        # 模拟生成文件
        import time
        file_name = f"history_{history_id}_{int(time.time())}.{request.format}"
        
        # 模拟URL（实际应该是真实的云存储URL）
        download_url = f"https://cdn.example.com/exports/{file_name}"
        
        # 过期时间（24小时后）
        expires_at = datetime.now() + timedelta(hours=24)
        
        # 模拟文件大小
        content = f"{history.title}\n\n{history.output_text or history.input_text or ''}"
        file_size = len(content.encode('utf-8')) * 2  # 粗略估算
        
        logger.info(f"User {current_user.id} exported history {history_id} as {request.format}")
        
        return APIResponse(
            code=0,
            message="success",
            data=ExportResponse(
                download_url=download_url,
                expires_at=expires_at.strftime("%Y-%m-%d %H:%M:%S"),
                file_size=file_size
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Export history error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"导出失败: {str(e)}",
            data=None
        )
