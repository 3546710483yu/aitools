# 初始化邮件场景数据

import asyncio
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select
from app.database import AsyncSession, engine
from app.models.email_scene import EmailScene


INITIAL_SCENES = [
    {
        "scene_id": "leave_request",
        "name": "请假申请",
        "description": "向上级请假",
        "category": "work",
        "icon": "🏖",
        "fields": [
            {
                "name": "recipient",
                "label": "收件人",
                "type": "text",
                "required": True,
                "placeholder": "请输入收件人姓名",
                "default_value": ""
            },
            {
                "name": "leaveType",
                "label": "请假类型",
                "type": "select",
                "required": True,
                "options": ["病假", "事假", "年假", "调休"],
                "default_value": "事假"
            },
            {
                "name": "startDate",
                "label": "开始日期",
                "type": "date",
                "required": True
            },
            {
                "name": "endDate",
                "label": "结束日期",
                "type": "date",
                "required": True
            },
            {
                "name": "reason",
                "label": "请假原因",
                "type": "textarea",
                "required": True,
                "placeholder": "请简要说明请假原因"
            },
            {
                "name": "handover",
                "label": "工作交接人",
                "type": "text",
                "required": False
            }
        ],
        "default_tone": "formal",
        "default_style": "concise",
        "prompt_template": "生成一封请假申请邮件",
        "sort_order": 100
    },
    {
        "scene_id": "internship_application",
        "name": "实习申请",
        "description": "向公司申请实习岗位",
        "category": "job",
        "icon": "📝",
        "fields": [
            {
                "name": "company",
                "label": "公司名称",
                "type": "text",
                "required": True,
                "placeholder": "请输入公司名称"
            },
            {
                "name": "position",
                "label": "申请岗位",
                "type": "text",
                "required": True,
                "placeholder": "请输入申请的岗位"
            },
            {
                "name": "school",
                "label": "学校",
                "type": "text",
                "required": True,
                "placeholder": "请输入学校名称"
            },
            {
                "name": "major",
                "label": "专业",
                "type": "text",
                "required": True,
                "placeholder": "请输入专业"
            },
            {
                "name": "grade",
                "label": "年级",
                "type": "text",
                "required": True,
                "placeholder": "如：大三"
            },
            {
                "name": "skills",
                "label": "技能特长",
                "type": "textarea",
                "required": True,
                "placeholder": "请列举您的相关技能和特长"
            },
            {
                "name": "duration",
                "label": "实习期限",
                "type": "text",
                "required": False,
                "placeholder": "如：3个月"
            }
        ],
        "default_tone": "formal",
        "default_style": "detailed",
        "prompt_template": "生成一封实习申请邮件",
        "sort_order": 95
    },
    {
        "scene_id": "work_report",
        "name": "工作汇报",
        "description": "向上级汇报工作进展",
        "category": "work",
        "icon": "📊",
        "fields": [
            {
                "name": "recipient",
                "label": "收件人",
                "type": "text",
                "required": True,
                "placeholder": "请输入收件人姓名"
            },
            {
                "name": "period",
                "label": "汇报周期",
                "type": "select",
                "required": True,
                "options": ["日报", "周报", "月报", "季度报告"],
                "default_value": "周报"
            },
            {
                "name": "completed",
                "label": "已完成工作",
                "type": "textarea",
                "required": True,
                "placeholder": "请列举本周期已完成的工作"
            },
            {
                "name": "inProgress",
                "label": "进行中工作",
                "type": "textarea",
                "required": False,
                "placeholder": "请列举正在进行的工作"
            },
            {
                "name": "nextPlan",
                "label": "下周期计划",
                "type": "textarea",
                "required": True,
                "placeholder": "请列举下周期的工作计划"
            },
            {
                "name": "issues",
                "label": "遇到的问题",
                "type": "textarea",
                "required": False,
                "placeholder": "请说明遇到的问题或需要的支持"
            }
        ],
        "default_tone": "formal",
        "default_style": "detailed",
        "prompt_template": "生成一封工作汇报邮件",
        "sort_order": 90
    },
    {
        "scene_id": "business_cooperation",
        "name": "商务合作",
        "description": "洽谈商务合作事宜",
        "category": "daily",
        "icon": "🤝",
        "fields": [
            {
                "name": "company",
                "label": "对方公司",
                "type": "text",
                "required": True,
                "placeholder": "请输入对方公司名称"
            },
            {
                "name": "contact",
                "label": "联系人",
                "type": "text",
                "required": True,
                "placeholder": "请输入联系人姓名"
            },
            {
                "name": "purpose",
                "label": "合作目的",
                "type": "textarea",
                "required": True,
                "placeholder": "请说明合作的目的和意向"
            },
            {
                "name": "advantages",
                "label": "我方优势",
                "type": "textarea",
                "required": True,
                "placeholder": "请说明我方的优势和资源"
            },
            {
                "name": "expectations",
                "label": "期望成果",
                "type": "textarea",
                "required": False,
                "placeholder": "请说明期望达成的合作成果"
            }
        ],
        "default_tone": "formal",
        "default_style": "detailed",
        "prompt_template": "生成一封商务合作邮件",
        "sort_order": 85
    },
    {
        "scene_id": "thank_you_letter",
        "name": "感谢信",
        "description": "表达感谢之情",
        "category": "daily",
        "icon": "💝",
        "fields": [
            {
                "name": "recipient",
                "label": "收件人",
                "type": "text",
                "required": True,
                "placeholder": "请输入收件人姓名"
            },
            {
                "name": "reason",
                "label": "感谢原因",
                "type": "textarea",
                "required": True,
                "placeholder": "请说明感谢的原因"
            },
            {
                "name": "details",
                "label": "具体事例",
                "type": "textarea",
                "required": False,
                "placeholder": "可以描述具体的事例或细节"
            },
            {
                "name": "impact",
                "label": "对我的影响",
                "type": "textarea",
                "required": False,
                "placeholder": "说明对您的帮助或影响"
            }
        ],
        "default_tone": "friendly",
        "default_style": "sincere",
        "prompt_template": "生成一封感谢信",
        "sort_order": 80
    },
    {
        "scene_id": "meeting_invitation",
        "name": "会议邀请",
        "description": "邀请参加会议",
        "category": "work",
        "icon": "📅",
        "fields": [
            {
                "name": "recipient",
                "label": "收件人",
                "type": "text",
                "required": True,
                "placeholder": "请输入收件人姓名"
            },
            {
                "name": "meetingTitle",
                "label": "会议主题",
                "type": "text",
                "required": True,
                "placeholder": "请输入会议主题"
            },
            {
                "name": "meetingTime",
                "label": "会议时间",
                "type": "text",
                "required": True,
                "placeholder": "如：2025年10月28日 14:00-16:00"
            },
            {
                "name": "location",
                "label": "会议地点",
                "type": "text",
                "required": True,
                "placeholder": "请输入会议地点或线上会议链接"
            },
            {
                "name": "agenda",
                "label": "会议议程",
                "type": "textarea",
                "required": True,
                "placeholder": "请说明会议的主要议程"
            },
            {
                "name": "preparation",
                "label": "准备事项",
                "type": "textarea",
                "required": False,
                "placeholder": "需要参会者提前准备的内容"
            }
        ],
        "default_tone": "formal",
        "default_style": "detailed",
        "prompt_template": "生成一封会议邀请邮件",
        "sort_order": 75
    },
    {
        "scene_id": "academic_inquiry",
        "name": "学术咨询",
        "description": "向导师或专家请教学术问题",
        "category": "academic",
        "icon": "🎓",
        "fields": [
            {
                "name": "recipient",
                "label": "收件人",
                "type": "text",
                "required": True,
                "placeholder": "请输入收件人姓名和职称"
            },
            {
                "name": "background",
                "label": "背景介绍",
                "type": "textarea",
                "required": True,
                "placeholder": "简要介绍您的背景和研究方向"
            },
            {
                "name": "question",
                "label": "咨询问题",
                "type": "textarea",
                "required": True,
                "placeholder": "请详细说明您的问题"
            },
            {
                "name": "reference",
                "label": "参考资料",
                "type": "textarea",
                "required": False,
                "placeholder": "已查阅的相关资料或文献"
            }
        ],
        "default_tone": "formal",
        "default_style": "detailed",
        "prompt_template": "生成一封学术咨询邮件",
        "sort_order": 70
    },
    {
        "scene_id": "complaint_feedback",
        "name": "投诉反馈",
        "description": "反馈问题或投诉",
        "category": "daily",
        "icon": "📢",
        "fields": [
            {
                "name": "recipient",
                "label": "收件人/部门",
                "type": "text",
                "required": True,
                "placeholder": "请输入收件人或部门"
            },
            {
                "name": "issue",
                "label": "问题描述",
                "type": "textarea",
                "required": True,
                "placeholder": "请详细描述遇到的问题"
            },
            {
                "name": "impact",
                "label": "影响说明",
                "type": "textarea",
                "required": True,
                "placeholder": "说明问题带来的影响"
            },
            {
                "name": "expectation",
                "label": "期望解决方案",
                "type": "textarea",
                "required": False,
                "placeholder": "说明您期望的解决方案"
            }
        ],
        "default_tone": "formal",
        "default_style": "detailed",
        "prompt_template": "生成一封投诉反馈邮件",
        "sort_order": 65
    }
]


async def init_scenes():
    """初始化邮件场景数据"""
    async with AsyncSession(engine) as session:
        try:
            for scene_data in INITIAL_SCENES:
                # 检查场景是否已存在
                result = await session.execute(
                    select(EmailScene).where(EmailScene.scene_id == scene_data["scene_id"])
                )
                existing = result.scalar_one_or_none()
                
                if existing:
                    print(f"✓ 场景已存在: {scene_data['name']} ({scene_data['scene_id']})")
                    continue
                
                # 创建新场景
                scene = EmailScene(**scene_data)
                session.add(scene)
                print(f"+ 添加场景: {scene_data['name']} ({scene_data['scene_id']})")
            
            await session.commit()
            print(f"\n✅ 成功初始化 {len(INITIAL_SCENES)} 个邮件场景！")
        
        except Exception as e:
            print(f"\n❌ 初始化失败: {e}")
            await session.rollback()
            raise


if __name__ == "__main__":
    print("开始初始化邮件场景数据...\n")
    asyncio.run(init_scenes())

