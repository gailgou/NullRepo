#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
二手物品交易管理工具
主入口文件
"""

import tkinter as tk
from gui.main_window import MainWindow


def main():
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
