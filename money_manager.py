import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from datetime import datetime, date, timedelta
from collections import defaultdict
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# 配置常量
INCOME_CATEGORIES = ["工资", "奖金", "投资", "意外", "红包"]
EXPENSE_CATEGORIES = ["房租", "吃饭", "出行", "娱乐", "穿着", "工作", "人际交往", "物业水电", "服务费", "教育", "子女"]
DATA_FILE = "money_records.json"

# 配色方案
COLORS = {
    'bg_main': '#f5f5f7',
    'bg_card': '#ffffff',
    'bg_hover': '#e8e8ed',
    'text_primary': '#1d1d1f',
    'text_secondary': '#86868b',
    'accent_blue': '#007aff',
    'accent_green': '#34c759',
    'accent_red': '#ff3b30',
    'accent_orange': '#ff9500',
    'border': '#d1d1d6',
}

class Record:
    """收支记录类"""
    def __init__(self, amount, record_type, category, note="", record_time=None, record_id=None):
        self.id = record_id if record_id else datetime.now().strftime("%Y%m%d%H%M%S%f")
        self.amount = float(amount)
        self.type = record_type  # "income" 或 "expense"
        self.category = category
        self.note = note
        self.time = record_time if record_time else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def to_dict(self):
        return {
            "id": self.id,
            "amount": self.amount,
            "type": self.type,
            "category": self.category,
            "note": self.note,
            "time": self.time
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            amount=data["amount"],
            record_type=data["type"],
            category=data["category"],
            note=data.get("note", ""),
            record_time=data["time"],
            record_id=data["id"]
        )

class DataManager:
    """数据管理类，负责数据的持久化"""
    def __init__(self, data_file=DATA_FILE):
        self.data_file = data_file
        self.records = []
        self.load_data()
    
    def load_data(self):
        """从JSON文件加载数据"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.records = [Record.from_dict(record) for record in data]
            except (json.JSONDecodeError, KeyError):
                self.records = []
        else:
            self.records = []
    
    def save_data(self):
        """保存数据到JSON文件"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump([record.to_dict() for record in self.records], f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存数据失败: {e}")
            return False
    
    def add_record(self, record):
        """添加新记录"""
        self.records.append(record)
        return self.save_data()
    
    def update_record(self, record_id, updated_data):
        """更新记录"""
        for i, record in enumerate(self.records):
            if record.id == record_id:
                new_record = Record(
                    amount=updated_data.get("amount", record.amount),
                    record_type=updated_data.get("type", record.type),
                    category=updated_data.get("category", record.category),
                    note=updated_data.get("note", record.note),
                    record_time=record.time,
                    record_id=record.id
                )
                self.records[i] = new_record
                return self.save_data()
        return False
    
    def delete_record(self, record_id):
        """删除记录"""
        for i, record in enumerate(self.records):
            if record.id == record_id:
                del self.records[i]
                return self.save_data()
        return False
    
    def get_records(self, start_date=None, end_date=None, record_type=None, category=None):
        """查询记录，支持多种筛选条件"""
        result = self.records
        
        if start_date:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            result = [r for r in result if datetime.strptime(r.time, "%Y-%m-%d %H:%M:%S") >= start_dt]
        
        if end_date:
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            end_dt = end_dt.replace(hour=23, minute=59, second=59)
            result = [r for r in result if datetime.strptime(r.time, "%Y-%m-%d %H:%M:%S") <= end_dt]
        
        if record_type:
            result = [r for r in result if r.type == record_type]
        
        if category:
            result = [r for r in result if r.category == category]
        
        result.sort(key=lambda x: x.time, reverse=True)
        return result
    
    def get_monthly_summary(self, year, month):
        """获取指定月份的收支统计"""
        start_date = f"{year}-{month:02d}-01"
        if month == 12:
            next_month = 1
            next_year = year + 1
        else:
            next_month = month + 1
            next_year = year
        
        end_date = f"{next_year}-{next_month:02d}-01"
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        end_date = (end_dt - timedelta(days=1)).strftime("%Y-%m-%d")
        
        records = self.get_records(start_date=start_date, end_date=end_date)
        
        income_total = sum(r.amount for r in records if r.type == "income")
        expense_total = sum(r.amount for r in records if r.type == "expense")
        
        income_by_category = defaultdict(float)
        expense_by_category = defaultdict(float)
        
        for r in records:
            if r.type == "income":
                income_by_category[r.category] += r.amount
            else:
                expense_by_category[r.category] += r.amount
        
        return {
            "income_total": income_total,
            "expense_total": expense_total,
            "balance": income_total - expense_total,
            "income_by_category": dict(income_by_category),
            "expense_by_category": dict(expense_by_category),
            "records": records
        }
    
    def get_category_summary(self, start_date=None, end_date=None):
        """获取按分类的统计"""
        records = self.get_records(start_date=start_date, end_date=end_date)
        
        income_by_category = defaultdict(float)
        expense_by_category = defaultdict(float)
        
        for r in records:
            if r.type == "income":
                income_by_category[r.category] += r.amount
            else:
                expense_by_category[r.category] += r.amount
        
        return {
            "income_by_category": dict(income_by_category),
            "expense_by_category": dict(expense_by_category),
            "income_total": sum(income_by_category.values()),
            "expense_total": sum(expense_by_category.values())
        }

