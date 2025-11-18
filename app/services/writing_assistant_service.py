from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, desc
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import time

from app.models.writing_task import WritingTask
from app.models.writing_template import WritingTemplate
from app.models.sentence_library import SentenceLibrary
from app.models.user_glossary import UserGlossary
from app.models.writing_prompt import WritingPrompt
from app.models.writing_statistics import WritingStatistics
from app.models.rewrite_config import RewriteConfig
from app.models.history import History
# ai_service 将在需要时导入


async def create_history_record(
    db: AsyncSession,
    user_id: int,
    sub_type: str,
    title: str,
    input_text: str,
    output_text: str,
    metadata: Optional[Dict[str, Any]] = None,
    processing_time: Optional[int] = None
) -> History:
    word_count = len(output_text)
    
    history = History(
        user_id=user_id,
        type="writing",
        sub_type=sub_type,
        title=title,
        input_text=input_text,
        output_text=output_text,
        metadata_json=metadata,
        word_count=word_count,
        processing_time=processing_time
    )
    
    db.add(history)
    await db.commit()
    await db.refresh(history)
    
    return history


async def update_statistics(
    db: AsyncSession,
    user_id: int,
    task_type: str,
    word_count: int,
    processing_time: int,
    success: bool = True
):
    today = datetime.now().date()
    
    stmt = select(WritingStatistics).where(
        and_(
            WritingStatistics.user_id == user_id,
            WritingStatistics.stat_date == today,
            WritingStatistics.task_type == task_type
        )
    )
    result = await db.execute(stmt)
    stats = result.scalar_one_or_none()
    
    if not stats:
        stats = WritingStatistics(
            user_id=user_id,
            stat_date=today,
            task_type=task_type,
            task_count=0,
            success_count=0,
            failed_count=0,
            total_words=0,
            total_tokens=0,
            total_time=0
        )
        db.add(stats)
    
    stats.task_count += 1
    if success:
        stats.success_count += 1
    else:
        stats.failed_count += 1
    stats.total_words += word_count
    stats.total_time += processing_time
    
    await db.commit()


async def paper_assistant(
    db: AsyncSession,
    user_id: int,
    topic: str,
    requirements: Optional[str] = None,
    word_count: int = 3000
) -> Dict[str, Any]:
    start_time = time.time()
    
    stmt = select(WritingPrompt).where(
        and_(
            WritingPrompt.prompt_key == "paper_assistant",
            WritingPrompt.is_active == True
        )
    )
    result = await db.execute(stmt)
    prompt_obj = result.scalar_one_or_none()
    
    if prompt_obj:
        try:
            prompt = prompt_obj.user_prompt_template.format(
                topic=topic,
                paper_type="论文",
                requirements=requirements or "无特殊要求",
                word_count=word_count
            )
        except KeyError:
            prompt = f"请帮我写一篇关于「{topic}」的论文，要求：{requirements or '无'}，字数约{word_count}字。"
    else:
        prompt = f"请帮我写一篇关于「{topic}」的论文，要求：{requirements or '无'}，字数约{word_count}字。"

    from app.services.ai_service import get_ai_service
    ai_service = get_ai_service()
    ai_response = await ai_service.chat(
        messages=[{"role": "user", "content": prompt}]
    )
    
    result_text = ai_response
    processing_time = int((time.time() - start_time) * 1000)
    
    task = WritingTask(
        user_id=user_id,
        template_id="paper_assistant",
        task_type="paper",
        title=f"论文助手 - {topic}",
        input_text=f"主题: {topic}\n要求: {requirements or '无'}",
        output_text=result_text,
        status="completed",
        processing_time=processing_time,
        parameters={"topic": topic, "requirements": requirements, "target_word_count": word_count}
    )
    
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    history = await create_history_record(
        db=db,
        user_id=user_id,
        sub_type="paper_assistant",
        title=f"论文助手 - {topic}",
        input_text=f"主题: {topic}\n要求: {requirements or '无'}",
        output_text=result_text,
        metadata={"topic": topic, "word_count": word_count},
        processing_time=processing_time
    )
    
    await update_statistics(db, user_id, "paper", len(result_text), processing_time)
    
    return {
        "task_id": task.id,
        "result": result_text,
        "word_count": len(result_text),
        "processing_time": processing_time,
        "history_id": history.id
    }


