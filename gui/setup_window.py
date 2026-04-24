import tkinter as tk
from tkinter import ttk, messagebox


class SetupWindow(tk.Toplevel):
    """首次运行设置密码窗口"""
    
    def __init__(self, parent: tk.Tk, crypto_manager):
        super().__init__(parent)
        
        self.parent = parent
        self.crypto = crypto_manager
        self.success = False
        
        self.title("设置主密码 - 隐私日记")
        self.geometry("450x350")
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
            font=("PingFang SC", 20, "bold")
        )
        title_label.pack(pady=(0, 5))
        
        desc_label = ttk.Label(
            main_frame,
            text="首次使用，请设置主密码以保护您的日记安全",
            font=("PingFang SC", 12)
        )
        desc_label.pack(pady=(0, 25))
        
        password_frame = ttk.Frame(main_frame)
        password_frame.pack(fill=tk.X, pady=8)
        
        ttk.Label(password_frame, text="主密码:", font=("PingFang SC", 12)).pack(anchor=tk.W)
        self.password_entry = ttk.Entry(password_frame, show="●", font=("PingFang SC", 14))
        self.password_entry.pack(fill=tk.X, pady=5)
        
        confirm_frame = ttk.Frame(main_frame)
        confirm_frame.pack(fill=tk.X, pady=8)
        
        ttk.Label(confirm_frame, text="确认密码:", font=("PingFang SC", 12)).pack(anchor=tk.W)
        self.confirm_entry = ttk.Entry(confirm_frame, show="●", font=("PingFang SC", 14))
        self.confirm_entry.pack(fill=tk.X, pady=5)
        
        hint_label = ttk.Label(
            main_frame,
            text="⚠️  请牢记密码，密码丢失无法恢复",
            font=("PingFang SC", 10),
            foreground="#FF3B30"
        )
        hint_label.pack(pady=15)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        confirm_btn = ttk.Button(
            button_frame, 
            text="确认设置", 
            command=self._confirm_setup,
            style='Accent.TButton'
        )
        confirm_btn.pack(side=tk.RIGHT, padx=5)
        
        cancel_btn = ttk.Button(
            button_frame, 
            text="取消", 
            command=self._on_close
        )
        cancel_btn.pack(side=tk.RIGHT, padx=5)
        
        self.password_entry.bind('<Return>', lambda e: self.confirm_entry.focus_set())
        self.confirm_entry.bind('<Return>', lambda e: self._confirm_setup())
        
        self.password_entry.focus_set()
    
    def _confirm_setup(self):
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        
        if not password or not confirm:
            messagebox.showwarning("提示", "密码不能为空", parent=self)
            return
        
        if password != confirm:
            messagebox.showerror("错误", "两次输入的密码不一致", parent=self)
            return
        
        if len(password) < 6:
            messagebox.showwarning("提示", "密码长度至少为6位", parent=self)
            return
        
        if self.crypto.setup_master_password(password):
            messagebox.showinfo("成功", "密码设置成功！\n请妥善保管您的密码", parent=self)
            self.success = True
            self.grab_release()
            self.destroy()
        else:
            messagebox.showerror("错误", "密码设置失败，请重试", parent=self)
    
    def _on_close(self):
        if messagebox.askyesno("确认", "取消设置将无法使用程序，确定要取消吗？", parent=self):
            self.success = False
            self.grab_release()
            self.destroy()
