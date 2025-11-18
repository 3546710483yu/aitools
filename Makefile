# ================================
# Makefile - 常用命令快捷方式
# ================================

.PHONY: help install dev clean test run format lint migrate init-db

# 默认目标：显示帮助
help:
	@echo "Smart Text Assistant - 可用命令："
	@echo ""
	@echo "  make install      - 安装项目依赖"
	@echo "  make dev          - 安装开发依赖"
	@echo "  make run          - 启动开发服务器"
	@echo "  make test         - 运行测试"
	@echo "  make format       - 格式化代码"
	@echo "  make lint         - 代码检查"
	@echo "  make init-db      - 初始化数据库"
	@echo "  make migrate      - 运行数据库迁移"
	@echo "  make clean        - 清理临时文件"
	@echo ""

# 安装生产依赖
install:
	pip install -r requirements.txt

# 安装开发依赖
dev:
	pip install -r requirements-dev.txt

# 运行开发服务器
run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 运行测试
test:
	pytest tests/ -v --cov=app --cov-report=html

# 格式化代码
format:
	black app/ tests/
	isort app/ tests/

# 代码检查
lint:
	flake8 app/ tests/
	mypy app/
	black --check app/ tests/

# 初始化数据库
init-db:
	python scripts/init_db.py

# 数据库迁移
migrate:
	alembic upgrade head

# 创建新的迁移
migration:
	alembic revision --autogenerate -m "$(msg)"

# 清理临时文件
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.log" -delete
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -rf dist
	rm -rf build
	rm -rf *.egg-info

# Docker 相关
docker-build:
	docker build -t smart-text-assistant -f docker/Dockerfile .

docker-run:
	docker-compose -f docker/docker-compose.yml up -d

docker-stop:
	docker-compose -f docker/docker-compose.yml down

docker-logs:
	docker-compose -f docker/docker-compose.yml logs -f

