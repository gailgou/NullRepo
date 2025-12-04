#!/usr/bin/env python3
"""视频播放器启动脚本"""

import sys
import os
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

try:
    from video_player import VideoPlayer
    import tkinter as tk
    
    print("正在启动视频播放器...")
    
    # 创建主窗口
    root = tk.Tk()
    
    # 创建播放器实例
    player = VideoPlayer(root)
    
    # 设置窗口关闭事件
    root.protocol("WM_DELETE_WINDOW", player.on_closing)
    
    # 启动主循环
    root.mainloop()
    
except ImportError as e:
    print(f"导入错误: {e}")
    print("请确保已安装所有依赖:")
    print("pip3 install -r requirements.txt --break-system-packages")
    input("按回车键退出...")
except Exception as e:
    print(f"启动播放器时发生错误: {e}")
    input("按回车键退出...")