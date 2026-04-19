import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import pyperclip
from typing import Optional
from data.record_manager import RecordManager
from data.storage import StorageManager
from utils.password_utils import PasswordUtils


class MainWindow:
    def __init__(self, root: tk.Tk, record_manager: RecordManager, 
                 storage_manager: StorageManager):
        self.root = root
        self.record_manager = record_manager
        self.storage_manager = storage_manager
        self.selected_record_id: Optional[int] = None
        
        self.root.title("🔐 密码管理器")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)
        
        self._create_widgets()
        self._load_records()
        
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        toolbar_frame = ttk.Frame(main_frame)
        toolbar_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar_frame, text="搜索:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self._on_search)
        self.search_entry = ttk.Entry(toolbar_frame, textvariable=self.search_var, width=25)
        self.search_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Label(toolbar_frame, text="平台:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.platform_var = tk.StringVar()
        self.platform_var.trace('w', self._on_search)
        self.platform_combo = ttk.Combobox(toolbar_frame, textvariable=self.platform_var, width=15)
        self.platform_combo.pack(side=tk.LEFT, padx=(0, 10))
        
        add_button = ttk.Button(toolbar_frame, text="➕ 添加", command=self._add_record)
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
        self.platform_entry = ttk.Entry(form_frame, width=25)
        self.platform_entry.grid(row=0, column=1, padx=(0, 15), pady=5)
        
        ttk.Label(form_frame, text="账号:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5), pady=5)
        self.account_entry = ttk.Entry(form_frame, width=25)
        self.account_entry.grid(row=0, column=3, padx=(0, 15), pady=5)
        
        self.copy_account_btn = ttk.Button(form_frame, text="📋 复制", command=lambda: self._copy_to_clipboard("account"))
        self.copy_account_btn.grid(row=0, column=4, padx=(0, 5), pady=5)
        
        ttk.Label(form_frame, text="密码:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.password_entry = ttk.Entry(form_frame, width=25, show="*")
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
        
        self.copy_password_btn = ttk.Button(form_frame, text="📋 复制", command=lambda: self._copy_to_clipboard("password"))
        self.copy_password_btn.grid(row=1, column=4, padx=(0, 5), pady=5)
        
        ttk.Label(form_frame, text="备注:").grid(row=2, column=0, sticky=tk.W, padx=(0, 5), pady=5)
        self.notes_entry = ttk.Entry(form_frame, width=60)
        self.notes_entry.grid(row=2, column=1, columnspan=4, sticky=tk.EW, padx=(0, 15), pady=5)
        
        button_frame = ttk.Frame(detail_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.edit_button = ttk.Button(button_frame, text="✏️ 编辑", command=self._edit_record, state=tk.DISABLED)
        self.edit_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.save_button = ttk.Button(button_frame, text="💾 保存", command=self._save_record, state=tk.DISABLED)
        self.save_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.delete_button = ttk.Button(button_frame, text="🗑️ 删除", command=self._delete_record, state=tk.DISABLED)
        self.delete_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.cancel_button = ttk.Button(button_frame, text="❌ 取消", command=self._cancel_edit, state=tk.DISABLED)
        self.cancel_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.status_label = ttk.Label(main_frame, text="就绪", relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(fill=tk.X, pady=(10, 0))
        
        self.password_entry.bind("<KeyRelease>", self._check_password_strength)
    
    def _load_records(self):
        encrypted_data = self.storage_manager.load_records()
        if encrypted_data:
            self.record_manager.load_records(encrypted_data)
        
        self._refresh_tree()
        self._update_platform_list()
    
    def _refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        keyword = self.search_var.get()
        platform = self.platform_var.get()
        
        records = self.record_manager.search_records(keyword, platform)
        
        for record in records:
            updated_at = record.get("updated_at", "")
            if updated_at:
                from datetime import datetime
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
    
    def _on_search(self, *args):
        self._refresh_tree()
    
    def _on_select(self, event):
        selection = self.tree.selection()
        if not selection:
            self._clear_detail()
            return
        
        record_id = int(selection[0])
        record = self.record_manager.get_record(record_id)
        
        if record:
            self.selected_record_id = record_id
            self._fill_detail(record)
            self._set_edit_mode(False)
    
    def _clear_detail(self):
        self.selected_record_id = None
        self.platform_entry.delete(0, tk.END)
        self.account_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.notes_entry.delete(0, tk.END)
        self.strength_label.config(text="")
        self._set_detail_state(False)
    
    def _fill_detail(self, record):
        self.platform_entry.delete(0, tk.END)
        self.platform_entry.insert(0, record["platform"])
        
        self.account_entry.delete(0, tk.END)
        self.account_entry.insert(0, record["account"])
        
        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, record["password"])
        
        self.notes_entry.delete(0, tk.END)
        self.notes_entry.insert(0, record.get("notes", ""))
        
        self._check_password_strength()
    
    def _set_detail_state(self, enabled: bool):
        state = tk.NORMAL if enabled else tk.DISABLED
        self.platform_entry.config(state=state)
        self.account_entry.config(state=state)
        self.password_entry.config(state=state)
        self.notes_entry.config(state=state)
    
    def _set_edit_mode(self, is_editing: bool):
        if is_editing:
            self._set_detail_state(True)
            self.edit_button.config(state=tk.DISABLED)
            self.save_button.config(state=tk.NORMAL)
            self.delete_button.config(state=tk.DISABLED)
            self.cancel_button.config(state=tk.NORMAL)
            self.status_label.config(text="编辑中...")
        else:
            self._set_detail_state(False)
            self.edit_button.config(state=tk.NORMAL if self.selected_record_id else tk.DISABLED)
            self.save_button.config(state=tk.DISABLED)
            self.delete_button.config(state=tk.NORMAL if self.selected_record_id else tk.DISABLED)
            self.cancel_button.config(state=tk.DISABLED)
    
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
            pyperclip.copy(value)
            self.status_label.config(text=f"已复制到剪贴板: {value[:3]}{'*' * (len(value) - 3)}")
        except Exception as e:
            messagebox.showerror("错误", f"复制失败: {e}")
    
    def _add_record(self):
        self.selected_record_id = None
        self._clear_detail()
        self._set_detail_state(True)
        self._set_edit_mode(True)
        self.save_button.config(text="💾 添加")
    
    def _edit_record(self):
        if not self.selected_record_id:
            return
        self._set_edit_mode(True)
    
    def _save_record(self):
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
        
        if self.selected_record_id:
            self.record_manager.update_record(
                self.selected_record_id,
                platform=platform,
                account=account,
                password=password,
                notes=notes
            )
            messagebox.showinfo("成功", "记录已更新")
        else:
            self.record_manager.add_record(
                platform=platform,
                account=account,
                password=password,
                notes=notes
            )
            messagebox.showinfo("成功", "记录已添加")
        
        self._save_records_to_file()
        self._refresh_tree()
        self._update_platform_list()
        self._set_edit_mode(False)
        self.save_button.config(text="💾 保存")
    
    def _delete_record(self):
        if not self.selected_record_id:
            return
        
        if not messagebox.askyesno("确认", "确定要删除这条记录吗？"):
            return
        
        self.record_manager.delete_record(self.selected_record_id)
        self._save_records_to_file()
        self._refresh_tree()
        self._update_platform_list()
        self._clear_detail()
        self.status_label.config(text="记录已删除")
    
    def _cancel_edit(self):
        if self.selected_record_id:
            record = self.record_manager.get_record(self.selected_record_id)
            if record:
                self._fill_detail(record)
            self._set_edit_mode(False)
        else:
            self._clear_detail()
        
        self.save_button.config(text="💾 保存")
    
    def _save_records_to_file(self):
        encrypted_data = self.record_manager.save_records()
        self.storage_manager.save_records(encrypted_data)
    
    def _show_password_generator(self):
        generator = PasswordGeneratorWindow(self.root, self._on_password_generated)
    
    def _on_password_generated(self, password: str):
        if self.selected_record_id:
            self.password_entry.config(state=tk.NORMAL)
            self.password_entry.delete(0, tk.END)
            self.password_entry.insert(0, password)
            self._check_password_strength()
            if not self.save_button['state'] == tk.NORMAL:
                self.password_entry.config(state=tk.DISABLED)
        else:
            try:
                pyperclip.copy(password)
                messagebox.showinfo("已生成", f"密码已复制到剪贴板:\n{password}")
            except:
                messagebox.showinfo("已生成", f"生成的密码:\n{password}")
    
    def _on_close(self):
        self._save_records_to_file()
        self.root.quit()


class PasswordGeneratorWindow:
    def __init__(self, parent, on_generate_callback):
        self.on_generate = on_generate_callback
        self.window = tk.Toplevel(parent)
        self.window.title("密码生成器")
        self.window.geometry("400x350")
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
        title_label.pack(pady=(0, 20))
        
        length_frame = ttk.Frame(main_frame)
        length_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(length_frame, text="密码长度:").pack(side=tk.LEFT)
        
        self.length_var = tk.IntVar(value=16)
        length_spin = ttk.Spinbox(
            length_frame,
            from_=8,
            to=64,
            textvariable=self.length_var,
            width=10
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
        ttk.Checkbutton(options_frame, text="大写字母 (A-Z)", variable=self.include_upper).pack(anchor=tk.W)
        
        self.include_lower = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="小写字母 (a-z)", variable=self.include_lower).pack(anchor=tk.W)
        
        self.include_digits = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="数字 (0-9)", variable=self.include_digits).pack(anchor=tk.W)
        
        self.include_special = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="特殊字符 (!@#$...)", variable=self.include_special).pack(anchor=tk.W)
        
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