class MoneyManagerApp:
    """主应用程序类"""
    def __init__(self, root):
        self.root = root
        self.root.title("个人收支记账系统")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        self.root.configure(bg=COLORS['bg_main'])
        
        # 初始化数据管理器
        self.data_manager = DataManager()
        
        # 当前选中的记录ID
        self.selected_record_id = None
        
        # 图表显示类型（收入/支出）
        self.chart_display_type = tk.StringVar(value="expense")
        
        # 当前统计数据缓存
        self.current_stats_data = None
        
        # 设置样式
        self.setup_styles()
        
        # 创建界面
        self.create_menu()
        self.create_notebook()
        
        # 刷新数据显示
        self.refresh_all()
    
    def setup_styles(self):
        """设置样式"""
        style = ttk.Style()
        
        # 尝试使用适合Mac的主题
        try:
            available_themes = style.theme_names()
            if 'aqua' in available_themes:
                style.theme_use('aqua')
            elif 'clam' in available_themes:
                style.theme_use('clam')
        except:
            pass
        
        # 配置通用样式
        style.configure('TFrame', background=COLORS['bg_main'])
        style.configure('TLabelframe', background=COLORS['bg_card'])
        style.configure('TLabelframe.Label', background=COLORS['bg_card'], 
                       foreground=COLORS['text_primary'], font=('PingFang SC', 12, 'bold'))
        style.configure('TNotebook', background=COLORS['bg_main'])
        style.configure('TNotebook.Tab', font=('PingFang SC', 12), padding=[15, 8])
        style.configure('TButton', font=('PingFang SC', 12), padding=[15, 8])
        style.configure('TCombobox', font=('PingFang SC', 12))
        style.configure('Treeview', font=('PingFang SC', 11), rowheight=28)
        style.configure('Treeview.Heading', font=('PingFang SC', 12, 'bold'))
        style.configure('Horizontal.TScrollbar', background=COLORS['bg_card'])
        style.configure('Vertical.TScrollbar', background=COLORS['bg_card'])
        
        # 自定义按钮样式
        style.configure('Primary.TButton', font=('PingFang SC', 12, 'bold'))
        style.configure('Success.TButton', font=('PingFang SC', 12))
        style.configure('Danger.TButton', font=('PingFang SC', 12))
    
    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root, font=('PingFang SC', 12))
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0, font=('PingFang SC', 12))
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="导出数据", command=self.export_data)
        file_menu.add_command(label="导入数据", command=self.import_data)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0, font=('PingFang SC', 12))
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)
    
    def create_notebook(self):
        """创建标签页"""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 记账标签页
        self.tab_add = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_add, text="  记账  ")
        self.create_add_tab()
        
        # 记录查询标签页
        self.tab_query = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_query, text="  记录查询  ")
        self.create_query_tab()
        
        # 统计分析标签页
        self.tab_stats = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_stats, text="  统计分析  ")
        self.create_stats_tab()
    
    def create_add_tab(self):
        """创建记账标签页"""
        # 主容器
        main_container = ttk.Frame(self.tab_add)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # 左侧表单区域
        left_frame = ttk.LabelFrame(main_container, text="记账信息", padding="20")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # 标题
        title_label = tk.Label(left_frame, text="记录收支", 
                              font=('PingFang SC', 20, 'bold'),
                              fg=COLORS['text_primary'],
                              bg=COLORS['bg_card'])
        title_label.pack(pady=(0, 25))
        
        # 表单内容
        form_frame = ttk.Frame(left_frame)
        form_frame.pack(fill=tk.X)
        
        # 金额
        tk.Label(form_frame, text="金额", font=('PingFang SC', 14),
                fg=COLORS['text_primary'], bg=COLORS['bg_card']).grid(row=0, column=0, sticky=tk.W, pady=12)
        self.amount_var = tk.StringVar()
        amount_frame = ttk.Frame(form_frame)
        amount_frame.grid(row=0, column=1, sticky=tk.W, pady=12, padx=15)
        tk.Label(amount_frame, text="¥", font=('PingFang SC', 16, 'bold'),
                fg=COLORS['accent_blue'], bg=COLORS['bg_card']).pack(side=tk.LEFT)
        amount_entry = tk.Entry(amount_frame, textvariable=self.amount_var, 
                               font=('PingFang SC', 16), width=18,
                               bg=COLORS['bg_main'], fg=COLORS['text_primary'],
                               relief=tk.FLAT, highlightthickness=1,
                               highlightbackground=COLORS['border'],
                               highlightcolor=COLORS['accent_blue'])
        amount_entry.pack(side=tk.LEFT, padx=5)
        
        # 类型
        tk.Label(form_frame, text="类型", font=('PingFang SC', 14),
                fg=COLORS['text_primary'], bg=COLORS['bg_card']).grid(row=1, column=0, sticky=tk.W, pady=12)
        self.type_var = tk.StringVar(value="expense")
        type_frame = ttk.Frame(form_frame)
        type_frame.grid(row=1, column=1, sticky=tk.W, pady=12, padx=15)
        
        # 支出按钮
        self.expense_btn = tk.Button(type_frame, text="支出", 
                                     font=('PingFang SC', 13, 'bold'),
                                     width=10, height=2,
                                     bg=COLORS['accent_red'],
                                     fg='white',
                                     relief=tk.FLAT,
                                     cursor='hand2',
                                     command=lambda: self.select_type("expense"))
        self.expense_btn.pack(side=tk.LEFT, padx=5)
        
        # 收入按钮
        self.income_btn = tk.Button(type_frame, text="收入", 
                                    font=('PingFang SC', 13),
                                    width=10, height=2,
                                    bg=COLORS['bg_main'],
                                    fg=COLORS['text_secondary'],
                                    relief=tk.FLAT,
                                    cursor='hand2',
                                    command=lambda: self.select_type("income"))
        self.income_btn.pack(side=tk.LEFT, padx=5)
        
        # 分类
        tk.Label(form_frame, text="分类", font=('PingFang SC', 14),
                fg=COLORS['text_primary'], bg=COLORS['bg_card']).grid(row=2, column=0, sticky=tk.W, pady=12)
        self.category_var = tk.StringVar()
        category_frame = ttk.Frame(form_frame)
        category_frame.grid(row=2, column=1, sticky=tk.W, pady=12, padx=15)
        self.category_combo = ttk.Combobox(category_frame, textvariable=self.category_var, 
                                           width=25, state="readonly", font=('PingFang SC', 13))
        self.category_combo.pack()
        self.update_categories()
        
        # 备注
        tk.Label(form_frame, text="备注", font=('PingFang SC', 14),
                fg=COLORS['text_primary'], bg=COLORS['bg_card']).grid(row=3, column=0, sticky=tk.W, pady=12)
        self.note_var = tk.StringVar()
        note_frame = ttk.Frame(form_frame)
        note_frame.grid(row=3, column=1, sticky=tk.W, pady=12, padx=15)
        note_entry = tk.Entry(note_frame, textvariable=self.note_var, 
                             font=('PingFang SC', 13), width=28,
                             bg=COLORS['bg_main'], fg=COLORS['text_primary'],
                             relief=tk.FLAT, highlightthickness=1,
                             highlightbackground=COLORS['border'],
                             highlightcolor=COLORS['accent_blue'])
        note_entry.pack()
        
        # 按钮区域
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(pady=30)
        
        self.add_button = tk.Button(button_frame, text="添加记录", 
                                    font=('PingFang SC', 14, 'bold'),
                                    width=15, height=2,
                                    bg=COLORS['accent_blue'],
                                    fg='white',
                                    relief=tk.FLAT,
                                    cursor='hand2',
                                    command=self.add_record)
        self.add_button.pack(side=tk.LEFT, padx=8)
        
        self.update_button = tk.Button(button_frame, text="修改记录", 
                                       font=('PingFang SC', 14),
                                       width=15, height=2,
                                       bg=COLORS['bg_main'],
                                       fg=COLORS['text_secondary'],
                                       relief=tk.FLAT,
                                       cursor='hand2',
                                       state=tk.DISABLED,
                                       command=self.update_record)
        self.update_button.pack(side=tk.LEFT, padx=8)
        
        self.clear_button = tk.Button(button_frame, text="清空", 
                                      font=('PingFang SC', 14),
                                      width=10, height=2,
                                      bg=COLORS['bg_main'],
                                      fg=COLORS['text_secondary'],
                                      relief=tk.FLAT,
                                      cursor='hand2',
                                      command=self.clear_form)
        self.clear_button.pack(side=tk.LEFT, padx=8)
        
        # 右侧最近记录区域
        right_frame = ttk.LabelFrame(main_container, text="最近记录", padding="15")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        # 创建表格
        columns = ("时间", "类型", "分类", "金额", "备注")
        self.recent_tree = ttk.Treeview(right_frame, columns=columns, show="headings", height=18)
        
        # 设置列宽
        self.recent_tree.column("时间", width=160, anchor=tk.CENTER)
        self.recent_tree.column("类型", width=70, anchor=tk.CENTER)
        self.recent_tree.column("分类", width=90, anchor=tk.CENTER)
        self.recent_tree.column("金额", width=100, anchor=tk.E)
        self.recent_tree.column("备注", width=150, anchor=tk.W)
        
        # 设置表头
        for col in columns:
            self.recent_tree.heading(col, text=col)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.recent_tree.yview)
        self.recent_tree.configure(yscrollcommand=scrollbar.set)
        
        self.recent_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定双击事件
        self.recent_tree.bind("<Double-1>", self.on_recent_double_click)
    
    def select_type(self, record_type):
        """选择收入/支出类型"""
        self.type_var.set(record_type)
        self.update_categories()
        
        # 更新按钮样式
        if record_type == "expense":
            self.expense_btn.config(bg=COLORS['accent_red'], fg='white', font=('PingFang SC', 13, 'bold'))
            self.income_btn.config(bg=COLORS['bg_main'], fg=COLORS['text_secondary'], font=('PingFang SC', 13))
        else:
            self.income_btn.config(bg=COLORS['accent_green'], fg='white', font=('PingFang SC', 13, 'bold'))
            self.expense_btn.config(bg=COLORS['bg_main'], fg=COLORS['text_secondary'], font=('PingFang SC', 13))
    
    def create_query_tab(self):
        """创建记录查询标签页"""
        # 主容器
        main_container = ttk.Frame(self.tab_query)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # 筛选条件区域
        filter_frame = ttk.LabelFrame(main_container, text="筛选条件", padding="15")
        filter_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 第一行：时间范围
        time_frame = ttk.Frame(filter_frame)
        time_frame.pack(fill=tk.X, pady=8)
        
        tk.Label(time_frame, text="开始日期:", font=('PingFang SC', 12),
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=5)
        self.query_start_var = tk.StringVar()
        start_entry = tk.Entry(time_frame, textvariable=self.query_start_var, 
                               font=('PingFang SC', 12), width=15,
                               bg=COLORS['bg_main'], fg=COLORS['text_primary'],
                               relief=tk.FLAT, highlightthickness=1,
                               highlightbackground=COLORS['border'])
        start_entry.pack(side=tk.LEFT, padx=5)
        tk.Label(time_frame, text="(YYYY-MM-DD)", font=('PingFang SC', 11),
                 bg=COLORS['bg_card'], fg=COLORS['text_secondary']).pack(side=tk.LEFT, padx=5)
        
        tk.Label(time_frame, text="结束日期:", font=('PingFang SC', 12),
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(20, 5))
        self.query_end_var = tk.StringVar()
        end_entry = tk.Entry(time_frame, textvariable=self.query_end_var, 
                             font=('PingFang SC', 12), width=15,
                             bg=COLORS['bg_main'], fg=COLORS['text_primary'],
                             relief=tk.FLAT, highlightthickness=1,
                             highlightbackground=COLORS['border'])
        end_entry.pack(side=tk.LEFT, padx=5)
        tk.Label(time_frame, text="(YYYY-MM-DD)", font=('PingFang SC', 11),
                 bg=COLORS['bg_card'], fg=COLORS['text_secondary']).pack(side=tk.LEFT, padx=5)
        
        # 第二行：类型和分类
        type_frame = ttk.Frame(filter_frame)
        type_frame.pack(fill=tk.X, pady=8)
        
        tk.Label(type_frame, text="类型:", font=('PingFang SC', 12),
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=5)
        self.query_type_var = tk.StringVar(value="全部")
        type_combo = ttk.Combobox(type_frame, textvariable=self.query_type_var, 
                                  values=["全部", "收入", "支出"], width=10, 
                                  state="readonly", font=('PingFang SC', 12))
        type_combo.pack(side=tk.LEFT, padx=5)
        
        tk.Label(type_frame, text="分类:", font=('PingFang SC', 12),
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(20, 5))
        self.query_category_var = tk.StringVar(value="全部")
        self.query_category_combo = ttk.Combobox(type_frame, textvariable=self.query_category_var, 
                                                  width=15, state="readonly", font=('PingFang SC', 12))
        self.query_category_combo.pack(side=tk.LEFT, padx=5)
        self.update_query_categories()
        
        # 绑定类型变化事件
        type_combo.bind("<<ComboboxSelected>>", self.on_query_type_change)
        
        # 按钮
        button_frame = ttk.Frame(filter_frame)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="查询", font=('PingFang SC', 12, 'bold'),
                 width=12, height=1, bg=COLORS['accent_blue'], fg='white',
                 relief=tk.FLAT, cursor='hand2', command=self.query_records).pack(side=tk.LEFT, padx=8)
        tk.Button(button_frame, text="重置", font=('PingFang SC', 12),
                 width=12, height=1, bg=COLORS['bg_main'], fg=COLORS['text_primary'],
                 relief=tk.FLAT, cursor='hand2', command=self.reset_query).pack(side=tk.LEFT, padx=8)
        tk.Button(button_frame, text="删除选中", font=('PingFang SC', 12),
                 width=12, height=1, bg=COLORS['accent_red'], fg='white',
                 relief=tk.FLAT, cursor='hand2', command=self.delete_selected_record).pack(side=tk.LEFT, padx=8)
        
        # 汇总信息区域
        summary_frame = ttk.LabelFrame(main_container, text="汇总信息", padding="15")
        summary_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 创建三个卡片显示收入、支出、结余
        summary_inner = ttk.Frame(summary_frame)
        summary_inner.pack(fill=tk.X)
        
        # 收入卡片
        income_card = tk.Frame(summary_inner, bg=COLORS['accent_green'], padx=30, pady=15)
        income_card.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        tk.Label(income_card, text="总收入", font=('PingFang SC', 12),
                bg=COLORS['accent_green'], fg='white').pack()
        self.income_summary_label = tk.Label(income_card, text="¥0.00", 
                                             font=('PingFang SC', 20, 'bold'),
                                             bg=COLORS['accent_green'], fg='white')
        self.income_summary_label.pack()
        
        # 支出卡片
        expense_card = tk.Frame(summary_inner, bg=COLORS['accent_red'], padx=30, pady=15)
        expense_card.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        tk.Label(expense_card, text="总支出", font=('PingFang SC', 12),
                bg=COLORS['accent_red'], fg='white').pack()
        self.expense_summary_label = tk.Label(expense_card, text="¥0.00", 
                                              font=('PingFang SC', 20, 'bold'),
                                              bg=COLORS['accent_red'], fg='white')
        self.expense_summary_label.pack()
        
        # 结余卡片
        balance_card = tk.Frame(summary_inner, bg=COLORS['accent_blue'], padx=30, pady=15)
        balance_card.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
        tk.Label(balance_card, text="结余", font=('PingFang SC', 12),
                bg=COLORS['accent_blue'], fg='white').pack()
        self.balance_summary_label = tk.Label(balance_card, text="¥0.00", 
                                              font=('PingFang SC', 20, 'bold'),
                                              bg=COLORS['accent_blue'], fg='white')
        self.balance_summary_label.pack()
        
        # 记录表格区域
        table_frame = ttk.LabelFrame(main_container, text="记录明细", padding="15")
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建表格
        columns = ("ID", "时间", "类型", "分类", "金额", "备注")
        self.query_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # 设置列宽
        self.query_tree.column("ID", width=180, anchor=tk.W)
        self.query_tree.column("时间", width=160, anchor=tk.CENTER)
        self.query_tree.column("类型", width=70, anchor=tk.CENTER)
        self.query_tree.column("分类", width=90, anchor=tk.CENTER)
        self.query_tree.column("金额", width=100, anchor=tk.E)
        self.query_tree.column("备注", width=150, anchor=tk.W)
        
        # 设置表头
        for col in columns:
            self.query_tree.heading(col, text=col)
        
        # 添加滚动条
        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.query_tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.query_tree.xview)
        self.query_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.query_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定双击事件
        self.query_tree.bind("<Double-1>", self.on_query_double_click)
    
    def create_stats_tab(self):
        """创建统计分析标签页"""
        # 主容器
        main_container = ttk.Frame(self.tab_stats)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # 统计类型选择
        stats_type_frame = ttk.LabelFrame(main_container, text="统计类型", padding="15")
        stats_type_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.stats_type_var = tk.StringVar(value="monthly")
        
        # 月度统计按钮
        self.monthly_stats_btn = tk.Button(stats_type_frame, text="月度统计", 
                                           font=('PingFang SC', 13, 'bold'),
                                           width=15, height=2,
                                           bg=COLORS['accent_blue'],
                                           fg='white',
                                           relief=tk.FLAT,
                                           cursor='hand2',
                                           command=lambda: self.select_stats_type("monthly"))
        self.monthly_stats_btn.pack(side=tk.LEFT, padx=20, pady=10)
        
        # 分类统计按钮
        self.category_stats_btn = tk.Button(stats_type_frame, text="分类统计", 
                                            font=('PingFang SC', 13),
                                            width=15, height=2,
                                            bg=COLORS['bg_main'],
                                            fg=COLORS['text_secondary'],
                                            relief=tk.FLAT,
                                            cursor='hand2',
                                            command=lambda: self.select_stats_type("category"))
        self.category_stats_btn.pack(side=tk.LEFT, padx=20, pady=10)
        
        # 月度统计控制
        self.monthly_frame = ttk.LabelFrame(main_container, text="选择月份", padding="15")
        self.monthly_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 年份选择
        year_frame = ttk.Frame(self.monthly_frame)
        year_frame.pack(side=tk.LEFT, padx=20, pady=10)
        tk.Label(year_frame, text="年份", font=('PingFang SC', 12),
                bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=5)
        current_year = datetime.now().year
        self.stats_year_var = tk.StringVar(value=str(current_year))
        year_values = [str(y) for y in range(current_year-5, current_year+1)]
        self.year_combo = ttk.Combobox(year_frame, textvariable=self.stats_year_var, 
                                       values=year_values, width=10, 
                                       state="readonly", font=('PingFang SC', 12))
        self.year_combo.pack(side=tk.LEFT, padx=5)
        
        # 月份选择
        month_frame = ttk.Frame(self.monthly_frame)
        month_frame.pack(side=tk.LEFT, padx=20, pady=10)
        tk.Label(month_frame, text="月份", font=('PingFang SC', 12),
                bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=5)
        current_month = datetime.now().month
        self.stats_month_var = tk.StringVar(value=str(current_month))
        month_values = [str(m) for m in range(1, 13)]
        self.month_combo = ttk.Combobox(month_frame, textvariable=self.stats_month_var, 
                                        values=month_values, width=10, 
                                        state="readonly", font=('PingFang SC', 12))
        self.month_combo.pack(side=tk.LEFT, padx=5)
        
        # 分类统计控制
        self.category_frame = ttk.LabelFrame(main_container, text="时间范围", padding="15")
        self.category_frame.pack(fill=tk.X, pady=(0, 15))
        self.category_frame.pack_forget()  # 初始隐藏
        
        tk.Label(self.category_frame, text="开始日期:", font=('PingFang SC', 12),
                bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=5)
        self.stats_start_var = tk.StringVar()
        tk.Entry(self.category_frame, textvariable=self.stats_start_var, 
                font=('PingFang SC', 12), width=15,
                bg=COLORS['bg_main'], fg=COLORS['text_primary'],
                relief=tk.FLAT, highlightthickness=1,
                highlightbackground=COLORS['border']).pack(side=tk.LEFT, padx=5)
        
        tk.Label(self.category_frame, text="结束日期:", font=('PingFang SC', 12),
                bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(20, 5))
        self.stats_end_var = tk.StringVar()
        tk.Entry(self.category_frame, textvariable=self.stats_end_var, 
                font=('PingFang SC', 12), width=15,
                bg=COLORS['bg_main'], fg=COLORS['text_primary'],
                relief=tk.FLAT, highlightthickness=1,
                highlightbackground=COLORS['border']).pack(side=tk.LEFT, padx=5)
        
        # 生成统计按钮
        button_frame = ttk.Frame(main_container)
        button_frame.pack(pady=10)
        tk.Button(button_frame, text="生成统计", font=('PingFang SC', 14, 'bold'),
                 width=15, height=2, bg=COLORS['accent_blue'], fg='white',
                 relief=tk.FLAT, cursor='hand2', command=self.generate_stats).pack()
        
        # 统计结果显示区域
        self.stats_result_frame = ttk.LabelFrame(main_container, text="统计结果", padding="15")
        self.stats_result_frame.pack(fill=tk.BOTH, expand=True, pady=(15, 0))
        
        # 图表类型切换
        chart_type_frame = ttk.Frame(self.stats_result_frame)
        chart_type_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(chart_type_frame, text="图表类型:", font=('PingFang SC', 12),
                bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=5)
        
        # 支出图表按钮
        self.expense_chart_btn = tk.Button(chart_type_frame, text="支出分类", 
                                           font=('PingFang SC', 12, 'bold'),
                                           width=12, height=1,
                                           bg=COLORS['accent_red'],
                                           fg='white',
                                           relief=tk.FLAT,
                                           cursor='hand2',
                                           command=lambda: self.switch_chart_type("expense"))
        self.expense_chart_btn.pack(side=tk.LEFT, padx=5)
        
        # 收入图表按钮
        self.income_chart_btn = tk.Button(chart_type_frame, text="收入分类", 
                                          font=('PingFang SC', 12),
                                          width=12, height=1,
                                          bg=COLORS['bg_main'],
                                          fg=COLORS['text_secondary'],
                                          relief=tk.FLAT,
                                          cursor='hand2',
                                          command=lambda: self.switch_chart_type("income"))
        self.income_chart_btn.pack(side=tk.LEFT, padx=5)
        
        # 文本信息
        self.stats_text = tk.Text(self.stats_result_frame, height=10, font=('PingFang SC', 12),
                                  bg=COLORS['bg_main'], fg=COLORS['text_primary'],
                                  relief=tk.FLAT, padx=15, pady=10)
        self.stats_text.pack(fill=tk.X, pady=(0, 10))
        
        # 图表区域
        self.chart_frame = ttk.Frame(self.stats_result_frame)
        self.chart_frame.pack(fill=tk.BOTH, expand=True)
    
    def select_stats_type(self, stats_type):
        """选择统计类型"""
        self.stats_type_var.set(stats_type)
        
        # 更新按钮样式
        if stats_type == "monthly":
            self.monthly_stats_btn.config(bg=COLORS['accent_blue'], fg='white', font=('PingFang SC', 13, 'bold'))
            self.category_stats_btn.config(bg=COLORS['bg_main'], fg=COLORS['text_secondary'], font=('PingFang SC', 13))
            self.monthly_frame.pack(fill=tk.X, pady=(0, 15))
            self.category_frame.pack_forget()
        else:
            self.category_stats_btn.config(bg=COLORS['accent_blue'], fg='white', font=('PingFang SC', 13, 'bold'))
            self.monthly_stats_btn.config(bg=COLORS['bg_main'], fg=COLORS['text_secondary'], font=('PingFang SC', 13))
            self.category_frame.pack(fill=tk.X, pady=(0, 15))
            self.monthly_frame.pack_forget()
    
    def switch_chart_type(self, chart_type):
        """切换图表显示类型（收入/支出）"""
        self.chart_display_type.set(chart_type)
        
        # 更新按钮样式
        if chart_type == "expense":
            self.expense_chart_btn.config(bg=COLORS['accent_red'], fg='white', font=('PingFang SC', 12, 'bold'))
            self.income_chart_btn.config(bg=COLORS['bg_main'], fg=COLORS['text_secondary'], font=('PingFang SC', 12))
        else:
            self.income_chart_btn.config(bg=COLORS['accent_green'], fg='white', font=('PingFang SC', 12, 'bold'))
            self.expense_chart_btn.config(bg=COLORS['bg_main'], fg=COLORS['text_secondary'], font=('PingFang SC', 12))
        
        # 刷新图表
        if self.current_stats_data:
            self.refresh_chart()
    
    def update_categories(self):
        """更新分类下拉框"""
        record_type = self.type_var.get()
        if record_type == "income":
            self.category_combo['values'] = INCOME_CATEGORIES
            if self.category_var.get() not in INCOME_CATEGORIES:
                self.category_var.set(INCOME_CATEGORIES[0] if INCOME_CATEGORIES else "")
        else:
            self.category_combo['values'] = EXPENSE_CATEGORIES
            if self.category_var.get() not in EXPENSE_CATEGORIES:
                self.category_var.set(EXPENSE_CATEGORIES[0] if EXPENSE_CATEGORIES else "")
    
    def update_query_categories(self):
        """更新查询分类下拉框"""
        record_type = self.query_type_var.get()
        if record_type == "收入":
            categories = ["全部"] + INCOME_CATEGORIES
        elif record_type == "支出":
            categories = ["全部"] + EXPENSE_CATEGORIES
        else:
            categories = ["全部"] + INCOME_CATEGORIES + EXPENSE_CATEGORIES
        
        self.query_category_combo['values'] = categories
        if self.query_category_var.get() not in categories:
            self.query_category_var.set("全部")
    
    def on_query_type_change(self, event=None):
        """查询类型变化时更新分类"""
        self.update_query_categories()
    
    def add_record(self):
        """添加记录"""
        try:
            amount = float(self.amount_var.get().strip())
            if amount <= 0:
                messagebox.showerror("错误", "金额必须大于0")
                return
        except ValueError:
            messagebox.showerror("错误", "请输入有效的金额")
            return
        
        record_type = self.type_var.get()
        category = self.category_var.get()
        note = self.note_var.get().strip()
        
        if not category:
            messagebox.showerror("错误", "请选择分类")
            return
        
        # 创建记录
        record = Record(
            amount=amount,
            record_type=record_type,
            category=category,
            note=note
        )
        
        if self.data_manager.add_record(record):
            messagebox.showinfo("成功", "记录添加成功！")
            self.clear_form()
            self.refresh_all()
        else:
            messagebox.showerror("错误", "记录添加失败！")
    
    def update_record(self):
        """更新记录"""
        if not self.selected_record_id:
            messagebox.showwarning("警告", "请先选择要修改的记录")
            return
        
        try:
            amount = float(self.amount_var.get().strip())
            if amount <= 0:
                messagebox.showerror("错误", "金额必须大于0")
                return
        except ValueError:
            messagebox.showerror("错误", "请输入有效的金额")
            return
        
        record_type = self.type_var.get()
        category = self.category_var.get()
        note = self.note_var.get().strip()
        
        if not category:
            messagebox.showerror("错误", "请选择分类")
            return
        
        updated_data = {
            "amount": amount,
            "type": record_type,
            "category": category,
            "note": note
        }
        
        if self.data_manager.update_record(self.selected_record_id, updated_data):
            messagebox.showinfo("成功", "记录修改成功！")
            self.clear_form()
            self.refresh_all()
        else:
            messagebox.showerror("错误", "记录修改失败！")
    
    def delete_selected_record(self):
        """删除选中的记录"""
        selection = self.query_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择要删除的记录")
            return
        
        if messagebox.askyesno("确认", "确定要删除选中的记录吗？"):
            for item in selection:
                record_id = self.query_tree.item(item)['values'][0]
                self.data_manager.delete_record(record_id)
            
            messagebox.showinfo("成功", "记录删除成功！")
            self.refresh_all()
    
    def clear_form(self):
        """清空表单"""
        self.amount_var.set("")
        self.type_var.set("expense")
        self.select_type("expense")  # 重置按钮样式
        self.update_categories()
        self.note_var.set("")
        self.selected_record_id = None
        
        # 重置按钮状态
        self.add_button.config(state=tk.NORMAL, bg=COLORS['accent_blue'], fg='white')
        self.update_button.config(state=tk.DISABLED, bg=COLORS['bg_main'], fg=COLORS['text_secondary'])
    
    def query_records(self):
        """查询记录"""
        start_date = self.query_start_var.get().strip() or None
        end_date = self.query_end_var.get().strip() or None
        
        # 验证日期格式
        if start_date:
            try:
                datetime.strptime(start_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("错误", "开始日期格式错误，请使用 YYYY-MM-DD 格式")
                return
        
        if end_date:
            try:
                datetime.strptime(end_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("错误", "结束日期格式错误，请使用 YYYY-MM-DD 格式")
                return
        
        # 类型转换
        record_type = None
        type_text = self.query_type_var.get()
        if type_text == "收入":
            record_type = "income"
        elif type_text == "支出":
            record_type = "expense"
        
        # 分类
        category = self.query_category_var.get()
        if category == "全部":
            category = None
        
        # 查询记录
        records = self.data_manager.get_records(
            start_date=start_date,
            end_date=end_date,
            record_type=record_type,
            category=category
        )
        
        # 清空表格
        for item in self.query_tree.get_children():
            self.query_tree.delete(item)
        
        # 计算汇总
        income_total = 0.0
        expense_total = 0.0
        
        # 填充表格
        for record in records:
            type_text = "收入" if record.type == "income" else "支出"
            amount_str = f"¥{record.amount:.2f}"
            
            self.query_tree.insert("", tk.END, values=(
                record.id,
                record.time,
                type_text,
                record.category,
                amount_str,
                record.note
            ))
            
            if record.type == "income":
                income_total += record.amount
            else:
                expense_total += record.amount
        
        # 更新汇总信息
        balance = income_total - expense_total
        self.income_summary_label.config(text=f"¥{income_total:.2f}")
        self.expense_summary_label.config(text=f"¥{expense_total:.2f}")
        self.balance_summary_label.config(text=f"¥{balance:.2f}")
    
    def reset_query(self):
        """重置查询条件"""
        self.query_start_var.set("")
        self.query_end_var.set("")
        self.query_type_var.set("全部")
        self.query_category_var.set("全部")
        self.update_query_categories()
        self.query_records()
    
    def on_recent_double_click(self, event):
        """双击最近记录表格"""
        selection = self.recent_tree.selection()
        if selection:
            item = selection[0]
            values = self.recent_tree.item(item)['values']
            time_str = values[0]
            type_text = values[1]
            category = values[2]
            amount_str = values[3].replace("¥", "")
            
            # 查找对应的记录
            records = self.data_manager.get_records()
            for record in records:
                if (record.time == time_str and 
                    (record.type == "income" and type_text == "收入" or 
                     record.type == "expense" and type_text == "支出") and
                    record.category == category and
                    abs(record.amount - float(amount_str)) < 0.01):
                    self.load_record_to_form(record)
                    break
    
    def on_query_double_click(self, event):
        """双击查询表格"""
        selection = self.query_tree.selection()
        if selection:
            item = selection[0]
            values = self.query_tree.item(item)['values']
            record_id = values[0]
            
            # 查找记录
            records = self.data_manager.get_records()
            for record in records:
                if record.id == record_id:
                    self.load_record_to_form(record)
                    self.notebook.select(self.tab_add)
                    break
    
    def load_record_to_form(self, record):
        """加载记录到表单"""
        self.selected_record_id = record.id
        self.amount_var.set(str(record.amount))
        self.type_var.set(record.type)
        self.select_type(record.type)
        self.update_categories()
        self.category_var.set(record.category)
        self.note_var.set(record.note)
        
        # 更新按钮状态
        self.add_button.config(state=tk.DISABLED, bg=COLORS['bg_main'], fg=COLORS['text_secondary'])
        self.update_button.config(state=tk.NORMAL, bg=COLORS['accent_orange'], fg='white')
    
    def generate_stats(self):
        """生成统计"""
        if self.stats_type_var.get() == "monthly":
            self.generate_monthly_stats()
        else:
            self.generate_category_stats()
    
    def generate_monthly_stats(self):
        """生成月度统计"""
        try:
            year = int(self.stats_year_var.get())
            month = int(self.stats_month_var.get())
        except ValueError:
            messagebox.showerror("错误", "请选择有效的年份和月份")
            return
        
        summary = self.data_manager.get_monthly_summary(year, month)
        
        # 缓存统计数据
        self.current_stats_data = summary
        
        # 清空文本
        self.stats_text.delete(1.0, tk.END)
        
        # 添加统计信息
        self.stats_text.insert(tk.END, f"{'='*60}\n")
        self.stats_text.insert(tk.END, f"{year}年{month}月 收支统计\n")
        self.stats_text.insert(tk.END, f"{'='*60}\n\n")
        self.stats_text.insert(tk.END, f"总收入: ¥{summary['income_total']:.2f}\n")
        self.stats_text.insert(tk.END, f"总支出: ¥{summary['expense_total']:.2f}\n")
        self.stats_text.insert(tk.END, f"结余: ¥{summary['balance']:.2f}\n\n")
        
        # 收入分类统计
        if summary['income_by_category']:
            self.stats_text.insert(tk.END, "【收入分类统计】\n")
            for category, amount in sorted(summary['income_by_category'].items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / summary['income_total'] * 100) if summary['income_total'] > 0 else 0
                self.stats_text.insert(tk.END, f"  {category}: ¥{amount:.2f} ({percentage:.1f}%)\n")
            self.stats_text.insert(tk.END, "\n")
        
        # 支出分类统计
        if summary['expense_by_category']:
            self.stats_text.insert(tk.END, "【支出分类统计】\n")
            for category, amount in sorted(summary['expense_by_category'].items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / summary['expense_total'] * 100) if summary['expense_total'] > 0 else 0
                self.stats_text.insert(tk.END, f"  {category}: ¥{amount:.2f} ({percentage:.1f}%)\n")
        
        # 生成图表
        self.refresh_chart()
    
    def generate_category_stats(self):
        """生成分类统计"""
        start_date = self.stats_start_var.get().strip() or None
        end_date = self.stats_end_var.get().strip() or None
        
        # 验证日期格式
        if start_date:
            try:
                datetime.strptime(start_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("错误", "开始日期格式错误，请使用 YYYY-MM-DD 格式")
                return
        
        if end_date:
            try:
                datetime.strptime(end_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("错误", "结束日期格式错误，请使用 YYYY-MM-DD 格式")
                return
        
        summary = self.data_manager.get_category_summary(start_date, end_date)
        
        # 缓存统计数据
        self.current_stats_data = summary
        
        # 清空文本
        self.stats_text.delete(1.0, tk.END)
        
        # 添加统计信息
        self.stats_text.insert(tk.END, f"{'='*60}\n")
        date_range = ""
        if start_date and end_date:
            date_range = f"{start_date} 至 {end_date}"
        elif start_date:
            date_range = f"从 {start_date} 开始"
        elif end_date:
            date_range = f"截至 {end_date}"
        else:
            date_range = "全部时间"
        self.stats_text.insert(tk.END, f"{date_range} 分类统计\n")
        self.stats_text.insert(tk.END, f"{'='*60}\n\n")
        self.stats_text.insert(tk.END, f"总收入: ¥{summary['income_total']:.2f}\n")
        self.stats_text.insert(tk.END, f"总支出: ¥{summary['expense_total']:.2f}\n")
        self.stats_text.insert(tk.END, f"净收入: ¥{summary['income_total'] - summary['expense_total']:.2f}\n\n")
        
        # 收入分类统计
        if summary['income_by_category']:
            self.stats_text.insert(tk.END, "【收入分类统计】\n")
            for category, amount in sorted(summary['income_by_category'].items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / summary['income_total'] * 100) if summary['income_total'] > 0 else 0
                self.stats_text.insert(tk.END, f"  {category}: ¥{amount:.2f} ({percentage:.1f}%)\n")
            self.stats_text.insert(tk.END, "\n")
        
        # 支出分类统计
        if summary['expense_by_category']:
            self.stats_text.insert(tk.END, "【支出分类统计】\n")
            for category, amount in sorted(summary['expense_by_category'].items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / summary['expense_total'] * 100) if summary['expense_total'] > 0 else 0
                self.stats_text.insert(tk.END, f"  {category}: ¥{amount:.2f} ({percentage:.1f}%)\n")
        
        # 生成图表
        self.refresh_chart()
    
    def refresh_chart(self):
        """刷新图表"""
        if not self.current_stats_data:
            return
        
        # 根据当前选择的图表类型显示对应的数据
        chart_type = self.chart_display_type.get()
        
        if chart_type == "income":
            data = self.current_stats_data.get('income_by_category', {})
            title = "收入分类占比"
        else:
            data = self.current_stats_data.get('expense_by_category', {})
            title = "支出分类占比"
        
        self.create_pie_chart(data, title)
    
    def create_pie_chart(self, data, title):
        """创建饼图"""
        # 清空图表区域
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
        
        if not data:
            # 显示提示信息
            hint_label = tk.Label(self.chart_frame, text="暂无数据", 
                                 font=('PingFang SC', 16),
                                 fg=COLORS['text_secondary'],
                                 bg=COLORS['bg_card'])
            hint_label.pack(expand=True)
            return
        
        # 准备数据
        categories = list(data.keys())
        amounts = list(data.values())
        
        # 创建图表
        fig = Figure(figsize=(10, 7), dpi=100, facecolor=COLORS['bg_card'])
        ax = fig.add_subplot(111)
        ax.set_facecolor(COLORS['bg_card'])
        
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC', 'SimHei', 'STHeiti']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 使用更美观的颜色
        if self.chart_display_type.get() == "income":
            # 收入使用绿色系
            colors = ['#34c759', '#30d158', '#34c759', '#32d74b', '#30d158', 
                     '#34c759', '#32d74b', '#30d158', '#34c759', '#32d74b']
        else:
            # 支出使用红色/橙色系
            colors = ['#ff3b30', '#ff6b6b', '#ff9500', '#ffcc00', '#ff3b30',
                     '#ff6b6b', '#ff9500', '#ffcc00', '#ff3b30', '#ff6b6b']
        
        # 绘制饼图
        wedges, texts, autotexts = ax.pie(
            amounts,
            labels=categories,
            colors=colors[:len(categories)],
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontsize': 11, 'color': COLORS['text_primary']},
            wedgeprops={'edgecolor': 'white', 'linewidth': 2},
            shadow=False
        )
        
        ax.set_title(title, fontsize=16, fontweight='bold', color=COLORS['text_primary'], pad=20)
        ax.axis('equal')
        
        # 添加图例
        ax.legend(wedges, categories, loc="best", 
                 bbox_to_anchor=(1.2, 0.5),
                 fontsize=11,
                 facecolor=COLORS['bg_card'],
                 edgecolor=COLORS['border'])
        
        # 调整布局
        fig.tight_layout()
        
        # 显示图表
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def refresh_all(self):
        """刷新所有数据显示"""
        self.refresh_recent_records()
        self.query_records()
    
    def refresh_recent_records(self):
        """刷新最近记录"""
        # 清空表格
        for item in self.recent_tree.get_children():
            self.recent_tree.delete(item)
        
        # 获取最近10条记录
        records = self.data_manager.get_records()[:10]
        
        # 填充表格
        for record in records:
            type_text = "收入" if record.type == "income" else "支出"
            amount_str = f"¥{record.amount:.2f}"
            
            self.recent_tree.insert("", tk.END, values=(
                record.time,
                type_text,
                record.category,
                amount_str,
                record.note
            ))
    
    def export_data(self):
        """导出数据"""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                if file_path.endswith('.csv'):
                    import csv
                    with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
                        writer = csv.writer(f)
                        writer.writerow(['ID', '时间', '类型', '分类', '金额', '备注'])
                        for record in self.data_manager.records:
                            type_text = "收入" if record.type == "income" else "支出"
                            writer.writerow([
                                record.id,
                                record.time,
                                type_text,
                                record.category,
                                record.amount,
                                record.note
                            ])
                else:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump([r.to_dict() for r in self.data_manager.records], f, ensure_ascii=False, indent=2)
                
                messagebox.showinfo("成功", f"数据已导出到: {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {e}")
    
    def import_data(self):
        """导入数据"""
        file_path = filedialog.askopenfilename(
            filetypes=[("JSON文件", "*.json"), ("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                if messagebox.askyesno("确认", "导入数据将覆盖现有数据，是否继续？"):
                    if file_path.endswith('.csv'):
                        import csv
                        records = []
                        with open(file_path, 'r', encoding='utf-8-sig') as f:
                            reader = csv.DictReader(f)
                            for row in reader:
                                record_type = "income" if row['类型'] == "收入" else "expense"
                                record = Record(
                                    amount=float(row['金额']),
                                    record_type=record_type,
                                    category=row['分类'],
                                    note=row.get('备注', ''),
                                    record_time=row['时间'],
                                    record_id=row['ID']
                                )
                                records.append(record)
                        self.data_manager.records = records
                    else:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            self.data_manager.records = [Record.from_dict(r) for r in data]
                    
                    self.data_manager.save_data()
                    self.refresh_all()
                    messagebox.showinfo("成功", "数据导入成功！")
            except Exception as e:
                messagebox.showerror("错误", f"导入失败: {e}")
    
    def show_about(self):
        """显示关于对话框"""
        messagebox.showinfo(
            "关于",
            "个人收支记账系统 v2.0\n\n"
            "功能特点:\n"
            "- 记录收入和支出\n"
            "- 按时间、类型、分类查询\n"
            "- 月度统计和分类统计\n"
            "- 收入/支出图表切换\n"
            "- 数据持久化存储\n"
            "- 支持数据导入导出\n\n"
            "支持Mac OS系统"
        )

def main():
    """主函数"""
    root = tk.Tk()
    
    # 设置Mac OS特定的属性
    try:
        # 对于Mac OS，设置应用程序名称
        from tkinter import _tkinter
        root.tk.call('tk', 'scaling', 1.5)  # 适配高DPI
    except:
        pass
    
    # 创建应用
    app = MoneyManagerApp(root)
    
    # 运行主循环
    root.mainloop()

if __name__ == "__main__":
    main()
