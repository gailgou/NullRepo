import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional


class LoginWindow:
    """登录验证窗口"""
    
    def __init__(self, parent: tk.Tk, crypto_manager):
        """
        初始化登录窗口
        
        Args:
            parent: 父窗口
            crypto_manager: 加密管理器实例
        """
        self.parent = parent
        self.crypto = crypto_manager
        self.success = False
        self.attempts = 0
        self.max_attempts = 5
        
        self.window = tk.Toplevel(parent)
        self.window.title("登录 - 隐私日记")
        self.window.geometry("400x250")
        self.window.resizable(False, False)
        self.window.transient(parent)
        self.window.grab_set()
        
        self._center_window()
        self._create_widgets()
        
        self.window.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _center_window(self):
        """将窗口居中显示"""
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def _create_widgets(self):
        """创建界面组件"""
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(
            main_frame, 
            text="隐私日记", 
            font=("PingFang SC", 18, "bold")
        )
        title_label.pack(pady=(0, 5))
        
        subtitle_label = ttk.Label(
            main_frame,
            text="请输入主密码以解锁您的日记",
            font=("PingFang SC", 11)
        )
        subtitle_label.pack(pady=(0, 20))
        
        password_frame = ttk.Frame(main_frame)
        password_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(password_frame, text="主密码:", font=("PingFang SC", 11)).pack(anchor=tk.W)
        self.password_entry = ttk.Entry(password_frame, show="●", font=("PingFang SC", 14))
        self.password_entry.pack(fill=tk.X, pady=5)
        self.password_entry.focus_set()
        
        self.attempt_label = ttk.Label(
            main_frame,
            text="",
            font=("PingFang SC", 9),
            foreground="red"
        )
        self.attempt_label.pack(pady=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(
            button_frame, 
            text="登录", 
            command=self._do_login
        ).pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(
            button_frame, 
            text="取消", 
            command=self._on_close
        ).pack(side=tk.RIGHT, padx=5)
        
        self.password_entry.bind('<Return>', lambda e: self._do_login())
    
    def _do_login(self):
        """执行登录验证"""
        password = self.password_entry.get()
        
        if not password:
            messagebox.showwarning("提示", "请输入密码", parent=self.window)
            return
        
        if self.crypto.verify_master_password(password):
            self.success = True
            self.window.destroy()
        else:
            self.attempts += 1
            remaining = self.max_attempts - self.attempts
            
            if remaining <= 0:
                messagebox.showerror(
                    "错误", 
                    f"密码错误次数过多\n程序将退出", 
                    parent=self.window
                )
                self.success = False
                self.window.destroy()
                self.parent.destroy()
            else:
                self.attempt_label.config(
                    text=f"密码错误，剩余尝试次数：{remaining}"
                )
                self.password_entry.delete(0, tk.END)
                self.password_entry.focus_set()
    
    def _on_close(self):
        """关闭窗口"""
        if messagebox.askyesno("确认", "确定要退出吗？", parent=self.window):
            self.success = False
            self.window.destroy()
