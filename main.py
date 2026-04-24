import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys
from datetime import datetime

# 添加当前目录到模块搜索路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import APP_CONFIG, DB_CONFIG
from database import Database, init_database
from crypto import CryptoManager
from gui.main_window import MainWindow
from gui.login_window import LoginWindow


def ensure_directories():
    """确保必要的目录存在"""
    for dir_path in [APP_CONFIG['data_dir'], APP_CONFIG['images_dir'], APP_CONFIG['backup_dir']]:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)


def main():
    """主程序入口"""
    try:
        # 确保目录存在
        ensure_directories()
        
        # 初始化数据库
        db_file = os.path.join(APP_CONFIG['data_dir'], DB_CONFIG['db_name'])
        db_exists = os.path.exists(db_file)
        
        # 创建根窗口（用于登录对话框）
        root = tk.Tk()
        root.withdraw()  # 隐藏主窗口
        
        # 初始化加密管理器
        crypto = CryptoManager(APP_CONFIG['data_dir'])
        
        # 检查是否需要设置密码
        if not db_exists:
            # 首次运行，需要设置主密码
            from gui.setup_window import SetupWindow
            setup_window = SetupWindow(root, crypto)
            setup_window.wait_window()
            
            if not setup_window.success:
                messagebox.showerror("错误", "必须设置密码才能使用程序")
                root.destroy()
                return
            
            # 初始化数据库
            init_database(db_file)
        else:
            # 检查数据库是否加密
            if crypto.is_db_encrypted():
                # 需要登录
                login_window = LoginWindow(root, crypto)
                login_window.wait_window()
                
                if not login_window.success:
                    messagebox.showerror("错误", "密码错误或取消登录")
                    root.destroy()
                    return
            else:
                # 数据库未加密，直接进入
                pass
        
        # 初始化数据库连接
        db = Database(db_file)
        
        # 创建主窗口
        root.deiconify()
        main_window = MainWindow(root, db, crypto)
        
        # 主循环
        root.mainloop()
        
        # 清理
        db.close()
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        messagebox.showerror("严重错误", f"程序启动失败：\n{str(e)}")


if __name__ == "__main__":
    main()
