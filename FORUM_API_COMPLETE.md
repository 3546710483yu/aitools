# 论坛功能完整API文档

Base URL: `http://localhost:8000/api/v1/forum`

---

## 1️⃣ 获取分类列表

### 接口信息
- **路径**: `GET /api/v1/forum/categories`
- **认证**: 无需认证

### 请求参数
无

### 返回值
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
    },
    {
      "id": 2,
      "name": "简历技巧",
      "description": "简历撰写和优化技巧",
      "icon": "file-text",
      "post_count": 89,
      "sort_order": 2
    }
  ]
}
```

---

## 2️⃣ 发布帖子

### 接口信息
- **路径**: `POST /api/v1/forum/posts`
- **认证**: 需要Bearer Token

### 请求头
```
Authorization: Bearer {access_token}
Content-Type: application/json
```

### 请求体
```json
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
      "file_size": 1024000,
      "width": 1920,
      "height": 1080
    },
    {
      "media_type": "video",
      "url": "https://cdn.example.com/video1.mp4",
      "thumbnail_url": "https://cdn.example.com/video_thumb.jpg",
      "file_size": 10240000,
      "width": 1920,
      "height": 1080,
      "duration": 120
    }
  ]
}
```

**字段说明：**
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| category_id | int | 否 | 分类ID |
| title | string | 是 | 标题（1-200字符） |
| content | string | 是 | 内容（至少1字符） |
| content_type | string | 否 | 内容类型：article/image/video/mixed（默认article） |
| cover_image | string | 否 | 封面图URL |
| tags | string | 否 | 标签（逗号分隔） |
| media | array | 否 | 媒体文件列表 |

**media数组元素：**
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| media_type | string | 是 | 媒体类型：image/video |
| url | string | 是 | 文件URL |
| thumbnail_url | string | 否 | 缩略图URL |
| file_size | int | 否 | 文件大小（字节） |
| width | int | 否 | 宽度 |
| height | int | 否 | 高度 |
| duration | int | 否 | 视频时长（秒） |

### 返回值
```json
{
  "code": 0,
  "message": "发布成功",
  "data": {
    "id": 1,
    "title": "如何写好简历？",
    "content": "分享一些简历撰写心得...",
    "content_type": "article",
    "cover_image": "https://cdn.example.com/cover.jpg",
    "tags": "简历,求职,技巧",
    "view_count": 0,
    "like_count": 0,
    "comment_count": 0,
    "is_top": false,
    "is_essence": false,
    "is_hot": false,
    "status": "published",
    "author": {
      "id": 5,
      "nickname": "张三",
      "avatar_url": "https://cdn.example.com/avatar.jpg"
    },
    "category_id": 1,
    "published_at": "2025-11-03T10:30:00",
    "created_at": "2025-11-03T10:30:00",
    "media": [
      {
        "id": 1,
        "media_type": "image",
        "url": "https://cdn.example.com/image1.jpg",
        "thumbnail_url": "https://cdn.example.com/thumb1.jpg",
        "file_size": 1024000,
        "width": 1920,
        "height": 1080,
        "duration": null,
        "sort_order": 0
      }
    ],
    "is_liked": false,
    "is_favorited": false
  }
}
```

---

## 3️⃣ 获取帖子列表

### 接口信息
- **路径**: `GET /api/v1/forum/posts`
- **认证**: 无需认证（登录后可显示点赞/收藏状态）

### 请求参数（Query）
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| category_id | int | 否 | 分类ID |
| keyword | string | 否 | 搜索关键词 |
| sort_by | string | 否 | 排序方式：latest（最新，默认）/hot（热门）/essence（精华） |
| page | int | 否 | 页码（默认1） |
| page_size | int | 否 | 每页数量（默认20，最大100） |

### 返回值
```json
{
  "code": 0,
  "message": "获取成功",
  "data": {
    "items": [
      {
        "id": 1,
        "title": "如何写好简历？",
        "content": "分享一些简历撰写心得...",
        "content_type": "article",
        "cover_image": "https://cdn.example.com/cover.jpg",
        "tags": "简历,求职,技巧",
        "view_count": 158,
        "like_count": 23,
        "comment_count": 12,
        "is_top": false,
        "is_essence": true,
        "is_hot": false,
        "status": "published",
        "author": {
          "id": 5,
          "nickname": "张三",
          "avatar_url": "https://cdn.example.com/avatar.jpg"
        },
        "category_id": 1,
        "published_at": "2025-11-03T10:30:00",
        "created_at": "2025-11-03T10:30:00"
      }
    ],
    "total": 125,
    "page": 1,
    "page_size": 20,
    "total_pages": 7
  }
}
```

---

## 4️⃣ 获取帖子详情

### 接口信息
- **路径**: `GET /api/v1/forum/posts/{post_id}`
- **认证**: 无需认证（登录后可显示点赞/收藏状态）

### 路径参数
| 参数 | 类型 | 说明 |
|------|------|------|
| post_id | int | 帖子ID |

### 返回值
```json
{
  "code": 0,
  "message": "获取成功",
  "data": {
    "id": 1,
    "title": "如何写好简历？",
    "content": "分享一些简历撰写心得...",
    "content_type": "mixed",
    "cover_image": "https://cdn.example.com/cover.jpg",
    "tags": "简历,求职,技巧",
    "view_count": 159,
    "like_count": 23,
    "comment_count": 12,
    "is_top": false,
    "is_essence": true,
    "is_hot": false,
    "status": "published",
    "author": {
      "id": 5,
      "nickname": "张三",
      "avatar_url": "https://cdn.example.com/avatar.jpg"
    },
    "category_id": 1,
    "published_at": "2025-11-03T10:30:00",
    "created_at": "2025-11-03T10:30:00",
    "media": [
      {
        "id": 1,
        "media_type": "image",
        "url": "https://cdn.example.com/image1.jpg",
        "thumbnail_url": "https://cdn.example.com/thumb1.jpg",
        "file_size": 1024000,
        "width": 1920,
        "height": 1080,
        "duration": null,
        "sort_order": 0
      },
      {
        "id": 2,
        "media_type": "video",
        "url": "https://cdn.example.com/video1.mp4",
        "thumbnail_url": "https://cdn.example.com/video_thumb.jpg",
        "file_size": 10240000,
        "width": 1920,
        "height": 1080,
        "duration": 120,
        "sort_order": 1
      }
    ],
    "is_liked": true,
    "is_favorited": false
  }
}
```

**错误响应：**
```json
{
  "code": 40401,
  "message": "帖子不存在",
  "data": null
}
```

---

## 5️⃣ 更新帖子

### 接口信息
- **路径**: `PUT /api/v1/forum/posts/{post_id}`
- **认证**: 需要Bearer Token（只能修改自己的帖子）

### 请求头
```
Authorization: Bearer {access_token}
Content-Type: application/json
```

### 路径参数
| 参数 | 类型 | 说明 |
|------|------|------|
| post_id | int | 帖子ID |

### 请求体
```json
{
  "title": "新标题",
  "content": "更新后的内容",
  "category_id": 2,
  "tags": "新标签1,新标签2",
  "cover_image": "https://cdn.example.com/new_cover.jpg"
}
```

**字段说明：**（所有字段都是可选的，只更新提供的字段）
| 字段 | 类型 | 说明 |
|------|------|------|
| title | string | 新标题（1-200字符） |
| content | string | 新内容 |
| category_id | int | 新分类ID |
| tags | string | 新标签 |
| cover_image | string | 新封面图 |

### 返回值
```json
{
  "code": 0,
  "message": "更新成功",
  "data": {
    "id": 1,
    "title": "新标题",
    "content": "更新后的内容",
    ...
  }
}
```

**错误响应：**
```json
{
  "code": 40401,
  "message": "帖子不存在或无权限",
  "data": null
}
```

---

## 6️⃣ 删除帖子

### 接口信息
- **路径**: `DELETE /api/v1/forum/posts/{post_id}`
- **认证**: 需要Bearer Token（只能删除自己的帖子）

### 请求头
```
Authorization: Bearer {access_token}
```

### 路径参数
| 参数 | 类型 | 说明 |
|------|------|------|
| post_id | int | 帖子ID |

### 返回值
```json
{
  "code": 0,
  "message": "删除成功",
  "data": {
    "post_id": 1
  }
}
```

---

## 7️⃣ 发表评论

### 接口信息
- **路径**: `POST /api/v1/forum/posts/{post_id}/comments`
- **认证**: 需要Bearer Token

### 请求头
```
Authorization: Bearer {access_token}
Content-Type: application/json
```

### 路径参数
| 参数 | 类型 | 说明 |
|------|------|------|
| post_id | int | 帖子ID |

### 请求体
```json
{
  "content": "这是一条评论内容",
  "parent_id": null,
  "root_id": null,
  "reply_to_user_id": null
}
```

**字段说明：**
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| content | string | 是 | 评论内容（1-5000字符） |
| parent_id | int | 否 | 父评论ID（回复评论时填写） |
| root_id | int | 否 | 根评论ID（多层回复时填写） |
| reply_to_user_id | int | 否 | 被回复的用户ID |

**场景示例：**
1. **直接评论帖子**：所有字段都为null
2. **回复一级评论**：parent_id=评论ID，root_id=评论ID，reply_to_user_id=评论者ID
3. **回复二级评论**：parent_id=二级评论ID，root_id=一级评论ID，reply_to_user_id=二级评论者ID

### 返回值
```json
{
  "code": 0,
  "message": "评论成功",
  "data": {
    "id": 1,
    "post_id": 1,
    "user_id": 5,
    "author": {
      "id": 5,
      "nickname": "张三",
      "avatar_url": "https://cdn.example.com/avatar.jpg"
    },
    "parent_id": null,
    "root_id": null,
    "reply_to_user_id": null,
    "content": "这是一条评论内容",
    "like_count": 0,
    "reply_count": 0,
    "status": "published",
    "is_liked": false,
    "created_at": "2025-11-03T11:00:00"
  }
}
```

---

## 8️⃣ 获取评论列表

### 接口信息
- **路径**: `GET /api/v1/forum/posts/{post_id}/comments`
- **认证**: 无需认证（登录后可显示点赞状态）

### 路径参数
| 参数 | 类型 | 说明 |
|------|------|------|
| post_id | int | 帖子ID |

### 请求参数（Query）
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码（默认1） |
| page_size | int | 否 | 每页数量（默认20） |

### 返回值
```json
{
  "code": 0,
  "message": "获取成功",
  "data": {
    "items": [
      {
        "id": 1,
        "post_id": 1,
        "user_id": 5,
        "author": {
          "id": 5,
          "nickname": "张三",
          "avatar_url": "https://cdn.example.com/avatar.jpg"
        },
        "parent_id": null,
        "root_id": null,
        "reply_to_user_id": null,
        "content": "这是一条评论内容",
        "like_count": 15,
        "reply_count": 3,
        "status": "published",
        "is_liked": true,
        "created_at": "2025-11-03T11:00:00"
      }
    ],
    "total": 12,
    "page": 1,
    "page_size": 20
  }
}
```

---

## 9️⃣ 点赞帖子

### 接口信息
- **路径**: `POST /api/v1/forum/posts/{post_id}/like`
- **认证**: 需要Bearer Token

### 请求头
```
Authorization: Bearer {access_token}
```

### 路径参数
| 参数 | 类型 | 说明 |
|------|------|------|
| post_id | int | 帖子ID |

### 返回值

**点赞成功：**
```json
{
  "code": 0,
  "message": "点赞成功",
  "data": {
    "is_liked": true,
    "post_id": 1
  }
}
```

**取消点赞：**
```json
{
  "code": 0,
  "message": "取消点赞",
  "data": {
    "is_liked": false,
    "post_id": 1
  }
}
```

---

## 🔟 点赞评论

### 接口信息
- **路径**: `POST /api/v1/forum/comments/{comment_id}/like`
- **认证**: 需要Bearer Token

### 请求头
```
Authorization: Bearer {access_token}
```

### 路径参数
| 参数 | 类型 | 说明 |
|------|------|------|
| comment_id | int | 评论ID |

### 返回值

**点赞成功：**
```json
{
  "code": 0,
  "message": "点赞成功",
  "data": {
    "is_liked": true,
    "comment_id": 1
  }
}
```

**取消点赞：**
```json
{
  "code": 0,
  "message": "取消点赞",
  "data": {
    "is_liked": false,
    "comment_id": 1
  }
}
```

---

## 1️⃣1️⃣ 收藏帖子

### 接口信息
- **路径**: `POST /api/v1/forum/posts/{post_id}/favorite`
- **认证**: 需要Bearer Token

### 请求头
```
Authorization: Bearer {access_token}
```

### 路径参数
| 参数 | 类型 | 说明 |
|------|------|------|
| post_id | int | 帖子ID |

### 返回值

**收藏成功：**
```json
{
  "code": 0,
  "message": "收藏成功",
  "data": {
    "is_favorited": true,
    "post_id": 1
  }
}
```

**取消收藏：**
```json
{
  "code": 0,
  "message": "取消收藏",
  "data": {
    "is_favorited": false,
    "post_id": 1
  }
}
```

---

## 统一错误码

| 错误码 | 说明 |
|--------|------|
| 0 | 成功 |
| 40401 | 资源不存在或无权限 |
| 40101 | 未登录或令牌无效 |
| 50000 | 服务器内部错误 |

---

## 完整测试流程

```bash
# 1. 登录获取token
TOKEN=$(curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"account":"user@example.com","password":"Password123"}' \
  | jq -r '.data.access_token')

