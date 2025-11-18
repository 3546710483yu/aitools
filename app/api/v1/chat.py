# AI 聊天对话 API

import math
import time
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, delete
from loguru import logger

from app.database import get_db
from app.models.user import User
from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage
from app.schemas.common import APIResponse
from app.schemas.chat import (
    CreateSessionRequest,
    CreateSessionResponse,
    SendMessageRequest,
    SendMessageResponse,
    ChatSessionListItem,
    ChatSessionListResponse,
    ChatSessionDetailResponse,
    ChatMessageItem,
    UpdateSessionRequest,
    ClearMessagesResponse
)
from app.utils.dependencies import get_current_user
from app.services.ai_service import AIService
from app.services.usage_stats_service import usage_stats_service
from app.utils.usage_limit import check_usage_limit
from app.config import settings


router = APIRouter()
ai_service = AIService()


@router.post("/sessions", response_model=APIResponse[CreateSessionResponse], status_code=status.HTTP_201_CREATED)
async def create_session(
    request: CreateSessionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    创建新的聊天会话
    """
    try:
        # 创建会话
        session = ChatSession(
            user_id=current_user.id,
            title=request.title or "新对话",
            ai_model=settings.DEEPSEEK_MODEL,
            ai_provider="deepseek",
            message_count=0,
            total_tokens=0
        )
        
        db.add(session)
        await db.commit()
        await db.refresh(session)
        
        # 如果有系统提示词，创建系统消息
        if request.system_prompt:
            system_message = ChatMessage(
                session_id=session.id,
                role="system",
                content=request.system_prompt,
                tokens=0
            )
            db.add(system_message)
            session.message_count += 1
            await db.commit()
        
        logger.info(f"User {current_user.id} created chat session {session.id}")
        
        return APIResponse(
            code=0,
            message="success",
            data=CreateSessionResponse(
                session_id=session.id,
                title=session.title,
                ai_model=session.ai_model,
                ai_provider=session.ai_provider,
                created_at=session.created_at.strftime("%Y-%m-%d %H:%M:%S")
            )
        )
    
    except Exception as e:
        logger.error(f"Create session error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"创建会话失败: {str(e)}",
            data=None
        )


@router.post("/sessions/{session_id}/messages", response_model=APIResponse[SendMessageResponse], status_code=status.HTTP_200_OK)
@check_usage_limit("chat", "message")
async def send_message(
    session_id: int,
    request: SendMessageRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    发送消息给 AI
    """
    start_time = time.time()
    
    try:
        # 验证会话
        result = await db.execute(
            select(ChatSession).where(
                ChatSession.id == session_id,
                ChatSession.user_id == current_user.id
            )
        )
        session = result.scalar_one_or_none()
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="会话不存在"
            )
        
        # 保存用户消息
        user_message = ChatMessage(
            session_id=session.id,
            role="user",
            content=request.content,
            tokens=0
        )
        db.add(user_message)
        
        # 获取历史消息（最近10条）
        messages_result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session.id)
            .order_by(ChatMessage.created_at.desc())
            .limit(10)
        )
        history_messages = list(reversed(messages_result.scalars().all()))
        
        # 构建消息列表
        messages = []
        for msg in history_messages:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        # 添加当前用户消息
        messages.append({
            "role": "user",
            "content": request.content
        })
        
        # 调用 AI
        logger.info(f"Calling AI for session {session_id} with {len(messages)} messages")
        
        ai_response = await ai_service.chat(messages)
        
        processing_time = int((time.time() - start_time) * 1000)
        
        # 保存 AI 回复
        assistant_message = ChatMessage(
            session_id=session.id,
            role="assistant",
            content=ai_response,
            tokens=0,  # 实际项目中应计算token
            processing_time=processing_time
        )
        db.add(assistant_message)
        
        # 更新会话
        session.message_count += 2  # 用户消息 + AI消息
        session.updated_at = datetime.now()
        
        # 自动生成标题（第一次对话时）
        if session.message_count == 2 and session.title == "新对话":
            session.title = request.content[:30] + ("..." if len(request.content) > 30 else "")
        
        await db.commit()
        await db.refresh(assistant_message)
        
        # 记录使用统计
        await usage_stats_service.record_usage(
            db=db,
            user_id=current_user.id,
            usage_type="chat",
            sub_type="message",
            word_count=len(ai_response),
            processing_time=processing_time
        )
        
        logger.info(f"AI response for session {session_id}: {len(ai_response)} chars in {processing_time}ms")
        
        return APIResponse(
            code=0,
            message="success",
            data=SendMessageResponse(
                message_id=assistant_message.id,
                role="assistant",
                content=ai_response,
                tokens=assistant_message.tokens,
                processing_time=processing_time,
                created_at=assistant_message.created_at.strftime("%Y-%m-%d %H:%M:%S")
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Send message error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"发送消息失败: {str(e)}",
            data=None
        )


@router.get("/sessions", response_model=APIResponse[ChatSessionListResponse], status_code=status.HTTP_200_OK)
async def get_session_list(
    page: int = Query(default=1, ge=1, description="页码"),
    page_size: int = Query(default=20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户的聊天会话列表
    """
    try:
        # 统计总数
        count_result = await db.execute(
            select(func.count())
            .select_from(ChatSession)
            .where(ChatSession.user_id == current_user.id)
        )
        total = count_result.scalar()
        
        # 分页查询
        query = select(ChatSession).where(ChatSession.user_id == current_user.id)
        query = query.order_by(desc(ChatSession.updated_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await db.execute(query)
        sessions = result.scalars().all()
        
        # 构建响应
        items = []
        for session in sessions:
            # 获取最后一条消息
            last_msg_result = await db.execute(
                select(ChatMessage)
                .where(ChatMessage.session_id == session.id)
                .order_by(desc(ChatMessage.created_at))
                .limit(1)
            )
            last_message = last_msg_result.scalar_one_or_none()
            
            last_message_preview = None
            if last_message:
                content = last_message.content
                last_message_preview = content[:50] + ("..." if len(content) > 50 else "")
            
            items.append(ChatSessionListItem(
                session_id=session.id,
                title=session.title,
                ai_model=session.ai_model,
                message_count=session.message_count,
                last_message=last_message_preview,
                created_at=session.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                updated_at=session.updated_at.strftime("%Y-%m-%d %H:%M:%S")
            ))
        
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        
        return APIResponse(
            code=0,
            message="success",
            data=ChatSessionListResponse(
                total=total,
                page=page,
                page_size=page_size,
                total_pages=total_pages,
                items=items
            )
        )
    
    except Exception as e:
        logger.error(f"Get session list error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"获取会话列表失败: {str(e)}",
            data=None
        )


@router.get("/sessions/{session_id}", response_model=APIResponse[ChatSessionDetailResponse], status_code=status.HTTP_200_OK)
async def get_session_detail(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取会话详情（包含所有消息）
    """
    try:
        # 验证会话
        result = await db.execute(
            select(ChatSession).where(
                ChatSession.id == session_id,
                ChatSession.user_id == current_user.id
            )
        )
        session = result.scalar_one_or_none()
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="会话不存在"
            )
        
        # 获取所有消息
        messages_result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session.id)
            .order_by(ChatMessage.created_at.asc())
        )
        messages = messages_result.scalars().all()
        
        # 构建消息列表
        message_items = [
            ChatMessageItem(
                id=msg.id,
                role=msg.role,
                content=msg.content,
                tokens=msg.tokens,
                processing_time=msg.processing_time,
                created_at=msg.created_at.strftime("%Y-%m-%d %H:%M:%S")
            )
            for msg in messages
        ]
        
        return APIResponse(
            code=0,
            message="success",
            data=ChatSessionDetailResponse(
                session_id=session.id,
                title=session.title,
                ai_model=session.ai_model,
                ai_provider=session.ai_provider,
                message_count=session.message_count,
                total_tokens=session.total_tokens,
                messages=message_items,
                created_at=session.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                updated_at=session.updated_at.strftime("%Y-%m-%d %H:%M:%S")
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get session detail error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"获取会话详情失败: {str(e)}",
            data=None
        )


@router.put("/sessions/{session_id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def update_session(
    session_id: int,
    request: UpdateSessionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    更新会话（修改标题）
    """
    try:
        # 验证会话
        result = await db.execute(
            select(ChatSession).where(
                ChatSession.id == session_id,
                ChatSession.user_id == current_user.id
            )
        )
        session = result.scalar_one_or_none()
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="会话不存在"
            )
        
        # 更新标题
        if request.title is not None:
            session.title = request.title
        
        await db.commit()
        
        logger.info(f"User {current_user.id} updated session {session_id}")
        
        return APIResponse(
            code=0,
            message="更新成功",
            data=None
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update session error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"更新会话失败: {str(e)}",
            data=None
        )


@router.delete("/sessions/{session_id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    删除会话（及其所有消息）
    """
    try:
        # 验证会话
        result = await db.execute(
            select(ChatSession).where(
                ChatSession.id == session_id,
                ChatSession.user_id == current_user.id
            )
        )
        session = result.scalar_one_or_none()
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="会话不存在"
            )
        
        await db.delete(session)
        await db.commit()
        
        logger.info(f"User {current_user.id} deleted session {session_id}")
        
        return APIResponse(
            code=0,
            message="删除成功",
            data=None
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete session error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"删除会话失败: {str(e)}",
            data=None
        )


@router.delete("/sessions/{session_id}/messages", response_model=APIResponse[ClearMessagesResponse], status_code=status.HTTP_200_OK)
async def clear_messages(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    清空会话消息（保留会话）
    """
    try:
        # 验证会话
        result = await db.execute(
            select(ChatSession).where(
                ChatSession.id == session_id,
                ChatSession.user_id == current_user.id
            )
        )
        session = result.scalar_one_or_none()
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="会话不存在"
            )
        
        # 统计消息数量
        count_result = await db.execute(
            select(func.count())
            .select_from(ChatMessage)
            .where(ChatMessage.session_id == session_id)
        )
        deleted_count = count_result.scalar()
        
        # 删除所有消息
        await db.execute(
            delete(ChatMessage).where(ChatMessage.session_id == session_id)
        )
        
        # 重置会话统计
        session.message_count = 0
        session.total_tokens = 0
        
        await db.commit()
        
        logger.info(f"User {current_user.id} cleared {deleted_count} messages in session {session_id}")
        
        return APIResponse(
            code=0,
            message="清空成功",
            data=ClearMessagesResponse(
                session_id=session.id,
                deleted_count=deleted_count
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Clear messages error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"清空消息失败: {str(e)}",
            data=None
        )