async def remove_ai_traces(
    db: AsyncSession,
    user_id: int,
    content: str,
    strength: str = "medium"
) -> Dict[str, Any]:
    start_time = time.time()
    
    strength_prompts = {
        "light": "轻度修改，保持大部分原文",
        "medium": "中度修改，自然流畅",
        "heavy": "深度改写，完全人性化"
    }
    
    prompt = f"请将以下AI生成的内容进行{strength_prompts.get(strength, '中度')}改写，使其更具人性化特征：\n\n{content}"

    from app.services.ai_service import get_ai_service
    ai_service = get_ai_service()
    ai_response = await ai_service.chat(
        messages=[{"role": "user", "content": prompt}]
    )
    
    result_text = ai_response
    processing_time = int((time.time() - start_time) * 1000)
    
    task = WritingTask(
        user_id=user_id,
        template_id="remove_ai_traces",
        task_type="remove_ai",
        title=f"去AI痕迹 - {strength}",
        input_text=content,
        output_text=result_text,
        status="completed",
        processing_time=processing_time,
        parameters={"strength": strength}
    )
    
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    history = await create_history_record(
        db=db,
        user_id=user_id,
        sub_type="remove_ai_traces",
        title=f"去AI痕迹 - {strength}",
        input_text=content,
        output_text=result_text,
        metadata={"strength": strength},
        processing_time=processing_time
    )
    
    await update_statistics(db, user_id, "remove_ai", len(result_text), processing_time)
    
    return {
        "task_id": task.id,
        "result": result_text,
        "word_count": len(result_text),
        "processing_time": processing_time,
        "history_id": history.id
    }


async def article_rewrite(
    db: AsyncSession,
    user_id: int,
    content: str,
    similarity_threshold: float = 0.3
) -> Dict[str, Any]:
    start_time = time.time()
    
    # RewriteConfig 是系统级配置，查询 reduce_similarity 类型的配置
    stmt = select(RewriteConfig).where(
        and_(
            RewriteConfig.rewrite_type == "reduce_similarity",
            RewriteConfig.is_active == True
        )
    )
    result = await db.execute(stmt)
    config = result.scalar_one_or_none()
    
    # 如果有配置，可以从 strategies JSON 中读取阈值，这里暂时使用默认值
    
    prompt = f"请对以下文章进行降重改写，目标相似度低于{similarity_threshold*100}%：\n\n{content}"

    from app.services.ai_service import get_ai_service
    ai_service = get_ai_service()
    ai_response = await ai_service.chat(
        messages=[{"role": "user", "content": prompt}]
    )
    
    result_text = ai_response
    processing_time = int((time.time() - start_time) * 1000)
    
    task = WritingTask(
        user_id=user_id,
        template_id="article_rewrite",
        task_type="reduce_similarity",
        title="文章降重",
        input_text=content,
        output_text=result_text,
        status="completed",
        processing_time=processing_time,
        parameters={"similarity_threshold": similarity_threshold}
    )
    
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    history = await create_history_record(
        db=db,
        user_id=user_id,
        sub_type="article_rewrite",
        title="文章降重",
        input_text=content,
        output_text=result_text,
        metadata={"similarity_threshold": similarity_threshold},
        processing_time=processing_time
    )
    
    await update_statistics(db, user_id, "reduce_similarity", len(result_text), processing_time)
    
    return {
        "task_id": task.id,
        "result": result_text,
        "word_count": len(result_text),
        "processing_time": processing_time,
        "history_id": history.id
    }


async def find_words(
    db: AsyncSession,
    user_id: int,
    keyword: str,
    context_type: str = "general",
    limit: int = 20
) -> Dict[str, Any]:
    start_time = time.time()
    
    stmt = select(SentenceLibrary).where(
        and_(
            or_(
                SentenceLibrary.sentence.like(f"%{keyword}%"),
                SentenceLibrary.keywords.like(f"%{keyword}%")
            ),
            SentenceLibrary.category == context_type
        )
    ).limit(limit)
    
    result = await db.execute(stmt)
    sentences = result.scalars().all()
    
    if not sentences:
        prompt = f"请提供{limit}个包含「{keyword}」的{context_type}类型的优质句子或用法示例。"

        from app.services.ai_service import ai_service
        ai_response = await ai_service.chat(
            messages=[{"role": "user", "content": prompt}]
        )
        
        result_text = ai_response
        results = [{"sentence": result_text, "source": "AI生成"}]
    else:
        results = [
            {
                "sentence": s.sentence,
                "source": "句库",
                "usage_count": s.use_count
            }
            for s in sentences
        ]
        result_text = "\n".join([r["sentence"] for r in results])
    
    processing_time = int((time.time() - start_time) * 1000)
    
    task = WritingTask(
        user_id=user_id,
        template_id="find_words",
        task_type="custom",
        title=f"找词找句 - {keyword}",
        input_text=keyword,
        output_text=result_text,
        status="completed",
        processing_time=processing_time,
        parameters={"keyword": keyword, "context_type": context_type, "count": len(results)}
    )
    
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    history = await create_history_record(
        db=db,
        user_id=user_id,
        sub_type="find_words",
        title=f"找词找句 - {keyword}",
        input_text=keyword,
        output_text=result_text,
        metadata={"keyword": keyword, "count": len(results)},
        processing_time=processing_time
    )
    
    await update_statistics(db, user_id, "custom", len(result_text), processing_time)
    
    return {
        "task_id": task.id,
        "results": results,
        "word_count": len(result_text),
        "processing_time": processing_time,
        "history_id": history.id
    }