# 2. 获取分类列表
curl "http://localhost:8000/api/v1/forum/categories"

# 3. 发布帖子
curl -X POST "http://localhost:8000/api/v1/forum/posts" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "category_id": 1,
    "title": "测试帖子",
    "content": "这是测试内容",
    "content_type": "article",
    "tags": "测试,示例"
  }'

# 4. 获取帖子列表
curl "http://localhost:8000/api/v1/forum/posts?page=1&page_size=10&sort_by=latest"

# 5. 获取帖子详情
curl "http://localhost:8000/api/v1/forum/posts/1"

# 6. 更新帖子
curl -X PUT "http://localhost:8000/api/v1/forum/posts/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "更新后的标题"}'

# 7. 发表评论
curl -X POST "http://localhost:8000/api/v1/forum/posts/1/comments" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content": "这是一条评论"}'

# 8. 获取评论列表
curl "http://localhost:8000/api/v1/forum/posts/1/comments?page=1&page_size=20"

# 9. 点赞帖子
curl -X POST "http://localhost:8000/api/v1/forum/posts/1/like" \
  -H "Authorization: Bearer $TOKEN"

# 10. 点赞评论
curl -X POST "http://localhost:8000/api/v1/forum/comments/1/like" \
  -H "Authorization: Bearer $TOKEN"

