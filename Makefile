# 视频播放器 Makefile

# Python 命令
PYTHON := python3
PIP := pip3

# 目标
.PHONY: install run run-with-config test clean help

# 安装依赖
install:
	@echo "安装依赖..."
	$(PIP) install -r requirements.txt
	@echo "依赖安装完成！"

# 运行播放器（基本版本）
run:
	@echo "启动视频播放器..."
	$(PYTHON) video_player.py

# 运行播放器（带配置文件版本）
run-with-config:
	@echo "启动带配置文件的视频播放器..."
	$(PYTHON) video_player_with_config.py

# 运行测试
test:
	@echo "运行测试..."
	$(PYTHON) -m pytest test_video_player.py -v

# 清理临时文件
clean:
	@echo "清理临时文件..."
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -type d -prune -exec rm -rf {} \;
	find . -name "*.log" -delete
	@echo "清理完成！"

# 帮助信息
help:
	@echo "可用命令："
	@echo "  make install          - 安装依赖"
	@echo "  make run              - 运行基本版本播放器"
	@echo "  make run-with-config  - 运行带配置文件的播放器"
	@echo "  make test             - 运行测试"
	@echo "  make clean            - 清理临时文件"
	@echo "  make help             - 显示此帮助信息"

# 默认目标
.DEFAULT_GOAL := help