import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional


class SetupWindow:
    """首次运行设置密码窗口"""
    
    def __init__(self, parent: tk.Tk, crypto_manager):
        """
        初始化设置窗口
        
        Args:
            parent: 父窗口
            crypto_manager: 加密管理器实例
        """
        self.parent = parent
        self.crypto = crypto_manager
        self.success = False
        
        self.window = tk.Toplevel(parent)
        self.window.title("设置主密码 - 隐私日记")
        self.window.geometry("400x300")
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
            text="欢迎使用隐私日记", 
            font=("PingFang SC", 16, "bold")
        )
        title_label.pack(pady=(0, 10))
        
        desc_label = ttk.Label(
            main_frame,
            text="请设置主密码以保护您的日记安全\n密码设置后将用于每次启动验证",
            font=("PingFang SC", 11),
            justify=tk.CENTER
        )
        desc_label.pack(pady=(0, 20))
        
        password_frame = ttk.Frame(main_frame)
        password_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(password_frame, text="主密码:", font=("PingFang SC", 11)).pack(anchor=tk.W)
        self.password_entry = ttk.Entry(password_frame, show="●", font=("PingFang SC", 12))
        self.password_entry.pack(fill=tk.X, pady=5)
        self.password_entry.focus_set()
        
        confirm_frame = ttk.Frame(main_frame)
        confirm_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(confirm_frame, text="确认密码:", font=("PingFang SC", 11)).pack(anchor=tk.W)
        self.confirm_entry = ttk.Entry(confirm_frame, show="●", font=("PingFang SC", 12))
        self.confirm_entry.pack(fill=tk.X, pady=5)
        
        hint_label = ttk.Label(
            main_frame,
            text="提示：请牢记密码，密码丢失无法恢复",
            font=("PingFang SC", 9),
            foreground="red"
        )
        hint_label.pack(pady=10)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(
            button_frame, 
            text="确认设置", 
            command=self._confirm_setup
        ).pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(
            button_frame, 
            text="取消", 
            command=self._on_close
        ).pack(side=tk.RIGHT, padx=5)
        
        self.password_entry.bind('<Return>', lambda e: self.confirm_entry.focus_set())
        self.confirm_entry.bind('<Return>', lambda e: self._confirm_setup())
    
    def _confirm_setup(self):
        """确认设置密码"""
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        
        if not password or not confirm:
            messagebox.showwarning("提示", "密码不能为空", parent=self.window)
            return
        
        if password != confirm:
            messagebox.showerror("错误", "两次输入的密码不一致", parent=self.window)
            return
        
        if len(password) < 6:
            messagebox.showwarning("提示", "密码长度至少为6位", parent=self.window)
            return
        
        if self.crypto.setup_master_password(password):
            messagebox.showinfo("成功", "密码设置成功！\n请妥善保管您的密码", parent=self.window)
            self.success = True
            self.window.destroy()
        else:
            messagebox.showerror("错误", "密码设置失败，请重试", parent=self.window)
    
    def _on_close(self):
        """关闭窗口"""
        if messagebox.askyesno("确认", "取消设置将无法使用程序，确定要取消吗？", parent=self.window):
            self.success = False
            self.window.destroy()