async def elaboration(
    db: AsyncSession,
    user_id: int,
    content: str,
    target_length: Optional[int] = None,
    style: str = "professional"
) -> Dict[str, Any]:
    start_time = time.time()
    
    length_hint = f"，扩写到约{target_length}字" if target_length else ""
    prompt = f"请对以下内容进行{style}风格的扩写{length_hint}：\n\n{content}"

    from app.services.ai_service import get_ai_service
    ai_service = get_ai_service()
    ai_response = await ai_service.chat(
        messages=[{"role": "user", "content": prompt}]
    )
    
    result_text = ai_response
    processing_time = int((time.time() - start_time) * 1000)
    
    task = WritingTask(
        user_id=user_id,
        template_id="elaboration",
        task_type="expand",
        title=f"扩写 - {style}风格",
        input_text=content,
        output_text=result_text,
        status="completed",
        processing_time=processing_time,
        parameters={"target_length": target_length, "style": style}
    )
    
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    history = await create_history_record(
        db=db,
        user_id=user_id,
        sub_type="elaboration",
        title=f"扩写 - {style}风格",
        input_text=content,
        output_text=result_text,
        metadata={"style": style, "target_length": target_length},
        processing_time=processing_time
    )
    
    await update_statistics(db, user_id, "expand", len(result_text), processing_time)
    
    return {
        "task_id": task.id,
        "result": result_text,
        "word_count": len(result_text),
        "processing_time": processing_time,
        "history_id": history.id
    }


async def work_summary(
    db: AsyncSession,
    user_id: int,
    work_content: str,
    time_period: Optional[str] = None,
    highlights: Optional[List[str]] = None
) -> Dict[str, Any]:
    start_time = time.time()
    
    period_str = f"（{time_period}）" if time_period else ""
    highlights_str = f"\n重点突出：{', '.join(highlights)}" if highlights else ""
    
    prompt = f"请根据以下工作内容生成工作总结{period_str}：{highlights_str}\n\n{work_content}"

    from app.services.ai_service import get_ai_service
    ai_service = get_ai_service()
    ai_response = await ai_service.chat(
        messages=[{"role": "user", "content": prompt}]
    )
    
    result_text = ai_response
    processing_time = int((time.time() - start_time) * 1000)
    
    task = WritingTask(
        user_id=user_id,
        template_id="work_summary",
        task_type="summary",
        title=f"工作总结{period_str}",
        input_text=work_content,
        output_text=result_text,
        status="completed",
        processing_time=processing_time,
        parameters={"time_period": time_period, "highlights": highlights}
    )
    
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    history = await create_history_record(
        db=db,
        user_id=user_id,
        sub_type="work_summary",
        title=f"工作总结{period_str}",
        input_text=work_content,
        output_text=result_text,
        metadata={"time_period": time_period, "highlights": highlights},
        processing_time=processing_time
    )
    
    await update_statistics(db, user_id, "summary", len(result_text), processing_time)
    
    return {
        "task_id": task.id,
        "result": result_text,
        "word_count": len(result_text),
        "processing_time": processing_time,
        "history_id": history.id
    }


async def continue_writing(
    db: AsyncSession,
    user_id: int,
    existing_content: str,
    direction: Optional[str] = None,
    target_length: int = 500
) -> Dict[str, Any]:
    start_time = time.time()
    
    direction_str = f"，方向：{direction}" if direction else ""
    prompt = f"请续写以下内容{direction_str}，续写约{target_length}字：\n\n{existing_content}"

    from app.services.ai_service import get_ai_service
    ai_service = get_ai_service()
    ai_response = await ai_service.chat(
        messages=[{"role": "user", "content": prompt}]
    )
    
    result_text = ai_response
    processing_time = int((time.time() - start_time) * 1000)
    
    task = WritingTask(
        user_id=user_id,
        template_id="continue_writing",
        task_type="continue",
        title="续写",
        input_text=existing_content,
        output_text=result_text,
        status="completed",
        processing_time=processing_time,
        parameters={"direction": direction, "target_length": target_length}
    )
    
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    history = await create_history_record(
        db=db,
        user_id=user_id,
        sub_type="continue_writing",
        title="续写",
        input_text=existing_content,
        output_text=result_text,
        metadata={"direction": direction, "target_length": target_length},
        processing_time=processing_time
    )
    
    await update_statistics(db, user_id, "continue", len(result_text), processing_time)
    
    return {
        "task_id": task.id,
        "result": result_text,
        "word_count": len(result_text),
        "processing_time": processing_time,
        "history_id": history.id
    }


