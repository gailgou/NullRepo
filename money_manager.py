import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from datetime import datetime, date
from collections import defaultdict
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# 配置常量
INCOME_CATEGORIES = ["工资", "奖金", "投资", "意外", "红包"]
EXPENSE_CATEGORIES = ["房租", "吃饭", "出行", "娱乐", "穿着", "工作", "人际交往", "物业水电", "服务费", "教育", "子女"]
DATA_FILE = "money_records.json"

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
                # 创建新的记录对象，保留原ID和时间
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
        
        # 按时间范围筛选
        if start_date:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            result = [r for r in result if datetime.strptime(r.time, "%Y-%m-%d %H:%M:%S") >= start_dt]
        
        if end_date:
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            # 将结束日期设置为当天的23:59:59
            end_dt = end_dt.replace(hour=23, minute=59, second=59)
            result = [r for r in result if datetime.strptime(r.time, "%Y-%m-%d %H:%M:%S") <= end_dt]
        
        # 按类型筛选
        if record_type:
            result = [r for r in result if r.type == record_type]
        
        # 按分类筛选
        if category:
            result = [r for r in result if r.category == category]
        
        # 按时间倒序排列
        result.sort(key=lambda x: x.time, reverse=True)
        return result
    
    def get_monthly_summary(self, year, month):
        """获取指定月份的收支统计"""
        start_date = f"{year}-{month:02d}-01"
        # 计算下个月的第一天
        if month == 12:
            next_month = 1
            next_year = year + 1
        else:
            next_month = month + 1
            next_year = year
        
        end_date = f"{next_year}-{next_month:02d}-01"
        # 调整结束日期为当月最后一天
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        end_date = (end_dt - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
        
        records = self.get_records(start_date=start_date, end_date=end_date)
        
        income_total = sum(r.amount for r in records if r.type == "income")
        expense_total = sum(r.amount for r in records if r.type == "expense")
        
        # 按分类统计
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
        
        # 初始化数据管理器
        self.data_manager = DataManager()
        
        # 当前选中的记录ID
        self.selected_record_id = None
        
        # 创建界面
        self.create_menu()
        self.create_notebook()
        
        # 刷新数据显示
        self.refresh_all()
    
    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="导出数据", command=self.export_data)
        file_menu.add_command(label="导入数据", command=self.import_data)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)
    
    def create_notebook(self):
        """创建标签页"""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 记账标签页
        self.tab_add = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_add, text="记账")
        self.create_add_tab()
        
        # 记录查询标签页
        self.tab_query = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_query, text="记录查询")
        self.create_query_tab()
        
        # 统计分析标签页
        self.tab_stats = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_stats, text="统计分析")
        self.create_stats_tab()
    
    def create_add_tab(self):
        """创建记账标签页"""
        # 主框架
        main_frame = ttk.Frame(self.tab_add, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(main_frame, text="记录收支", font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # 表单框架
        form_frame = ttk.LabelFrame(main_frame, text="记账信息", padding="20")
        form_frame.pack(fill=tk.X, pady=10)
        
        # 金额
        ttk.Label(form_frame, text="金额:", font=("Arial", 12)).grid(row=0, column=0, sticky=tk.W, pady=10)
        self.amount_var = tk.StringVar()
        amount_entry = ttk.Entry(form_frame, textvariable=self.amount_var, font=("Arial", 12), width=30)
        amount_entry.grid(row=0, column=1, sticky=tk.W, pady=10, padx=10)
        
        # 类型
        ttk.Label(form_frame, text="类型:", font=("Arial", 12)).grid(row=1, column=0, sticky=tk.W, pady=10)
        self.type_var = tk.StringVar(value="expense")
        type_frame = ttk.Frame(form_frame)
        type_frame.grid(row=1, column=1, sticky=tk.W, pady=10, padx=10)
        ttk.Radiobutton(type_frame, text="支出", variable=self.type_var, value="expense", 
                       command=self.update_categories, font=("Arial", 11)).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(type_frame, text="收入", variable=self.type_var, value="income", 
                       command=self.update_categories, font=("Arial", 11)).pack(side=tk.LEFT, padx=10)
        
        # 分类
        ttk.Label(form_frame, text="分类:", font=("Arial", 12)).grid(row=2, column=0, sticky=tk.W, pady=10)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(form_frame, textvariable=self.category_var, 
                                            font=("Arial", 12), width=28, state="readonly")
        self.category_combo.grid(row=2, column=1, sticky=tk.W, pady=10, padx=10)
        self.update_categories()
        
        # 备注
        ttk.Label(form_frame, text="备注:", font=("Arial", 12)).grid(row=3, column=0, sticky=tk.W, pady=10)
        self.note_var = tk.StringVar()
        note_entry = ttk.Entry(form_frame, textvariable=self.note_var, font=("Arial", 12), width=30)
        note_entry.grid(row=3, column=1, sticky=tk.W, pady=10, padx=10)
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        self.add_button = ttk.Button(button_frame, text="添加记录", command=self.add_record, 
                                      width=15, style='Accent.TButton')
        self.add_button.pack(side=tk.LEFT, padx=10)
        
        self.update_button = ttk.Button(button_frame, text="修改记录", command=self.update_record, 
                                         width=15, state=tk.DISABLED)
        self.update_button.pack(side=tk.LEFT, padx=10)
        
        self.clear_button = ttk.Button(button_frame, text="清空", command=self.clear_form, 
                                        width=15)
        self.clear_button.pack(side=tk.LEFT, padx=10)
        
        # 最近记录显示
        recent_frame = ttk.LabelFrame(main_frame, text="最近记录", padding="10")
        recent_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # 创建表格
        columns = ("时间", "类型", "分类", "金额", "备注")
        self.recent_tree = ttk.Treeview(recent_frame, columns=columns, show="headings", height=10)
        
        # 设置列宽
        self.recent_tree.column("时间", width=180, anchor=tk.CENTER)
        self.recent_tree.column("类型", width=80, anchor=tk.CENTER)
        self.recent_tree.column("分类", width=100, anchor=tk.CENTER)
        self.recent_tree.column("金额", width=120, anchor=tk.E)
        self.recent_tree.column("备注", width=200, anchor=tk.W)
        
        # 设置表头
        for col in columns:
            self.recent_tree.heading(col, text=col)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(recent_frame, orient=tk.VERTICAL, command=self.recent_tree.yview)
        self.recent_tree.configure(yscrollcommand=scrollbar.set)
        
        self.recent_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定双击事件
        self.recent_tree.bind("<Double-1>", self.on_recent_double_click)
    
    def create_query_tab(self):
        """创建记录查询标签页"""
        # 主框架
        main_frame = ttk.Frame(self.tab_query, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 筛选条件框架
        filter_frame = ttk.LabelFrame(main_frame, text="筛选条件", padding="10")
        filter_frame.pack(fill=tk.X, pady=10)
        
        # 第一行：时间范围
        ttk.Label(filter_frame, text="开始日期:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.query_start_var = tk.StringVar()
        start_entry = ttk.Entry(filter_frame, textvariable=self.query_start_var, width=15)
        start_entry.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(filter_frame, text="(格式: YYYY-MM-DD)").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(filter_frame, text="结束日期:").grid(row=0, column=3, sticky=tk.W, padx=5, pady=5)
        self.query_end_var = tk.StringVar()
        end_entry = ttk.Entry(filter_frame, textvariable=self.query_end_var, width=15)
        end_entry.grid(row=0, column=4, padx=5, pady=5)
        ttk.Label(filter_frame, text="(格式: YYYY-MM-DD)").grid(row=0, column=5, sticky=tk.W, padx=5, pady=5)
        
        # 第二行：类型和分类
        ttk.Label(filter_frame, text="类型:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.query_type_var = tk.StringVar(value="全部")
        type_combo = ttk.Combobox(filter_frame, textvariable=self.query_type_var, 
                                   values=["全部", "收入", "支出"], width=10, state="readonly")
        type_combo.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(filter_frame, text="分类:").grid(row=1, column=3, sticky=tk.W, padx=5, pady=5)
        self.query_category_var = tk.StringVar(value="全部")
        self.query_category_combo = ttk.Combobox(filter_frame, textvariable=self.query_category_var, 
                                                   width=15, state="readonly")
        self.query_category_combo.grid(row=1, column=4, padx=5, pady=5)
        self.update_query_categories()
        
        # 绑定类型变化事件
        type_combo.bind("<<ComboboxSelected>>", self.on_query_type_change)
        
        # 按钮
        button_frame = ttk.Frame(filter_frame)
        button_frame.grid(row=2, column=0, columnspan=6, pady=10)
        
        ttk.Button(button_frame, text="查询", command=self.query_records, width=10).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="重置", command=self.reset_query, width=10).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="删除选中", command=self.delete_selected_record, width=10).pack(side=tk.LEFT, padx=10)
        
        # 汇总信息框架
        summary_frame = ttk.LabelFrame(main_frame, text="汇总信息", padding="10")
        summary_frame.pack(fill=tk.X, pady=10)
        
        self.summary_label = ttk.Label(summary_frame, text="收入: ¥0.00 | 支出: ¥0.00 | 结余: ¥0.00", 
                                        font=("Arial", 12, "bold"))
        self.summary_label.pack()
        
        # 记录表格框架
        table_frame = ttk.LabelFrame(main_frame, text="记录明细", padding="10")
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # 创建表格
        columns = ("ID", "时间", "类型", "分类", "金额", "备注")
        self.query_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # 设置列宽
        self.query_tree.column("ID", width=180, anchor=tk.W)
        self.query_tree.column("时间", width=180, anchor=tk.CENTER)
        self.query_tree.column("类型", width=80, anchor=tk.CENTER)
        self.query_tree.column("分类", width=100, anchor=tk.CENTER)
        self.query_tree.column("金额", width=120, anchor=tk.E)
        self.query_tree.column("备注", width=200, anchor=tk.W)
        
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
        # 主框架
        main_frame = ttk.Frame(self.tab_stats, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 统计类型选择
        stats_type_frame = ttk.LabelFrame(main_frame, text="统计类型", padding="10")
        stats_type_frame.pack(fill=tk.X, pady=10)
        
        self.stats_type_var = tk.StringVar(value="monthly")
        ttk.Radiobutton(stats_type_frame, text="月度统计", variable=self.stats_type_var, 
                       value="monthly", command=self.update_stats_controls).pack(side=tk.LEFT, padx=20)
        ttk.Radiobutton(stats_type_frame, text="分类统计", variable=self.stats_type_var, 
                       value="category", command=self.update_stats_controls).pack(side=tk.LEFT, padx=20)
        
        # 月度统计控制
        self.monthly_frame = ttk.LabelFrame(main_frame, text="选择月份", padding="10")
        self.monthly_frame.pack(fill=tk.X, pady=10)
        
        # 年份选择
        ttk.Label(self.monthly_frame, text="年份:").pack(side=tk.LEFT, padx=5)
        current_year = datetime.now().year
        self.stats_year_var = tk.StringVar(value=str(current_year))
        year_combo = ttk.Combobox(self.monthly_frame, textvariable=self.stats_year_var, 
                                   values=[str(y) for y in range(current_year-5, current_year+1)], 
                                   width=10, state="readonly")
        year_combo.pack(side=tk.LEFT, padx=5)
        
        # 月份选择
        ttk.Label(self.monthly_frame, text="月份:").pack(side=tk.LEFT, padx=5)
        current_month = datetime.now().month
        self.stats_month_var = tk.StringVar(value=str(current_month))
        month_combo = ttk.Combobox(self.monthly_frame, textvariable=self.stats_month_var, 
                                    values=[str(m) for m in range(1, 13)], 
                                    width=10, state="readonly")
        month_combo.pack(side=tk.LEFT, padx=5)
        
        # 分类统计控制
        self.category_frame = ttk.LabelFrame(main_frame, text="时间范围", padding="10")
        self.category_frame.pack(fill=tk.X, pady=10)
        self.category_frame.pack_forget()  # 初始隐藏
        
        ttk.Label(self.category_frame, text="开始日期:").pack(side=tk.LEFT, padx=5)
        self.stats_start_var = tk.StringVar()
        ttk.Entry(self.category_frame, textvariable=self.stats_start_var, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Label(self.category_frame, text="结束日期:").pack(side=tk.LEFT, padx=5)
        self.stats_end_var = tk.StringVar()
        ttk.Entry(self.category_frame, textvariable=self.stats_end_var, width=15).pack(side=tk.LEFT, padx=5)
        
        # 统计按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=10)
        ttk.Button(button_frame, text="生成统计", command=self.generate_stats, width=15).pack()
        
        # 统计结果显示区域
        self.stats_result_frame = ttk.LabelFrame(main_frame, text="统计结果", padding="10")
        self.stats_result_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # 文本信息
        self.stats_text = tk.Text(self.stats_result_frame, height=8, font=("Arial", 11))
        self.stats_text.pack(fill=tk.X, pady=5)
        
        # 图表区域
        self.chart_frame = ttk.Frame(self.stats_result_frame)
        self.chart_frame.pack(fill=tk.BOTH, expand=True, pady=5)
    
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
    
    def update_stats_controls(self):
        """更新统计控制显示"""
        if self.stats_type_var.get() == "monthly":
            self.monthly_frame.pack(fill=tk.X, pady=10)
            self.category_frame.pack_forget()
        else:
            self.monthly_frame.pack_forget()
            self.category_frame.pack(fill=tk.X, pady=10)
    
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
        self.update_categories()
        self.note_var.set("")
        self.selected_record_id = None
        self.add_button.config(state=tk.NORMAL)
        self.update_button.config(state=tk.DISABLED)
    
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
        self.summary_label.config(
            text=f"收入: ¥{income_total:.2f} | 支出: ¥{expense_total:.2f} | 结余: ¥{balance:.2f}"
        )
    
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
            # 从表格中获取记录ID（需要从数据中查找）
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
                    # 切换到记账标签页
                    self.notebook.select(self.tab_add)
                    break
    
    def load_record_to_form(self, record):
        """加载记录到表单"""
        self.selected_record_id = record.id
        self.amount_var.set(str(record.amount))
        self.type_var.set(record.type)
        self.update_categories()
        self.category_var.set(record.category)
        self.note_var.set(record.note)
        
        # 更新按钮状态
        self.add_button.config(state=tk.DISABLED)
        self.update_button.config(state=tk.NORMAL)
    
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
            messagebox.showerror("错误", "请输入有效的年份和月份")
            return
        
        summary = self.data_manager.get_monthly_summary(year, month)
        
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
        self.create_pie_chart(summary['expense_by_category'], "支出分类占比")
    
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
        self.create_pie_chart(summary['expense_by_category'], "支出分类占比")
    
    def create_pie_chart(self, data, title):
        """创建饼图"""
        # 清空图表区域
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
        
        if not data:
            return
        
        # 准备数据
        categories = list(data.keys())
        amounts = list(data.values())
        
        # 创建图表
        fig = Figure(figsize=(8, 6), dpi=100)
        ax = fig.add_subplot(111)
        
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'STHeiti']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 绘制饼图
        colors = plt.cm.Set3(range(len(categories)))
        wedges, texts, autotexts = ax.pie(
            amounts,
            labels=categories,
            colors=colors,
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontsize': 10}
        )
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.axis('equal')  # 保证饼图是圆形
        
        # 添加图例
        ax.legend(wedges, categories, loc="best", bbox_to_anchor=(1, 0, 0.5, 1))
        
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
                    # 导出为CSV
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
                    # 导出为JSON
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
                        # 从CSV导入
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
                        # 从JSON导入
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
            "个人收支记账系统 v1.0\n\n"
            "功能特点:\n"
            "- 记录收入和支出\n"
            "- 按时间、类型、分类查询\n"
            "- 月度统计和分类统计\n"
            "- 数据持久化存储\n"
            "- 支持数据导入导出\n\n"
            "支持Mac OS系统"
        )

def main():
    """主函数"""
    root = tk.Tk()
    
    # 设置样式
    style = ttk.Style()
    style.theme_use('clam')  # 使用clam主题，在Mac上显示更好
    
    # 创建应用
    app = MoneyManagerApp(root)
    
    # 运行主循环
    root.mainloop()

if __name__ == "__main__":
    main()
