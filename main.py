import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data.storage import StorageManager
from data.record_manager import RecordManager
from utils.encryption import EncryptionManager
from utils.password_utils import PasswordUtils


class PasswordManagerApp:
    def __init__(self):
        self.storage_manager = StorageManager()
        self.encryption_manager = None
        self.record_manager = None
        
        self.root = tk.Tk()
        self.root.title("密码管理器")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)
        self.root.withdraw()
        
        self._start_login()
    
    def _start_login(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.root.deiconify()
        self.root.title("密码管理器 - 登录")
        self.root.geometry("400x350")
        self.root.resizable(False, False)
        
        self._create_login_ui()
        
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()
    
    def _create_login_ui(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(
            main_frame, 
            text="🔐 密码管理器",
            font=("Arial", 18, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        is_first_run = self.storage_manager.is_first_run()
        
        if is_first_run:
            setup_label = ttk.Label(
                main_frame,
                text="首次使用，请设置主密码",
                font=("Arial", 10)
            )
            setup_label.pack(pady=(0, 10))
            
            ttk.Label(main_frame, text="设置主密码:").pack(anchor=tk.W, pady=(5, 0))
            self.password_entry = ttk.Entry(main_frame, show="*", width=30)
            self.password_entry.pack(fill=tk.X, pady=(5, 0))
            
            ttk.Label(main_frame, text="确认主密码:").pack(anchor=tk.W, pady=(10, 0))
            self.confirm_entry = ttk.Entry(main_frame, show="*", width=30)
            self.confirm_entry.pack(fill=tk.X, pady=(5, 0))
            
            ttk.Label(main_frame, text="密码找回提示 (可选):").pack(anchor=tk.W, pady=(10, 0))
            self.hint_entry = ttk.Entry(main_frame, width=30)
            self.hint_entry.pack(fill=tk.X, pady=(5, 0))
            
            action_button = ttk.Button(
                main_frame,
                text="设置密码",
                command=self._setup_password
            )
            action_button.pack(pady=(20, 0))
        else:
            login_label = ttk.Label(
                main_frame,
                text="请输入主密码登录",
                font=("Arial", 10)
            )
            login_label.pack(pady=(0, 10))
            
            is_locked, attempts, remaining = self.storage_manager.check_lock_status()
            
            ttk.Label(main_frame, text="主密码:").pack(anchor=tk.W, pady=(5, 0))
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
            
            self.login_button = ttk.Button(
                button_frame,
                text="登录",
                command=self._verify_password
            )
            self.login_button.pack(side=tk.LEFT, padx=(0, 10))
            
            hint_button = ttk.Button(
                button_frame,
                text="找回提示",
                command=self._show_hint
            )
            hint_button.pack(side=tk.LEFT)
            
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
        if hasattr(self, 'login_button'):
            self.login_button.config(state=tk.DISABLED)
        if hasattr(self, 'password_entry'):
            self.password_entry.config(state=tk.DISABLED)
        
        import threading
        import time
        
        def countdown():
            nonlocal remaining_seconds
            while remaining_seconds > 0:
                minutes = remaining_seconds // 60
                seconds = remaining_seconds % 60
                if hasattr(self, 'lock_label') and self.lock_label.winfo_exists():
                    self.lock_label.config(
                        text=f"账号已锁定，请等待 {minutes:02d}:{seconds:02d}"
                    )
                time.sleep(1)
                remaining_seconds -= 1
            
            if hasattr(self, 'lock_label') and self.lock_label.winfo_exists():
                self.lock_label.config(text="")
            if hasattr(self, 'login_button') and self.login_button.winfo_exists():
                self.login_button.config(state=tk.NORMAL)
            if hasattr(self, 'password_entry') and self.password_entry.winfo_exists():
                self.password_entry.config(state=tk.NORMAL)
            if hasattr(self, 'attempts_label') and self.attempts_label.winfo_exists():
                self._update_attempts_label(0)
        
        thread = threading.Thread(target=countdown, daemon=True)
        thread.start()
    
    def _setup_password(self):
        try:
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
            
            password_hash, salt = EncryptionManager.hash_password(password)
            self.storage_manager.save_master_password(password_hash, salt, hint)
            
            messagebox.showinfo("成功", "主密码设置成功！")
            
            self._on_login_success(password)
        except Exception as e:
            messagebox.showerror("错误", f"设置密码失败: {e}")
            traceback.print_exc()
    
    def _verify_password(self):
        try:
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
                self._reset_config()
                return
            
            if EncryptionManager.verify_password(password, stored_hash, salt):
                self.storage_manager.unlock_on_success()
                self._on_login_success(password)
            else:
                new_attempts = self.storage_manager.increment_failed_attempts()
                
                if new_attempts >= 5:
                    messagebox.showerror("错误", "密码错误次数过多，账号已锁定5分钟")
                    self._start_login()
                else:
                    messagebox.showerror("错误", f"密码错误，剩余尝试次数: {5 - new_attempts}")
                    self._update_attempts_label(new_attempts)
                    self.password_entry.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("错误", f"验证密码时出错: {e}")
            traceback.print_exc()
    
    def _reset_config(self):
        import shutil
        try:
            shutil.rmtree(self.storage_manager.data_dir)
        except Exception:
            pass
        messagebox.showinfo("提示", "配置已重置，请重新启动程序")
        self._on_close()
    
    def _show_hint(self):
        hint = self.storage_manager.get_hint()
        if hint:
            messagebox.showinfo("密码提示", hint)
        else:
            messagebox.showinfo("密码提示", "未设置密码提示")
    
    def _on_login_success(self, master_password: str):
        try:
            config = self.storage_manager.load_config()
            salt = config.get("salt")
            
            if salt is None:
                messagebox.showerror("错误", "配置文件损坏")
                return
            
            self.encryption_manager = EncryptionManager(master_password, salt)
            self.record_manager = RecordManager(self.encryption_manager)
            
            encrypted_records = self.storage_manager.load_records()
            if encrypted_records:
                try:
                    self.record_manager.load_records(encrypted_records)
                except Exception as e:
                    print(f"加载记录警告: {e}")
            
            self._show_main_window()
        except Exception as e:
            messagebox.showerror("错误", f"初始化失败: {e}")
            traceback.print_exc()
    
    def _show_main_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.root.title("🔐 密码管理器")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        self._create_main_ui()
    
    def _create_main_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        toolbar_frame = ttk.Frame(main_frame)
        toolbar_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar_frame, text="搜索:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(toolbar_frame, textvariable=self.search_var, width=25)
        self.search_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", self._on_search)
        
        ttk.Label(toolbar_frame, text="平台:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.platform_var = tk.StringVar()
        self.platform_combo = ttk.Combobox(toolbar_frame, textvariable=self.platform_var, width=15)
        self.platform_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.platform_combo.bind("<<ComboboxSelected>>", self._on_search)
        
        add_button = ttk.Button(toolbar_frame, text="➕ 添加", command=self._on_add_clicked)
        add_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        gen_button = ttk.Button(toolbar_frame, text="🔑 生成密码", command=self._show_password_generator)
        gen_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        list_frame = ttk.LabelFrame(main_frame, text="密码记录", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("platform", "account", "updated_at")
        self.tree = ttk.Treeview(
            list_frame, 
            columns=columns,
            show="headings",
            selectmode="browse"
        )
        
        self.tree.heading("platform", text="平台")
        self.tree.heading("account", text="账号")
        self.tree.heading("updated_at", text="更新时间")
        
        self.tree.column("platform", width=200)
        self.tree.column("account", width=200)
        self.tree.column("updated_at", width=150)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        
        detail_frame = ttk.LabelFrame(main_frame, text="详情", padding="10")
        detail_frame.pack(fill=tk.X, pady=(10, 0))
        
        form_frame = ttk.Frame(detail_frame)
        form_frame.pack(fill=tk.X)
        
        ttk.Label(form_frame, text="平台:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.platform_entry = ttk.Entry(form_frame, width=25, state=tk.DISABLED)
        self.platform_entry.grid(row=0, column=1, padx=(0, 15), pady=5)
        
        ttk.Label(form_frame, text="账号:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5), pady=5)
        self.account_entry = ttk.Entry(form_frame, width=25, state=tk.DISABLED)
        self.account_entry.grid(row=0, column=3, padx=(0, 15), pady=5)
        
        self.copy_account_btn = ttk.Button(form_frame, text="📋 复制", command=lambda: self._copy_to_clipboard("account"), state=tk.DISABLED)
        self.copy_account_btn.grid(row=0, column=4, padx=(0, 5), pady=5)
        
        ttk.Label(form_frame, text="密码:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.password_entry = ttk.Entry(form_frame, width=25, show="*", state=tk.DISABLED)
        self.password_entry.grid(row=1, column=1, padx=(0, 15), pady=5)
        
        self.show_password_var = tk.BooleanVar(value=False)
        self.show_password_check = ttk.Checkbutton(
            form_frame,
            text="显示",
            variable=self.show_password_var,
            command=self._toggle_password_visibility
        )
        self.show_password_check.grid(row=1, column=2, sticky=tk.W, padx=(0, 5), pady=5)
        
        self.strength_label = ttk.Label(form_frame, text="")
        self.strength_label.grid(row=1, column=3, padx=(0, 15), pady=5)
        
        self.copy_password_btn = ttk.Button(form_frame, text="📋 复制", command=lambda: self._copy_to_clipboard("password"), state=tk.DISABLED)
        self.copy_password_btn.grid(row=1, column=4, padx=(0, 5), pady=5)
        
        ttk.Label(form_frame, text="备注:").grid(row=2, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.notes_entry = ttk.Entry(form_frame, width=60, state=tk.DISABLED)
        self.notes_entry.grid(row=2, column=1, columnspan=4, sticky=tk.EW, padx=(0, 15), pady=5)
        
        button_frame = ttk.Frame(detail_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.edit_button = ttk.Button(button_frame, text="✏️ 编辑", command=self._on_edit_clicked, state=tk.DISABLED)
        self.edit_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.save_button = ttk.Button(button_frame, text="💾 保存", command=self._on_save_clicked, state=tk.DISABLED)
        self.save_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.delete_button = ttk.Button(button_frame, text="🗑️ 删除", command=self._on_delete_clicked, state=tk.DISABLED)
        self.delete_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.cancel_button = ttk.Button(button_frame, text="❌ 取消", command=self._on_cancel_clicked, state=tk.DISABLED)
        self.cancel_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.status_label = ttk.Label(main_frame, text="就绪", relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(fill=tk.X, pady=(10, 0))
        
        self.selected_record_id = None
        self.is_editing = False
        
        self._refresh_tree()
        self._update_platform_list()
    
    def _refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        keyword = self.search_var.get()
        platform = self.platform_var.get()
        
        records = self.record_manager.search_records(keyword, platform)
        
        from datetime import datetime
        for record in records:
            updated_at = record.get("updated_at", "")
            if updated_at:
                try:
                    dt = datetime.fromisoformat(updated_at)
                    updated_at = dt.strftime("%Y-%m-%d %H:%M")
                except:
                    pass
            
            self.tree.insert("", tk.END, iid=str(record["id"]), values=(
                record["platform"],
                record["account"],
                updated_at
            ))
        
        count = len(records)
        self.status_label.config(text=f"共 {count} 条记录")
    
    def _update_platform_list(self):
        records = self.record_manager.get_all_records()
        platforms = sorted(set(r["platform"] for r in records))
        self.platform_combo['values'] = [""] + platforms
    
    def _on_search(self, event=None):
        self._refresh_tree()
    
    def _on_select(self, event):
        if self.is_editing:
            return
        
        selection = self.tree.selection()
        if not selection:
            self._clear_detail()
            return
        
        record_id = int(selection[0])
        record = self.record_manager.get_record(record_id)
        
        if record:
            self.selected_record_id = record_id
            self._fill_detail(record)
            self._set_view_mode()
    
    def _clear_detail(self):
        self.selected_record_id = None
        
        self.platform_entry.config(state=tk.NORMAL)
        self.platform_entry.delete(0, tk.END)
        self.platform_entry.config(state=tk.DISABLED)
        
        self.account_entry.config(state=tk.NORMAL)
        self.account_entry.delete(0, tk.END)
        self.account_entry.config(state=tk.DISABLED)
        
        self.password_entry.config(state=tk.NORMAL)
        self.password_entry.delete(0, tk.END)
        self.password_entry.config(state=tk.DISABLED)
        
        self.notes_entry.config(state=tk.NORMAL)
        self.notes_entry.delete(0, tk.END)
        self.notes_entry.config(state=tk.DISABLED)
        
        self.strength_label.config(text="")
        
        self._set_view_mode()
    
    def _fill_detail(self, record):
        self.platform_entry.config(state=tk.NORMAL)
        self.platform_entry.delete(0, tk.END)
        self.platform_entry.insert(0, record["platform"])
        self.platform_entry.config(state=tk.DISABLED)
        
        self.account_entry.config(state=tk.NORMAL)
        self.account_entry.delete(0, tk.END)
        self.account_entry.insert(0, record["account"])
        self.account_entry.config(state=tk.DISABLED)
        
        self.password_entry.config(state=tk.NORMAL)
        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, record["password"])
        self.password_entry.config(state=tk.DISABLED)
        
        self.notes_entry.config(state=tk.NORMAL)
        self.notes_entry.delete(0, tk.END)
        self.notes_entry.insert(0, record.get("notes", ""))
        self.notes_entry.config(state=tk.DISABLED)
        
        self._check_password_strength()
    
    def _set_view_mode(self):
        self.is_editing = False
        
        self.platform_entry.config(state=tk.DISABLED)
        self.account_entry.config(state=tk.DISABLED)
        self.password_entry.config(state=tk.DISABLED)
        self.notes_entry.config(state=tk.DISABLED)
        
        self.edit_button.config(state=tk.NORMAL if self.selected_record_id else tk.DISABLED)
        self.save_button.config(state=tk.DISABLED)
        self.delete_button.config(state=tk.NORMAL if self.selected_record_id else tk.DISABLED)
        self.cancel_button.config(state=tk.DISABLED)
        
        self.copy_account_btn.config(state=tk.NORMAL if self.selected_record_id else tk.DISABLED)
        self.copy_password_btn.config(state=tk.NORMAL if self.selected_record_id else tk.DISABLED)
        
        self.save_button.config(text="💾 保存")
    
    def _set_edit_mode(self):
        self.is_editing = True
        
        self.platform_entry.config(state=tk.NORMAL)
        self.account_entry.config(state=tk.NORMAL)
        self.password_entry.config(state=tk.NORMAL)
        self.notes_entry.config(state=tk.NORMAL)
        
        self.edit_button.config(state=tk.DISABLED)
        self.save_button.config(state=tk.NORMAL)
        self.delete_button.config(state=tk.DISABLED)
        self.cancel_button.config(state=tk.NORMAL)
        
        self.copy_account_btn.config(state=tk.DISABLED)
        self.copy_password_btn.config(state=tk.DISABLED)
        
        self.status_label.config(text="编辑中...")
    
    def _toggle_password_visibility(self):
        if self.show_password_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")
    
    def _check_password_strength(self, event=None):
        password = self.password_entry.get()
        if not password:
            self.strength_label.config(text="")
            return
        
        result = PasswordUtils.check_password_strength(password)
        self.strength_label.config(
            text=f"强度: {result['strength']}",
            foreground=result["color"]
        )
    
    def _copy_to_clipboard(self, field: str):
        if not self.selected_record_id:
            return
        
        record = self.record_manager.get_record(self.selected_record_id)
        if not record:
            return
        
        if field == "account":
            value = record["account"]
        elif field == "password":
            value = record["password"]
        else:
            return
        
        try:
            import pyperclip
            pyperclip.copy(value)
            self.status_label.config(text=f"已复制到剪贴板: {value[:3]}{'*' * (len(value) - 3)}")
        except Exception as e:
            messagebox.showerror("错误", f"复制失败: {e}")
    
    def _on_add_clicked(self):
        AddRecordDialog(self.root, self._on_add_record)
    
    def _on_add_record(self, platform, account, password, notes):
        try:
            self.record_manager.add_record(
                platform=platform,
                account=account,
                password=password,
                notes=notes
            )
            
            self._save_records_to_file()
            self._refresh_tree()
            self._update_platform_list()
            
            self.status_label.config(text="记录已添加")
        except Exception as e:
            messagebox.showerror("错误", f"添加记录失败: {e}")
            traceback.print_exc()
    
    def _on_edit_clicked(self):
        if not self.selected_record_id:
            return
        self._set_edit_mode()
    
    def _on_save_clicked(self):
        if not self.selected_record_id:
            return
        
        try:
            platform = self.platform_entry.get().strip()
            account = self.account_entry.get().strip()
            password = self.password_entry.get()
            notes = self.notes_entry.get().strip()
            
            if not platform:
                messagebox.showerror("错误", "请输入平台名称")
                return
            if not account:
                messagebox.showerror("错误", "请输入账号")
                return
            if not password:
                messagebox.showerror("错误", "请输入密码")
                return
            
            self.record_manager.update_record(
                self.selected_record_id,
                platform=platform,
                account=account,
                password=password,
                notes=notes
            )
            
            self._save_records_to_file()
            self._refresh_tree()
            self._update_platform_list()
            
            record = self.record_manager.get_record(self.selected_record_id)
            if record:
                self._fill_detail(record)
            self._set_view_mode()
            
            self.status_label.config(text="记录已更新")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {e}")
            traceback.print_exc()
    
    def _on_delete_clicked(self):
        if not self.selected_record_id:
            return
        
        if not messagebox.askyesno("确认", "确定要删除这条记录吗？"):
            return
        
        try:
            self.record_manager.delete_record(self.selected_record_id)
            self._save_records_to_file()
            self._refresh_tree()
            self._update_platform_list()
            self._clear_detail()
            self.status_label.config(text="记录已删除")
        except Exception as e:
            messagebox.showerror("错误", f"删除失败: {e}")
            traceback.print_exc()
    
    def _on_cancel_clicked(self):
        if self.selected_record_id:
            record = self.record_manager.get_record(self.selected_record_id)
            if record:
                self._fill_detail(record)
            self._set_view_mode()
        
        self.save_button.config(text="💾 保存")
    
    def _save_records_to_file(self):
        try:
            encrypted_data = self.record_manager.save_records()
            self.storage_manager.save_records(encrypted_data)
        except Exception as e:
            messagebox.showerror("错误", f"保存记录失败: {e}")
            traceback.print_exc()
    
    def _show_password_generator(self):
        PasswordGeneratorWindow(self.root, self._on_password_generated)
    
    def _on_password_generated(self, password: str):
        if self.is_editing:
            current_state = self.password_entry['state']
            self.password_entry.config(state=tk.NORMAL)
            self.password_entry.delete(0, tk.END)
            self.password_entry.insert(0, password)
            self._check_password_strength()
            if current_state != tk.NORMAL:
                self.password_entry.config(state=tk.DISABLED)
        else:
            try:
                import pyperclip
                pyperclip.copy(password)
                messagebox.showinfo("已生成", f"密码已复制到剪贴板:\n{password}")
            except:
                messagebox.showinfo("已生成", f"生成的密码:\n{password}")
    
    def _on_close(self):
        try:
            if self.record_manager:
                self._save_records_to_file()
        except Exception:
            pass
        self.root.quit()
        self.root.destroy()
        sys.exit(0)


class AddRecordDialog:
    def __init__(self, parent, on_add_callback):
        self.on_add = on_add_callback
        self.parent = parent
        
        self.window = tk.Toplevel(parent)
        self.window.title("添加密码记录")
        self.window.geometry("450x380")
        self.window.resizable(False, False)
        self.window.transient(parent)
        self.window.grab_set()
        
        self._create_widgets()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(
            main_frame,
            text="添加新密码记录",
            font=("Arial", 14, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.X)
        
        ttk.Label(form_frame, text="平台:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.platform_entry = ttk.Entry(form_frame, width=30)
        self.platform_entry.grid(row=0, column=1, columnspan=2, sticky=tk.EW, pady=5)
        
        ttk.Label(form_frame, text="账号:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.account_entry = ttk.Entry(form_frame, width=30)
        self.account_entry.grid(row=1, column=1, columnspan=2, sticky=tk.EW, pady=5)
        
        ttk.Label(form_frame, text="密码:").grid(row=2, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.password_entry = ttk.Entry(form_frame, width=30, show="*")
        self.password_entry.grid(row=2, column=1, sticky=tk.EW, pady=5)
        
        self.show_password_var = tk.BooleanVar(value=False)
        self.show_password_check = ttk.Checkbutton(
            form_frame,
            text="显示",
            variable=self.show_password_var,
            command=self._toggle_password_visibility
        )
        self.show_password_check.grid(row=2, column=2, padx=(10, 0), pady=5)
        
        self.strength_label = ttk.Label(form_frame, text="")
        self.strength_label.grid(row=3, column=1, columnspan=2, sticky=tk.W, pady=5)
        
        ttk.Label(form_frame, text="备注:").grid(row=4, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.notes_entry = ttk.Entry(form_frame, width=30)
        self.notes_entry.grid(row=4, column=1, columnspan=2, sticky=tk.EW, pady=5)
        
        gen_frame = ttk.Frame(main_frame)
        gen_frame.pack(fill=tk.X, pady=(15, 0))
        
        gen_button = ttk.Button(
            gen_frame,
            text="🔑 生成随机密码",
            command=self._show_generator
        )
        gen_button.pack(side=tk.LEFT)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        ok_button = ttk.Button(
            button_frame,
            text="确定",
            command=self._on_ok
        )
        ok_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_button = ttk.Button(
            button_frame,
            text="取消",
            command=self._on_cancel
        )
        cancel_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        self.password_entry.bind("<KeyRelease>", self._check_strength)
        
        self.platform_entry.focus_set()
    
    def _toggle_password_visibility(self):
        if self.show_password_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")
    
    def _check_strength(self, event=None):
        password = self.password_entry.get()
        if not password:
            self.strength_label.config(text="")
            return
        
        result = PasswordUtils.check_password_strength(password)
        self.strength_label.config(
            text=f"强度: {result['strength']}",
            foreground=result["color"]
        )
    
    def _show_generator(self):
        PasswordGeneratorWindow(self.window, self._on_password_generated)
    
    def _on_password_generated(self, password: str):
        self.password_entry.config(state=tk.NORMAL)
        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, password)
        self._check_strength()
    
    def _on_ok(self):
        platform = self.platform_entry.get().strip()
        account = self.account_entry.get().strip()
        password = self.password_entry.get()
        notes = self.notes_entry.get().strip()
        
        if not platform:
            messagebox.showerror("错误", "请输入平台名称")
            self.platform_entry.focus_set()
            return
        if not account:
            messagebox.showerror("错误", "请输入账号")
            self.account_entry.focus_set()
            return
        if not password:
            messagebox.showerror("错误", "请输入密码")
            self.password_entry.focus_set()
            return
        
        self.on_add(platform, account, password, notes)
        self.window.destroy()
    
    def _on_cancel(self):
        self.window.destroy()


class PasswordGeneratorWindow:
    def __init__(self, parent, on_generate_callback):
        self.on_generate = on_generate_callback
        self.window = tk.Toplevel(parent)
        self.window.title("密码生成器")
        self.window.geometry("420x400")
        self.window.resizable(False, False)
        self.window.transient(parent)
        self.window.grab_set()
        
        self._create_widgets()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(
            main_frame,
            text="🔑 随机密码生成器",
            font=("Arial", 14, "bold")
        )
        title_label.pack(pady=(0, 15))
        
        length_frame = ttk.Frame(main_frame)
        length_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(length_frame, text="密码长度:").pack(side=tk.LEFT)
        
        self.length_var = tk.IntVar(value=16)
        
        length_spin = ttk.Spinbox(
            length_frame,
            from_=8,
            to=64,
            textvariable=self.length_var,
            width=10,
            command=self._on_param_changed
        )
        length_spin.pack(side=tk.LEFT, padx=(10, 0))
        
        self.length_slider = ttk.Scale(
            length_frame,
            from_=8,
            to=64,
            orient=tk.HORIZONTAL,
            variable=self.length_var
        )
        self.length_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
        
        options_frame = ttk.LabelFrame(main_frame, text="字符选项", padding="10")
        options_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.include_upper = tk.BooleanVar(value=True)
        cb_upper = ttk.Checkbutton(
            options_frame, 
            text="大写字母 (A-Z)", 
            variable=self.include_upper,
            command=self._on_param_changed
        )
        cb_upper.pack(anchor=tk.W)
        
        self.include_lower = tk.BooleanVar(value=True)
        cb_lower = ttk.Checkbutton(
            options_frame, 
            text="小写字母 (a-z)", 
            variable=self.include_lower,
            command=self._on_param_changed
        )
        cb_lower.pack(anchor=tk.W)
        
        self.include_digits = tk.BooleanVar(value=True)
        cb_digits = ttk.Checkbutton(
            options_frame, 
            text="数字 (0-9)", 
            variable=self.include_digits,
            command=self._on_param_changed
        )
        cb_digits.pack(anchor=tk.W)
        
        self.include_special = tk.BooleanVar(value=True)
        cb_special = ttk.Checkbutton(
            options_frame, 
            text="特殊字符 (!@#$...)", 
            variable=self.include_special,
            command=self._on_param_changed
        )
        cb_special.pack(anchor=tk.W)
        
        result_frame = ttk.LabelFrame(main_frame, text="生成结果", padding="10")
        result_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.result_var = tk.StringVar()
        self.result_entry = ttk.Entry(
            result_frame,
            textvariable=self.result_var,
            font=("Courier", 12),
            justify=tk.CENTER
        )
        self.result_entry.pack(fill=tk.X)
        
        self.strength_label = ttk.Label(result_frame, text="")
        self.strength_label.pack(pady=(5, 0))
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        generate_button = ttk.Button(
            button_frame,
            text="生成密码",
            command=self._generate
        )
        generate_button.pack(side=tk.LEFT, padx=(0, 10))
        
        copy_button = ttk.Button(
            button_frame,
            text="复制到剪贴板",
            command=self._copy
        )
        copy_button.pack(side=tk.LEFT, padx=(0, 10))
        
        use_button = ttk.Button(
            button_frame,
            text="使用此密码",
            command=self._use
        )
        use_button.pack(side=tk.LEFT)
        
        self.length_slider.bind("<ButtonRelease-1>", self._on_slider_released)
        
        self._generate()
    
    def _on_param_changed(self):
        self._generate()
    
    def _on_slider_released(self, event=None):
        self._generate()
    
    def _generate(self):
        length = self.length_var.get()
        
        try:
            password = PasswordUtils.generate_password(
                length=length,
                include_upper=self.include_upper.get(),
                include_lower=self.include_lower.get(),
                include_digits=self.include_digits.get(),
                include_special=self.include_special.get()
            )
            self.result_var.set(password)
            self._check_strength()
        except ValueError as e:
            self.result_var.set("")
            self.strength_label.config(text=str(e), foreground="red")
    
    def _check_strength(self):
        password = self.result_var.get()
        if not password:
            return
        
        result = PasswordUtils.check_password_strength(password)
        self.strength_label.config(
            text=f"密码强度: {result['strength']}",
            foreground=result["color"]
        )
    
    def _copy(self):
        password = self.result_var.get()
        if not password:
            return
        
        try:
            import pyperclip
            pyperclip.copy(password)
            self.strength_label.config(text="已复制到剪贴板!")
        except Exception as e:
            messagebox.showerror("错误", f"复制失败: {e}")
    
    def _use(self):
        password = self.result_var.get()
        if not password:
            messagebox.showwarning("警告", "请先生成密码")
            return
        
        self.on_generate(password)
        self.window.destroy()


def main():
    app = PasswordManagerApp()


if __name__ == "__main__":
    main()
