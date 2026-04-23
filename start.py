#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
二手物品交易管理工具 - 启动脚本
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import tkinter as tk
from gui.main_window import MainWindow


def main():
    print("=" * 50)
    print("  二手物品交易管理工具 v1.0")
    print("=" * 50)
    print("\n正在启动图形界面...")
    print("数据文件将保存在项目目录下的 'data' 文件夹中")
    
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
