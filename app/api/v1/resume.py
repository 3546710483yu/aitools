# 简历优化 API

import json
import time
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, status, HTTPException, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from loguru import logger

from app.database import get_db
from app.models.user import User
from app.models.jd_analysis import JDAnalysis
from app.models.history import History
from app.schemas.common import APIResponse
from app.schemas.resume import (
    JDParseRequest,
    JDParseResponse,
    JobInfo,
    Requirements,
    RequirementItem,
    Skills,
    JDStatistics,
    JDListResponse,
    JDListItem,
    ResumeMatchRequest,
    ResumeMatchResponse,
    MatchedItem,
    MissingItem,
    OptimizationSuggestion,
    MatchLocation,
    MatchStatistics,
    ResumeRewriteRequest,
    ResumeRewriteResponse,
    RewriteChange,
    RewriteStatistics,
    ResumeExportRequest,
    ResumeExportResponse,
    FileParseResponse
)
from app.utils.dependencies import get_current_user
from app.services.ai_service import AIService
from app.services.usage_stats_service import usage_stats_service
from app.config import settings


router = APIRouter()
ai_service = AIService()


def clean_json_response(text: str) -> str:
    """
    清理AI返回的JSON响应，移除markdown代码块标记
    """
    cleaned = text.strip()
    
    # 移除开头的 ```json 或 ```
    if cleaned.startswith("```"):
        lines = cleaned.split('\n', 1)
        if len(lines) > 1:
            cleaned = lines[1]
        else:
            cleaned = cleaned[3:]
    
    # 移除结尾的 ```
    if cleaned.endswith("```"):
        lines = cleaned.rsplit('\n', 1)
        if len(lines) > 1:
            cleaned = lines[0]
        else:
            cleaned = cleaned[:-3]
    
    return cleaned.strip()


