from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class CategoryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    icon: Optional[str] = None
    post_count: int
    sort_order: int
    
    class Config:
        from_attributes = True


class MediaCreate(BaseModel):
    media_type: str = Field(..., pattern="^(image|video)$")
    url: str
    thumbnail_url: Optional[str] = None
    file_size: Optional[int] = None
    width: Optional[int] = None
    height: Optional[int] = None
    duration: Optional[int] = None


class MediaResponse(BaseModel):
    id: int
    media_type: str
    url: str
    thumbnail_url: Optional[str] = None
    file_size: Optional[int] = None
    width: Optional[int] = None
    height: Optional[int] = None
    duration: Optional[int] = None
    sort_order: int
    
    class Config:
        from_attributes = True


class PostCreate(BaseModel):
    category_id: Optional[int] = None
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    content_type: str = Field(default="article", pattern="^(article|image|video|mixed)$")
    cover_image: Optional[str] = None
    tags: Optional[str] = None
    media: Optional[List[MediaCreate]] = None


class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    category_id: Optional[int] = None
    tags: Optional[str] = None
    cover_image: Optional[str] = None


class PostAuthor(BaseModel):
    id: int
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    
    class Config:
        from_attributes = True


class PostListItem(BaseModel):
    id: int
    title: str
    content: str
    content_type: str
    cover_image: Optional[str] = None
    tags: Optional[str] = None
    view_count: int
    like_count: int
    comment_count: int
    is_top: bool
    is_essence: bool
    is_hot: bool
    status: str
    author: PostAuthor
    category_id: Optional[int] = None
    published_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class PostDetailResponse(PostListItem):
    media: List[MediaResponse] = []
    is_liked: bool = False
    is_favorited: bool = False
    
    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)
    parent_id: Optional[int] = None
    root_id: Optional[int] = None
    reply_to_user_id: Optional[int] = None


class CommentAuthor(BaseModel):
    id: int
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    
    class Config:
        from_attributes = True


class CommentResponse(BaseModel):
    id: int
    post_id: int
    user_id: int
    author: CommentAuthor
    parent_id: Optional[int] = None
    root_id: Optional[int] = None
    reply_to_user_id: Optional[int] = None
    content: str
    like_count: int
    reply_count: int
    status: str
    is_liked: bool = False
    created_at: datetime
    
    class Config:
        from_attributes = True


class PostListQuery(BaseModel):
    category_id: Optional[int] = None
    keyword: Optional[str] = None
    sort_by: str = Field(default="latest", pattern="^(latest|hot|essence)$")
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class PostListResponse(BaseModel):
    items: List[PostListItem]
    total: int
    page: int
    page_size: int
    total_pages: int


class CommentListResponse(BaseModel):
    items: List[CommentResponse]
    total: int
    page: int
    page_size: int

