#!/bin/bash
# 启动简易图片编辑器

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "正在创建虚拟环境..."
    python3 -m venv venv
    
    echo "正在安装依赖..."
    source venv/bin/activate
    pip install -r requirements.txt
fi

# 激活虚拟环境并运行程序
echo "正在启动简易图片编辑器..."
source venv/bin/activate
python image_editor.py