@router.post("/jd/parse", response_model=APIResponse[JDParseResponse], status_code=status.HTTP_200_OK)
async def parse_jd(
    request: JDParseRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    解析JD（职位描述）
    """
    try:
        logger.info(f"User {current_user.id} parsing JD, length: {len(request.jd_text)}")
        
        # 构建AI提示词
        system_prompt = """你是一位资深的HR和招聘顾问，拥有10年以上的招聘经验。
你的专长是深度分析职位描述（JD），精准提取关键信息，并为求职者提供专业建议。

**分析原则：**
1. **必备 vs 加分项识别**：
   - 必备要求：明确写出"必须"、"要求"、"需要"等强制性词汇的内容
   - 加分项：使用"熟悉"、"了解"、"优先"等词汇的内容
   - 重要性评级：high（核心技能）、medium（重要技能）、low（辅助技能）

2. **技能分类**：
   - technical：编程语言、框架、工具、数据库、云服务等硬技能
   - soft：沟通、协作、领导力、学习能力等软技能

3. **category 分类规则**：
   - tech：技术技能（如 Python、MySQL、Docker）
   - soft：软技能（如团队协作、沟通能力）
   - other：其他要求

4. **建议撰写**：
   - 针对性强，具体到技能点
   - 可操作，给出明确改进方向
   - 优先级清晰，先说必备再说加分

**输出格式（严格的 JSON）：**
```json
{
  "job_info": {
    "title": "岗位名称",
    "company": "公司名称",
    "location": "工作地点（如无则填null）",
    "salary": "薪资范围（如无则填null）"
  },
  "requirements": {
    "must_have": [
      {"text": "Python", "category": "tech", "importance": "high"},
      {"text": "MySQL", "category": "tech", "importance": "high"}
    ],
    "nice_to_have": [
      {"text": "FastAPI", "category": "tech", "importance": "medium"},
      {"text": "Redis", "category": "tech", "importance": "low"}
    ],
    "education": ["本科及以上"],
    "experience": ["1-3年"]
  },
  "skills": {
    "technical": ["Python", "MySQL", "Git", "Linux"],
    "soft": ["团队协作", "沟通能力", "学习能力"]
  },
  "responsibilities": [
    "负责后端API开发和维护",
    "参与系统架构设计与优化",
    "编写技术文档和代码注释"
  ],
  "suggestions": [
    "【必备】简历需重点突出Python项目经验，建议列举3个以上实际项目",
    "【必备】补充MySQL数据库设计和优化案例，展示性能提升数据",
    "【加分】如有FastAPI使用经验，务必在技能栏和项目中体现",
    "【加分】了解Redis可作为技能点补充，说明使用场景即可"
  ]
}
```

**注意事项：**
- 必须输出完整的 JSON，不要有其他文字
- 确保 JSON 格式正确，可被直接解析
- suggestions 要按优先级排序（必备在前，加分在后）
- 每个技能要点要具体，避免模糊表述"""
        
        user_prompt = f"""请深度分析以下JD，提取所有关键信息：

=== JD内容 ===
{request.jd_text}

=== 已知信息 ===
{f'岗位名称：{request.job_title}' if request.job_title else '岗位名称：未提供，请从JD中提取'}
{f'公司名称：{request.company}' if request.company else '公司名称：未提供，请从JD中提取'}

=== 分析任务 ===
1. 提取完整的岗位基本信息（标题、公司、地点、薪资）
2. 精准区分必备要求和加分项，并标注重要性
3. 分类整理所有技能要求（技术技能 vs 软技能）
4. 提炼岗位核心职责（3-5条）
5. 针对性地给出简历优化建议（按优先级排序）

请严格按照 JSON 格式返回，不要有任何额外说明。"""
        
        # 调用AI分析
        response_text = await ai_service.simple_chat(
            prompt=user_prompt,
            system_prompt=system_prompt
        )
        
        # 解析JSON响应
        try:
            result = json.loads(clean_json_response(response_text))
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse AI response as JSON: {response_text[:200]}")
            # 使用默认结构
            result = {
                "job_info": {
                    "title": request.job_title or "未知职位",
                    "company": request.company or "未知公司",
                    "location": None,
                    "salary": None
                },
                "requirements": {
                    "must_have": [],
                    "nice_to_have": [],
                    "education": ["不限"],
                    "experience": ["不限"]
                },
                "skills": {
                    "technical": [],
                    "soft": []
                },
                "responsibilities": [],
                "suggestions": ["请补充更详细的JD信息"]
            }
        
        # 构建响应数据
        # 处理可能为None的company字段
        job_info_data = result["job_info"]
        if job_info_data.get("company") is None:
            job_info_data["company"] = "未知公司"
        job_info = JobInfo(**job_info_data)
        
        requirements_data = result["requirements"]
        requirements = Requirements(
            must_have=[RequirementItem(**item) for item in requirements_data.get("must_have", [])],
            nice_to_have=[RequirementItem(**item) for item in requirements_data.get("nice_to_have", [])],
            education=requirements_data.get("education", []),
            experience=requirements_data.get("experience", [])
        )
        
        skills = Skills(**result["skills"])
        responsibilities = result.get("responsibilities", [])
        suggestions = result.get("suggestions", [])
        
        # 计算统计
        statistics = JDStatistics(
            must_have_count=len(requirements.must_have),
            nice_to_have_count=len(requirements.nice_to_have),
            total_keywords=len(skills.technical) + len(skills.soft)
        )
        
        # 保存到数据库
        jd_analysis = JDAnalysis(
            user_id=current_user.id,
            job_title=job_info.title,
            company=job_info.company or "未知公司",  # 确保不为None
            jd_text=request.jd_text[:2000],  # 限制长度
            analysis_result={
                "job_info": result["job_info"],
                "requirements": requirements_data,
                "skills": result["skills"],
                "responsibilities": responsibilities,
                "suggestions": suggestions
            },
            must_have_count=len(requirements.must_have),
            nice_to_have_count=len(requirements.nice_to_have)
        )
        
        db.add(jd_analysis)
        await db.commit()
        await db.refresh(jd_analysis)
        
        # 记录使用统计
        await usage_stats_service.record_usage(
            db=db,
            user_id=current_user.id,
            usage_type="resume",
            sub_type="jd_parse",
            word_count=len(request.jd_text),
            processing_time=0  # JD解析没有处理时间统计
        )
        
        logger.info(f"JD parsed successfully, jd_id: {jd_analysis.id}")
        
        return APIResponse(
            code=0,
            message="解析成功",
            data=JDParseResponse(
                jd_id=jd_analysis.id,
                job_info=job_info,
                requirements=requirements,
                skills=skills,
                responsibilities=responsibilities,
                suggestions=suggestions,
                statistics=statistics
            )
        )
    
    except Exception as e:
        logger.error(f"JD parse error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"JD解析失败: {str(e)}",
            data=None
        )


@router.get("/jd", response_model=APIResponse[JDListResponse], status_code=status.HTTP_200_OK)
async def get_jd_list(
    page: int = Query(default=1, ge=1, description="页码"),
    page_size: int = Query(default=20, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(default=None, description="搜索关键词"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取已解析的JD列表
    """
    try:
        # 构建查询
        query = select(JDAnalysis).where(JDAnalysis.user_id == current_user.id)
        
        if keyword:
            query = query.where(
                (JDAnalysis.job_title.contains(keyword)) |
                (JDAnalysis.company.contains(keyword))
            )
        
        # 统计总数
        count_result = await db.execute(
            select(func.count()).select_from(query.subquery())
        )
        total = count_result.scalar()
        
        # 分页查询
        query = query.order_by(desc(JDAnalysis.created_at))
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await db.execute(query)
        jd_list = result.scalars().all()
        
        # 构建响应
        items = [
            JDListItem(
                jd_id=jd.id,
                job_title=jd.job_title,
                company=jd.company,
                must_have_count=jd.must_have_count,
                nice_to_have_count=jd.nice_to_have_count,
                use_count=jd.use_count,
                created_at=jd.created_at.strftime("%Y-%m-%d %H:%M:%S")
            )
            for jd in jd_list
        ]
        
        return APIResponse(
            code=0,
            message="success",
            data=JDListResponse(
                total=total,
                items=items
            )
        )
    
    except Exception as e:
        logger.error(f"Get JD list error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"获取JD列表失败: {str(e)}",
            data=None
        )


@router.get("/jd/{jd_id}", response_model=APIResponse[JDParseResponse], status_code=status.HTTP_200_OK)
async def get_jd_detail(
    jd_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取JD详情
    """
    try:
        result = await db.execute(
            select(JDAnalysis).where(
                JDAnalysis.id == jd_id,
                JDAnalysis.user_id == current_user.id
            )
        )
        jd = result.scalar_one_or_none()
        
        if not jd:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="JD不存在"
            )
        
        # 构建响应
        analysis_result = jd.analysis_result
        
        # 处理可能为None的company字段
        job_info_data = analysis_result["job_info"]
        if job_info_data.get("company") is None:
            job_info_data["company"] = "未知公司"
        job_info = JobInfo(**job_info_data)
        
        requirements = Requirements(
            must_have=[RequirementItem(**item) for item in analysis_result["requirements"].get("must_have", [])],
            nice_to_have=[RequirementItem(**item) for item in analysis_result["requirements"].get("nice_to_have", [])],
            education=analysis_result["requirements"].get("education", []),
            experience=analysis_result["requirements"].get("experience", [])
        )
        
        skills = Skills(**analysis_result["skills"])
        
        statistics = JDStatistics(
            must_have_count=len(requirements.must_have),
            nice_to_have_count=len(requirements.nice_to_have),
            total_keywords=len(skills.technical) + len(skills.soft)
        )
        
        return APIResponse(
            code=0,
            message="success",
            data=JDParseResponse(
                jd_id=jd.id,
                job_info=job_info,
                requirements=requirements,
                skills=skills,
                responsibilities=analysis_result.get("responsibilities", []),
                suggestions=analysis_result.get("suggestions", []),
                statistics=statistics
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get JD detail error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"获取JD详情失败: {str(e)}",
            data=None
        )


@router.delete("/jd/{jd_id}", response_model=APIResponse, status_code=status.HTTP_200_OK)
async def delete_jd(
    jd_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    删除JD
    """
    try:
        result = await db.execute(
            select(JDAnalysis).where(
                JDAnalysis.id == jd_id,
                JDAnalysis.user_id == current_user.id
            )
        )
        jd = result.scalar_one_or_none()
        
        if not jd:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="JD不存在"
            )
        
        await db.delete(jd)
        await db.commit()
        
        logger.info(f"User {current_user.id} deleted JD {jd_id}")
        
        return APIResponse(
            code=0,
            message="删除成功",
            data=None
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete JD error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"删除JD失败: {str(e)}",
            data=None
        )


@router.post("/match", response_model=APIResponse[ResumeMatchResponse], status_code=status.HTTP_200_OK)
async def match_resume(
    request: ResumeMatchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    简历匹配度分析
    """
    start_time = time.time()
    
    try:
        # 查询JD
        result = await db.execute(
            select(JDAnalysis).where(
                JDAnalysis.id == request.jd_id,
                JDAnalysis.user_id == current_user.id
            )
        )
        jd = result.scalar_one_or_none()
        
        if not jd:
            return APIResponse(
                code=40002,
                message=f"JD不存在: {request.jd_id}",
                data=None
            )
        
        logger.info(f"User {current_user.id} matching resume with JD {request.jd_id}")
        
        # 构建AI提示词
        system_prompt = """你是一位资深的招聘顾问和简历专家，精通ATS（申请人追踪系统）算法和HR筛选逻辑。
你的任务是深度分析简历与JD的匹配度，给出专业的评估和优化建议。

**匹配度评分标准（0-100分）：**
- 90-100分：完美匹配，所有必备要求+大部分加分项都满足
- 75-89分：高度匹配，必备要求全部满足，部分加分项满足
- 60-74分：中等匹配，大部分必备要求满足，加分项较少
- 40-59分：低度匹配，部分必备要求满足，需要大幅优化
- 0-39分：不匹配，多数必备要求缺失

**匹配分析原则：**
1. **关键词识别**：精准匹配技能名称，考虑同义词和相关技术
2. **上下文理解**：不仅看关键词出现，还要看使用深度和经验描述
3. **量化评估**：优先识别有数据支撑的项目经验
4. **位置标注**：准确标记技能在简历中的位置（section、line）

**优化建议要求：**
- 具体到行，给出原文和改进示例
- 补充缺失技能的方法（如何在现有经验中体现）
- 优先级排序（必备 > 加分项）
- 可操作性强，避免空泛建议

**输出格式（严格的 JSON）：**
```json
{
  "match_score": 75,
  "matched_items": [
    {
      "requirement": "Python",
      "matched": true,
      "locations": [
        {"section": "projects", "text": "使用Python+Django开发后端API", "line": 15},
        {"section": "skills", "text": "熟练掌握Python", "line": 45}
      ],
      "count": 2
    }
  ],
  "missing_items": [
    {
      "requirement": "Redis",
      "importance": "medium",
      "suggestion": "在项目经验中补充缓存使用场景，如'使用Redis缓存热点数据，将接口响应时间从500ms降至80ms'"
    }
  ],
  "optimization_suggestions": [
    {
      "section": "projects",
      "line": 15,
      "original": "使用Python开发",
      "suggestion": "补充具体框架、版本和技术栈",
      "example": "使用Python 3.9 + FastAPI框架开发RESTful API，集成MySQL数据库和Redis缓存"
    }
  ]
}
```

**注意事项：**
- 必须输出完整的 JSON，确保可被直接解析
- 匹配度评分要客观公正，有理有据
- 建议要具体可操作，附带具体示例
- section 类型：projects（项目）、skills（技能）、education（教育）、experience（工作经验）"""
        
        jd_requirements = jd.analysis_result.get("requirements", {})
        must_have = [item["text"] for item in jd_requirements.get("must_have", [])]
        nice_to_have = [item["text"] for item in jd_requirements.get("nice_to_have", [])]
        
        user_prompt = f"""请对以下简历与JD进行深度匹配分析：

=== 目标岗位 ===
岗位名称：{jd.job_title}
公司名称：{jd.company}

=== 必备要求（缺一不可）===
{chr(10).join([f'- {req}（重要）' for req in must_have])}

=== 加分项（优先考虑）===
{chr(10).join([f'- {req}' for req in nice_to_have])}

=== 候选人简历 ===
{request.resume_text}

=== 分析任务 ===
1. **精准匹配**：逐一检查所有必备要求和加分项在简历中的体现
2. **评分计算**：基于匹配情况给出客观的分数（0-100）
3. **定位标注**：标记每个匹配项在简历中的准确位置
4. **缺失分析**：列出所有缺失的技能，并给出补充建议
5. **优化方案**：针对现有内容提供具体的改进示例

请严格按照 JSON 格式返回，确保数据结构完整准确。"""
        
        # 调用AI分析
        response_text = await ai_service.simple_chat(
            prompt=user_prompt,
            system_prompt=system_prompt
        )
        
        # 解析JSON响应
        try:
            result_data = json.loads(clean_json_response(response_text))
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse AI response as JSON: {response_text[:200]}")
            # 使用默认结构
            result_data = {
                "match_score": 50,
                "matched_items": [],
                "missing_items": [],
                "optimization_suggestions": []
            }
        
        match_score = result_data.get("match_score", 50)
        level = "high" if match_score > 75 else "medium" if match_score >= 50 else "low"
        
        # 构建响应
        matched_items = [
            MatchedItem(
                requirement=item["requirement"],
                matched=item["matched"],
                locations=[MatchLocation(**loc) for loc in item.get("locations", [])],
                count=item.get("count", 0)
            )
            for item in result_data.get("matched_items", [])
        ]
        
        missing_items = [
            MissingItem(**item)
            for item in result_data.get("missing_items", [])
        ]
        
        optimization_suggestions = [
            OptimizationSuggestion(**item)
            for item in result_data.get("optimization_suggestions", [])
        ]
        
        total_requirements = len(must_have) + len(nice_to_have)
        matched_count = len(matched_items)
        missing_count = total_requirements - matched_count
        match_rate = f"{(matched_count / total_requirements * 100):.1f}%" if total_requirements > 0 else "0%"
        
        statistics = MatchStatistics(
            total_requirements=total_requirements,
            matched_count=matched_count,
            missing_count=missing_count,
            match_rate=match_rate
        )
        
        processing_time = int((time.time() - start_time) * 1000)
        
        # 保存历史记录
        history = History(
            user_id=current_user.id,
            type="resume",
            sub_type="match",
            title=f"简历匹配 - {jd.job_title}",
            input_text=request.resume_text[:1000],
            output_text=f"匹配度：{match_score}分",
            metadata_json={
                "jd_id": request.jd_id,
                "match_score": match_score,
                "level": level
            },
            word_count=len(request.resume_text),
            processing_time=processing_time
        )
        
        db.add(history)
        
        # 更新JD使用次数
        jd.use_count += 1
        
        await db.commit()
        await db.refresh(history)
        
        logger.info(f"Resume matched, history_id: {history.id}, score: {match_score}")
        
        return APIResponse(
            code=0,
            message="success",
            data=ResumeMatchResponse(
                history_id=history.id,
                match_score=match_score,
                level=level,
                matched_items=matched_items,
                missing_items=missing_items,
                optimization_suggestions=optimization_suggestions,
                statistics=statistics
            )
        )
    
    except Exception as e:
        logger.error(f"Resume match error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"简历匹配失败: {str(e)}",
            data=None
        )


@router.post("/rewrite", response_model=APIResponse[ResumeRewriteResponse], status_code=status.HTTP_200_OK)
async def rewrite_resume(
    request: ResumeRewriteRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    简历内容改写
    """
    start_time = time.time()
    
    try:
        logger.info(f"User {current_user.id} rewriting resume: {request.direction}")
        
        # 改写方向说明
        direction_map = {
            "highlight_achievement": "突出成果和亮点",
            "add_tech_stack": "补充技术栈细节",
            "quantify_data": "量化数据和成果",
            "clarify_responsibility": "明确职责和贡献",
            "improve_professionalism": "提升专业度"
        }
        
        direction_desc = direction_map.get(request.direction, request.direction)
        
        # 如果提供了JD ID，获取JD信息
        jd_context = ""
        if request.jd_id:
            result = await db.execute(
                select(JDAnalysis).where(
                    JDAnalysis.id == request.jd_id,
                    JDAnalysis.user_id == current_user.id
                )
            )
            jd = result.scalar_one_or_none()
            if jd:
                jd_requirements = jd.analysis_result.get("requirements", {})
                must_have = [item["text"] for item in jd_requirements.get("must_have", [])]
                jd_context = f"\n目标岗位：{jd.job_title}\n关键要求：{', '.join(must_have)}\n"
        
        # 构建AI提示词
        system_prompt = f"""你是一位资深的简历撰写专家和职业规划师，拥有超过15年的简历优化经验。
你精通STAR法则（Situation-Task-Action-Result）、行动动词选择和成果量化表达。

**改写方向：{direction_desc}**

**⚠️ 核心原则：只优化表达，绝不删减内容**

**严格禁止的操作：**
1. ❌ **不能删除或省略原文的任何内容**（包括基本信息、联系方式、经历等）
2. ❌ **不能改变用户的真实信息**（学历、公司、项目名称、时间等）
3. ❌ **不能编造虚假经历或夸大事实**
4. ❌ **不能删除看似不相关的经历**（所有经历都要保留并优化）

**改写原则：**
1. **完整性第一**：必须保留原文的所有内容和段落结构
2. **真实性第一**：只优化表达方式，不改变事实
3. **STAR法则**：情境-任务-行动-结果，让经历更有说服力
4. **行动动词**：使用强有力的动词（如"主导"、"设计"、"优化"而非"参与"、"了解"）
5. **量化成果**：尽量添加数字（用户量、性能提升、时间节省等）
6. **专业表达**：使用行业术语，展现专业度

**各方向的优化重点：**

- **highlight_achievement（突出成果）**：
  - 强调项目影响力和个人贡献
  - 补充数据和量化指标
  - 突出亮点和创新点
  - 示例："参与开发"→"主导开发XX系统，服务10万+用户，将响应时间优化60%"

- **add_tech_stack（补充技术栈）**：
  - 明确技术选型和版本
  - 补充架构和设计模式
  - 体现技术深度和广度
  - 示例："使用Python开发"→"使用Python 3.9 + FastAPI + MySQL + Redis实现微服务架构"

- **quantify_data（量化数据）**：
  - 补充用户量、数据量
  - 添加性能指标、提升比例
  - 体现影响范围和规模
  - 示例："优化系统性能"→"通过引入Redis缓存，将API响应时间从500ms降至80ms，用户体验提升5倍"

- **clarify_responsibility（明确职责）**：
  - 明确角色定位（主导/独立/协作）
  - 具体负责的模块和功能
  - 团队规模和协作方式
  - 示例："参与项目"→"作为核心开发，独立负责用户模块和支付模块，与3名前端工程师协作"

- **improve_professionalism（提升专业度）**：
  - 使用行业标准术语
  - 补充设计思想和方法论
  - 体现系统性思考
  - 示例："写代码"→"采用RESTful API设计规范，遵循Clean Architecture原则，实现高内聚低耦合"

**输出格式（严格的 JSON）：**
```json
{{
  "rewritten": "改写后的完整文本（保持原文结构）",
  "changes": [
    {{"type": "verb", "from_text": "参与", "to_text": "主导", "reason": "使用更强的行动动词，明确职责"}},
    {{"type": "add", "text": "使用Django+MySQL+Redis技术栈", "reason": "补充具体技术栈，展现技术深度"}},
    {{"type": "modify", "from_text": "开发了系统", "to_text": "设计并开发了用户管理系统，支持10万+并发用户", "reason": "量化成果，添加数据支撑"}}
  ],
  "suggestions": [
    "可进一步补充项目的时间跨度（如'历时3个月'）",
    "建议说明在项目中的具体角色占比（如'独立完成70%核心功能'）"
  ]
}}
```

**注意事项：**
- 必须输出完整的 JSON，确保可被直接解析
- 改写要保持原文的基本事实和逻辑结构
- changes 要详细记录每个改动点和理由
- suggestions 给出进一步改进的方向"""
        
        user_prompt = f"""请对以下简历内容进行专业改写优化：

=== 原始文本 ===
{request.text}
{jd_context}
{f'=== 自定义要求 ===\n{request.custom_requirements}' if request.custom_requirements else ''}

=== 改写方向 ===
{direction_desc}

=== 改写要求 ===
⚠️ **必须保留：**
- 保留原文的所有内容，不删除任何段落或信息
- 保留所有基本信息（姓名、联系方式、教育背景等）
- 保留所有工作和项目经历
- 保持原文的结构和段落顺序

✅ **可以优化：**
1. **{direction_desc}**：聚焦这个改写方向
2. **优化表达**：使用STAR法则和行动动词，使描述更专业
3. **补充细节**：在现有基础上添加技术栈、量化数据等
4. **提升专业度**：使用行业术语，优化句式结构
5. **保持真实**：所有优化必须基于原文，不编造虚假信息

请严格按照 JSON 格式返回改写结果、变更记录和进一步建议。
确保"rewritten"字段包含完整的优化后文本，保留原文的所有内容。"""
        
        # 调用AI改写
        response_text = await ai_service.simple_chat(
            prompt=user_prompt,
            system_prompt=system_prompt
        )
        
        # 解析JSON响应
        try:
            result_data = json.loads(clean_json_response(response_text))
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse AI response as JSON: {response_text[:200]}")
            # 使用AI响应作为改写结果
            result_data = {
                "rewritten": response_text,
                "changes": [],
                "suggestions": []
            }
        
        rewritten = result_data.get("rewritten", response_text)
        
        changes = [
            RewriteChange(**change)
            for change in result_data.get("changes", [])
        ]
        
        suggestions = result_data.get("suggestions", [])
        
        # 计算统计
        original_length = len(request.text)
        rewritten_length = len(rewritten)
        improvement_rate = f"{(rewritten_length / original_length * 100 - 100):.0f}%" if original_length > 0 else "0%"
        
        statistics = RewriteStatistics(
            original_length=original_length,
            rewritten_length=rewritten_length,
            improvement_rate=improvement_rate
        )
        
        processing_time = int((time.time() - start_time) * 1000)
        
        # 保存历史记录
        history = History(
            user_id=current_user.id,
            type="resume",
            sub_type=f"rewrite_{request.direction}",
            title=f"简历改写 - {direction_desc}",
            input_text=request.text,
            output_text=rewritten,
            metadata_json={
                "direction": request.direction,
                "jd_id": request.jd_id
            },
            word_count=rewritten_length,
            processing_time=processing_time
        )
        
        db.add(history)
        await db.commit()
        await db.refresh(history)
        
        logger.info(f"Resume rewritten, history_id: {history.id}")
        
        return APIResponse(
            code=0,
            message="success",
            data=ResumeRewriteResponse(
                history_id=history.id,
                original=request.text,
                rewritten=rewritten,
                changes=changes,
                statistics=statistics,
                suggestions=suggestions
            )
        )
    
    except Exception as e:
        logger.error(f"Resume rewrite error: {e}", exc_info=True)
        await db.rollback()
        return APIResponse(
            code=50001,
            message=f"简历改写失败: {str(e)}",
            data=None
        )


@router.post("/export", response_model=APIResponse[ResumeExportResponse], status_code=status.HTTP_200_OK)
async def export_resume(
    request: ResumeExportRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    导出简历PDF（简化实现，返回模拟链接）
    """
    try:
        logger.info(f"User {current_user.id} exporting resume, format: {request.format}")
        
        # 这里是简化实现，实际应该：
        # 1. 使用 reportlab 或 python-docx 生成文件
        # 2. 上传到云存储（如OSS）
        # 3. 返回下载链接
        
        # 模拟生成文件
        from datetime import datetime, timedelta
        
        file_name = f"resume_{current_user.id}_{int(time.time())}.{request.format}"
        
        # 模拟URL（实际应该是真实的云存储URL）
        download_url = f"https://cdn.example.com/exports/{file_name}"
        preview_url = f"https://cdn.example.com/previews/{file_name}.png"
        
        expires_at = datetime.now() + timedelta(hours=24)
        
        # 模拟文件大小（实际应该是真实文件大小）
        file_size = len(request.resume_text) * 100
        
        logger.info(f"Resume export simulated: {file_name}")
        
        return APIResponse(
            code=0,
            message="success",
            data=ResumeExportResponse(
                download_url=download_url,
                expires_at=expires_at.strftime("%Y-%m-%d %H:%M:%S"),
                file_size=file_size,
                preview_url=preview_url
            )
        )
    
    except Exception as e:
        logger.error(f"Resume export error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"简历导出失败: {str(e)}",
            data=None
        )


@router.post("/parse-file", response_model=APIResponse[FileParseResponse], status_code=status.HTTP_200_OK)
async def parse_file(
    file: UploadFile = File(..., description="上传的文件（PDF或DOCX）"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    解析简历文件（PDF或Word）
    """
    start_time = time.time()
    
    try:
        logger.info(f"User {current_user.id} parsing file: {file.filename}, type: {file.content_type}")
        
        # 验证文件类型
        file_ext = file.filename.lower().split('.')[-1] if '.' in file.filename else ''
        
        if file_ext not in ['pdf', 'docx', 'doc']:
            return APIResponse(
                code=40001,
                message="不支持的文件格式，仅支持 PDF 和 DOCX",
                data=None
            )
        
        # 读取文件内容
        file_content = await file.read()
        
        # 验证文件大小（限制10MB）
        max_size = 10 * 1024 * 1024  # 10MB
        if len(file_content) > max_size:
            return APIResponse(
                code=40001,
                message=f"文件过大，最大支持10MB（当前：{len(file_content) / 1024 / 1024:.2f}MB）",
                data=None
            )
        
        # 解析文件
        text = ""
        page_count = None
        
        if file_ext == 'pdf':
            # 解析PDF
            try:
                import PyPDF2
                import io
                
                pdf_file = io.BytesIO(file_content)
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                
                page_count = len(pdf_reader.pages)
                
                # 提取所有页面的文本
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                logger.info(f"PDF parsed: {page_count} pages, {len(text)} chars")
            
            except Exception as e:
                logger.error(f"PDF parse error: {e}")
                return APIResponse(
                    code=50001,
                    message=f"PDF解析失败: {str(e)}",
                    data=None
                )
        
        elif file_ext in ['docx', 'doc']:
            # 解析Word
            try:
                from docx import Document
                import io
                
                doc_file = io.BytesIO(file_content)
                doc = Document(doc_file)
                
                # 提取所有段落的文本
                for paragraph in doc.paragraphs:
                    text += paragraph.text + "\n"
                
                # 提取表格中的文本
                for table in doc.tables:
                    for row in table.rows:
                        for cell in row.cells:
                            text += cell.text + " "
                    text += "\n"
                
                logger.info(f"DOCX parsed: {len(doc.paragraphs)} paragraphs, {len(text)} chars")
            
            except Exception as e:
                logger.error(f"DOCX parse error: {e}")
                return APIResponse(
                    code=50001,
                    message=f"Word文档解析失败: {str(e)}",
                    data=None
                )
        
        # 清理文本
        text = text.strip()
        
        if not text:
            return APIResponse(
                code=40001,
                message="无法从文件中提取文本内容",
                data=None
            )
        
        # 计算统计信息
        char_count = len(text)
        
        # 中文字数统计
        import re
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        english_words = len(re.findall(r'\b[a-zA-Z]+\b', text))
        word_count = chinese_chars + english_words
        
        parse_time = int((time.time() - start_time) * 1000)
        
        logger.info(f"File parsed successfully: {file.filename}, {word_count} words, {parse_time}ms")
        
        return APIResponse(
            code=0,
            message="success",
            data=FileParseResponse(
                text=text,
                file_name=file.filename,
                file_type=file_ext,
                page_count=page_count,
                word_count=word_count,
                char_count=char_count,
                parse_time=parse_time
            )
        )
    
    except Exception as e:
        logger.error(f"File parse error: {e}", exc_info=True)
        return APIResponse(
            code=50001,
            message=f"文件解析失败: {str(e)}",
            data=None
        )
