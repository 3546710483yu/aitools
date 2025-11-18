 # AI智能助手平台 - 完整API文档

## 概述

本项目是一个基于FastAPI开发的AI智能助手平台，提供全面的AI功能服务。本文档包含所有已完成的API接口、请求参数和响应格式。

## 目录

1. [认证接口](#认证接口)
2. [用户管理接口](#用户管理接口)
3. [AI对话接口](#ai对话接口)
4. [AI媒体生成接口](#ai媒体生成接口)
5. [邮件生成接口](#邮件生成接口)
6. [文档摘要接口](#文档摘要接口)
7. [简历优化接口](#简历优化接口)
8. [历史记录接口](#历史记录接口)
9. [写作助手接口](#写作助手接口)
10. [VIP会员接口](#vip会员接口)
11. [论坛接口](#论坛接口)
12. [验证码接口](#验证码接口)
13. [系统配置接口](#系统配置接口)
14. [后台管理接口](#后台管理接口)

---

## 认证接口

### 1. 用户注册

**接口**: `POST /api/v1/auth/register`

**请求体**:
```json
{
  "phone": "13812345678",
  "email": "user@example.com",
  "password": "password123",
  "nickname": "用户名",
  "verification_code": "123456"
}
```

**响应**:
```json
{
  "code": 0,
  "message": "注册成功",
  "data": {
    "user_id": 1,
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "token_type": "Bearer",
    "expires_in": 3600
  }
}
```

### 2. 用户登录

**接口**: `POST /api/v1/auth/login`

**请求体**:
```json
{
  "account": "13812345678",
  "password": "password123",
  "remember_me": false
}
```

**响应**:
```json
{
  "code": 0,
  "message": "登录成功",
  "data": {
    "user_id": 1,
    "nickname": "用户名",
    "avatar_url": "https://cdn.example.com/avatar.jpg",
    "user_type": "free",
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh_token": null,
    "token_type": "Bearer",
    "expires_in": 3600
  }
}
```

### 3. 刷新令牌

**接口**: `POST /api/v1/auth/refresh`

**状态**: 未实现

### 4. 用户登出

**接口**: `POST /api/v1/auth/logout`

**状态**: 未实现

---

## 用户管理接口

### 1. 获取用户资料

**接口**: `GET /api/v1/user/profile`

**认证**: 需要JWT令牌

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "phone": "138****0001",
    "email": "u***@example.com",
    "nickname": "用户名",
    "avatar_url": "https://cdn.example.com/avatar.jpg",
    "user_type": "free",
    "created_at": "2023-12-01 10:00:00",
    "quota": {
      "daily_limit": 50,
      "daily_used": 10,
      "monthly_limit": 1000,
      "monthly_used": 150
    }
  }
}
```

### 2. 更新用户资料

**接口**: `PUT /api/v1/user/profile`

**请求体**:
```json
{
  "nickname": "新昵称",
  "avatar_url": "https://cdn.example.com/new-avatar.jpg"
}
```

### 3. 上传头像

**接口**: `POST /api/v1/user/avatar`

**请求体**: FormData
- `file`: 图片文件（最大2MB）

**响应**:
```json
{
  "code": 0,
  "message": "上传成功",
  "data": {
    "avatar_url": "https://cdn.example.com/avatars/user_1_1704067200.jpg"
  }
}
```

### 4. 获取用户统计

**接口**: `GET /api/v1/user/stats`

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "total_requests": 1000,
    "today_requests": 50,
    "this_month_requests": 300,
    "most_used_feature": "chat",
    "feature_usage": {
      "chat": 500,
      "email": 300,
      "resume": 200
    },
    "recent_activity": [
      {
        "type": "chat",
        "title": "AI对话记录",
        "created_at": "2023-12-15 14:30:00"
      }
    ]
  }
}
```

### 5. 修改密码

**接口**: `PUT /api/v1/user/password`

**请求体**:
```json
{
  "old_password": "oldpassword123",
  "new_password": "newpassword123"
}
```

### 6. 获取配额信息

**接口**: `GET /api/v1/user/quota`

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "quota": {
      "daily_limit": 50,
      "daily_used": 10,
      "monthly_limit": 1000,
      "monthly_used": 150
    },
    "tips": "配额充足，感谢使用"
  }
}
```

---

## AI对话接口

### 1. 创建会话

**接口**: `POST /api/v1/chat/sessions`

**请求体**:
```json
{
  "title": "新对话",
  "system_prompt": "你是一个专业的AI助手"
}
```

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "session_id": 1,
    "title": "新对话",
    "ai_model": "deepseek-chat",
    "ai_provider": "deepseek",
    "created_at": "2023-12-15 10:00:00"
  }
}
```

### 2. 发送消息

**接口**: `POST /api/v1/chat/sessions/{session_id}/messages`

**请求体**:
```json
{
  "content": "你好，请介绍一下你自己"
}
```

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "message_id": 1,
    "role": "assistant",
    "content": "你好！我是AI助手...",
    "tokens": 150,
    "processing_time": 1200,
    "created_at": "2023-12-15 10:00:05"
  }
}
```

### 3. 获取会话列表

**接口**: `GET /api/v1/chat/sessions`

**查询参数**:
- `page`: 页码（默认1）
- `page_size`: 每页数量（默认20）

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "total": 10,
    "page": 1,
    "page_size": 20,
    "total_pages": 1,
    "items": [
      {
        "session_id": 1,
        "title": "新对话",
        "ai_model": "deepseek-chat",
        "message_count": 5,
        "last_message": "你好！我是AI助手...",
        "created_at": "2023-12-15 10:00:00",
        "updated_at": "2023-12-15 10:05:00"
      }
    ]
  }
}
```

### 4. 获取会话详情

**接口**: `GET /api/v1/chat/sessions/{session_id}`

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "session_id": 1,
    "title": "新对话",
    "ai_model": "deepseek-chat",
    "ai_provider": "deepseek",
    "message_count": 5,
    "total_tokens": 1000,
    "messages": [
      {
        "id": 1,
        "role": "user",
        "content": "你好",
        "tokens": 1,
        "processing_time": null,
        "created_at": "2023-12-15 10:00:00"
      },
      {
        "id": 2,
        "role": "assistant",
        "content": "你好！我是AI助手",
        "tokens": 10,
        "processing_time": 800,
        "created_at": "2023-12-15 10:00:05"
      }
    ],
    "created_at": "2023-12-15 10:00:00",
    "updated_at": "2023-12-15 10:05:00"
  }
}
```

### 5. 更新会话

**接口**: `PUT /api/v1/chat/sessions/{session_id}`

**请求体**:
```json
{
  "title": "更新的对话标题"
}
```

### 6. 删除会话

**接口**: `DELETE /api/v1/chat/sessions/{session_id}`

### 7. 清空会话消息

**接口**: `DELETE /api/v1/chat/sessions/{session_id}/messages`

**响应**:
```json
{
  "code": 0,
  "message": "清空成功",
  "data": {
    "session_id": 1,
    "deleted_count": 10
  }
}
```

---

## AI媒体生成接口

### 1. 生成图片

**接口**: `POST /api/v1/ai-media/images/generate`

**请求体**:
```json
{
  "prompt": "一只可爱的小猫在花园里玩耍",
  "style": "anime",
  "model": "flux-dev",
  "width": 1024,
  "height": 1024,
  "count": 1
}
```

**响应**:
```json
{
  "code": 200,
  "message": "图片生成任务已提交",
  "data": {
    "id": 1,
    "user_id": 1,
    "prompt": "一只可爱的小猫在花园里玩耍",
    "style": "anime",
    "model": "flux-dev",
    "width": 1024,
    "height": 1024,
    "count": 1,
    "status": "pending",
    "created_at": "2023-12-15 10:00:00"
  }
}
```

### 2. 获取图片生成状态

**接口**: `GET /api/v1/ai-media/images/{task_id}`

**响应**:
```json
{
  "code": 200,
  "message": "图片生成任务状态",
  "data": {
    "id": 1,
    "status": "completed",
    "output_urls": [
      "https://cdn.example.com/generated/image1.jpg",
      "https://cdn.example.com/generated/image2.jpg"
    ],
    "error_message": null
  }
}
```

### 3. 生成视频

**接口**: `POST /api/v1/ai-media/videos/generate`

**请求体**:
```json
{
  "prompt": "一只在宇宙中跳舞的宇航员，未来科技感",
  "style": "cinematic",
  "duration_seconds": 5,
  "frame_rate": 30,
  "model": "gen-2"
}
```

**响应**:
```json
{
  "code": 200,
  "message": "视频生成任务已提交",
  "data": {
    "id": 1,
    "user_id": 1,
    "prompt": "一只在宇宙中跳舞的宇航员，未来科技感",
    "style": "cinematic",
    "duration_seconds": 5,
    "frame_rate": 30,
    "model": "gen-2",
    "status": "pending",
    "created_at": "2023-12-15 10:00:00"
  }
}
```

### 4. 获取视频生成状态

**接口**: `GET /api/v1/ai-media/videos/{task_id}`

**响应**:
```json
{
  "code": 200,
  "message": "视频生成任务状态",
  "data": {
    "id": 1,
    "status": "completed",
    "output_url": "https://cdn.example.com/generated/video1.mp4",
    "preview_image_url": "https://cdn.example.com/generated/preview1.jpg",
    "error_message": null
  }
}
```

---

## 邮件生成接口

### 1. 获取邮件场景

**接口**: `GET /api/v1/email/scenes`

**响应**:
```json
{
  "code": 0,
  "message": "获取成功",
  "data": [
    {
      "id": 1,
      "name": "商务邮件",
      "description": "正式商务沟通邮件",
      "category": "business",
      "fields": [
        {
          "name": "recipient",
          "label": "收件人",
          "type": "text",
          "required": true
        }
      ]
    }
  ]
}
```

### 2. 生成邮件

**接口**: `POST /api/v1/email/generate`

**请求体**:
```json
{
  "scene_id": 1,
  "language": "zh-CN",
  "tone": "professional",
  "fields": {
    "recipient": "张经理",
    "purpose": "项目合作",
    "content": "我想与贵公司讨论合作事宜"
  }
}
```

**响应**:
```json
{
  "code": 0,
  "message": "邮件生成成功",
  "data": {
    "subject": "关于项目合作的邮件",
    "content": "尊敬的张经理：\n\n您好！\n\n我是...",
    "language": "zh-CN",
    "tone": "professional",
    "word_count": 250,
    "processing_time": 1500
  }
}
```

### 3. 优化邮件

**接口**: `POST /api/v1/email/optimize`

**请求体**:
```json
{
  "content": "原来的邮件内容...",
  "optimization_type": "tone",
  "target_tone": "more_formal"
}
```

### 4. 调整语气

**接口**: `POST /api/v1/email/adjust-tone`

**请求体**:
```json
{
  "content": "邮件内容...",
  "current_tone": "casual",
  "target_tone": "professional"
}
```

### 5. 获取邮件统计

**接口**: `GET /api/v1/email/statistics`

---

## 文档摘要接口

### 1. 解析文档文本

**接口**: `POST /api/v1/summary/parse-document`

**请求体**:
```json
{
  "content": "这是要解析的文档内容...",
  "content_type": "text/plain"
}
```

**响应**:
```json
{
  "code": 0,
  "message": "文档解析成功",
  "data": {
    "content": "解析后的文本内容",
    "statistics": {
      "word_count": 1500,
      "sentence_count": 45,
      "paragraph_count": 12,
      "language": "zh-CN"
    },
    "hash": "abc123..."
  }
}
```

### 2. 生成摘要

**接口**: `POST /api/v1/summary/generate`

**请求体**:
```json
{
  "document_hash": "abc123...",
  "summary_type": "extractive",
  "summary_length": "medium",
  "focus_points": ["主要观点", "关键数据"]
}
```

**响应**:
```json
{
  "code": 0,
  "message": "摘要生成成功",
  "data": {
    "summary": {
      "title": "文档摘要",
      "content": "这是生成的摘要内容...",
      "summary_type": "extractive",
      "compression_ratio": 0.3,
      "word_count": 450
    },
    "statistics": {
      "processing_time": 2000,
      "model_used": "deepseek-chat"
    }
  }
}
```

### 3. 提取句子

**接口**: `POST /api/v1/summary/extract-sentences`

**请求体**:
```json
{
  "document_hash": "abc123...",
  "criteria": "包含关键词'重要'",
  "max_sentences": 10
}
```

### 4. 提取关键词

**接口**: `POST /api/v1/summary/extract-keywords`

**请求体**:
```json
{
  "document_hash": "abc123...",
  "max_keywords": 20,
  "algorithm": "tfidf"
}
```

### 5. 获取词云数据

**接口**: `GET /api/v1/summary/wordcloud/{document_hash}`

### 6. 解析URL内容

**接口**: `POST /api/v1/summary/fetch-url`

**请求体**:
```json
{
  "url": "https://example.com/article",
  "include_images": false
}
```

---

## 简历优化接口

### 1. 解析职位描述

**接口**: `POST /api/v1/resume/parse-jd`

**请求体**:
```json
{
  "content": "职位描述内容...",
  "source_type": "text"
}
```

**响应**:
```json
{
  "code": 0,
  "message": "职位描述解析成功",
  "data": {
    "job_info": {
      "title": "软件工程师",
      "company": "ABC公司",
      "location": "北京",
      "salary_range": "15k-25k"
    },
    "requirements": {
      "education": "本科及以上",
      "experience": "3年以上",
      "skills": ["Python", "Java", "SQL"],
      "certifications": []
    },
    "statistics": {
      "word_count": 800,
      "key_skills_count": 12
    }
  }
}
```

### 2. 获取JD列表

**接口**: `GET /api/v1/resume/jd-list`

**查询参数**:
- `page`: 页码
- `page_size`: 每页数量
- `search`: 搜索关键词

### 3. 简历匹配分析

**接口**: `POST /api/v1/resume/match`

**请求体**:
```json
{
  "jd_id": 1,
  "resume_content": "简历内容...",
  "match_type": "comprehensive"
}
```

**响应**:
```json
{
  "code": 0,
  "message": "简历匹配分析完成",
  "data": {
    "overall_score": 85,
    "matched_items": [
      {
        "requirement": "Python经验",
        "matched_content": "熟练使用Python开发",
        "score": 95,
        "locations": ["工作经验"]
      }
    ],
    "missing_items": [
      {
        "requirement": "AWS经验",
        "suggestion": "建议补充AWS相关经验"
      }
    ],
    "optimization_suggestions": [
      {
        "category": "技能",
        "suggestion": "添加Docker相关经验",
        "priority": "high"
      }
    ],
    "statistics": {
      "skill_match_rate": 0.8,
      "experience_match_rate": 0.7
    }
  }
}
```

### 4. 简历重写优化

**接口**: `POST /api/v1/resume/rewrite`

**请求体**:
```json
{
  "jd_id": 1,
  "resume_content": "原始简历内容...",
  "optimization_focus": ["skills", "experience"],
  "target_industry": "互联网"
}
```

### 5. 简历导出

**接口**: `POST /api/v1/resume/export`

**请求体**:
```json
{
  "resume_content": "简历内容...",
  "format": "pdf",
  "template": "modern"
}
```

### 6. 解析简历文件

**接口**: `POST /api/v1/resume/parse-file`

**请求体**: FormData
- `file`: 简历文件

---

## 历史记录接口

### 1. 获取历史记录列表

**接口**: `GET /api/v1/history`

**查询参数**:
- `type`: 类型筛选
- `is_starred`: 只看收藏
- `page`: 页码
- `page_size`: 每页数量
- `sort`: 排序字段
- `order`: 排序方向

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5,
    "items": [
      {
        "id": 1,
        "type": "chat",
        "title": "AI对话记录",
        "input_text": "用户输入...",
        "output_text": "AI回复...",
        "is_starred": false,
        "created_at": "2023-12-15 10:00:00",
        "updated_at": "2023-12-15 10:00:00"
      }
    ]
  }
}
```

### 2. 获取历史记录详情

**接口**: `GET /api/v1/history/{history_id}`

### 3. 收藏/取消收藏

**接口**: `POST /api/v1/history/{history_id}/star`

**请求体**:
```json
{
  "is_starred": true
}
```

### 4. 搜索历史记录

**接口**: `GET /api/v1/history/search`

**查询参数**:
- `query`: 搜索关键词
- `type`: 类型筛选

### 5. 导出历史记录

**接口**: `POST /api/v1/history/export`

**请求体**:
```json
{
  "history_ids": [1, 2, 3],
  "format": "json"
}
```

### 6. 批量删除

**接口**: `POST /api/v1/history/batch-delete`

**请求体**:
```json
{
  "history_ids": [1, 2, 3]
}
```

### 7. 删除单个记录

**接口**: `DELETE /api/v1/history/{history_id}`

---

## 写作助手接口

### 1. 论文助手

**接口**: `POST /api/v1/writing-assistant/paper-assistant`

**请求体**:
```json
{
  "topic": "人工智能的发展",
  "requirements": "需要包含历史、现状和未来展望",
  "word_count": 2000
}
```

### 2. 去除AI痕迹

**接口**: `POST /api/v1/writing-assistant/remove-ai-traces`

**请求体**:
```json
{
  "content": "AI生成的文本内容...",
  "target_style": "academic"
}
```

### 3. 文章改写

**接口**: `POST /api/v1/writing-assistant/article-rewrite`

**请求体**:
```json
{
  "content": "原文内容...",
  "rewrite_type": "paraphrase",
  "target_audience": "general"
}
```

### 4. 找词助手

**接口**: `POST /api/v1/writing-assistant/find-words`

**请求体**:
```json
{
  "context": "写作上下文...",
  "word_type": "adjective",
  "theme": "positive"
}
```

### 5. 内容扩写

**接口**: `POST /api/v1/writing-assistant/elaboration`

**请求体**:
```json
{
  "content": "简短内容...",
  "expansion_type": "detail",
  "target_length": 500
}
```

### 6. 工作总结

**接口**: `POST /api/v1/writing-assistant/work-summary`

**请求体**:
```json
{
  "achievements": ["完成项目A", "优化系统性能"],
  "challenges": ["技术难点", "时间压力"],
  "learnings": ["新技术应用", "团队协作"]
}
```

### 7. 续写助手

**接口**: `POST /api/v1/writing-assistant/continue-writing`

**请求体**:
```json
{
  "content": "现有内容...",
  "continuation_type": "story",
  "word_count": 300
}
```

### 8. 自定义摘要

**接口**: `POST /api/v1/writing-assistant/custom-summary`

**请求体**:
```json
{
  "content": "原文内容...",
  "summary_focus": "key_points",
  "max_length": 200
}
```

### 9. 获取模板列表

**接口**: `GET /api/v1/writing-assistant/templates`

### 10. 获取模板详情

**接口**: `GET /api/v1/writing-assistant/templates/{template_id}`

### 11. 句子搜索

**接口**: `GET /api/v1/writing-assistant/sentences`

### 12. 获取词汇表

**接口**: `GET /api/v1/writing-assistant/glossary`

### 13. 创建词汇表条目

**接口**: `POST /api/v1/writing-assistant/glossary`

### 14. 更新词汇表条目

**接口**: `PUT /api/v1/writing-assistant/glossary/{glossary_id}`

### 15. 删除词汇表条目

**接口**: `DELETE /api/v1/writing-assistant/glossary/{glossary_id}`

### 16. 获取统计信息

**接口**: `GET /api/v1/writing-assistant/statistics`

### 17. 获取改写配置

**接口**: `GET /api/v1/writing-assistant/rewrite-config`

---

## VIP会员接口

### 1. 获取VIP套餐列表

**接口**: `GET /api/v1/vip/packages`

**响应**:
```json
{
  "code": 0,
  "message": "获取成功",
  "data": [
    {
      "id": 1,
      "name": "基础会员",
      "description": "基础功能使用",
      "price": 29.9,
      "duration_days": 30,
      "features": ["无限对话", "高级模型"],
      "is_active": true
    }
  ]
}
```

### 2. 获取VIP状态

**接口**: `GET /api/v1/vip/status`

**响应**:
```json
{
  "code": 0,
  "message": "获取成功",
  "data": {
    "is_vip": true,
    "vip_level": "premium",
    "expire_at": "2024-01-15 23:59:59",
    "days_remaining": 15,
    "features": ["无限对话", "高级模型", "优先支持"]
  }
}
```

### 3. 创建订单

**接口**: `POST /api/v1/vip/orders`

**请求体**:
```json
{
  "package_id": 1,
  "payment_method": "alipay"
}
```

### 4. 支付订单

**接口**: `POST /api/v1/vip/orders/{order_id}/pay`

**请求体**:
```json
{
  "payment_data": {
    "alipay_trade_no": "202312150001"
  }
}
```

---

## 论坛接口

### 1. 获取分类列表

**接口**: `GET /api/v1/forum/categories`

### 2. 创建帖子

**接口**: `POST /api/v1/forum/posts`

**请求体**:
```json
{
  "category_id": 1,
  "title": "帖子标题",
  "content": "帖子内容...",
  "tags": ["标签1", "标签2"],
  "is_anonymous": false
}
```

### 3. 获取帖子列表

**接口**: `GET /api/v1/forum/posts`

**查询参数**:
- `category_id`: 分类ID
- `page`: 页码
- `page_size`: 每页数量
- `sort`: 排序方式

### 4. 获取帖子详情

**接口**: `GET /api/v1/forum/posts/{post_id}`

### 5. 更新帖子

**接口**: `PUT /api/v1/forum/posts/{post_id}`

### 6. 删除帖子

**接口**: `DELETE /api/v1/forum/posts/{post_id}`

### 7. 点赞帖子

**接口**: `POST /api/v1/forum/posts/{post_id}/like`

### 8. 取消点赞

**接口**: `DELETE /api/v1/forum/posts/{post_id}/like`

### 9. 创建评论

**接口**: `POST /api/v1/forum/posts/{post_id}/comments`

**请求体**:
```json
{
  "content": "评论内容...",
  "parent_id": null,
  "is_anonymous": false
}
```

### 10. 获取评论列表

**接口**: `GET /api/v1/forum/posts/{post_id}/comments`

### 11. 删除评论

**接口**: `DELETE /api/v1/forum/comments/{comment_id}`

### 12. 收藏帖子

**接口**: `POST /api/v1/forum/posts/{post_id}/favorite`

### 13. 取消收藏

**接口**: `DELETE /api/v1/forum/posts/{post_id}/favorite`

---

## 验证码接口

### 1. 发送验证码

**接口**: `POST /api/v1/verification/send-code`

**请求体**:
```json
{
  "account": "13812345678",
  "code_type": "register"
}
```

**响应**:
```json
{
  "code": 0,
  "message": "验证码发送成功",
  "data": {
    "account": "13812345678"
  }
}
```

---

## 系统配置接口

### 1. 获取系统信息

**接口**: `GET /api/v1/system/info`

**响应**:
```json
{
  "app_name": "Smart Text Assistant",
  "version": "1.0.0",
  "environment": "development",
  "debug": true
}
```

### 2. 获取系统配置

**接口**: `GET /api/v1/system/config`

### 3. 健康检查

**接口**: `GET /api/v1/system/health`

### 4. 详细健康检查

**接口**: `GET /api/v1/system/health/detailed`

### 5. 获取系统统计

**接口**: `GET /api/v1/system/stats`

**响应**:
```json
{
  "app_version": "1.0.0",
  "environment": "development",
  "features_enabled": {
    "user_registration": true,
    "email_verification": true,
    "ai_services": true,
    "forum": true,
    "vip_system": true
  },
  "note": "详细统计信息请使用后台管理API"
}
```

### 6. AI服务健康检查

**接口**: `GET /api/v1/system/ai/health`

### 7. 测试AI服务

**接口**: `POST /api/v1/system/ai/test`

### 8. 重新加载配置

**接口**: `POST /api/v1/system/reload-config`

---

## 后台管理接口

### 用户管理

#### 1. 获取用户列表

**接口**: `GET /api/v1/admin/user/list`

**查询参数**:
- `page`: 页码
- `page_size`: 每页数量
- `search`: 搜索关键词
- `user_type`: 用户类型筛选
- `sort_by`: 排序字段
- `sort_order`: 排序顺序

#### 2. 获取用户详情

**接口**: `GET /api/v1/admin/user/{user_id}`

#### 3. 修改用户类型

**接口**: `PUT /api/v1/admin/user/{user_id}/type`

**请求体**:
```json
{
  "user_type": "premium"
}
```

#### 4. 重置用户密码

**接口**: `POST /api/v1/admin/user/{user_id}/reset-password`

**请求体**:
```json
{
  "new_password": "newpassword123"
}
```

#### 5. 删除用户

**接口**: `DELETE /api/v1/admin/user/{user_id}`

### 系统管理

#### 1. 系统概览统计

**接口**: `GET /api/v1/admin/system/stats/overview`

#### 2. 用户活跃度统计

**接口**: `GET /api/v1/admin/system/stats/user-activity`

**查询参数**:
- `days`: 统计天数（默认30）

#### 3. API使用统计

**接口**: `GET /api/v1/admin/system/stats/api-usage`

**查询参数**:
- `start_date`: 开始日期
- `end_date`: 结束日期

#### 4. 获取系统配置

**接口**: `GET /api/v1/admin/system/config`

#### 5. 修改AI提供商

**接口**: `PUT /api/v1/admin/system/config/ai-provider`

**请求体**:
```json
{
  "provider": "openai"
}
```

#### 6. 数据清理

**接口**: `POST /api/v1/admin/system/maintenance/cleanup`

**请求体**:
```json
{
  "days": 90
}
```

#### 7. 获取最近日志

**接口**: `GET /api/v1/admin/system/logs/recent`

**查询参数**:
- `lines`: 日志行数

---

## 响应格式规范

### 成功响应

```json
{
  "code": 0,
  "message": "success",
  "data": {
    // 具体数据
  }
}
```

### 错误响应

```json
{
  "code": 错误码,
  "message": "错误信息",
  "data": null
}
```

### 分页响应

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5,
    "items": [...]
  }
}
```

## 认证要求

- 大部分接口需要JWT认证
- 在请求头中添加：`Authorization: Bearer <access_token>`
- Token有效期为1小时
- 敏感操作可能需要额外的权限验证

## 错误码说明

- `0`: 成功
- `400xx`: 客户端错误
- `401xx`: 认证错误
- `403xx`: 权限错误
- `500xx`: 服务器错误

## 版本信息

- **API版本**: v1
- **基础路径**: `/api/v1/`
- **文档版本**: 1.0.0
- **最后更新**: 2025-11-17
