#!/bin/bash

# 多类别场景识别程序启动脚本
# 支持 Mac OS

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cd "$SCRIPT_DIR"

if [ -d "venv" ]; then
    echo "使用现有的虚拟环境..."
    source venv/bin/activate
else
    echo "创建虚拟环境..."
    python3 -m venv venv
    source venv/bin/activate
    echo "安装依赖..."
    pip install --upgrade pip
    pip install -r requirements.txt
fi

echo "启动程序..."
python3 scene_classifier.py
