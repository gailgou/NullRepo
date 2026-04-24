import tkinter as tk
from tkinter import ttk, messagebox


class LoginWindow(tk.Toplevel):
    """登录验证窗口"""
    
    def __init__(self, parent: tk.Tk, crypto_manager):
        super().__init__(parent)
        
        self.parent = parent
        self.crypto = crypto_manager
        self.success = False
        self.attempts = 0
        self.max_attempts = 5
        
        self.title("登录 - 隐私日记")
        self.geometry("400x300")
        self.resizable(False, False)
        
        self._center_window()
        self._create_widgets()
        
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        
        self.after(100, self._bring_to_front)
    
    def _center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def _bring_to_front(self):
        self.lift()
        self.focus_force()
        self.grab_set()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="30")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(
            main_frame, 
            text="🔒 隐私日记", 
            font=("PingFang SC", 22, "bold")
        )
        title_label.pack(pady=(0, 5))
        
        subtitle_label = ttk.Label(
            main_frame,
            text="请输入主密码以解锁您的日记",
            font=("PingFang SC", 12)
        )
        subtitle_label.pack(pady=(0, 25))
        
        password_frame = ttk.Frame(main_frame)
        password_frame.pack(fill=tk.X, pady=8)
        
        ttk.Label(password_frame, text="主密码:", font=("PingFang SC", 12)).pack(anchor=tk.W)
        self.password_entry = ttk.Entry(password_frame, show="●", font=("PingFang SC", 16))
        self.password_entry.pack(fill=tk.X, pady=8)
        
        self.attempt_label = ttk.Label(
            main_frame,
            text="",
            font=("PingFang SC", 10),
            foreground="#FF3B30"
        )
        self.attempt_label.pack(pady=8)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=15)
        
        login_btn = ttk.Button(
            button_frame, 
            text="登录", 
            command=self._do_login,
            style='Accent.TButton'
        )
        login_btn.pack(side=tk.RIGHT, padx=5)
        
        cancel_btn = ttk.Button(
            button_frame, 
            text="取消", 
            command=self._on_close
        )
        cancel_btn.pack(side=tk.RIGHT, padx=5)
        
        self.password_entry.bind('<Return>', lambda e: self._do_login())
        
        self.password_entry.focus_set()
    
    def _do_login(self):
        password = self.password_entry.get()
        
        if not password:
            messagebox.showwarning("提示", "请输入密码", parent=self)
            return
        
        if self.crypto.verify_master_password(password):
            self.success = True
            self.grab_release()
            self.destroy()
        else:
            self.attempts += 1
            remaining = self.max_attempts - self.attempts
            
            if remaining <= 0:
                messagebox.showerror(
                    "错误", 
                    f"密码错误次数过多\n程序将退出", 
                    parent=self
                )
                self.success = False
                self.grab_release()
                self.destroy()
                if self.parent.winfo_exists():
                    self.parent.destroy()
            else:
                self.attempt_label.config(
                    text=f"密码错误，剩余尝试次数：{remaining}"
                )
                self.password_entry.delete(0, tk.END)
                self.password_entry.focus_set()
    
    def _on_close(self):
        if messagebox.askyesno("确认", "确定要退出吗？", parent=self):
            self.success = False
            self.grab_release()
            self.destroy()