async def custom_summary(
    db: AsyncSession,
    user_id: int,
    content: str,
    summary_type: str = "general",
    max_length: int = 500
) -> Dict[str, Any]:
    start_time = time.time()
    
    type_prompts = {
        "general": "通用摘要",
        "academic": "学术摘要",
        "business": "商业摘要",
        "news": "新闻摘要"
    }
    
    prompt_type = type_prompts.get(summary_type, "通用摘要")
    prompt = f"请生成{prompt_type}，不超过{max_length}字：\n\n{content}"

    from app.services.ai_service import get_ai_service
    ai_service = get_ai_service()
    ai_response = await ai_service.chat(
        messages=[{"role": "user", "content": prompt}]
    )
    
    result_text = ai_response
    processing_time = int((time.time() - start_time) * 1000)
    
    task = WritingTask(
        user_id=user_id,
        template_id="custom_summary",
        task_type="summary",
        title=f"自定义摘要 - {type_prompts.get(summary_type, '通用摘要')}",
        input_text=content,
        output_text=result_text,
        status="completed",
        processing_time=processing_time,
        parameters={"summary_type": summary_type, "max_length": max_length}
    )
    
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    history = await create_history_record(
        db=db,
        user_id=user_id,
        sub_type="custom_summary",
        title=f"自定义摘要 - {prompt_type}",
        input_text=content,
        output_text=result_text,
        metadata={"summary_type": summary_type, "max_length": max_length},
        processing_time=processing_time
    )
    
    await update_statistics(db, user_id, "summary", len(result_text), processing_time)
    
    return {
        "task_id": task.id,
        "result": result_text,
        "word_count": len(result_text),
        "processing_time": processing_time,
        "history_id": history.id
    }


async def get_templates(
    db: AsyncSession,
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 20
) -> Dict[str, Any]:
    stmt = select(WritingTemplate).where(WritingTemplate.is_active == True)
    
    if category:
        stmt = stmt.where(WritingTemplate.category == category)
    
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()
    
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    templates = result.scalars().all()
    
    items = [
        {
            "id": t.id,
            "name": t.name,
            "description": t.description,
            "category": t.category,
            "usage_count": t.usage_count
        }
        for t in templates
    ]
    
    return {"total": total, "items": items}


async def get_template_detail(db: AsyncSession, template_id: int) -> Optional[Dict[str, Any]]:
    stmt = select(WritingTemplate).where(WritingTemplate.id == template_id)
    result = await db.execute(stmt)
    template = result.scalar_one_or_none()
    
    if not template:
        return None
    
    return {
        "id": template.id,
        "name": template.name,
        "description": template.description,
        "category": template.category,
        "template_content": template.template_content,
        "variables": template.variables_json,
        "usage_count": template.usage_count,
        "is_active": template.is_active
    }


async def get_user_glossary(
    db: AsyncSession,
    user_id: int,
    skip: int = 0,
    limit: int = 50
) -> Dict[str, Any]:
    stmt = select(UserGlossary).where(UserGlossary.user_id == user_id)
    
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()
    
    stmt = stmt.order_by(desc(UserGlossary.created_at)).offset(skip).limit(limit)
    result = await db.execute(stmt)
    glossary = result.scalars().all()
    
    items = [
        {
            "id": g.id,
            "word": g.word,
            "translation": g.translation,
            "category": g.category,
            "example": g.example,
            "note": g.note,
            "use_count": g.use_count,
            "created_at": g.created_at.isoformat()
        }
        for g in glossary
    ]
    
    return {"total": total, "items": items}


async def create_glossary(
    db: AsyncSession,
    user_id: int,
    word: str,
    translation: str,
    category: Optional[str] = None,
    example: Optional[str] = None,
    note: Optional[str] = None
) -> Dict[str, Any]:
    glossary = UserGlossary(
        user_id=user_id,
        word=word,
        translation=translation,
        category=category,
        example=example,
        note=note
    )
    
    db.add(glossary)
    await db.commit()
    await db.refresh(glossary)
    
    return {
        "id": glossary.id,
        "word": glossary.word,
        "translation": glossary.translation,
        "category": glossary.category,
        "example": glossary.example,
        "note": glossary.note
    }


