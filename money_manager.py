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

# 深色主题配色方案
COLORS = {
    'bg_main': '#1a1a2e',
    'bg_card': '#16213e',
    'bg_input': '#0f0f23',
    'bg_hover': '#2a2a4a',
    'text_primary': '#ffffff',
    'text_secondary': '#a0a0c0',
    'accent_blue': '#4361ee',
    'accent_green': '#2ec4b6',
    'accent_red': '#e63946',
    'accent_orange': '#ff9f1c',
    'accent_purple': '#9d4edd',
    'border': '#3a3a5a',
}

class Record:
    """收支记录类"""
    def __init__(self, amount, record_type, category, note="", record_time=None, record_id=None):
        self.id = record_id if record_id else datetime.now().strftime("%Y%m%d%H%M%S%f")
        self.amount = float(amount)
        self.type = record_type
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
    """数据管理类"""
    def __init__(self, data_file=DATA_FILE):
        self.data_file = data_file
        self.records = []
        self.load_data()
    
    def load_data(self):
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
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump([record.to_dict() for record in self.records], f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存数据失败: {e}")
            return False
    
    def add_record(self, record):
        self.records.append(record)
        return self.save_data()
    
    def update_record(self, record_id, updated_data):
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
        for i, record in enumerate(self.records):
            if record.id == record_id:
                del self.records[i]
                return self.save_data()
        return False
    
    def get_records(self, start_date=None, end_date=None, record_type=None, category=None):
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

class ChartWindow:
    """图表展示窗口"""
    def __init__(self, parent, data, title, chart_type="expense"):
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry("1200x900")
        self.window.configure(bg=COLORS['bg_main'])
        self.window.transient(parent)
        self.window.grab_set()
        
        self.data = data
        self.title = title
        self.chart_type = chart_type
        
        self.create_widgets()
    
    def create_widgets(self):
        title_label = tk.Label(self.window, text=self.title, 
                              font=('PingFang SC', 24, 'bold'),
                              fg=COLORS['text_primary'],
                              bg=COLORS['bg_main'])
        title_label.pack(pady=30)
        
        container = ttk.Frame(self.window)
        container.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)
        
        self.create_chart(container)
        
        close_btn = tk.Button(self.window, text="关闭", 
                             font=('PingFang SC', 16),
                             width=18, height=2,
                             bg=COLORS['accent_blue'],
                             fg=COLORS['text_primary'],
                             relief=tk.FLAT,
                             cursor='hand2',
                             command=self.window.destroy)
        close_btn.pack(pady=30)
    
    def create_chart(self, parent):
        if not self.data:
            hint_label = tk.Label(parent, text="暂无数据", 
                                 font=('PingFang SC', 20),
                                 fg=COLORS['text_secondary'],
                                 bg=COLORS['bg_main'])
            hint_label.pack(expand=True)
            return
        
        categories = list(self.data.keys())
        amounts = list(self.data.values())
        
        fig = Figure(figsize=(14, 10), dpi=100, facecolor=COLORS['bg_main'])
        ax = fig.add_subplot(111)
        ax.set_facecolor(COLORS['bg_main'])
        
        plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC', 'SimHei', 'STHeiti']
        plt.rcParams['axes.unicode_minus'] = False
        
        if self.chart_type == "income":
            colors = ['#2ec4b6', '#4ecdc4', '#45b7d1', '#96ceb4', '#88d8b0',
                     '#2ec4b6', '#4ecdc4', '#45b7d1', '#96ceb4', '#88d8b0']
        else:
            colors = ['#e63946', '#ff6b6b', '#ff9f1c', '#ffca3a', '#e63946',
                     '#ff6b6b', '#ff9f1c', '#ffca3a', '#e63946', '#ff6b6b']
        
        wedges, texts, autotexts = ax.pie(
            amounts,
            labels=categories,
            colors=colors[:len(categories)],
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontsize': 16, 'color': COLORS['text_primary']},
            wedgeprops={'edgecolor': COLORS['bg_main'], 'linewidth': 3},
            shadow=False
        )
        
        ax.set_title(self.title, fontsize=24, fontweight='bold', color=COLORS['text_primary'], pad=40)
        ax.axis('equal')
        
        ax.legend(wedges, categories, loc="best", 
                 bbox_to_anchor=(1.3, 0.5),
                 fontsize=16,
                 facecolor=COLORS['bg_card'],
                 edgecolor=COLORS['border'],
                 labelcolor=COLORS['text_primary'])
        
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

