# Alembic 迁移环境配置
# 此文件用于配置 Alembic 的迁移环境

from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import os
import sys
from pathlib import Path

# 将项目根目录添加到 Python 路径
sys.path.append(str(Path(__file__).resolve().parents[1]))

# 导入应用配置和模型
from app.config import settings
from app.database import Base
from app.models import *  # noqa: 导入所有模型以便 Alembic 检测

# Alembic Config 对象
config = context.config

# 设置数据库 URL（从环境变量读取）
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 设置 target_metadata 为 Base.metadata
target_metadata = Base.metadata

# 其他配置...

