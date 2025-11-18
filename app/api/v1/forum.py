from typing import List, Optional
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger
from math import ceil

from app.database import get_db
from app.schemas.common import APIResponse
from app.schemas.forum import (
    CategoryResponse,
    PostCreate,
    PostUpdate,
    PostListItem,
    PostDetailResponse,
    PostListResponse,
    PostListQuery,
    CommentCreate,
    CommentResponse,
    CommentListResponse,
    PostAuthor,
    CommentAuthor
)
from app.services.forum_service import forum_service
from app.utils.dependencies import get_current_user, get_current_user_optional
from app.models.user import User

router = APIRouter()


@router.get("/categories", response_model=APIResponse[List[CategoryResponse]])
async def get_categories(db: AsyncSession = Depends(get_db)):
    try:
        categories = await forum_service.get_categories(db)
        return APIResponse(
            code=0,
            message="获取成功",
            data=[CategoryResponse.from_orm(c) for c in categories]
        )
    except Exception as e:
        logger.error(f"Get categories error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"获取失败: {str(e)}", data=None)


@router.post("/posts", response_model=APIResponse[PostDetailResponse])
async def create_post(
    request_data: PostCreate,
    req: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        ip_address = req.client.host if req.client else None
        
        media_list = None
        if request_data.media:
            media_list = [m.dict() for m in request_data.media]
        
        post = await forum_service.create_post(
            db=db,
            user_id=current_user.id,
            title=request_data.title,
            content=request_data.content,
            category_id=request_data.category_id,
            content_type=request_data.content_type,
            cover_image=request_data.cover_image,
            tags=request_data.tags,
            media_list=media_list,
            ip_address=ip_address
        )
        
        post_detail = await forum_service.get_post_detail(db, post.id, current_user.id)
        
        response_data = PostDetailResponse.from_orm(post_detail)
        response_data.author = PostAuthor.from_orm(post_detail.user)
        response_data.is_liked = False
        response_data.is_favorited = False
        
        return APIResponse(code=0, message="发布成功", data=response_data)
    except Exception as e:
        logger.error(f"Create post error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"发布失败: {str(e)}", data=None)


@router.get("/posts", response_model=APIResponse[PostListResponse])
async def get_posts(
    category_id: Optional[int] = None,
    keyword: Optional[str] = None,
    sort_by: str = "latest",
    page: int = 1,
    page_size: int = 20,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    try:
        user_id = current_user.id if current_user else None
        
        posts, total = await forum_service.get_posts(
            db=db,
            category_id=category_id,
            keyword=keyword,
            sort_by=sort_by,
            page=page,
            page_size=page_size,
            user_id=user_id
        )
        
        items = []
        for post in posts:
            item = PostListItem.from_orm(post)
            item.author = PostAuthor.from_orm(post.user)
            items.append(item)
        
        return APIResponse(
            code=0,
            message="获取成功",
            data=PostListResponse(
                items=items,
                total=total,
                page=page,
                page_size=page_size,
                total_pages=ceil(total / page_size) if total > 0 else 0
            )
        )
    except Exception as e:
        logger.error(f"Get posts error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"获取失败: {str(e)}", data=None)


@router.get("/posts/{post_id}", response_model=APIResponse[PostDetailResponse])
async def get_post_detail(
    post_id: int,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    try:
        user_id = current_user.id if current_user else None
        post = await forum_service.get_post_detail(db, post_id, user_id)
        
        if not post:
            return APIResponse(code=40401, message="帖子不存在", data=None)
        
        response_data = PostDetailResponse.from_orm(post)
        response_data.author = PostAuthor.from_orm(post.user)
        
        if user_id:
            response_data.is_liked = await forum_service.check_like_status(db, user_id, "post", post_id)
            response_data.is_favorited = await forum_service.check_favorite_status(db, user_id, post_id)
        else:
            response_data.is_liked = False
            response_data.is_favorited = False
        
        return APIResponse(code=0, message="获取成功", data=response_data)
    except Exception as e:
        logger.error(f"Get post detail error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"获取失败: {str(e)}", data=None)


@router.put("/posts/{post_id}", response_model=APIResponse[PostDetailResponse])
async def update_post(
    post_id: int,
    request_data: PostUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        update_data = request_data.dict(exclude_unset=True)
        post = await forum_service.update_post(db, post_id, current_user.id, **update_data)
        
        if not post:
            return APIResponse(code=40401, message="帖子不存在或无权限", data=None)
        
        post_detail = await forum_service.get_post_detail(db, post_id, current_user.id)
        response_data = PostDetailResponse.from_orm(post_detail)
        response_data.author = PostAuthor.from_orm(post_detail.user)
        
        return APIResponse(code=0, message="更新成功", data=response_data)
    except Exception as e:
        logger.error(f"Update post error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"更新失败: {str(e)}", data=None)


@router.delete("/posts/{post_id}", response_model=APIResponse[dict])
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        success = await forum_service.delete_post(db, post_id, current_user.id)
        if success:
            return APIResponse(code=0, message="删除成功", data={"post_id": post_id})
        else:
            return APIResponse(code=40401, message="帖子不存在或无权限", data=None)
    except Exception as e:
        logger.error(f"Delete post error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"删除失败: {str(e)}", data=None)


@router.post("/posts/{post_id}/comments", response_model=APIResponse[CommentResponse])
async def create_comment(
    post_id: int,
    request_data: CommentCreate,
    req: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        ip_address = req.client.host if req.client else None
        
        comment = await forum_service.create_comment(
            db=db,
            post_id=post_id,
            user_id=current_user.id,
            content=request_data.content,
            parent_id=request_data.parent_id,
            root_id=request_data.root_id,
            reply_to_user_id=request_data.reply_to_user_id,
            ip_address=ip_address
        )
        
        response_data = CommentResponse.from_orm(comment)
        response_data.author = CommentAuthor.from_orm(comment.user)
        response_data.is_liked = False
        
        return APIResponse(code=0, message="评论成功", data=response_data)
    except Exception as e:
        logger.error(f"Create comment error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"评论失败: {str(e)}", data=None)


@router.get("/posts/{post_id}/comments", response_model=APIResponse[CommentListResponse])
async def get_comments(
    post_id: int,
    page: int = 1,
    page_size: int = 20,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    try:
        user_id = current_user.id if current_user else None
        
        comments, total = await forum_service.get_comments(
            db=db,
            post_id=post_id,
            page=page,
            page_size=page_size,
            user_id=user_id
        )
        
        items = []
        for comment in comments:
            item = CommentResponse.from_orm(comment)
            item.author = CommentAuthor.from_orm(comment.user)
            
            if user_id:
                item.is_liked = await forum_service.check_like_status(db, user_id, "comment", comment.id)
            else:
                item.is_liked = False
            
            items.append(item)
        
        return APIResponse(
            code=0,
            message="获取成功",
            data=CommentListResponse(
                items=items,
                total=total,
                page=page,
                page_size=page_size
            )
        )
    except Exception as e:
        logger.error(f"Get comments error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"获取失败: {str(e)}", data=None)


@router.post("/posts/{post_id}/like", response_model=APIResponse[dict])
async def toggle_post_like(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        is_liked = await forum_service.toggle_like(db, current_user.id, "post", post_id)
        return APIResponse(
            code=0,
            message="点赞成功" if is_liked else "取消点赞",
            data={"is_liked": is_liked, "post_id": post_id}
        )
    except Exception as e:
        logger.error(f"Toggle post like error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"操作失败: {str(e)}", data=None)


@router.post("/comments/{comment_id}/like", response_model=APIResponse[dict])
async def toggle_comment_like(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        is_liked = await forum_service.toggle_like(db, current_user.id, "comment", comment_id)
        return APIResponse(
            code=0,
            message="点赞成功" if is_liked else "取消点赞",
            data={"is_liked": is_liked, "comment_id": comment_id}
        )
    except Exception as e:
        logger.error(f"Toggle comment like error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"操作失败: {str(e)}", data=None)


@router.post("/posts/{post_id}/favorite", response_model=APIResponse[dict])
async def toggle_favorite(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        is_favorited = await forum_service.toggle_favorite(db, current_user.id, post_id)
        return APIResponse(
            code=0,
            message="收藏成功" if is_favorited else "取消收藏",
            data={"is_favorited": is_favorited, "post_id": post_id}
        )
    except Exception as e:
        logger.error(f"Toggle favorite error: {e}", exc_info=True)
        return APIResponse(code=50000, message=f"操作失败: {str(e)}", data=None)