class MoneyManagerApp:
    """主应用程序类"""
    def __init__(self, root):
        self.root = root
        self.root.title("个人收支记账系统")
        self.root.geometry("1400x900")
        self.root.resizable(True, True)
        self.root.configure(bg=COLORS['bg_main'])
        
        self.data_manager = DataManager()
        self.selected_record_id = None
        self.chart_display_type = tk.StringVar(value="expense")
        self.current_stats_data = None
        
        self.setup_styles()
        self.create_menu()
        self.create_notebook()
        self.refresh_all()
    
    def setup_styles(self):
        style = ttk.Style()
        
        try:
            available_themes = style.theme_names()
            if 'aqua' in available_themes:
                style.theme_use('aqua')
            elif 'clam' in available_themes:
                style.theme_use('clam')
        except:
            pass
        
        style.configure('TFrame', background=COLORS['bg_main'])
        style.configure('TLabelframe', background=COLORS['bg_card'])
        style.configure('TLabelframe.Label', background=COLORS['bg_card'], 
                       foreground=COLORS['text_primary'], font=('PingFang SC', 12, 'bold'))
        style.configure('TNotebook', background=COLORS['bg_main'])
        style.configure('TNotebook.Tab', font=('PingFang SC', 12), padding=[20, 10])
        style.configure('TButton', font=('PingFang SC', 12), padding=[15, 8])
        style.configure('TCombobox', font=('PingFang SC', 12))
        style.configure('Treeview', font=('PingFang SC', 11), rowheight=35, 
                       background=COLORS['bg_card'], foreground=COLORS['text_primary'],
                       fieldbackground=COLORS['bg_card'])
        style.configure('Treeview.Heading', font=('PingFang SC', 12, 'bold'),
                       background=COLORS['bg_hover'], foreground=COLORS['text_primary'])
        style.map('Treeview', background=[('selected', COLORS['accent_blue'])])
    
    def create_menu(self):
        menubar = tk.Menu(self.root, font=('PingFang SC', 12), bg=COLORS['bg_card'], fg=COLORS['text_primary'])
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0, font=('PingFang SC', 12), 
                           bg=COLORS['bg_card'], fg=COLORS['text_primary'])
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="导出数据", command=self.export_data)
        file_menu.add_command(label="导入数据", command=self.import_data)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        help_menu = tk.Menu(menubar, tearoff=0, font=('PingFang SC', 12),
                           bg=COLORS['bg_card'], fg=COLORS['text_primary'])
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)
    
    def create_notebook(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.tab_add = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_add, text="  记账  ")
        self.create_add_tab()
        
        self.tab_query = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_query, text="  记录查询  ")
        self.create_query_tab()
        
        self.tab_stats = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.tab_stats, text="  统计分析  ")
        self.create_stats_tab()
    
    def create_add_tab(self):
        main_container = ttk.Frame(self.tab_add)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        left_frame = tk.Frame(main_container, bg=COLORS['bg_card'], padx=40, pady=30)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        title_label = tk.Label(left_frame, text="记录收支", 
                              font=('PingFang SC', 24, 'bold'),
                              fg=COLORS['text_primary'],
                              bg=COLORS['bg_card'])
        title_label.pack(pady=(0, 40))
        
        form_frame = tk.Frame(left_frame, bg=COLORS['bg_card'])
        form_frame.pack(fill=tk.X)
        
        tk.Label(form_frame, text="金额", font=('PingFang SC', 16),
                fg=COLORS['text_primary'], bg=COLORS['bg_card']).grid(row=0, column=0, sticky=tk.W, pady=20)
        self.amount_var = tk.StringVar()
        amount_frame = tk.Frame(form_frame, bg=COLORS['bg_card'])
        amount_frame.grid(row=0, column=1, sticky=tk.W, pady=20, padx=30)
        tk.Label(amount_frame, text="¥", font=('PingFang SC', 20, 'bold'),
                fg=COLORS['accent_blue'], bg=COLORS['bg_card']).pack(side=tk.LEFT)
        amount_entry = tk.Entry(amount_frame, textvariable=self.amount_var, 
                               font=('PingFang SC', 18), width=15,
                               bg=COLORS['bg_input'], fg=COLORS['text_primary'],
                               relief=tk.FLAT, highlightthickness=2,
                               highlightbackground=COLORS['border'],
                               highlightcolor=COLORS['accent_blue'],
                               insertbackground=COLORS['text_primary'])
        amount_entry.pack(side=tk.LEFT, padx=10)
        
        tk.Label(form_frame, text="类型", font=('PingFang SC', 16),
                fg=COLORS['text_primary'], bg=COLORS['bg_card']).grid(row=1, column=0, sticky=tk.W, pady=20)
        self.type_var = tk.StringVar(value="expense")
        type_frame = tk.Frame(form_frame, bg=COLORS['bg_card'])
        type_frame.grid(row=1, column=1, sticky=tk.W, pady=20, padx=30)
        
        self.expense_btn = tk.Button(type_frame, text="支出", 
                                     font=('PingFang SC', 15, 'bold'),
                                     width=12, height=2,
                                     bg=COLORS['accent_red'],
                                     fg=COLORS['text_primary'],
                                     relief=tk.FLAT,
                                     cursor='hand2',
                                     command=lambda: self.select_type("expense"))
        self.expense_btn.pack(side=tk.LEFT, padx=10)
        
        self.income_btn = tk.Button(type_frame, text="收入", 
                                    font=('PingFang SC', 15),
                                    width=12, height=2,
                                    bg=COLORS['bg_hover'],
                                    fg=COLORS['text_secondary'],
                                    relief=tk.FLAT,
                                    cursor='hand2',
                                    command=lambda: self.select_type("income"))
        self.income_btn.pack(side=tk.LEFT, padx=10)
        
        tk.Label(form_frame, text="分类", font=('PingFang SC', 16),
                fg=COLORS['text_primary'], bg=COLORS['bg_card']).grid(row=2, column=0, sticky=tk.W, pady=20)
        self.category_var = tk.StringVar()
        category_frame = tk.Frame(form_frame, bg=COLORS['bg_card'])
        category_frame.grid(row=2, column=1, sticky=tk.W, pady=20, padx=30)
        
        self.category_combo = ttk.Combobox(category_frame, textvariable=self.category_var, 
                                           width=25, state="readonly", font=('PingFang SC', 14))
        self.category_combo.pack()
        self.update_categories()
        
        tk.Label(form_frame, text="备注", font=('PingFang SC', 16),
                fg=COLORS['text_primary'], bg=COLORS['bg_card']).grid(row=3, column=0, sticky=tk.W, pady=20)
        self.note_var = tk.StringVar()
        note_frame = tk.Frame(form_frame, bg=COLORS['bg_card'])
        note_frame.grid(row=3, column=1, sticky=tk.W, pady=20, padx=30)
        note_entry = tk.Entry(note_frame, textvariable=self.note_var, 
                             font=('PingFang SC', 14), width=28,
                             bg=COLORS['bg_input'], fg=COLORS['text_primary'],
                             relief=tk.FLAT, highlightthickness=2,
                             highlightbackground=COLORS['border'],
                             highlightcolor=COLORS['accent_blue'],
                             insertbackground=COLORS['text_primary'])
        note_entry.pack()
        
        button_frame = tk.Frame(left_frame, bg=COLORS['bg_card'])
        button_frame.pack(pady=50)
        
        self.add_button = tk.Button(button_frame, text="添加记录", 
                                    font=('PingFang SC', 16, 'bold'),
                                    width=15, height=2,
                                    bg=COLORS['accent_blue'],
                                    fg=COLORS['text_primary'],
                                    relief=tk.FLAT,
                                    cursor='hand2',
                                    command=self.add_record)
        self.add_button.pack(side=tk.LEFT, padx=15)
        
        self.update_button = tk.Button(button_frame, text="修改记录", 
                                       font=('PingFang SC', 16),
                                       width=15, height=2,
                                       bg=COLORS['bg_hover'],
                                       fg=COLORS['text_secondary'],
                                       relief=tk.FLAT,
                                       cursor='hand2',
                                       state=tk.DISABLED,
                                       command=self.update_record)
        self.update_button.pack(side=tk.LEFT, padx=15)
        
        self.clear_button = tk.Button(button_frame, text="清空", 
                                      font=('PingFang SC', 16),
                                      width=12, height=2,
                                      bg=COLORS['bg_hover'],
                                      fg=COLORS['text_secondary'],
                                      relief=tk.FLAT,
                                      cursor='hand2',
                                      command=self.clear_form)
        self.clear_button.pack(side=tk.LEFT, padx=15)
        
        right_frame = tk.Frame(main_container, bg=COLORS['bg_card'], padx=20, pady=20)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(15, 0))
        
        tk.Label(right_frame, text="最近记录", 
                font=('PingFang SC', 18, 'bold'),
                fg=COLORS['text_primary'],
                bg=COLORS['bg_card']).pack(pady=(0, 15))
        
        tree_frame = tk.Frame(right_frame, bg=COLORS['bg_card'])
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("时间", "类型", "分类", "金额", "备注")
        self.recent_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        self.recent_tree.column("时间", width=180, anchor=tk.CENTER)
        self.recent_tree.column("类型", width=80, anchor=tk.CENTER)
        self.recent_tree.column("分类", width=100, anchor=tk.CENTER)
        self.recent_tree.column("金额", width=120, anchor=tk.E)
        self.recent_tree.column("备注", width=180, anchor=tk.W)
        
        for col in columns:
            self.recent_tree.heading(col, text=col)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.recent_tree.yview)
        self.recent_tree.configure(yscrollcommand=scrollbar.set)
        
        self.recent_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.recent_tree.bind("<Double-1>", self.on_recent_double_click)
    
    def select_type(self, record_type):
        self.type_var.set(record_type)
        self.update_categories()
        
        if record_type == "expense":
            self.expense_btn.config(bg=COLORS['accent_red'], fg=COLORS['text_primary'], 
                                    font=('PingFang SC', 15, 'bold'))
            self.income_btn.config(bg=COLORS['bg_hover'], fg=COLORS['text_secondary'],
                                   font=('PingFang SC', 15))
        else:
            self.income_btn.config(bg=COLORS['accent_green'], fg=COLORS['text_primary'],
                                   font=('PingFang SC', 15, 'bold'))
            self.expense_btn.config(bg=COLORS['bg_hover'], fg=COLORS['text_secondary'],
                                    font=('PingFang SC', 15))
    
    def create_query_tab(self):
        main_container = ttk.Frame(self.tab_query)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        filter_frame = tk.Frame(main_container, bg=COLORS['bg_card'], padx=30, pady=20)
        filter_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(filter_frame, text="筛选条件", 
                font=('PingFang SC', 18, 'bold'),
                fg=COLORS['text_primary'],
                bg=COLORS['bg_card']).pack(anchor=tk.W, pady=(0, 15))
        
        time_frame = tk.Frame(filter_frame, bg=COLORS['bg_card'])
        time_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(time_frame, text="开始日期:", font=('PingFang SC', 14),
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=10)
        self.query_start_var = tk.StringVar()
        start_entry = tk.Entry(time_frame, textvariable=self.query_start_var, 
                               font=('PingFang SC', 13), width=15,
                               bg=COLORS['bg_input'], fg=COLORS['text_primary'],
                               relief=tk.FLAT, highlightthickness=2,
                               highlightbackground=COLORS['border'],
                               highlightcolor=COLORS['accent_blue'],
                               insertbackground=COLORS['text_primary'])
        start_entry.pack(side=tk.LEFT, padx=10)
        tk.Label(time_frame, text="(YYYY-MM-DD)", font=('PingFang SC', 12),
                 bg=COLORS['bg_card'], fg=COLORS['text_secondary']).pack(side=tk.LEFT, padx=5)
        
        tk.Label(time_frame, text="结束日期:", font=('PingFang SC', 14),
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(30, 10))
        self.query_end_var = tk.StringVar()
        end_entry = tk.Entry(time_frame, textvariable=self.query_end_var, 
                             font=('PingFang SC', 13), width=15,
                             bg=COLORS['bg_input'], fg=COLORS['text_primary'],
                             relief=tk.FLAT, highlightthickness=2,
                             highlightbackground=COLORS['border'],
                             highlightcolor=COLORS['accent_blue'],
                             insertbackground=COLORS['text_primary'])
        end_entry.pack(side=tk.LEFT, padx=10)
        tk.Label(time_frame, text="(YYYY-MM-DD)", font=('PingFang SC', 12),
                 bg=COLORS['bg_card'], fg=COLORS['text_secondary']).pack(side=tk.LEFT, padx=5)
        
        type_frame = tk.Frame(filter_frame, bg=COLORS['bg_card'])
        type_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(type_frame, text="类型:", font=('PingFang SC', 14),
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=10)
        self.query_type_var = tk.StringVar(value="全部")
        type_combo = ttk.Combobox(type_frame, textvariable=self.query_type_var, 
                                  values=["全部", "收入", "支出"], width=12, 
                                  state="readonly", font=('PingFang SC', 13))
        type_combo.pack(side=tk.LEFT, padx=10)
        
        tk.Label(type_frame, text="分类:", font=('PingFang SC', 14),
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(30, 10))
        self.query_category_var = tk.StringVar(value="全部")
        self.query_category_combo = ttk.Combobox(type_frame, textvariable=self.query_category_var, 
                                                  width=15, state="readonly", font=('PingFang SC', 13))
        self.query_category_combo.pack(side=tk.LEFT, padx=10)
        self.update_query_categories()
        
        type_combo.bind("<<ComboboxSelected>>", self.on_query_type_change)
        
        button_frame = tk.Frame(filter_frame, bg=COLORS['bg_card'])
        button_frame.pack(pady=15)
        
        tk.Button(button_frame, text="查询", font=('PingFang SC', 14, 'bold'),
                 width=12, height=1, bg=COLORS['accent_blue'], fg=COLORS['text_primary'],
                 relief=tk.FLAT, cursor='hand2', command=self.query_records).pack(side=tk.LEFT, padx=15)
        tk.Button(button_frame, text="重置", font=('PingFang SC', 14),
                 width=12, height=1, bg=COLORS['bg_hover'], fg=COLORS['text_secondary'],
                 relief=tk.FLAT, cursor='hand2', command=self.reset_query).pack(side=tk.LEFT, padx=15)
        tk.Button(button_frame, text="删除选中", font=('PingFang SC', 14),
                 width=12, height=1, bg=COLORS['accent_red'], fg=COLORS['text_primary'],
                 relief=tk.FLAT, cursor='hand2', command=self.delete_selected_record).pack(side=tk.LEFT, padx=15)
        
        summary_frame = tk.Frame(main_container, bg=COLORS['bg_card'], padx=30, pady=20)
        summary_frame.pack(fill=tk.X, pady=(0, 20))
        
        summary_inner = tk.Frame(summary_frame, bg=COLORS['bg_card'])
        summary_inner.pack(fill=tk.X)
        
        income_card = tk.Frame(summary_inner, bg=COLORS['accent_green'], padx=40, pady=20)
        income_card.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 15))
        tk.Label(income_card, text="总收入", font=('PingFang SC', 14),
                bg=COLORS['accent_green'], fg=COLORS['text_primary']).pack()
        self.income_summary_label = tk.Label(income_card, text="¥0.00", 
                                             font=('PingFang SC', 24, 'bold'),
                                             bg=COLORS['accent_green'], fg=COLORS['text_primary'])
        self.income_summary_label.pack()
        
        expense_card = tk.Frame(summary_inner, bg=COLORS['accent_red'], padx=40, pady=20)
        expense_card.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=15)
        tk.Label(expense_card, text="总支出", font=('PingFang SC', 14),
                bg=COLORS['accent_red'], fg=COLORS['text_primary']).pack()
        self.expense_summary_label = tk.Label(expense_card, text="¥0.00", 
                                              font=('PingFang SC', 24, 'bold'),
                                              bg=COLORS['accent_red'], fg=COLORS['text_primary'])
        self.expense_summary_label.pack()
        
        balance_card = tk.Frame(summary_inner, bg=COLORS['accent_blue'], padx=40, pady=20)
        balance_card.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(15, 0))
        tk.Label(balance_card, text="结余", font=('PingFang SC', 14),
                bg=COLORS['accent_blue'], fg=COLORS['text_primary']).pack()
        self.balance_summary_label = tk.Label(balance_card, text="¥0.00", 
                                              font=('PingFang SC', 24, 'bold'),
                                              bg=COLORS['accent_blue'], fg=COLORS['text_primary'])
        self.balance_summary_label.pack()
        
        table_frame = tk.Frame(main_container, bg=COLORS['bg_card'], padx=20, pady=20)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(table_frame, text="记录明细", 
                font=('PingFang SC', 18, 'bold'),
                fg=COLORS['text_primary'],
                bg=COLORS['bg_card']).pack(anchor=tk.W, pady=(0, 10))
        
        tree_container = tk.Frame(table_frame, bg=COLORS['bg_card'])
        tree_container.pack(fill=tk.BOTH, expand=True)
        
        columns = ("ID", "时间", "类型", "分类", "金额", "备注")
        self.query_tree = ttk.Treeview(tree_container, columns=columns, show="headings", height=12)
        
        self.query_tree.column("ID", width=200, anchor=tk.W)
        self.query_tree.column("时间", width=180, anchor=tk.CENTER)
        self.query_tree.column("类型", width=80, anchor=tk.CENTER)
        self.query_tree.column("分类", width=100, anchor=tk.CENTER)
        self.query_tree.column("金额", width=120, anchor=tk.E)
        self.query_tree.column("备注", width=180, anchor=tk.W)
        
        for col in columns:
            self.query_tree.heading(col, text=col)
        
        scrollbar_y = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.query_tree.yview)
        scrollbar_x = ttk.Scrollbar(tree_container, orient=tk.HORIZONTAL, command=self.query_tree.xview)
        self.query_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.query_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.query_tree.bind("<Double-1>", self.on_query_double_click)
    
    def create_stats_tab(self):
        main_container = ttk.Frame(self.tab_stats)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        stats_type_frame = tk.Frame(main_container, bg=COLORS['bg_card'], padx=30, pady=20)
        stats_type_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(stats_type_frame, text="统计类型", 
                font=('PingFang SC', 18, 'bold'),
                fg=COLORS['text_primary'],
                bg=COLORS['bg_card']).pack(anchor=tk.W, pady=(0, 15))
        
        self.stats_type_var = tk.StringVar(value="monthly")
        
        self.monthly_stats_btn = tk.Button(stats_type_frame, text="月度统计", 
                                           font=('PingFang SC', 15, 'bold'),
                                           width=15, height=2,
                                           bg=COLORS['accent_blue'],
                                           fg=COLORS['text_primary'],
                                           relief=tk.FLAT,
                                           cursor='hand2',
                                           command=lambda: self.select_stats_type("monthly"))
        self.monthly_stats_btn.pack(side=tk.LEFT, padx=30, pady=10)
        
        self.category_stats_btn = tk.Button(stats_type_frame, text="分类统计", 
                                            font=('PingFang SC', 15),
                                            width=15, height=2,
                                            bg=COLORS['bg_hover'],
                                            fg=COLORS['text_secondary'],
                                            relief=tk.FLAT,
                                            cursor='hand2',
                                            command=lambda: self.select_stats_type("category"))
        self.category_stats_btn.pack(side=tk.LEFT, padx=30, pady=10)
        
        self.monthly_frame = tk.Frame(main_container, bg=COLORS['bg_card'], padx=30, pady=20)
        self.monthly_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(self.monthly_frame, text="选择月份", 
                font=('PingFang SC', 16, 'bold'),
                fg=COLORS['text_primary'],
                bg=COLORS['bg_card']).pack(anchor=tk.W, pady=(0, 15))
        
        year_frame = tk.Frame(self.monthly_frame, bg=COLORS['bg_card'])
        year_frame.pack(side=tk.LEFT, padx=30, pady=10)
        tk.Label(year_frame, text="年份", font=('PingFang SC', 14),
                bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=10)
        current_year = datetime.now().year
        self.stats_year_var = tk.StringVar(value=str(current_year))
        year_values = [str(y) for y in range(current_year-5, current_year+1)]
        self.year_combo = ttk.Combobox(year_frame, textvariable=self.stats_year_var, 
                                       values=year_values, width=12, 
                                       state="readonly", font=('PingFang SC', 13))
        self.year_combo.pack(side=tk.LEFT, padx=10)
        
        month_frame = tk.Frame(self.monthly_frame, bg=COLORS['bg_card'])
        month_frame.pack(side=tk.LEFT, padx=30, pady=10)
        tk.Label(month_frame, text="月份", font=('PingFang SC', 14),
                bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=10)
        current_month = datetime.now().month
        self.stats_month_var = tk.StringVar(value=str(current_month))
        month_values = [str(m) for m in range(1, 13)]
        self.month_combo = ttk.Combobox(month_frame, textvariable=self.stats_month_var, 
                                        values=month_values, width=12, 
                                        state="readonly", font=('PingFang SC', 13))
        self.month_combo.pack(side=tk.LEFT, padx=10)
        
        self.category_frame = tk.Frame(main_container, bg=COLORS['bg_card'], padx=30, pady=20)
        self.category_frame.pack(fill=tk.X, pady=(0, 20))
        self.category_frame.pack_forget()
        
        tk.Label(self.category_frame, text="时间范围", 
                font=('PingFang SC', 16, 'bold'),
                fg=COLORS['text_primary'],
                bg=COLORS['bg_card']).pack(anchor=tk.W, pady=(0, 15))
        
        tk.Label(self.category_frame, text="开始日期:", font=('PingFang SC', 14),
                bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=10)
        self.stats_start_var = tk.StringVar()
        tk.Entry(self.category_frame, textvariable=self.stats_start_var, 
                font=('PingFang SC', 13), width=15,
                bg=COLORS['bg_input'], fg=COLORS['text_primary'],
                relief=tk.FLAT, highlightthickness=2,
                highlightbackground=COLORS['border'],
                highlightcolor=COLORS['accent_blue'],
                insertbackground=COLORS['text_primary']).pack(side=tk.LEFT, padx=10)
        
        tk.Label(self.category_frame, text="结束日期:", font=('PingFang SC', 14),
                bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(30, 10))
        self.stats_end_var = tk.StringVar()
        tk.Entry(self.category_frame, textvariable=self.stats_end_var, 
                font=('PingFang SC', 13), width=15,
                bg=COLORS['bg_input'], fg=COLORS['text_primary'],
                relief=tk.FLAT, highlightthickness=2,
                highlightbackground=COLORS['border'],
                highlightcolor=COLORS['accent_blue'],
                insertbackground=COLORS['text_primary']).pack(side=tk.LEFT, padx=10)
        
        button_frame = tk.Frame(main_container, bg=COLORS['bg_main'])
        button_frame.pack(pady=20)
        tk.Button(button_frame, text="生成统计", font=('PingFang SC', 16, 'bold'),
                 width=18, height=2, bg=COLORS['accent_blue'], fg=COLORS['text_primary'],
                 relief=tk.FLAT, cursor='hand2', command=self.generate_stats).pack()
        
        self.stats_result_frame = tk.Frame(main_container, bg=COLORS['bg_card'], padx=30, pady=20)
        self.stats_result_frame.pack(fill=tk.BOTH, expand=True, pady=(20, 0))
        
        tk.Label(self.stats_result_frame, text="统计结果", 
                font=('PingFang SC', 18, 'bold'),
                fg=COLORS['text_primary'],
                bg=COLORS['bg_card']).pack(anchor=tk.W, pady=(0, 15))
        
        chart_type_frame = tk.Frame(self.stats_result_frame, bg=COLORS['bg_card'])
        chart_type_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(chart_type_frame, text="图表类型:", font=('PingFang SC', 14),
                bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=10)
        
        self.expense_chart_btn = tk.Button(chart_type_frame, text="支出分类", 
                                           font=('PingFang SC', 14, 'bold'),
                                           width=14, height=1,
                                           bg=COLORS['accent_red'],
                                           fg=COLORS['text_primary'],
                                           relief=tk.FLAT,
                                           cursor='hand2',
                                           command=lambda: self.switch_chart_type("expense"))
        self.expense_chart_btn.pack(side=tk.LEFT, padx=15)
        
        self.income_chart_btn = tk.Button(chart_type_frame, text="收入分类", 
                                          font=('PingFang SC', 14),
                                          width=14, height=1,
                                          bg=COLORS['bg_hover'],
                                          fg=COLORS['text_secondary'],
                                          relief=tk.FLAT,
                                          cursor='hand2',
                                          command=lambda: self.switch_chart_type("income"))
        self.income_chart_btn.pack(side=tk.LEFT, padx=15)
        
        self.view_large_btn = tk.Button(chart_type_frame, text="查看大图", 
                                        font=('PingFang SC', 14),
                                        width=14, height=1,
                                        bg=COLORS['accent_purple'],
                                        fg=COLORS['text_primary'],
                                        relief=tk.FLAT,
                                        cursor='hand2',
                                        command=self.show_large_chart)
        self.view_large_btn.pack(side=tk.LEFT, padx=30)
        
        text_frame = tk.Frame(self.stats_result_frame, bg=COLORS['bg_input'])
        text_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.stats_text = tk.Text(text_frame, height=10, font=('PingFang SC', 13),
                                  bg=COLORS['bg_input'], fg=COLORS['text_primary'],
                                  relief=tk.FLAT, padx=20, pady=15,
                                  insertbackground=COLORS['text_primary'])
        self.stats_text.pack(fill=tk.X)
        
        chart_container = tk.Frame(self.stats_result_frame, bg=COLORS['bg_card'])
        chart_container.pack(fill=tk.BOTH, expand=True)
        
        self.chart_canvas = tk.Canvas(chart_container, bg=COLORS['bg_card'], 
                                       highlightthickness=0)
        scrollbar_y = ttk.Scrollbar(chart_container, orient=tk.VERTICAL, command=self.chart_canvas.yview)
        scrollbar_x = ttk.Scrollbar(chart_container, orient=tk.HORIZONTAL, command=self.chart_canvas.xview)
        
        self.chart_canvas.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.chart_inner_frame = tk.Frame(self.chart_canvas, bg=COLORS['bg_card'])
        
        self.chart_canvas.create_window((0, 0), window=self.chart_inner_frame, anchor=tk.NW, width=1300)
        
        self.chart_inner_frame.bind("<Configure>", self.on_chart_frame_configure)
        
        self.chart_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
    
    def on_chart_frame_configure(self, event=None):
        self.chart_canvas.configure(scrollregion=self.chart_canvas.bbox("all"))
    
    def select_stats_type(self, stats_type):
        self.stats_type_var.set(stats_type)
        
        if stats_type == "monthly":
            self.monthly_stats_btn.config(bg=COLORS['accent_blue'], fg=COLORS['text_primary'], 
                                          font=('PingFang SC', 15, 'bold'))
            self.category_stats_btn.config(bg=COLORS['bg_hover'], fg=COLORS['text_secondary'],
                                           font=('PingFang SC', 15))
            self.monthly_frame.pack(fill=tk.X, pady=(0, 20))
            self.category_frame.pack_forget()
        else:
            self.category_stats_btn.config(bg=COLORS['accent_blue'], fg=COLORS['text_primary'],
                                           font=('PingFang SC', 15, 'bold'))
            self.monthly_stats_btn.config(bg=COLORS['bg_hover'], fg=COLORS['text_secondary'],
                                          font=('PingFang SC', 15))
            self.category_frame.pack(fill=tk.X, pady=(0, 20))
            self.monthly_frame.pack_forget()
    
    def switch_chart_type(self, chart_type):
        self.chart_display_type.set(chart_type)
        
        if chart_type == "expense":
            self.expense_chart_btn.config(bg=COLORS['accent_red'], fg=COLORS['text_primary'], 
                                          font=('PingFang SC', 14, 'bold'))
            self.income_chart_btn.config(bg=COLORS['bg_hover'], fg=COLORS['text_secondary'],
                                         font=('PingFang SC', 14))
        else:
            self.income_chart_btn.config(bg=COLORS['accent_green'], fg=COLORS['text_primary'],
                                         font=('PingFang SC', 14, 'bold'))
            self.expense_chart_btn.config(bg=COLORS['bg_hover'], fg=COLORS['text_secondary'],
                                          font=('PingFang SC', 14))
        
        if self.current_stats_data:
            self.refresh_chart()
    
    def show_large_chart(self):
        if not self.current_stats_data:
            messagebox.showwarning("提示", "请先生成统计数据")
            return
        
        chart_type = self.chart_display_type.get()
        
        if chart_type == "income":
            data = self.current_stats_data.get('income_by_category', {})
            title = "收入分类占比"
        else:
            data = self.current_stats_data.get('expense_by_category', {})
            title = "支出分类占比"
        
        ChartWindow(self.root, data, title, chart_type)
    
    def update_categories(self):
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
        self.update_query_categories()
    
    def add_record(self):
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
        self.amount_var.set("")
        self.type_var.set("expense")
        self.select_type("expense")
        self.update_categories()
        self.note_var.set("")
        self.selected_record_id = None
        
        self.add_button.config(state=tk.NORMAL, bg=COLORS['accent_blue'], fg=COLORS['text_primary'])
        self.update_button.config(state=tk.DISABLED, bg=COLORS['bg_hover'], fg=COLORS['text_secondary'])
    
    def query_records(self):
        start_date = self.query_start_var.get().strip() or None
        end_date = self.query_end_var.get().strip() or None
        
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
        
        record_type = None
        type_text = self.query_type_var.get()
        if type_text == "收入":
            record_type = "income"
        elif type_text == "支出":
            record_type = "expense"
        
        category = self.query_category_var.get()
        if category == "全部":
            category = None
        
        records = self.data_manager.get_records(
            start_date=start_date,
            end_date=end_date,
            record_type=record_type,
            category=category
        )
        
        for item in self.query_tree.get_children():
            self.query_tree.delete(item)
        
        income_total = 0.0
        expense_total = 0.0
        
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
        
        balance = income_total - expense_total
        self.income_summary_label.config(text=f"¥{income_total:.2f}")
        self.expense_summary_label.config(text=f"¥{expense_total:.2f}")
        self.balance_summary_label.config(text=f"¥{balance:.2f}")
    
    def reset_query(self):
        self.query_start_var.set("")
        self.query_end_var.set("")
        self.query_type_var.set("全部")
        self.query_category_var.set("全部")
        self.update_query_categories()
        self.query_records()
    
    def on_recent_double_click(self, event):
        selection = self.recent_tree.selection()
        if selection:
            item = selection[0]
            values = self.recent_tree.item(item)['values']
            time_str = values[0]
            type_text = values[1]
            category = values[2]
            amount_str = values[3].replace("¥", "")
            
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
        selection = self.query_tree.selection()
        if selection:
            item = selection[0]
            values = self.query_tree.item(item)['values']
            record_id = values[0]
            
            records = self.data_manager.get_records()
            for record in records:
                if record.id == record_id:
                    self.load_record_to_form(record)
                    self.notebook.select(self.tab_add)
                    break
    
    def load_record_to_form(self, record):
        self.selected_record_id = record.id
        self.amount_var.set(str(record.amount))
        self.type_var.set(record.type)
        self.select_type(record.type)
        self.update_categories()
        self.category_var.set(record.category)
        self.note_var.set(record.note)
        
        self.add_button.config(state=tk.DISABLED, bg=COLORS['bg_hover'], fg=COLORS['text_secondary'])
        self.update_button.config(state=tk.NORMAL, bg=COLORS['accent_orange'], fg=COLORS['text_primary'])
    
    def generate_stats(self):
        if self.stats_type_var.get() == "monthly":
            self.generate_monthly_stats()
        else:
            self.generate_category_stats()
    
    def generate_monthly_stats(self):
        try:
            year = int(self.stats_year_var.get())
            month = int(self.stats_month_var.get())
        except ValueError:
            messagebox.showerror("错误", "请选择有效的年份和月份")
            return
        
        summary = self.data_manager.get_monthly_summary(year, month)
        self.current_stats_data = summary
        
        self.stats_text.delete(1.0, tk.END)
        
        self.stats_text.insert(tk.END, f"{'='*70}\n")
        self.stats_text.insert(tk.END, f"{year}年{month}月 收支统计\n")
        self.stats_text.insert(tk.END, f"{'='*70}\n\n")
        self.stats_text.insert(tk.END, f"总收入: ¥{summary['income_total']:.2f}\n")
        self.stats_text.insert(tk.END, f"总支出: ¥{summary['expense_total']:.2f}\n")
        self.stats_text.insert(tk.END, f"结余: ¥{summary['balance']:.2f}\n\n")
        
        if summary['income_by_category']:
            self.stats_text.insert(tk.END, "【收入分类统计】\n")
            for category, amount in sorted(summary['income_by_category'].items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / summary['income_total'] * 100) if summary['income_total'] > 0 else 0
                self.stats_text.insert(tk.END, f"  {category}: ¥{amount:.2f} ({percentage:.1f}%)\n")
            self.stats_text.insert(tk.END, "\n")
        
        if summary['expense_by_category']:
            self.stats_text.insert(tk.END, "【支出分类统计】\n")
            for category, amount in sorted(summary['expense_by_category'].items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / summary['expense_total'] * 100) if summary['expense_total'] > 0 else 0
                self.stats_text.insert(tk.END, f"  {category}: ¥{amount:.2f} ({percentage:.1f}%)\n")
        
        self.refresh_chart()
    
    def generate_category_stats(self):
        start_date = self.stats_start_var.get().strip() or None
        end_date = self.stats_end_var.get().strip() or None
        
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
        self.current_stats_data = summary
        
        self.stats_text.delete(1.0, tk.END)
        
        self.stats_text.insert(tk.END, f"{'='*70}\n")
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
        self.stats_text.insert(tk.END, f"{'='*70}\n\n")
        self.stats_text.insert(tk.END, f"总收入: ¥{summary['income_total']:.2f}\n")
        self.stats_text.insert(tk.END, f"总支出: ¥{summary['expense_total']:.2f}\n")
        self.stats_text.insert(tk.END, f"净收入: ¥{summary['income_total'] - summary['expense_total']:.2f}\n\n")
        
        if summary['income_by_category']:
            self.stats_text.insert(tk.END, "【收入分类统计】\n")
            for category, amount in sorted(summary['income_by_category'].items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / summary['income_total'] * 100) if summary['income_total'] > 0 else 0
                self.stats_text.insert(tk.END, f"  {category}: ¥{amount:.2f} ({percentage:.1f}%)\n")
            self.stats_text.insert(tk.END, "\n")
        
        if summary['expense_by_category']:
            self.stats_text.insert(tk.END, "【支出分类统计】\n")
            for category, amount in sorted(summary['expense_by_category'].items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / summary['expense_total'] * 100) if summary['expense_total'] > 0 else 0
                self.stats_text.insert(tk.END, f"  {category}: ¥{amount:.2f} ({percentage:.1f}%)\n")
        
        self.refresh_chart()
    
    def refresh_chart(self):
        if not self.current_stats_data:
            return
        
        chart_type = self.chart_display_type.get()
        
        if chart_type == "income":
            data = self.current_stats_data.get('income_by_category', {})
            title = "收入分类占比"
        else:
            data = self.current_stats_data.get('expense_by_category', {})
            title = "支出分类占比"
        
        self.create_pie_chart(data, title)
    
    def create_pie_chart(self, data, title):
        for widget in self.chart_inner_frame.winfo_children():
            widget.destroy()
        
        if not data:
            hint_label = tk.Label(self.chart_inner_frame, text="暂无数据", 
                                 font=('PingFang SC', 18),
                                 fg=COLORS['text_secondary'],
                                 bg=COLORS['bg_card'])
            hint_label.pack(expand=True, pady=50)
            self.on_chart_frame_configure()
            return
        
        categories = list(data.keys())
        amounts = list(data.values())
        
        fig = Figure(figsize=(12, 9), dpi=100, facecolor=COLORS['bg_card'])
        ax = fig.add_subplot(111)
        ax.set_facecolor(COLORS['bg_card'])
        
        plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC', 'SimHei', 'STHeiti']
        plt.rcParams['axes.unicode_minus'] = False
        
        if self.chart_display_type.get() == "income":
            colors = ['#2ec4b6', '#4ecdc4', '#45b7d1', '#96ceb4', '#88d8b0',
                     '#2ec4b6', '#4ecdc4', '#45b7d1', '#96ceb4', '#88d8b0']
        else:
            colors = ['#e63946', '#ff6b6b', '#ff9f1c', '#ffca3a', '#e63946',
                     '#ff6b6b', '#ff9f1c', '#ffca3a', '#e63946', '#ff6b6b']
        
        wedges, texts, autotexts = ax.pie(
            amounts,
            labels=categories,
            colors=colors[:len(categories)],
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontsize': 14, 'color': COLORS['text_primary']},
            wedgeprops={'edgecolor': COLORS['bg_card'], 'linewidth': 3},
            shadow=False
        )
        
        ax.set_title(title, fontsize=20, fontweight='bold', color=COLORS['text_primary'], pad=30)
        ax.axis('equal')
        
        ax.legend(wedges, categories, loc="best", 
                 bbox_to_anchor=(1.3, 0.5),
                 fontsize=14,
                 facecolor=COLORS['bg_input'],
                 edgecolor=COLORS['border'],
                 labelcolor=COLORS['text_primary'])
        
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=self.chart_inner_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.on_chart_frame_configure()
    
    def refresh_all(self):
        self.refresh_recent_records()
        self.query_records()
    
    def refresh_recent_records(self):
        for item in self.recent_tree.get_children():
            self.recent_tree.delete(item)
        
        records = self.data_manager.get_records()[:10]
        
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
        messagebox.showinfo(
            "关于",
            "个人收支记账系统 v2.0\n\n"
            "功能特点:\n"
            "- 记录收入和支出\n"
            "- 按时间、类型、分类查询\n"
            "- 月度统计和分类统计\n"
            "- 收入/支出图表切换\n"
            "- 支持查看大图\n"
            "- 数据持久化存储\n"
            "- 支持数据导入导出\n\n"
            "支持Mac OS系统"
        )

def main():
    root = tk.Tk()
    
    try:
        root.tk.call('tk', 'scaling', 1.5)
    except:
        pass
    
    app = MoneyManagerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
