import tkinter as tk
from tkinter import ttk
from data.storage import StorageManager
from data.record_manager import RecordManager
from utils.encryption import EncryptionManager
from ui.login_window import LoginWindow
from ui.main_window import MainWindow


class PasswordManagerApp:
    def __init__(self):
        self.storage_manager = StorageManager()
        self.encryption_manager = None
        self.record_manager = None
        
        self.root = tk.Tk()
        self.root.withdraw()
        
        self._start_login()
    
    def _start_login(self):
        login_root = tk.Toplevel()
        self.login_window = LoginWindow(
            login_root, 
            self.storage_manager,
            self._on_login_success
        )
        login_root.mainloop()
    
    def _on_login_success(self, master_password: str):
        config = self.storage_manager.load_config()
        salt = config.get("salt")
        
        if salt is None:
            import tkinter.messagebox as messagebox
            messagebox.showerror("错误", "配置文件损坏，请重新设置主密码")
            self._reset_and_restart()
            return
        
        try:
            self.encryption_manager = EncryptionManager(master_password, salt)
            self.record_manager = RecordManager(self.encryption_manager)
        except Exception as e:
            import tkinter.messagebox as messagebox
            messagebox.showerror("错误", f"初始化加密管理器失败: {e}")
            return
        
        self._show_main_window()
    
    def _reset_and_restart(self):
        import shutil
        try:
            shutil.rmtree(self.storage_manager.data_dir)
        except Exception:
            pass
        
        import tkinter.messagebox as messagebox
        messagebox.showinfo("提示", "配置已重置，请重新启动程序设置主密码")
        
        self.root.quit()
        import sys
        sys.exit(0)
    
    def _show_main_window(self):
        self.root.deiconify()
        self.main_window = MainWindow(
            self.root,
            self.record_manager,
            self.storage_manager
        )
        self.root.mainloop()


def main():
    app = PasswordManagerApp()


if __name__ == "__main__":
    main()
