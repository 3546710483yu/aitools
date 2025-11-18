# SQLAlchemy 模型

from app.models.user import User
from app.models.history import History
from app.models.jd_analysis import JDAnalysis
from app.models.resume_template import ResumeTemplate
from app.models.email_scene import EmailScene
from app.models.feedback import Feedback
from app.models.usage_stats import UsageStats
from app.models.ai_call_log import AICallLog
from app.models.share_link import ShareLink
from app.models.user_tag import UserTag
from app.models.history_tag import HistoryTag
from app.models.vip_package import VIPPackage
from app.models.user_vip_subscription import UserVIPSubscription
from app.models.forum_category import ForumCategory
from app.models.forum_post import ForumPost
from app.models.forum_post_media import ForumPostMedia
from app.models.forum_comment import ForumComment
from app.models.forum_like import ForumLike
from app.models.forum_favorite import ForumFavorite
from app.models.writing_template import WritingTemplate
from app.models.writing_task import WritingTask
from app.models.sentence_library import SentenceLibrary
from app.models.user_glossary import UserGlossary
from app.models.writing_prompt import WritingPrompt
from app.models.writing_statistics import WritingStatistics
from app.models.rewrite_config import RewriteConfig
from app.models.ai_image_generation import AIImageGeneration
from app.models.ai_video_generation import AIVideoGeneration

__all__ = [
    "User",
    "History",
    "JDAnalysis",
    "ResumeTemplate",
    "EmailScene",
    "Feedback",
    "UsageStats",
    "AICallLog",
    "ShareLink",
    "UserTag",
    "HistoryTag",
    "VIPPackage",
    "UserVIPSubscription",
    "ForumCategory",
    "ForumPost",
    "ForumPostMedia",
    "ForumComment",
    "ForumLike",
    "ForumFavorite",
    "WritingTemplate",
    "WritingTask",
    "SentenceLibrary",
    "UserGlossary",
    "WritingPrompt",
    "WritingStatistics",
    "RewriteConfig",
    "AIImageGeneration",
    "AIVideoGeneration",
]