async def update_glossary(
    db: AsyncSession,
    user_id: int,
    glossary_id: int,
    translation: Optional[str] = None,
    category: Optional[str] = None,
    example: Optional[str] = None,
    note: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    stmt = select(UserGlossary).where(
        and_(
            UserGlossary.id == glossary_id,
            UserGlossary.user_id == user_id
        )
    )
    result = await db.execute(stmt)
    glossary = result.scalar_one_or_none()
    
    if not glossary:
        return None
    
    if translation is not None:
        glossary.translation = translation
    if category is not None:
        glossary.category = category
    if example is not None:
        glossary.example = example
    if note is not None:
        glossary.note = note
    
    await db.commit()
    await db.refresh(glossary)
    
    return {
        "id": glossary.id,
        "word": glossary.word,
        "translation": glossary.translation,
        "category": glossary.category,
        "example": glossary.example,
        "note": glossary.note
    }


async def delete_glossary(
    db: AsyncSession,
    user_id: int,
    glossary_id: int
) -> bool:
    stmt = select(UserGlossary).where(
        and_(
            UserGlossary.id == glossary_id,
            UserGlossary.user_id == user_id
        )
    )
    result = await db.execute(stmt)
    glossary = result.scalar_one_or_none()
    
    if not glossary:
        return False
    
    await db.delete(glossary)
    await db.commit()
    
    return True


async def get_statistics(
    db: AsyncSession,
    user_id: int,
    days: int = 30
) -> Dict[str, Any]:
    start_date = datetime.now().date() - timedelta(days=days)
    
    stmt = select(WritingStatistics).where(
        and_(
            WritingStatistics.user_id == user_id,
            WritingStatistics.stat_date >= start_date
        )
    ).order_by(WritingStatistics.stat_date)
    
    result = await db.execute(stmt)
    stats = result.scalars().all()
    
    total_tasks = sum(s.task_count for s in stats)
    total_words = sum(s.total_words for s in stats)
    total_time = sum(s.total_time for s in stats)
    
    feature_stats = {}
    for s in stats:
        task_type = s.task_type
        if task_type not in feature_stats:
            feature_stats[task_type] = {
                "count": 0, 
                "words": 0, 
                "success": 0, 
                "failed": 0
            }
        feature_stats[task_type]["count"] += s.task_count
        feature_stats[task_type]["words"] += s.total_words
        feature_stats[task_type]["success"] += s.success_count
        feature_stats[task_type]["failed"] += s.failed_count
    
    daily_stats = []
    for date in [start_date + timedelta(days=i) for i in range(days)]:
        date_stats = [s for s in stats if s.stat_date == date]
        daily_stats.append({
            "date": date.isoformat(),
            "tasks": sum(s.task_count for s in date_stats),
            "words": sum(s.total_words for s in date_stats),
            "time": sum(s.total_time for s in date_stats)
        })
    
    return {
        "total_tasks": total_tasks,
        "total_words": total_words,
        "total_time": total_time,
        "feature_stats": feature_stats,
        "daily_stats": daily_stats
    }


async def get_rewrite_config(
    db: AsyncSession,
    user_id: int
) -> Optional[Dict[str, Any]]:
    # RewriteConfig 是系统级配置，返回所有激活的配置
    stmt = select(RewriteConfig).where(RewriteConfig.is_active == True)
    result = await db.execute(stmt)
    configs = result.scalars().all()
    
    if not configs:
        return None
    
    # 返回第一个配置的信息（简化处理）
    config = configs[0]
    
    return {
        "id": config.id,
        "config_key": config.config_key,
        "name": config.name,
        "rewrite_type": config.rewrite_type,
        "description": config.description,
        "strategies": config.strategies,
        "is_active": config.is_active
    }


async def update_rewrite_config(
    db: AsyncSession,
    user_id: int,
    similarity_threshold: Optional[float] = None,
    preserve_keywords: Optional[bool] = None,
    style_transfer: Optional[str] = None,
    custom_rules: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    # RewriteConfig 是系统级配置，普通用户不应该修改
    # 这里返回一个提示信息
    return {
        "message": "RewriteConfig 是系统级配置，如需修改请联系管理员",
        "current_settings": {
            "similarity_threshold": similarity_threshold or 0.3,
            "preserve_keywords": preserve_keywords or False,
            "style_transfer": style_transfer,
            "custom_rules": custom_rules
        }
    }

