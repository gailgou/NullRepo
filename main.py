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
        
        self.encryption_manager = EncryptionManager(master_password, salt)
        self.record_manager = RecordManager(self.encryption_manager)
        
        encrypted_records = self.storage_manager.load_records()
        if encrypted_records:
            try:
                self.record_manager.load_records(encrypted_records)
            except Exception as e:
                import tkinter.messagebox as messagebox
                messagebox.showerror("错误", f"加载记录失败: {e}")
        
        self._show_main_window()
    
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
