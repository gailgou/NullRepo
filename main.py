#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
校园/社团活动报名签到系统
本地版 - 纯 JSON 存储
"""

import tkinter as tk
from gui_app import ActivityApp
from logger_config import log_operation

def main():
    """主函数"""
    log_operation("系统启动", "开始初始化活动报名签到系统")
    
    root = tk.Tk()
    
    # 设置主题
    try:
        from tkinter import ttk
        style = ttk.Style()
        # 使用系统默认主题
        available_themes = style.theme_names()
        if 'clam' in available_themes:
            style.theme_use('clam')
        elif 'default' in available_themes:
            style.theme_use('default')
    except Exception as e:
        log_operation("主题设置", f"主题设置失败: {str(e)}", "WARNING")
    
    # 创建应用
    app = ActivityApp(root)
    
    # 设置窗口居中
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    # 启动主循环
    log_operation("系统启动", "活动报名签到系统已就绪，进入主循环")
    root.mainloop()
    
    log_operation("系统退出", "活动报名签到系统已退出")

if __name__ == "__main__":
    main()
