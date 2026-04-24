import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import os
import shutil
import uuid

from config import APP_CONFIG, UI_CONFIG
from database import Database
from crypto import CryptoManager


class MainWindow:
    """主窗口"""
    
    def __init__(self, root: tk.Tk, db: Database, crypto: CryptoManager):
        """
        初始化主窗口
        
        Args:
            root: Tk根窗口
            db: 数据库实例
            crypto: 加密管理器实例
        """
        self.root = root
        self.db = db
        self.crypto = crypto
        
        self.current_diary_id: Optional[int] = None
        self.current_diary_data: Optional[Dict[str, Any]] = None
        self.current_images: List[Dict[str, Any]] = []
        self.current_tags: List[Dict[str, Any]] = []
        self.diary_is_encrypted = False
        self.diary_password: Optional[str] = None
        
        self._setup_window()
        self._create_menu()
        self._create_layout()
        self._load_initial_data()
        
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _setup_window(self):
        """设置窗口属性"""
        self.root.title(APP_CONFIG['app_name'])
        self.root.geometry(APP_CONFIG['window_size'])
        self.root.minsize(*APP_CONFIG['min_window_size'])
        
        style = ttk.Style()
        style.theme_use('aqua')
        
        style.configure('Title.TLabel', font=(UI_CONFIG['font_family'], UI_CONFIG['title_font_size'], 'bold'))
        style.configure('Heading.TLabel', font=(UI_CONFIG['font_family'], UI_CONFIG['heading_font_size']))
        style.configure('Date.TLabel', font=(UI_CONFIG['font_family'], 24, 'bold'))
        style.configure('Day.TLabel', font=(UI_CONFIG['font_family'], 12))
    
    def _create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="新建日记", command=self._new_diary, accelerator="Cmd+N")
        file_menu.add_separator()
        file_menu.add_command(label="保存", command=self._save_diary, accelerator="Cmd+S")
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self._on_close, accelerator="Cmd+Q")
        menubar.add_cascade(label="文件", menu=file_menu)
        
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="插入图片", command=self._insert_image, accelerator="Cmd+I")
        edit_menu.add_separator()
        edit_menu.add_command(label="添加标签", command=self._add_tag_dialog)
        edit_menu.add_command(label="加密此日记", command=self._encrypt_diary_dialog)
        menubar.add_cascade(label="编辑", menu=edit_menu)
        
        search_menu = tk.Menu(menubar, tearoff=0)
        search_menu.add_command(label="搜索", command=self._show_search_dialog, accelerator="Cmd+F")
        menubar.add_cascade(label="搜索", menu=search_menu)
        
        settings_menu = tk.Menu(menubar, tearoff=0)
        settings_menu.add_command(label="修改主密码", command=self._change_password_dialog)
        settings_menu.add_separator()
        settings_menu.add_command(label="关于", command=self._show_about)
        menubar.add_cascade(label="设置", menu=settings_menu)
        
        self.root.config(menu=menubar)
        
        self.root.bind('<Command-n>', lambda e: self._new_diary())
        self.root.bind('<Command-s>', lambda e: self._save_diary())
        self.root.bind('<Command-i>', lambda e: self._insert_image())
        self.root.bind('<Command-f>', lambda e: self._show_search_dialog())
    
    def _create_layout(self):
        """创建界面布局"""
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        left_frame = ttk.Frame(main_paned, width=280)
        main_paned.add(left_frame, weight=0)
        
        self._create_left_panel(left_frame)
        
        right_frame = ttk.Frame(main_paned)
        main_paned.add(right_frame, weight=1)
        
        self._create_right_panel(right_frame)
    
    def _create_left_panel(self, parent):
        """创建左侧面板"""
        notebook = ttk.Notebook(parent)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        date_frame = ttk.Frame(notebook, padding=10)
        notebook.add(date_frame, text="日期")
        self._create_date_panel(date_frame)
        
        tag_frame = ttk.Frame(notebook, padding=10)
        notebook.add(tag_frame, text="标签")
        self._create_tag_panel(tag_frame)
        
        recent_frame = ttk.Frame(notebook, padding=10)
        notebook.add(recent_frame, text="最近")
        self._create_recent_panel(recent_frame)
    
    def _create_date_panel(self, parent):
        """创建日期选择面板"""
        today = datetime.now()
        self.selected_date = today.strftime("%Y-%m-%d")
        
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(
            header_frame, 
            text="<", 
            width=3,
            command=lambda: self._change_date(-1)
        ).pack(side=tk.LEFT)
        
        self.date_label = ttk.Label(
            header_frame,
            text=today.strftime("%Y年%m月"),
            style='Heading.TLabel'
        )
        self.date_label.pack(side=tk.LEFT, expand=True)
        
        ttk.Button(
            header_frame, 
            text=">", 
            width=3,
            command=lambda: self._change_date(1)
        ).pack(side=tk.RIGHT)
        
        ttk.Button(
            header_frame, 
            text="今天", 
            command=self._go_to_today
        ).pack(side=tk.RIGHT, padx=5)
        
        calendar_frame = ttk.Frame(parent)
        calendar_frame.pack(fill=tk.BOTH, expand=True)
        
        days = ['日', '一', '二', '三', '四', '五', '六']
        for i, day in enumerate(days):
            ttk.Label(
                calendar_frame, 
                text=day, 
                font=(UI_CONFIG['font_family'], 10),
                foreground=UI_CONFIG['secondary_text'],
                anchor=tk.CENTER
            ).grid(row=0, column=i, sticky='nsew', padx=2, pady=2)
        
        self.calendar_buttons = []
        for row in range(6):
            for col in range(7):
                btn = ttk.Button(
                    calendar_frame,
                    text="",
                    style='Toolbutton',
                    command=lambda r=row, c=col: self._select_calendar_date(r, c)
                )
                btn.grid(row=row+1, column=col, sticky='nsew', padx=2, pady=2)
                self.calendar_buttons.append(btn)
        
        for i in range(7):
            calendar_frame.columnconfigure(i, weight=1)
        for i in range(7):
            calendar_frame.rowconfigure(i, weight=1)
        
        diary_list_frame = ttk.LabelFrame(parent, text="当日日记", padding=5)
        diary_list_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.date_diary_listbox = tk.Listbox(
            diary_list_frame,
            height=4,
            font=(UI_CONFIG['font_family'], UI_CONFIG['font_size'])
        )
        self.date_diary_listbox.pack(fill=tk.X)
        self.date_diary_listbox.bind('<<ListboxSelect>>', self._on_date_diary_select)
        
        self._update_calendar()
    
    def _create_tag_panel(self, parent):
        """创建标签面板"""
        toolbar = ttk.Frame(parent)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(
            toolbar,
            text="新建标签",
            command=self._new_tag_dialog
        ).pack(side=tk.LEFT)
        
        ttk.Button(
            toolbar,
            text="全部",
            command=self._load_all_diaries
        ).pack(side=tk.RIGHT)
        
        self.tag_listbox = tk.Listbox(
            parent,
            font=(UI_CONFIG['font_family'], UI_CONFIG['font_size'])
        )
        self.tag_listbox.pack(fill=tk.BOTH, expand=True)
        self.tag_listbox.bind('<<ListboxSelect>>', self._on_tag_select)
        self.tag_listbox.bind('<Button-2>', self._show_tag_context_menu)
        self.tag_listbox.bind('<Control-Button-1>', self._show_tag_context_menu)
        
        self.tag_context_menu = tk.Menu(self.root, tearoff=0)
        self.tag_context_menu.add_command(label="编辑标签", command=self._edit_selected_tag)
        self.tag_context_menu.add_command(label="删除标签", command=self._delete_selected_tag)
    
    def _create_recent_panel(self, parent):
        """创建最近日记面板"""
        ttk.Label(
            parent,
            text="最近编辑的日记",
            style='Heading.TLabel'
        ).pack(anchor=tk.W, pady=(0, 10))
        
        self.recent_listbox = tk.Listbox(
            parent,
            font=(UI_CONFIG['font_family'], UI_CONFIG['font_size'])
        )
        self.recent_listbox.pack(fill=tk.BOTH, expand=True)
        self.recent_listbox.bind('<<ListboxSelect>>', self._on_recent_diary_select)
    
    def _create_right_panel(self, parent):
        """创建右侧编辑面板"""
        toolbar = ttk.Frame(parent)
        toolbar.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(
            toolbar,
            text="新建",
            command=self._new_diary
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="保存",
            command=self._save_diary
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="删除",
            command=self._delete_current_diary
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        ttk.Button(
            toolbar,
            text="插入图片",
            command=self._insert_image
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="添加标签",
            command=self._add_tag_dialog
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="加密",
            command=self._encrypt_diary_dialog
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Label(toolbar, text="日期:").pack(side=tk.LEFT)
        self.date_entry = ttk.Entry(
            toolbar,
            textvariable=self.date_var,
            width=12,
            font=(UI_CONFIG['font_family'], UI_CONFIG['font_size'])
        )
        self.date_entry.pack(side=tk.LEFT, padx=5)
        
        self.encrypted_status_label = ttk.Label(
            toolbar,
            text="",
            foreground=UI_CONFIG['accent_color'],
            font=(UI_CONFIG['font_family'], UI_CONFIG['font_size'], 'bold')
        )
        self.encrypted_status_label.pack(side=tk.RIGHT, padx=5)
        
        content_frame = ttk.Frame(parent)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        left_content = ttk.Frame(content_frame)
        left_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        title_frame = ttk.Frame(left_content)
        title_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(title_frame, text="标题:", font=(UI_CONFIG['font_family'], UI_CONFIG['font_size'])).pack(side=tk.LEFT)
        self.title_entry = ttk.Entry(
            title_frame,
            font=(UI_CONFIG['font_family'], UI_CONFIG['heading_font_size'])
        )
        self.title_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.tag_display_frame = ttk.Frame(left_content)
        self.tag_display_frame.pack(fill=tk.X, pady=(0, 5))
        
        content_paned = ttk.PanedWindow(left_content, orient=tk.VERTICAL)
        content_paned.pack(fill=tk.BOTH, expand=True)
        
        text_frame = ttk.Frame(content_paned)
        content_paned.add(text_frame, weight=3)
        
        self.content_text = tk.Text(
            text_frame,
            font=(UI_CONFIG['font_family'], UI_CONFIG['font_size']),
            wrap=tk.WORD,
            undo=True
        )
        self.content_text.pack(fill=tk.BOTH, expand=True)
        
        text_scroll = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.content_text.yview)
        text_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.content_text.config(yscrollcommand=text_scroll.set)
        
        image_frame = ttk.LabelFrame(content_paned, text="图片", padding=5)
        content_paned.add(image_frame, weight=1)
        
        self.image_canvas = tk.Canvas(image_frame, bg=UI_CONFIG['bg_color'])
        self.image_canvas.pack(fill=tk.BOTH, expand=True)
        
        image_scroll = ttk.Scrollbar(image_frame, orient=tk.VERTICAL, command=self.image_canvas.yview)
        image_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.image_canvas.config(yscrollcommand=image_scroll.set)
        
        self.image_inner_frame = ttk.Frame(self.image_canvas)
        self.image_canvas.create_window((0, 0), window=self.image_inner_frame, anchor=tk.NW)
        self.image_inner_frame.bind('<Configure>', lambda e: self.image_canvas.config(scrollregion=self.image_canvas.bbox("all")))
    
    def _update_calendar(self):
        """更新日历显示"""
        current = datetime.strptime(self.selected_date, "%Y-%m-%d")
        year = current.year
        month = current.month
        
        self.date_label.config(text=f"{year}年{month:02d}月")
        
        first_day = datetime(year, month, 1)
        last_day = datetime(year, month + 1, 1) - timedelta(days=1)
        start_weekday = first_day.weekday()
        
        if start_weekday == 6:
            start_weekday = -1
        
        days_in_month = last_day.day
        
        today = datetime.now().strftime("%Y-%m-%d")
        
        for i, btn in enumerate(self.calendar_buttons):
            btn.config(text="", state=tk.DISABLED)
            
            day_num = i - (start_weekday + 1)
            if day_num >= 0 and day_num < days_in_month:
                day_num += 1
                btn.config(
                    text=str(day_num),
                    state=tk.NORMAL
                )
                
                check_date = f"{year}-{month:02d}-{day_num:02d}"
                if check_date == self.selected_date:
                    btn.config(style='Accent.Toolbutton')
                else:
                    btn.config(style='Toolbutton')
                
                if check_date == today:
                    btn.config(foreground=UI_CONFIG['accent_color'])
    
    def _change_date(self, delta: int):
        """切换月份"""
        current = datetime.strptime(self.selected_date, "%Y-%m-%d")
        new_month = current.month + delta
        new_year = current.year
        
        if new_month > 12:
            new_month = 1
            new_year += 1
        elif new_month < 1:
            new_month = 12
            new_year -= 1
        
        last_day = (datetime(new_year, new_month + 1, 1) - timedelta(days=1)).day
        day = min(current.day, last_day)
        
        self.selected_date = f"{new_year}-{new_month:02d}-{day:02d}"
        self._update_calendar()
        self._load_date_diaries()
    
    def _go_to_today(self):
        """跳转到今天"""
        self.selected_date = datetime.now().strftime("%Y-%m-%d")
        self._update_calendar()
        self._load_date_diaries()
    
    def _select_calendar_date(self, row: int, col: int):
        """选择日历中的日期"""
        idx = row * 7 + col
        btn_text = self.calendar_buttons[idx].cget('text')
        
        if not btn_text:
            return
        
        current = datetime.strptime(self.selected_date, "%Y-%m-%d")
        day = int(btn_text)
        self.selected_date = f"{current.year}-{current.month:02d}-{day:02d}"
        
        self.date_var.set(self.selected_date)
        self._update_calendar()
        self._load_date_diaries()
    
    def _load_date_diaries(self):
        """加载指定日期的日记"""
        self.date_diary_listbox.delete(0, tk.END)
        
        diaries = self.db.get_diaries_by_date(self.selected_date)
        self._date_diaries = diaries
        
        for diary in diaries:
            title = diary['title'] if not diary['is_encrypted'] else "[已加密]"
            if not title:
                title = "无标题"
            if diary['is_encrypted']:
                title = "🔒 " + title
            self.date_diary_listbox.insert(tk.END, title)
    
    def _on_date_diary_select(self, event):
        """选择日期列表中的日记"""
        selection = self.date_diary_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        if idx < len(self._date_diaries):
            diary = self._date_diaries[idx]
            self._load_diary(diary['id'])
    
    def _load_initial_data(self):
        """加载初始数据"""
        self._load_tags()
        self._load_recent_diaries()
        self._load_date_diaries()
        self._new_diary()
    
    def _load_tags(self):
        """加载标签列表"""
        self.tag_listbox.delete(0, tk.END)
        
        tags = self.db.get_all_tags()
        self._all_tags = tags
        
        for tag in tags:
            self.tag_listbox.insert(tk.END, tag['name'])
    
    def _on_tag_select(self, event):
        """选择标签"""
        selection = self.tag_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        if idx < len(self._all_tags):
            tag = self._all_tags[idx]
            diaries = self.db.get_diaries_by_tag(tag['id'])
            
            self._show_search_results(diaries, f"标签: {tag['name']}")
    
    def _load_all_diaries(self):
        """加载所有日记"""
        diaries = self.db.get_all_diaries()
        self._show_search_results(diaries, "全部日记")
    
    def _show_search_results(self, diaries: List[Dict], title: str):
        """显示搜索结果"""
        self._search_results = diaries
        
        result_window = tk.Toplevel(self.root)
        result_window.title(title)
        result_window.geometry("500x400")
        
        listbox = tk.Listbox(
            result_window,
            font=(UI_CONFIG['font_family'], UI_CONFIG['font_size'])
        )
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for diary in diaries:
            display_title = diary['title'] if not diary['is_encrypted'] else "[已加密]"
            if not display_title:
                display_title = "无标题"
            if diary['is_encrypted']:
                display_title = "🔒 " + display_title
            display_text = f"{diary['diary_date']} - {display_title}"
            listbox.insert(tk.END, display_text)
        
        def on_select(event):
            selection = listbox.curselection()
            if selection:
                idx = selection[0]
                if idx < len(diaries):
                    self._load_diary(diaries[idx]['id'])
                    result_window.destroy()
        
        listbox.bind('<<ListboxSelect>>', on_select)
    
    def _load_recent_diaries(self):
        """加载最近日记"""
        self.recent_listbox.delete(0, tk.END)
        
        diaries = self.db.get_recent_diaries(20)
        self._recent_diaries = diaries
        
        for diary in diaries:
            display_title = diary['title'] if not diary['is_encrypted'] else "[已加密]"
            if not display_title:
                display_title = "无标题"
            if diary['is_encrypted']:
                display_title = "🔒 " + display_title
            display_text = f"{diary['diary_date']} - {display_title}"
            self.recent_listbox.insert(tk.END, display_text)
    
    def _on_recent_diary_select(self, event):
        """选择最近日记"""
        selection = self.recent_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        if idx < len(self._recent_diaries):
            diary = self._recent_diaries[idx]
            self._load_diary(diary['id'])
    
    def _new_diary(self):
        """新建日记"""
        if self.current_diary_id:
            if self._check_unsaved_changes():
                if not messagebox.askyesno("确认", "当前日记有未保存的更改，是否放弃？"):
                    return
        
        self.current_diary_id = None
        self.current_diary_data = None
        self.current_images = []
        self.current_tags = []
        self.diary_is_encrypted = False
        self.diary_password = None
        
        self.title_entry.delete(0, tk.END)
        self.content_text.delete(1.0, tk.END)
        self.date_var.set(self.selected_date)
        self.encrypted_status_label.config(text="")
        
        self._clear_image_display()
        self._clear_tag_display()
    
    def _load_diary(self, diary_id: int):
        """加载日记"""
        diary = self.db.get_diary(diary_id)
        if not diary:
            return
        
        if diary['is_encrypted']:
            if diary['encrypted_data'] and diary['nonce'] and diary['tag']:
                decrypted = self.crypto.decrypt_diary(
                    diary['encrypted_data'],
                    diary['nonce'],
                    diary['tag']
                )
                
                if decrypted is None:
                    password = self._ask_diary_password(diary_id)
                    if password:
                        decrypted = self.crypto.decrypt_single_diary_with_password(
                            diary['encrypted_data'],
                            diary['nonce'],
                            diary['tag'],
                            password
                        )
                        if decrypted:
                            self.diary_password = password
                        else:
                            messagebox.showerror("错误", "密码错误")
                            return
                    else:
                        return
                
                if decrypted:
                    self.title_entry.delete(0, tk.END)
                    self.title_entry.insert(0, decrypted.get('title', ''))
                    
                    self.content_text.delete(1.0, tk.END)
                    self.content_text.insert(1.0, decrypted.get('content', ''))
                else:
                    self.title_entry.delete(0, tk.END)
                    self.title_entry.insert(0, "[无法解密]")
                    self.content_text.delete(1.0, tk.END)
            else:
                self.title_entry.delete(0, tk.END)
                self.title_entry.insert(0, "[已加密]")
                self.content_text.delete(1.0, tk.END)
            
            self.diary_is_encrypted = True
            self.encrypted_status_label.config(text="🔒 已加密")
        else:
            self.title_entry.delete(0, tk.END)
            self.title_entry.insert(0, diary['title'] or '')
            
            self.content_text.delete(1.0, tk.END)
            self.content_text.insert(1.0, diary['content'] or '')
            
            self.diary_is_encrypted = False
            self.encrypted_status_label.config(text="")
            self.diary_password = None
        
        self.current_diary_id = diary_id
        self.current_diary_data = diary
        self.date_var.set(diary['diary_date'])
        
        self.current_images = self.db.get_diary_images(diary_id)
        self.current_tags = self.db.get_diary_tags(diary_id)
        
        self._display_images()
        self._display_tags()
    
    def _ask_diary_password(self, diary_id: int) -> Optional[str]:
        """询问日记密码"""
        dialog = tk.Toplevel(self.root)
        dialog.title("输入密码")
        dialog.geometry("300x150")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        result = [None]
        
        ttk.Label(dialog, text="此日记已加密，请输入密码:", padding=10).pack()
        
        password_var = tk.StringVar()
        entry = ttk.Entry(dialog, textvariable=password_var, show="●", width=30)
        entry.pack(pady=5)
        entry.focus_set()
        
        def on_ok():
            result[0] = password_var.get()
            dialog.destroy()
        
        def on_cancel():
            result[0] = None
            dialog.destroy()
        
        btn_frame = ttk.Frame(dialog, padding=10)
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="确定", command=on_ok).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="取消", command=on_cancel).pack(side=tk.RIGHT)
        
        entry.bind('<Return>', lambda e: on_ok())
        
        dialog.wait_window()
        return result[0]
    
    def _save_diary(self):
        """保存日记"""
        title = self.title_entry.get().strip()
        content = self.content_text.get(1.0, tk.END).strip()
        diary_date = self.date_var.get().strip()
        
        try:
            datetime.strptime(diary_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("错误", "日期格式不正确，请使用YYYY-MM-DD格式")
            return
        
        if not title and not content and not self.current_images:
            messagebox.showwarning("提示", "日记内容为空")
            return
        
        if self.diary_is_encrypted and self.diary_password:
            encrypted_data, nonce, tag = self.crypto.encrypt_single_diary_with_password(
                title, content, self.diary_password
            )
            
            if self.current_diary_id:
                self.db.update_diary(
                    self.current_diary_id, title, content, diary_date,
                    True, encrypted_data, nonce, tag
                )
            else:
                self.current_diary_id = self.db.create_diary(
                    title, content, diary_date,
                    True, encrypted_data, nonce, tag
                )
        elif self.diary_is_encrypted:
            encrypted_data, nonce, tag = self.crypto.encrypt_diary(title, content)
            
            if self.current_diary_id:
                self.db.update_diary(
                    self.current_diary_id, title, content, diary_date,
                    True, encrypted_data, nonce, tag
                )
            else:
                self.current_diary_id = self.db.create_diary(
                    title, content, diary_date,
                    True, encrypted_data, nonce, tag
                )
        else:
            if self.current_diary_id:
                self.db.update_diary(
                    self.current_diary_id, title, content, diary_date,
                    False, None, None, None
                )
            else:
                self.current_diary_id = self.db.create_diary(
                    title, content, diary_date,
                    False, None, None, None
                )
        
        tag_ids = [t['id'] for t in self.current_tags]
        self.db.set_diary_tags(self.current_diary_id, tag_ids)
        
        messagebox.showinfo("成功", "日记已保存")
        
        self._load_date_diaries()
        self._load_recent_diaries()
    
    def _check_unsaved_changes(self) -> bool:
        """检查是否有未保存的更改"""
        if not self.current_diary_id:
            title = self.title_entry.get().strip()
            content = self.content_text.get(1.0, tk.END).strip()
            return bool(title or content or self.current_images)
        
        return False
    
    def _delete_current_diary(self):
        """删除当前日记"""
        if not self.current_diary_id:
            messagebox.showwarning("提示", "没有选中的日记")
            return
        
        if not messagebox.askyesno("确认", "确定要删除这篇日记吗？此操作不可恢复。"):
            return
        
        images = self.db.get_diary_images(self.current_diary_id)
        for img in images:
            try:
                if os.path.exists(img['file_path']):
                    os.remove(img['file_path'])
            except Exception:
                pass
        
        self.db.delete_diary(self.current_diary_id)
        
        self._new_diary()
        self._load_date_diaries()
        self._load_recent_diaries()
        
        messagebox.showinfo("成功", "日记已删除")
    
    def _insert_image(self):
        """插入图片"""
        file_path = filedialog.askopenfilename(
            title="选择图片",
            filetypes=[
                ("图片文件", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("所有文件", "*.*")
            ]
        )
        
        if not file_path:
            return
        
        if not self.current_diary_id:
            self._save_diary()
            if not self.current_diary_id:
                return
        
        filename = os.path.basename(file_path)
        ext = os.path.splitext(filename)[1]
        new_filename = f"{uuid.uuid4().hex}{ext}"
        dest_path = os.path.join(APP_CONFIG['images_dir'], new_filename)
        
        try:
            shutil.copy2(file_path, dest_path)
        except Exception as e:
            messagebox.showerror("错误", f"无法保存图片: {e}")
            return
        
        file_size = os.path.getsize(dest_path)
        
        image_id = self.db.add_image(
            self.current_diary_id,
            dest_path,
            filename,
            file_size
        )
        
        self.current_images = self.db.get_diary_images(self.current_diary_id)
        self._display_images()
    
    def _display_images(self):
        """显示图片"""
        self._clear_image_display()
        
        for img in self.current_images:
            self._add_image_to_display(img)
    
    def _add_image_to_display(self, img_data: Dict):
        """添加单张图片到显示区域"""
        frame = ttk.Frame(self.image_inner_frame, padding=5)
        frame.pack(fill=tk.X, pady=5)
        
        try:
            from PIL import Image, ImageTk
            
            img = Image.open(img_data['file_path'])
            img.thumbnail((200, 150))
            photo = ImageTk.PhotoImage(img)
            
            label = ttk.Label(frame, image=photo)
            label.image = photo
            label.pack(side=tk.LEFT)
        except ImportError:
            ttk.Label(frame, text=f"[图片: {img_data['file_name']}]").pack(side=tk.LEFT)
        except Exception as e:
            ttk.Label(frame, text=f"[无法加载: {img_data['file_name']}]").pack(side=tk.LEFT)
        
        info_frame = ttk.Frame(frame)
        info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        ttk.Label(info_frame, text=img_data['file_name'], font=(UI_CONFIG['font_family'], 10, 'bold')).pack(anchor=tk.W)
        ttk.Label(info_frame, text=f"{img_data['file_size'] // 1024} KB", foreground=UI_CONFIG['secondary_text']).pack(anchor=tk.W)
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(side=tk.RIGHT)
        
        ttk.Button(
            btn_frame,
            text="删除",
            command=lambda iid=img_data['id']: self._delete_image(iid)
        ).pack()
    
    def _clear_image_display(self):
        """清除图片显示"""
        for widget in self.image_inner_frame.winfo_children():
            widget.destroy()
    
    def _delete_image(self, image_id: int):
        """删除图片"""
        if not messagebox.askyesno("确认", "确定要删除这张图片吗？"):
            return
        
        img = self.db.get_image(image_id)
        if img:
            try:
                if os.path.exists(img['file_path']):
                    os.remove(img['file_path'])
            except Exception:
                pass
            
            self.db.delete_image(image_id)
            
            if self.current_diary_id:
                self.current_images = self.db.get_diary_images(self.current_diary_id)
                self._display_images()
    
    def _display_tags(self):
        """显示标签"""
        self._clear_tag_display()
        
        ttk.Label(self.tag_display_frame, text="标签: ", font=(UI_CONFIG['font_family'], UI_CONFIG['font_size'])).pack(side=tk.LEFT)
        
        for tag in self.current_tags:
            tag_btn = ttk.Button(
                self.tag_display_frame,
                text=tag['name'],
                style='Toolbutton',
                command=lambda tid=tag['id']: self._remove_tag_from_current(tid)
            )
            tag_btn.pack(side=tk.LEFT, padx=2)
    
    def _clear_tag_display(self):
        """清除标签显示"""
        for widget in self.tag_display_frame.winfo_children():
            widget.destroy()
    
    def _add_tag_dialog(self):
        """添加标签对话框"""
        if not self.current_diary_id and not self.title_entry.get().strip() and not self.content_text.get(1.0, tk.END).strip():
            messagebox.showwarning("提示", "请先保存日记再添加标签")
            return
        
        all_tags = self.db.get_all_tags()
        current_tag_ids = [t['id'] for t in self.current_tags]
        
        dialog = tk.Toplevel(self.root)
        dialog.title("选择标签")
        dialog.geometry("300x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="选择要添加的标签:", padding=5).pack(anchor=tk.W)
        
        listbox = tk.Listbox(dialog, selectmode=tk.MULTIPLE, font=(UI_CONFIG['font_family'], UI_CONFIG['font_size']))
        listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        tag_list = []
        for tag in all_tags:
            listbox.insert(tk.END, tag['name'])
            tag_list.append(tag)
            if tag['id'] in current_tag_ids:
                listbox.selection_set(len(tag_list) - 1)
        
        ttk.Button(dialog, text="新建标签...", command=lambda: self._new_tag_for_dialog(dialog, listbox, tag_list)).pack(pady=5)
        
        def on_ok():
            selection = listbox.curselection()
            selected_tags = [tag_list[i] for i in selection]
            
            self.current_tags = selected_tags
            self._display_tags()
            
            if self.current_diary_id:
                tag_ids = [t['id'] for t in self.current_tags]
                self.db.set_diary_tags(self.current_diary_id, tag_ids)
            
            dialog.destroy()
        
        btn_frame = ttk.Frame(dialog, padding=5)
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="确定", command=on_ok).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="取消", command=dialog.destroy).pack(side=tk.RIGHT)
    
    def _new_tag_for_dialog(self, dialog, listbox, tag_list):
        """在对话框中新建标签"""
        from tkinter import simpledialog
        name = simpledialog.askstring("新建标签", "请输入标签名称:", parent=dialog)
        if name and name.strip():
            tag_id = self.db.create_tag(name.strip())
            if tag_id > 0:
                tag = self.db.get_tag(tag_id)
                if tag:
                    listbox.insert(tk.END, tag['name'])
                    tag_list.append(tag)
                    listbox.selection_set(len(tag_list) - 1)
                    self._load_tags()
    
    def _new_tag_dialog(self):
        """新建标签对话框"""
        from tkinter import simpledialog
        
        name = simpledialog.askstring("新建标签", "请输入标签名称:")
        if name and name.strip():
            tag_id = self.db.create_tag(name.strip())
            if tag_id > 0:
                self._load_tags()
    
    def _remove_tag_from_current(self, tag_id: int):
        """从当前日记移除标签"""
        self.current_tags = [t for t in self.current_tags if t['id'] != tag_id]
        self._display_tags()
        
        if self.current_diary_id:
            tag_ids = [t['id'] for t in self.current_tags]
            self.db.set_diary_tags(self.current_diary_id, tag_ids)
    
    def _show_tag_context_menu(self, event):
        """显示标签右键菜单"""
        selection = self.tag_listbox.curselection()
        if selection:
            try:
                self.tag_context_menu.tk_popup(event.x_root, event.y_root)
            finally:
                self.tag_context_menu.grab_release()
    
    def _edit_selected_tag(self):
        """编辑选中的标签"""
        from tkinter import simpledialog
        
        selection = self.tag_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        if idx < len(self._all_tags):
            tag = self._all_tags[idx]
            new_name = simpledialog.askstring("编辑标签", "请输入新的标签名称:", initialvalue=tag['name'])
            if new_name and new_name.strip() and new_name.strip() != tag['name']:
                self.db.update_tag(tag['id'], name=new_name.strip())
                self._load_tags()
    
    def _delete_selected_tag(self):
        """删除选中的标签"""
        selection = self.tag_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        if idx < len(self._all_tags):
            tag = self._all_tags[idx]
            if messagebox.askyesno("确认", f"确定要删除标签「{tag['name']}」吗？\n这不会删除已标记的日记。"):
                self.db.delete_tag(tag['id'])
                self._load_tags()
    
    def _encrypt_diary_dialog(self):
        """加密日记对话框"""
        if not self.current_diary_id:
            if self.title_entry.get().strip() or self.content_text.get(1.0, tk.END).strip():
                self._save_diary()
                if not self.current_diary_id:
                    return
            else:
                messagebox.showwarning("提示", "请先保存日记再加密")
                return
        
        if self.diary_is_encrypted:
            if messagebox.askyesno("确认", "此日记已加密，是否要解密？"):
                title = self.title_entry.get().strip()
                content = self.content_text.get(1.0, tk.END).strip()
                diary_date = self.date_var.get().strip()
                
                self.db.update_diary(
                    self.current_diary_id, title, content, diary_date,
                    False, None, None, None
                )
                
                self.diary_is_encrypted = False
                self.diary_password = None
                self.encrypted_status_label.config(text="")
                messagebox.showinfo("成功", "日记已解密")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("加密日记")
        dialog.geometry("350x250")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="选择加密方式:", padding=10, font=(UI_CONFIG['font_family'], UI_CONFIG['heading_font_size'])).pack(anchor=tk.W)
        
        encrypt_mode = tk.StringVar(value="master")
        
        master_frame = ttk.Frame(dialog, padding=5)
        master_frame.pack(fill=tk.X, padx=10)
        ttk.Radiobutton(
            master_frame,
            text="使用主密码加密（登录后可直接查看）",
            variable=encrypt_mode,
            value="master"
        ).pack(anchor=tk.W)
        
        custom_frame = ttk.Frame(dialog, padding=5)
        custom_frame.pack(fill=tk.X, padx=10)
        ttk.Radiobutton(
            custom_frame,
            text="使用独立密码加密（二次加密，更安全）",
            variable=encrypt_mode,
            value="custom"
        ).pack(anchor=tk.W)
        
        password_frame = ttk.Frame(dialog, padding=5)
        password_frame.pack(fill=tk.X, padx=10)
        
        ttk.Label(password_frame, text="独立密码:").pack(anchor=tk.W)
        password_entry = ttk.Entry(password_frame, show="●", width=30)
        password_entry.pack(fill=tk.X, pady=2)
        
        ttk.Label(password_frame, text="确认密码:").pack(anchor=tk.W)
        confirm_entry = ttk.Entry(password_frame, show="●", width=30)
        confirm_entry.pack(fill=tk.X, pady=2)
        
        def toggle_password_fields():
            if encrypt_mode.get() == "custom":
                password_entry.config(state=tk.NORMAL)
                confirm_entry.config(state=tk.NORMAL)
            else:
                password_entry.config(state=tk.DISABLED)
                confirm_entry.config(state=tk.DISABLED)
        
        encrypt_mode.trace('w', lambda *args: toggle_password_fields())
        toggle_password_fields()
        
        def on_encrypt():
            mode = encrypt_mode.get()
            
            title = self.title_entry.get().strip()
            content = self.content_text.get(1.0, tk.END).strip()
            diary_date = self.date_var.get().strip()
            
            if mode == "custom":
                password = password_entry.get()
                confirm = confirm_entry.get()
                
                if not password or not confirm:
                    messagebox.showwarning("提示", "请输入并确认密码", parent=dialog)
                    return
                
                if password != confirm:
                    messagebox.showerror("错误", "两次输入的密码不一致", parent=dialog)
                    return
                
                if len(password) < 4:
                    messagebox.showwarning("提示", "密码长度至少为4位", parent=dialog)
                    return
                
                encrypted_data, nonce, tag = self.crypto.encrypt_single_diary_with_password(
                    title, content, password
                )
                
                self.diary_password = password
            else:
                encrypted_data, nonce, tag = self.crypto.encrypt_diary(title, content)
                self.diary_password = None
            
            self.db.update_diary(
                self.current_diary_id, title, content, diary_date,
                True, encrypted_data, nonce, tag
            )
            
            self.diary_is_encrypted = True
            self.encrypted_status_label.config(text="🔒 已加密")
            
            messagebox.showinfo("成功", "日记已加密", parent=dialog)
            dialog.destroy()
            
            self._load_date_diaries()
            self._load_recent_diaries()
        
        btn_frame = ttk.Frame(dialog, padding=10)
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="加密", command=on_encrypt).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="取消", command=dialog.destroy).pack(side=tk.RIGHT)
    
    def _show_search_dialog(self):
        """显示搜索对话框"""
        from tkinter import simpledialog
        
        dialog = tk.Toplevel(self.root)
        dialog.title("搜索日记")
        dialog.geometry("500x350")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="关键词:", padding=5).grid(row=0, column=0, sticky=tk.W, padx=5)
        keyword_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=keyword_var, width=40).grid(row=0, column=1, sticky=tk.EW, padx=5, pady=5)
        
        ttk.Label(dialog, text="标签筛选:", padding=5).grid(row=1, column=0, sticky=tk.W, padx=5)
        tag_var = tk.StringVar(value="全部")
        tags = self.db.get_all_tags()
        tag_names = ["全部"] + [t['name'] for t in tags]
        tag_combo = ttk.Combobox(dialog, textvariable=tag_var, values=tag_names, state='readonly', width=37)
        tag_combo.grid(row=1, column=1, sticky=tk.EW, padx=5, pady=5)
        
        ttk.Label(dialog, text="日期范围:", padding=5).grid(row=2, column=0, sticky=tk.W, padx=5)
        
        date_frame = ttk.Frame(dialog)
        date_frame.grid(row=2, column=1, sticky=tk.EW, padx=5, pady=5)
        
        start_date_var = tk.StringVar()
        end_date_var = tk.StringVar()
        
        ttk.Label(date_frame, text="从:").pack(side=tk.LEFT)
        ttk.Entry(date_frame, textvariable=start_date_var, width=12).pack(side=tk.LEFT, padx=2)
        ttk.Label(date_frame, text="到:").pack(side=tk.LEFT, padx=5)
        ttk.Entry(date_frame, textvariable=end_date_var, width=12).pack(side=tk.LEFT, padx=2)
        
        ttk.Label(dialog, text="格式: YYYY-MM-DD", foreground=UI_CONFIG['secondary_text']).grid(row=3, column=1, sticky=tk.W, padx=5)
        
        def do_search():
            keyword = keyword_var.get().strip() or None
            tag_name = tag_var.get()
            start_date = start_date_var.get().strip() or None
            end_date = end_date_var.get().strip() or None
            
            tag_id = None
            if tag_name != "全部":
                for t in tags:
                    if t['name'] == tag_name:
                        tag_id = t['id']
                        break
            
            if start_date:
                try:
                    datetime.strptime(start_date, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("错误", "开始日期格式不正确", parent=dialog)
                    return
            
            if end_date:
                try:
                    datetime.strptime(end_date, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("错误", "结束日期格式不正确", parent=dialog)
                    return
            
            results = self.db.search_diaries(
                keyword=keyword,
                tag_id=tag_id,
                start_date=start_date,
                end_date=end_date
            )
            
            dialog.destroy()
            
            if results:
                self._show_search_results(results, f"搜索结果 ({len(results)}条)")
            else:
                messagebox.showinfo("提示", "没有找到匹配的日记")
        
        btn_frame = ttk.Frame(dialog, padding=10)
        btn_frame.grid(row=4, column=0, columnspan=2, sticky=tk.EW)
        
        ttk.Button(btn_frame, text="搜索", command=do_search).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="取消", command=dialog.destroy).pack(side=tk.RIGHT)
        
        dialog.columnconfigure(1, weight=1)
    
    def _change_password_dialog(self):
        """修改主密码对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("修改主密码")
        dialog.geometry("350x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="原密码:", padding=5).grid(row=0, column=0, sticky=tk.W, padx=5)
        old_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=old_var, show="●", width=30).grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(dialog, text="新密码:", padding=5).grid(row=1, column=0, sticky=tk.W, padx=5)
        new_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=new_var, show="●", width=30).grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(dialog, text="确认密码:", padding=5).grid(row=2, column=0, sticky=tk.W, padx=5)
        confirm_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=confirm_var, show="●", width=30).grid(row=2, column=1, padx=5, pady=5)
        
        def do_change():
            old = old_var.get()
            new = new_var.get()
            confirm = confirm_var.get()
            
            if not old or not new or not confirm:
                messagebox.showwarning("提示", "请填写所有字段", parent=dialog)
                return
            
            if new != confirm:
                messagebox.showerror("错误", "两次输入的新密码不一致", parent=dialog)
                return
            
            if len(new) < 6:
                messagebox.showwarning("提示", "新密码长度至少为6位", parent=dialog)
                return
            
            if self.crypto.change_master_password(old, new):
                messagebox.showinfo("成功", "主密码已修改", parent=dialog)
                dialog.destroy()
            else:
                messagebox.showerror("错误", "原密码错误", parent=dialog)
        
        btn_frame = ttk.Frame(dialog, padding=10)
        btn_frame.grid(row=3, column=0, columnspan=2, sticky=tk.EW)
        
        ttk.Button(btn_frame, text="确定", command=do_change).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="取消", command=dialog.destroy).pack(side=tk.RIGHT)
    
    def _show_about(self):
        """显示关于对话框"""
        messagebox.showinfo(
            "关于",
            f"{APP_CONFIG['app_name']}\n"
            f"版本: {APP_CONFIG['version']}\n\n"
            "一个纯本地运行的隐私日记系统\n"
            "支持日期管理、图片插入、标签分类\n"
            "支持库级加密和单条日记二次加密"
        )
    
    def _on_close(self):
        """关闭窗口"""
        if self._check_unsaved_changes():
            if messagebox.askyesno("确认", "当前日记有未保存的更改，是否放弃并退出？"):
                self.root.destroy()
        else:
            self.root.destroy()