# 11. 收藏帖子
curl -X POST "http://localhost:8000/api/v1/forum/posts/1/favorite" \
  -H "Authorization: Bearer $TOKEN"

# 12. 删除帖子
curl -X DELETE "http://localhost:8000/api/v1/forum/posts/1" \
  -H "Authorization: Bearer $TOKEN"
```

---

## API接口汇总表

| # | 接口名称 | 方法 | 路径 | 认证 |
|---|---------|------|------|------|
| 1 | 获取分类列表 | GET | /forum/categories | ❌ |
| 2 | 发布帖子 | POST | /forum/posts | ✅ |
| 3 | 获取帖子列表 | GET | /forum/posts | ❌ |
| 4 | 获取帖子详情 | GET | /forum/posts/{post_id} | ❌ |
| 5 | 更新帖子 | PUT | /forum/posts/{post_id} | ✅ |
| 6 | 删除帖子 | DELETE | /forum/posts/{post_id} | ✅ |
| 7 | 发表评论 | POST | /forum/posts/{post_id}/comments | ✅ |
| 8 | 获取评论列表 | GET | /forum/posts/{post_id}/comments | ❌ |
| 9 | 点赞帖子 | POST | /forum/posts/{post_id}/like | ✅ |
| 10 | 点赞评论 | POST | /forum/comments/{comment_id}/like | ✅ |
| 11 | 收藏帖子 | POST | /forum/posts/{post_id}/favorite | ✅ |

