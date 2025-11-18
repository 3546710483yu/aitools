from datetime import datetime
from typing import Optional, List, Tuple
from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from loguru import logger

from app.models.forum_category import ForumCategory
from app.models.forum_post import ForumPost
from app.models.forum_post_media import ForumPostMedia
from app.models.forum_comment import ForumComment
from app.models.forum_like import ForumLike
from app.models.forum_favorite import ForumFavorite
from app.models.user import User


class ForumService:
    
    @staticmethod
    async def get_categories(db: AsyncSession) -> List[ForumCategory]:
        stmt = select(ForumCategory).where(ForumCategory.is_active == True).order_by(ForumCategory.sort_order)
        result = await db.execute(stmt)
        return result.scalars().all()
    
    @staticmethod
    async def create_post(
        db: AsyncSession,
        user_id: int,
        title: str,
        content: str,
        category_id: Optional[int],
        content_type: str,
        cover_image: Optional[str],
        tags: Optional[str],
        media_list: Optional[List[dict]],
        ip_address: Optional[str]
    ) -> ForumPost:
        post = ForumPost(
            user_id=user_id,
            category_id=category_id,
            title=title,
            content=content,
            content_type=content_type,
            cover_image=cover_image,
            tags=tags,
            status="published",
            published_at=datetime.now(),
            ip_address=ip_address
        )
        
        db.add(post)
        await db.flush()
        
        if media_list:
            for idx, media in enumerate(media_list):
                post_media = ForumPostMedia(
                    post_id=post.id,
                    media_type=media.get("media_type"),
                    url=media.get("url"),
                    thumbnail_url=media.get("thumbnail_url"),
                    file_size=media.get("file_size"),
                    width=media.get("width"),
                    height=media.get("height"),
                    duration=media.get("duration"),
                    sort_order=idx
                )
                db.add(post_media)
        
        if category_id:
            category = await db.get(ForumCategory, category_id)
            if category:
                category.post_count += 1
        
        await db.commit()
        await db.refresh(post)
        return post
    
    @staticmethod
    async def get_posts(
        db: AsyncSession,
        category_id: Optional[int],
        keyword: Optional[str],
        sort_by: str,
        page: int,
        page_size: int,
        user_id: Optional[int] = None
    ) -> Tuple[List[ForumPost], int]:
        stmt = select(ForumPost).where(ForumPost.status == "published")
        
        if category_id:
            stmt = stmt.where(ForumPost.category_id == category_id)
        
        if keyword:
            stmt = stmt.where(
                or_(
                    ForumPost.title.contains(keyword),
                    ForumPost.content.contains(keyword)
                )
            )
        
        if sort_by == "hot":
            stmt = stmt.order_by(desc(ForumPost.like_count), desc(ForumPost.view_count))
        elif sort_by == "essence":
            stmt = stmt.where(ForumPost.is_essence == True).order_by(desc(ForumPost.published_at))
        else:
            stmt = stmt.order_by(desc(ForumPost.is_top), desc(ForumPost.published_at))
        
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = await db.scalar(count_stmt)
        
        stmt = stmt.options(selectinload(ForumPost.user)).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        posts = result.scalars().all()
        
        return posts, total or 0
    
    @staticmethod
    async def get_post_detail(
        db: AsyncSession,
        post_id: int,
        user_id: Optional[int] = None
    ) -> Optional[ForumPost]:
        stmt = (
            select(ForumPost)
            .options(
                selectinload(ForumPost.user),
                selectinload(ForumPost.media),
                selectinload(ForumPost.category)
            )
            .where(ForumPost.id == post_id, ForumPost.status == "published")
        )
        result = await db.execute(stmt)
        post = result.scalar_one_or_none()
        
        if post:
            post.view_count += 1
            await db.commit()
        
        return post
    
    @staticmethod
    async def update_post(
        db: AsyncSession,
        post_id: int,
        user_id: int,
        **kwargs
    ) -> Optional[ForumPost]:
        post = await db.get(ForumPost, post_id)
        if not post or post.user_id != user_id:
            return None
        
        for key, value in kwargs.items():
            if value is not None and hasattr(post, key):
                setattr(post, key, value)
        
        await db.commit()
        await db.refresh(post)
        return post
    
    @staticmethod
    async def delete_post(db: AsyncSession, post_id: int, user_id: int) -> bool:
        post = await db.get(ForumPost, post_id)
        if not post or post.user_id != user_id:
            return False
        
        post.status = "deleted"
        post.deleted_at = datetime.now()
        await db.commit()
        return True
    
    @staticmethod
    async def create_comment(
        db: AsyncSession,
        post_id: int,
        user_id: int,
        content: str,
        parent_id: Optional[int],
        root_id: Optional[int],
        reply_to_user_id: Optional[int],
        ip_address: Optional[str]
    ) -> ForumComment:
        comment = ForumComment(
            post_id=post_id,
            user_id=user_id,
            parent_id=parent_id,
            root_id=root_id,
            reply_to_user_id=reply_to_user_id,
            content=content,
            status="published",
            ip_address=ip_address
        )
        
        db.add(comment)
        
        post = await db.get(ForumPost, post_id)
        if post:
            post.comment_count += 1
        
        if parent_id:
            parent_comment = await db.get(ForumComment, parent_id)
            if parent_comment:
                parent_comment.reply_count += 1
        
        await db.commit()
        await db.refresh(comment)
        return comment
    
    @staticmethod
    async def get_comments(
        db: AsyncSession,
        post_id: int,
        page: int,
        page_size: int,
        user_id: Optional[int] = None
    ) -> Tuple[List[ForumComment], int]:
        stmt = (
            select(ForumComment)
            .options(selectinload(ForumComment.user))
            .where(
                ForumComment.post_id == post_id,
                ForumComment.status == "published",
                ForumComment.parent_id == None
            )
            .order_by(desc(ForumComment.like_count), ForumComment.created_at)
        )
        
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = await db.scalar(count_stmt)
        
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(stmt)
        comments = result.scalars().all()
        
        return comments, total or 0
    
    @staticmethod
    async def toggle_like(
        db: AsyncSession,
        user_id: int,
        target_type: str,
        target_id: int
    ) -> bool:
        stmt = select(ForumLike).where(
            and_(
                ForumLike.user_id == user_id,
                ForumLike.target_type == target_type,
                ForumLike.target_id == target_id
            )
        )
        result = await db.execute(stmt)
        existing_like = result.scalar_one_or_none()
        
        if existing_like:
            await db.delete(existing_like)
            
            if target_type == "post":
                post = await db.get(ForumPost, target_id)
                if post:
                    post.like_count = max(0, post.like_count - 1)
            else:
                comment = await db.get(ForumComment, target_id)
                if comment:
                    comment.like_count = max(0, comment.like_count - 1)
            
            await db.commit()
            return False
        else:
            new_like = ForumLike(
                user_id=user_id,
                target_type=target_type,
                target_id=target_id
            )
            db.add(new_like)
            
            if target_type == "post":
                post = await db.get(ForumPost, target_id)
                if post:
                    post.like_count += 1
            else:
                comment = await db.get(ForumComment, target_id)
                if comment:
                    comment.like_count += 1
            
            await db.commit()
            return True
    
    @staticmethod
    async def check_like_status(
        db: AsyncSession,
        user_id: int,
        target_type: str,
        target_id: int
    ) -> bool:
        stmt = select(ForumLike).where(
            and_(
                ForumLike.user_id == user_id,
                ForumLike.target_type == target_type,
                ForumLike.target_id == target_id
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none() is not None
    
    @staticmethod
    async def toggle_favorite(
        db: AsyncSession,
        user_id: int,
        post_id: int
    ) -> bool:
        stmt = select(ForumFavorite).where(
            and_(
                ForumFavorite.user_id == user_id,
                ForumFavorite.post_id == post_id
            )
        )
        result = await db.execute(stmt)
        existing_favorite = result.scalar_one_or_none()
        
        if existing_favorite:
            await db.delete(existing_favorite)
            await db.commit()
            return False
        else:
            new_favorite = ForumFavorite(
                user_id=user_id,
                post_id=post_id
            )
            db.add(new_favorite)
            await db.commit()
            return True
    
    @staticmethod
    async def check_favorite_status(
        db: AsyncSession,
        user_id: int,
        post_id: int
    ) -> bool:
        stmt = select(ForumFavorite).where(
            and_(
                ForumFavorite.user_id == user_id,
                ForumFavorite.post_id == post_id
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none() is not None


forum_service = ForumService()

