#!/usr/bin/env python3
"""
自动排班助手 - 桌面应用程序
运行方式: python3 run.py 或直接双击运行
"""

import sys
import os


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    sys.path.insert(0, script_dir)
    
    try:
        import tkinter as tk
        from main import AutoScheduleApp
        
        root = tk.Tk()
        app = AutoScheduleApp(root)
        root.mainloop()
    except ImportError as e:
        print(f"错误: 缺少必要的模块 - {e}")
        print("请确保您的Python安装包含tkinter模块")
        sys.exit(1)
    except Exception as e:
        print(f"程序启动失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
