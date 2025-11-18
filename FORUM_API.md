# 论坛功能 API 接口文档

Base URL: `http://localhost:8000/api/v1/forum`

## 1. 获取分类列表
```http
GET /api/v1/forum/categories
```
**返回值：**
```json
{
  "code": 0,
  "message": "获取成功",
  "data": [
    {
      "id": 1,
      "name": "职场经验",
      "description": "分享职场心得和经验",
      "icon": "briefcase",
      "post_count": 125,
      "sort_order": 1
    }
  ]
}
```

## 2. 发布帖子
```http
POST /api/v1/forum/posts
Authorization: Bearer {token}

Request Body:
{
  "category_id": 1,
  "title": "如何写好简历？",
  "content": "分享一些简历撰写心得...",
  "content_type": "article",
  "cover_image": "https://cdn.example.com/cover.jpg",
  "tags": "简历,求职,技巧",
  "media": [
    {
      "media_type": "image",
      "url": "https://cdn.example.com/image1.jpg",
      "thumbnail_url": "https://cdn.example.com/thumb1.jpg",
      "width": 1920,
      "height": 1080
    }
  ]
}
```

## 3. 获取帖子列表
```http
GET /api/v1/forum/posts?category_id=1&sort_by=latest&page=1&page_size=20
```
**参数：**
- `category_id`: 分类ID（可选）
- `keyword`: 搜索关键词（可选）
- `sort_by`: 排序方式（latest/hot/essence）
- `page`: 页码（默认1）
- `page_size`: 每页数量（默认20）

## 4. 获取帖子详情
```http
GET /api/v1/forum/posts/{post_id}
```

## 5. 更新帖子
```http
PUT /api/v1/forum/posts/{post_id}
Authorization: Bearer {token}

Request Body:
{
  "title": "新标题",
  "content": "新内容"
}
```

## 6. 删除帖子
```http
DELETE /api/v1/forum/posts/{post_id}
Authorization: Bearer {token}
```

## 7. 发表评论
```http
POST /api/v1/forum/posts/{post_id}/comments
Authorization: Bearer {token}

Request Body:
{
  "content": "评论内容",
  "parent_id": null,
  "root_id": null,
  "reply_to_user_id": null
}
```

## 8. 获取评论列表
```http
GET /api/v1/forum/posts/{post_id}/comments?page=1&page_size=20
```

## 9. 点赞帖子
```http
POST /api/v1/forum/posts/{post_id}/like
Authorization: Bearer {token}
```

## 10. 点赞评论
```http
POST /api/v1/forum/comments/{comment_id}/like
Authorization: Bearer {token}
```

## 11. 收藏帖子
```http
POST /api/v1/forum/posts/{post_id}/favorite
Authorization: Bearer {token}
```

## 使用步骤

### 1. 执行SQL创建表
```bash
mysql -u root -p smart_text_assistant < FORUM_TABLES.sql
```

### 2. 重启应用
```bash
uvicorn app.main:app --reload
```

### 3. 访问API文档
```
http://localhost:8000/docs
```

## 完整测试流程

```bash
# 1. 登录
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"account":"user@example.com","password":"Password123"}'

# 2. 获取分类
curl http://localhost:8000/api/v1/forum/categories

# 3. 发布帖子
curl -X POST "http://localhost:8000/api/v1/forum/posts" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "category_id": 1,
    "title": "测试帖子",
    "content": "这是测试内容",
    "content_type": "article"
  }'

# 4. 获取帖子列表
curl "http://localhost:8000/api/v1/forum/posts?page=1&page_size=20"

# 5. 获取帖子详情
curl "http://localhost:8000/api/v1/forum/posts/1"

# 6. 发表评论
curl -X POST "http://localhost:8000/api/v1/forum/posts/1/comments" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content": "这是一条评论"}'

# 7. 点赞帖子
curl -X POST "http://localhost:8000/api/v1/forum/posts/1/like" \
  -H "Authorization: Bearer YOUR_TOKEN"

# 8. 收藏帖子
curl -X POST "http://localhost:8000/api/v1/forum/posts/1/favorite" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 数据库表
- `forum_categories` - 分类表
- `forum_posts` - 帖子表
- `forum_post_media` - 媒体文件表
- `forum_comments` - 评论表
- `forum_likes` - 点赞表
- `forum_favorites` - 收藏表

## 核心功能
✅ 分类管理
✅ 发布文章
✅ 上传图片（支持多图）
✅ 上传视频（支持多视频）
✅ 评论功能（支持嵌套回复）
✅ 点赞功能（帖子/评论）
✅ 收藏功能
✅ 置顶/精华/热门标记
✅ 浏览统计
✅ 全文搜索

## 文件列表
```
✅ FORUM_TABLES.sql                  # 数据库建表SQL
✅ FORUM_API.md                      # API接口文档

✅ app/models/forum_category.py      # 分类模型
✅ app/models/forum_post.py          # 帖子模型
✅ app/models/forum_post_media.py    # 媒体文件模型
✅ app/models/forum_comment.py       # 评论模型
✅ app/models/forum_like.py          # 点赞模型
✅ app/models/forum_favorite.py      # 收藏模型
✅ app/schemas/forum.py              # Forum Schemas
✅ app/services/forum_service.py     # Forum服务层
✅ app/api/v1/forum.py               # Forum API路由

✅ app/models/__init__.py            # 已更新
✅ app/models/user.py                # 已更新（新增关系）
✅ app/main.py                       # 已更新（注册路由）
```

