import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable
import threading
import time


class LoginWindow:
    def __init__(self, root: tk.Tk, storage_manager, on_login_success: Callable):
        self.root = root
        self.storage_manager = storage_manager
        self.on_login_success = on_login_success
        
        self.root.title("密码管理器 - 登录")
        self.root.geometry("400x350")
        self.root.resizable(False, False)
        
        self.is_first_run = storage_manager.is_first_run()
        
        self._create_widgets()
        self._check_lock_status()
        
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(
            main_frame, 
            text="🔐 密码管理器",
            font=("Arial", 18, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        if self.is_first_run:
            setup_label = ttk.Label(
                main_frame,
                text="首次使用，请设置主密码",
                font=("Arial", 10)
            )
            setup_label.pack(pady=(0, 10))
            
            password_label = ttk.Label(main_frame, text="设置主密码:")
            password_label.pack(anchor=tk.W, pady=(5, 0))
            
            self.password_entry = ttk.Entry(main_frame, show="*", width=30)
            self.password_entry.pack(fill=tk.X, pady=(5, 0))
            
            confirm_label = ttk.Label(main_frame, text="确认主密码:")
            confirm_label.pack(anchor=tk.W, pady=(10, 0))
            
            self.confirm_entry = ttk.Entry(main_frame, show="*", width=30)
            self.confirm_entry.pack(fill=tk.X, pady=(5, 0))
            
            hint_label = ttk.Label(main_frame, text="密码找回提示 (可选):")
            hint_label.pack(anchor=tk.W, pady=(10, 0))
            
            self.hint_entry = ttk.Entry(main_frame, width=30)
            self.hint_entry.pack(fill=tk.X, pady=(5, 0))
            
            self.action_button = ttk.Button(
                main_frame,
                text="设置密码",
                command=self._setup_password
            )
            self.action_button.pack(pady=(20, 0))
        else:
            login_label = ttk.Label(
                main_frame,
                text="请输入主密码登录",
                font=("Arial", 10)
            )
            login_label.pack(pady=(0, 10))
            
            password_label = ttk.Label(main_frame, text="主密码:")
            password_label.pack(anchor=tk.W, pady=(5, 0))
            
            self.password_entry = ttk.Entry(main_frame, show="*", width=30)
            self.password_entry.pack(fill=tk.X, pady=(5, 0))
            self.password_entry.bind("<Return>", lambda e: self._verify_password())
            
            self.attempts_label = ttk.Label(
                main_frame,
                text="",
                font=("Arial", 9)
            )
            self.attempts_label.pack(pady=(5, 0))
            
            self.lock_label = ttk.Label(
                main_frame,
                text="",
                font=("Arial", 9),
                foreground="red"
            )
            self.lock_label.pack(pady=(5, 0))
            
            button_frame = ttk.Frame(main_frame)
            button_frame.pack(pady=(20, 0))
            
            self.action_button = ttk.Button(
                button_frame,
                text="登录",
                command=self._verify_password
            )
            self.action_button.pack(side=tk.LEFT, padx=(0, 10))
            
            hint_button = ttk.Button(
                button_frame,
                text="找回提示",
                command=self._show_hint
            )
            hint_button.pack(side=tk.LEFT)
    
    def _check_lock_status(self):
        if self.is_first_run:
            return
        
        is_locked, attempts, remaining = self.storage_manager.check_lock_status()
        
        if is_locked:
            self._start_lock_countdown(int(remaining))
        else:
            self._update_attempts_label(attempts)
    
    def _update_attempts_label(self, attempts: int):
        if attempts > 0:
            self.attempts_label.config(
                text=f"剩余尝试次数: {5 - attempts}",
                foreground="orange" if attempts >= 3 else "black"
            )
        else:
            self.attempts_label.config(text="")
    
    def _start_lock_countdown(self, remaining_seconds: int):
        self.action_button.config(state=tk.DISABLED)
        self.password_entry.config(state=tk.DISABLED)
        
        def countdown():
            nonlocal remaining_seconds
            while remaining_seconds > 0:
                minutes = remaining_seconds // 60
                seconds = remaining_seconds % 60
                self.lock_label.config(
                    text=f"账号已锁定，请等待 {minutes:02d}:{seconds:02d}"
                )
                time.sleep(1)
                remaining_seconds -= 1
            
            self.lock_label.config(text="")
            self.action_button.config(state=tk.NORMAL)
            self.password_entry.config(state=tk.NORMAL)
            self._update_attempts_label(0)
        
        thread = threading.Thread(target=countdown, daemon=True)
        thread.start()
    
    def _setup_password(self):
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        hint = self.hint_entry.get()
        
        if not password:
            messagebox.showerror("错误", "密码不能为空")
            return
        
        if len(password) < 6:
            messagebox.showerror("错误", "密码长度至少为6个字符")
            return
        
        if password != confirm:
            messagebox.showerror("错误", "两次输入的密码不一致")
            return
        
        from utils.encryption import EncryptionManager
        password_hash, salt = EncryptionManager.hash_password(password)
        self.storage_manager.save_master_password(password_hash, salt, hint)
        
        messagebox.showinfo("成功", "主密码设置成功！")
        
        self.on_login_success(password)
        self.root.destroy()
    
    def _verify_password(self):
        password = self.password_entry.get()
        
        if not password:
            messagebox.showerror("错误", "请输入密码")
            return
        
        is_locked, attempts, remaining = self.storage_manager.check_lock_status()
        if is_locked:
            return
        
        config = self.storage_manager.load_config()
        stored_hash = config.get("master_password_hash")
        salt = config.get("salt")
        
        if not stored_hash or not salt:
            messagebox.showerror("错误", "配置文件损坏，请重新设置主密码")
            return
        
        from utils.encryption import EncryptionManager
        try:
            if EncryptionManager.verify_password(password, stored_hash, salt):
                self.storage_manager.unlock_on_success()
                self.on_login_success(password)
                self.root.destroy()
            else:
                new_attempts = self.storage_manager.increment_failed_attempts()
                
                if new_attempts >= 5:
                    messagebox.showerror("错误", "密码错误次数过多，账号已锁定5分钟")
                    self._check_lock_status()
                else:
                    messagebox.showerror("错误", f"密码错误，剩余尝试次数: {5 - new_attempts}")
                    self._update_attempts_label(new_attempts)
                    self.password_entry.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("错误", f"验证密码时出错: {e}")
    
    def _show_hint(self):
        hint = self.storage_manager.get_hint()
        if hint:
            messagebox.showinfo("密码提示", hint)
        else:
            messagebox.showinfo("密码提示", "未设置密码提示")
    
    def _on_close(self):
        self.root.quit()
        import sys
        sys.exit(0)
