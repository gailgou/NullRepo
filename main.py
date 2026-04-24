import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import APP_CONFIG, DB_CONFIG
from database import Database, init_database
from crypto import CryptoManager
from gui.main_window import MainWindow
from gui.login_window import LoginWindow


def ensure_directories():
    for dir_path in [APP_CONFIG['data_dir'], APP_CONFIG['images_dir'], APP_CONFIG['backup_dir']]:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)


def main():
    try:
        ensure_directories()
        
        db_file = os.path.join(APP_CONFIG['data_dir'], DB_CONFIG['db_name'])
        db_exists = os.path.exists(db_file)
        
        root = tk.Tk()
        root.title(APP_CONFIG['app_name'])
        root.geometry(APP_CONFIG['window_size'])
        root.minsize(*APP_CONFIG['min_window_size'])
        
        style = ttk.Style()
        style.theme_use('aqua')
        
        crypto = CryptoManager(APP_CONFIG['data_dir'])
        
        if not db_exists:
            from gui.setup_window import SetupWindow
            
            root.withdraw()
            
            setup_window = SetupWindow(root, crypto)
            setup_window.wait_window()
            
            if not setup_window.success:
                if root.winfo_exists():
                    root.destroy()
                return
            
            init_database(db_file)
        else:
            if crypto.is_db_encrypted():
                root.withdraw()
                
                login_window = LoginWindow(root, crypto)
                login_window.wait_window()
                
                if not login_window.success:
                    if root.winfo_exists():
                        root.destroy()
                    return
        
        db = Database(db_file)
        
        root.deiconify()
        root.lift()
        root.focus_force()
        root.update()
        
        main_window = MainWindow(root, db, crypto)
        
        root.mainloop()
        
        db.close()
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        
        try:
            temp_root = tk.Tk()
            temp_root.withdraw()
            messagebox.showerror("严重错误", f"程序启动失败：\n{str(e)}")
            temp_root.destroy()
        except:
            pass


if __name__ == "__main__":
    main()
