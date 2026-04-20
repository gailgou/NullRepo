import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from datetime import datetime
from typing import Optional, Tuple, List, Dict
import os

from database_manager import DatabaseManager
from budget_manager import BudgetManager
from statistics_manager import StatisticsManager
from test_data_generator import TestDataGenerator


class BudgetApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("月度预算管理系统")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 800)
        
        self.db = DatabaseManager()
        self.bm = BudgetManager(self.db)
        self.sm = StatisticsManager(self.bm)
        
        self.current_year = datetime.now().year
        self.current_month = datetime.now().month
        
        self._setup_styles()
        self._init_data()
        self._create_menu()
        self._create_main_layout()
        self._refresh_all_data()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Card.TFrame', background='#ffffff')
        style.configure('Title.TLabel', font=('Microsoft YaHei UI', 14, 'bold'), foreground='#2c3e50')
        style.configure('Subtitle.TLabel', font=('Microsoft YaHei UI', 11), foreground='#34495e')
        style.configure('Value.TLabel', font=('Microsoft YaHei UI', 16, 'bold'), foreground='#1abc9c')
        style.configure('Header.TLabel', font=('Microsoft YaHei UI', 11, 'bold'), foreground='#2c3e50')
        style.configure('Status.TLabel', font=('Microsoft YaHei UI', 12, 'bold'))
        
        style.configure('Red.TLabel', foreground='#e74c3c')
        style.configure('Orange.TLabel', foreground='#e67e22')
        style.configure('Green.TLabel', foreground='#27ae60')
        style.configure('Blue.TLabel', foreground='#3498db')
        
        style.configure('Treeview', 
                       font=('Microsoft YaHei UI', 10),
                       rowheight=28,
                       fieldbackground='#ffffff')
        style.configure('Treeview.Heading', 
                       font=('Microsoft YaHei UI', 10, 'bold'),
                       background='#ecf0f1')
        
        style.configure('Accent.TButton', font=('Microsoft YaHei UI', 10))

    def _init_data(self):
        available_months = self.bm.get_available_months()
        
        if not available_months:
            generator = TestDataGenerator(self.bm)
            generator.generate_test_data(self.current_year)
        else:
            self.bm.delete_month_data(self.current_year, 4)

    def _create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="导出当前月报表", command=self._export_report)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        data_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="数据", menu=data_menu)
        data_menu.add_command(label="重新生成测试数据", command=self._regenerate_test_data)
        
        help_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self._show_about)

    def _create_main_layout(self):
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(top_frame, text="选择月份:", font=('Microsoft YaHei UI', 11, 'bold')).pack(side=tk.LEFT, padx=5)
        
        self.month_var = tk.StringVar()
        self.month_combo = ttk.Combobox(top_frame, textvariable=self.month_var, width=18, state='readonly', font=('Microsoft YaHei UI', 10))
        self.month_combo.pack(side=tk.LEFT, padx=10)
        self.month_combo.bind('<<ComboboxSelected>>', self._on_month_changed)
        
        refresh_btn = ttk.Button(top_frame, text="🔄 刷新数据", command=self._refresh_all_data, style='Accent.TButton')
        refresh_btn.pack(side=tk.LEFT, padx=15)
        
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        self.dashboard_tab = ttk.Frame(notebook, padding="10")
        notebook.add(self.dashboard_tab, text="  📊 仪表盘  ")
        self._create_dashboard_tab()
        
        self.transaction_tab = ttk.Frame(notebook, padding="10")
        notebook.add(self.transaction_tab, text="  💰 消费记录  ")
        self._create_transaction_tab()
        
        self.budget_tab = ttk.Frame(notebook, padding="10")
        notebook.add(self.budget_tab, text="  📋 预算设置  ")
        self._create_budget_tab()
        
        self.stats_tab = ttk.Frame(notebook, padding="10")
        notebook.add(self.stats_tab, text="  📈 统计分析  ")
        self._create_stats_tab()
        
        self.compare_tab = ttk.Frame(notebook, padding="10")
        notebook.add(self.compare_tab, text="  🔍 历史对比  ")
        self._create_compare_tab()

    def _create_card(self, parent, title: str, value: str, subtitle: str = "", 
                    color: str = "blue") -> ttk.Frame:
        card = ttk.Frame(parent, style='Card.TFrame')
        
        colors = {
            "red": "#e74c3c",
            "orange": "#e67e22",
            "green": "#27ae60",
            "blue": "#3498db",
            "purple": "#9b59b6",
            "gray": "#7f8c8d"
        }
        
        color_hex = colors.get(color, colors["blue"])
        
        canvas = tk.Canvas(card, width=4, height=100, bg=color_hex, highlightthickness=0)
        canvas.pack(side=tk.LEFT, fill=tk.Y)
        
        content_frame = ttk.Frame(card, padding="15")
        content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        ttk.Label(content_frame, text=title, style='Subtitle.TLabel').pack(anchor=tk.W)
        ttk.Label(content_frame, text=value, style='Value.TLabel', foreground=color_hex).pack(anchor=tk.W)
        if subtitle:
            ttk.Label(content_frame, text=subtitle, style='Subtitle.TLabel', foreground='#95a5a6').pack(anchor=tk.W)
        
        card.pack(side=tk.LEFT, padx=10, pady=5, fill=tk.BOTH, expand=True)
        return card

    def _create_dashboard_tab(self):
        main_container = ttk.Frame(self.dashboard_tab)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        top_cards_frame = ttk.Frame(main_container)
        top_cards_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.total_budget_card = self._create_card(top_cards_frame, "总预算", "¥0.00", "已设置的月度预算", "blue")
        self.total_expense_card = self._create_card(top_cards_frame, "总支出", "¥0.00", "已消费金额", "red")
        self.remaining_card = self._create_card(top_cards_frame, "剩余预算", "¥0.00", "可支配金额", "green")
        self.utilization_card = self._create_card(top_cards_frame, "预算使用率", "0%", "当前使用比例", "purple")
        
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        left_frame = ttk.Frame(content_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        status_frame = ttk.LabelFrame(left_frame, text=" 预算状态 ", padding="15", font=('Microsoft YaHei UI', 10, 'bold'))
        status_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.status_icon_label = ttk.Label(status_frame, text="●", font=('Arial', 24))
        self.status_icon_label.pack(side=tk.LEFT, padx=10)
        
        self.status_text_label = ttk.Label(status_frame, text="", style='Status.TLabel', wraplength=500)
        self.status_text_label.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        
        anomaly_frame = ttk.LabelFrame(left_frame, text=" 异常预警 ", padding="15", font=('Microsoft YaHei UI', 10, 'bold'))
        anomaly_frame.pack(fill=tk.BOTH, expand=True)
        
        self.anomaly_tree = ttk.Treeview(anomaly_frame, columns=('category', 'current', 'average', 'change'), show='headings', height=8)
        self.anomaly_tree.heading('category', text='类别')
        self.anomaly_tree.heading('current', text='当前金额')
        self.anomaly_tree.heading('average', text='历史均值')
        self.anomaly_tree.heading('change', text='变动幅度')
        
        self.anomaly_tree.column('category', width=100)
        self.anomaly_tree.column('current', width=120)
        self.anomaly_tree.column('average', width=120)
        self.anomaly_tree.column('change', width=120)
        
        anomaly_scroll = ttk.Scrollbar(anomaly_frame, orient=tk.VERTICAL, command=self.anomaly_tree.yview)
        self.anomaly_tree.configure(yscrollcommand=anomaly_scroll.set)
        
        self.anomaly_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        anomaly_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.no_anomaly_label = ttk.Label(anomaly_frame, text="✅ 未检测到支出异常", 
                                          font=('Microsoft YaHei UI', 12), foreground='#27ae60')
        
        right_frame = ttk.Frame(content_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        chart_frame = ttk.LabelFrame(right_frame, text=" 类别消费占比 ", padding="15", font=('Microsoft YaHei UI', 10, 'bold'))
        chart_frame.pack(fill=tk.BOTH, expand=True)
        
        self.category_tree = ttk.Treeview(chart_frame, columns=('name', 'amount', 'percentage', 'bar'), show='headings', height=12)
        self.category_tree.heading('name', text='类别')
        self.category_tree.heading('amount', text='消费金额')
        self.category_tree.heading('percentage', text='占比')
        self.category_tree.heading('bar', text='图表')
        
        self.category_tree.column('name', width=80)
        self.category_tree.column('amount', width=100)
        self.category_tree.column('percentage', width=70)
        self.category_tree.column('bar', width=200)
        
        chart_scroll = ttk.Scrollbar(chart_frame, orient=tk.VERTICAL, command=self.category_tree.yview)
        self.category_tree.configure(yscrollcommand=chart_scroll.set)
        
        self.category_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        chart_scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_transaction_tab(self):
        input_frame = ttk.LabelFrame(self.transaction_tab, text=" 添加消费记录 ", padding="15", font=('Microsoft YaHei UI', 10, 'bold'))
        input_frame.pack(fill=tk.X, pady=(0, 15))
        
        input_grid = ttk.Frame(input_frame)
        input_grid.pack(fill=tk.X)
        
        ttk.Label(input_grid, text="金额 (¥):", font=('Microsoft YaHei UI', 10)).grid(row=0, column=0, sticky=tk.W, padx=5, pady=8)
        self.amount_entry = ttk.Entry(input_grid, width=18, font=('Microsoft YaHei UI', 10))
        self.amount_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=8)
        
        ttk.Label(input_grid, text="描述:", font=('Microsoft YaHei UI', 10)).grid(row=0, column=2, sticky=tk.W, padx=5, pady=8)
        self.desc_entry = ttk.Entry(input_grid, width=35, font=('Microsoft YaHei UI', 10))
        self.desc_entry.grid(row=0, column=3, sticky=tk.W, padx=5, pady=8)
        
        ttk.Label(input_grid, text="类别:", font=('Microsoft YaHei UI', 10)).grid(row=0, column=4, sticky=tk.W, padx=5, pady=8)
        self.category_var = tk.StringVar(value="自动归类")
        categories = ["自动归类"] + self.bm.get_category_names()
        self.category_combo = ttk.Combobox(input_grid, textvariable=self.category_var, values=categories, 
                                           width=12, state='readonly', font=('Microsoft YaHei UI', 10))
        self.category_combo.grid(row=0, column=5, sticky=tk.W, padx=5, pady=8)
        
        ttk.Label(input_grid, text="日期:", font=('Microsoft YaHei UI', 10)).grid(row=1, column=0, sticky=tk.W, padx=5, pady=8)
        self.date_entry = ttk.Entry(input_grid, width=18, font=('Microsoft YaHei UI', 10))
        self.date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.date_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=8)
        
        add_btn = ttk.Button(input_grid, text="➕ 添加记录", command=self._add_transaction, style='Accent.TButton')
        add_btn.grid(row=1, column=2, sticky=tk.W, padx=15, pady=8)
        
        self.auto_category_label = ttk.Label(input_grid, text="", foreground='#3498db', font=('Microsoft YaHei UI', 10))
        self.auto_category_label.grid(row=1, column=3, columnspan=3, sticky=tk.W, padx=5, pady=8)
        
        list_frame = ttk.LabelFrame(self.transaction_tab, text=" 消费记录列表 ", padding="15", font=('Microsoft YaHei UI', 10, 'bold'))
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('date', 'amount', 'category', 'description', 'id')
        self.transaction_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.transaction_tree.heading('date', text='日期')
        self.transaction_tree.heading('amount', text='金额 (¥)')
        self.transaction_tree.heading('category', text='类别')
        self.transaction_tree.heading('description', text='描述')
        self.transaction_tree.heading('id', text='ID')
        
        self.transaction_tree.column('date', width=120)
        self.transaction_tree.column('amount', width=120)
        self.transaction_tree.column('category', width=100)
        self.transaction_tree.column('description', width=450)
        self.transaction_tree.column('id', width=50, stretch=tk.NO)
        
        scrollbar_y = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.transaction_tree.yview)
        scrollbar_x = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.transaction_tree.xview)
        self.transaction_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.transaction_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        btn_frame = ttk.Frame(list_frame)
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        
        delete_btn = ttk.Button(btn_frame, text="🗑️ 删除选中记录", command=self._delete_transaction, style='Accent.TButton')
        delete_btn.pack(side=tk.RIGHT, padx=5)

    def _create_budget_tab(self):
        budget_frame = ttk.LabelFrame(self.budget_tab, text=" 月度预算设置 ", padding="15", font=('Microsoft YaHei UI', 10, 'bold'))
        budget_frame.pack(fill=tk.X, pady=(0, 15))
        
        budget_grid = ttk.Frame(budget_frame)
        budget_grid.pack(fill=tk.X)
        
        ttk.Label(budget_grid, text="月度总预算 (¥):", font=('Microsoft YaHei UI', 11, 'bold')).grid(row=0, column=0, sticky=tk.W, padx=5, pady=12)
        self.budget_entry = ttk.Entry(budget_grid, width=22, font=('Microsoft YaHei UI', 11))
        self.budget_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=12)
        
        save_budget_btn = ttk.Button(budget_grid, text="💾 保存预算", command=self._save_budget, style='Accent.TButton')
        save_budget_btn.grid(row=0, column=2, sticky=tk.W, padx=25, pady=12)
        
        fixed_frame = ttk.LabelFrame(self.budget_tab, text=" 固定支出项 ", padding="15", font=('Microsoft YaHei UI', 10, 'bold'))
        fixed_frame.pack(fill=tk.BOTH, expand=True)
        
        add_fixed_frame = ttk.Frame(fixed_frame)
        add_fixed_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(add_fixed_frame, text="支出名称:", font=('Microsoft YaHei UI', 10)).pack(side=tk.LEFT, padx=5)
        self.fixed_name_entry = ttk.Entry(add_fixed_frame, width=18, font=('Microsoft YaHei UI', 10))
        self.fixed_name_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(add_fixed_frame, text="金额 (¥):", font=('Microsoft YaHei UI', 10)).pack(side=tk.LEFT, padx=10)
        self.fixed_amount_entry = ttk.Entry(add_fixed_frame, width=15, font=('Microsoft YaHei UI', 10))
        self.fixed_amount_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(add_fixed_frame, text="类别:", font=('Microsoft YaHei UI', 10)).pack(side=tk.LEFT, padx=10)
        self.fixed_category_var = tk.StringVar()
        fixed_categories = self.bm.get_category_names()
        self.fixed_category_combo = ttk.Combobox(add_fixed_frame, textvariable=self.fixed_category_var, 
                                                   values=fixed_categories, width=12, state='readonly', font=('Microsoft YaHei UI', 10))
        self.fixed_category_combo.pack(side=tk.LEFT, padx=5)
        
        add_fixed_btn = ttk.Button(add_fixed_frame, text="➕ 添加固定支出", command=self._add_fixed_expense, style='Accent.TButton')
        add_fixed_btn.pack(side=tk.LEFT, padx=20)
        
        list_frame = ttk.Frame(fixed_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('name', 'amount', 'category', 'id')
        self.fixed_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        self.fixed_tree.heading('name', text='支出名称')
        self.fixed_tree.heading('amount', text='金额 (¥)')
        self.fixed_tree.heading('category', text='类别')
        self.fixed_tree.heading('id', text='ID')
        
        self.fixed_tree.column('name', width=250)
        self.fixed_tree.column('amount', width=180)
        self.fixed_tree.column('category', width=180)
        self.fixed_tree.column('id', width=60, stretch=tk.NO)
        
        self.fixed_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        btn_frame = ttk.Frame(list_frame)
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        
        delete_fixed_btn = ttk.Button(btn_frame, text="🗑️ 删除选中项", command=self._delete_fixed_expense, style='Accent.TButton')
        delete_fixed_btn.pack(side=tk.RIGHT, padx=5)

    def _create_stats_tab(self):
        main_frame = ttk.Frame(self.stats_tab)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        summary_frame = ttk.LabelFrame(left_frame, text=" 月度报告概览 ", padding="15", font=('Microsoft YaHei UI', 10, 'bold'))
        summary_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('metric', 'value')
        self.report_tree = ttk.Treeview(summary_frame, columns=columns, show='headings', height=18)
        
        self.report_tree.heading('metric', text='项目')
        self.report_tree.heading('value', text='金额/数值')
        
        self.report_tree.column('metric', width=200)
        self.report_tree.column('value', width=250)
        
        report_scroll = ttk.Scrollbar(summary_frame, orient=tk.VERTICAL, command=self.report_tree.yview)
        self.report_tree.configure(yscrollcommand=report_scroll.set)
        
        self.report_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        report_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        btn_frame = ttk.Frame(left_frame)
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        
        ttk.Button(btn_frame, text="🔄 刷新报告", command=self._generate_full_report, style='Accent.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📥 导出CSV报告", command=self._export_report, style='Accent.TButton').pack(side=tk.LEFT, padx=5)
        
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        category_detail_frame = ttk.LabelFrame(right_frame, text=" 类别消费明细 ", padding="15", font=('Microsoft YaHei UI', 10, 'bold'))
        category_detail_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('name', 'amount', 'count', 'percentage')
        self.category_detail_tree = ttk.Treeview(category_detail_frame, columns=columns, show='headings', height=15)
        
        self.category_detail_tree.heading('name', text='类别')
        self.category_detail_tree.heading('amount', text='消费金额')
        self.category_detail_tree.heading('count', text='交易笔数')
        self.category_detail_tree.heading('percentage', text='占比')
        
        self.category_detail_tree.column('name', width=100)
        self.category_detail_tree.column('amount', width=120)
        self.category_detail_tree.column('count', width=80)
        self.category_detail_tree.column('percentage', width=80)
        
        category_scroll = ttk.Scrollbar(category_detail_frame, orient=tk.VERTICAL, command=self.category_detail_tree.yview)
        self.category_detail_tree.configure(yscrollcommand=category_scroll.set)
        
        self.category_detail_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        category_scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_compare_tab(self):
        select_frame = ttk.LabelFrame(self.compare_tab, text=" 选择要对比的月份 ", padding="15", font=('Microsoft YaHei UI', 10, 'bold'))
        select_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.compare_vars = []
        self.compare_checkboxes = []
        
        self.compare_grid = ttk.Frame(select_frame)
        self.compare_grid.pack(fill=tk.X)
        
        compare_btn = ttk.Button(select_frame, text="📊 生成对比分析", command=self._generate_comparison, style='Accent.TButton')
        compare_btn.pack(pady=15)
        
        result_frame = ttk.LabelFrame(self.compare_tab, text=" 对比分析结果 ", padding="15", font=('Microsoft YaHei UI', 10, 'bold'))
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        notebook_inner = ttk.Notebook(result_frame)
        notebook_inner.pack(fill=tk.BOTH, expand=True)
        
        summary_compare_tab = ttk.Frame(notebook_inner, padding="10")
        notebook_inner.add(summary_compare_tab, text=" 汇总对比 ")
        
        summary_columns = ('metric',)
        self.compare_summary_tree = ttk.Treeview(summary_compare_tab, columns=[], show='headings', height=15)
        self.compare_summary_tree.pack(fill=tk.BOTH, expand=True)
        
        summary_scroll_y = ttk.Scrollbar(summary_compare_tab, orient=tk.VERTICAL, command=self.compare_summary_tree.yview)
        summary_scroll_x = ttk.Scrollbar(summary_compare_tab, orient=tk.HORIZONTAL, command=self.compare_summary_tree.xview)
        self.compare_summary_tree.configure(yscrollcommand=summary_scroll_y.set, xscrollcommand=summary_scroll_x.set)
        summary_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        summary_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        category_compare_tab = ttk.Frame(notebook_inner, padding="10")
        notebook_inner.add(category_compare_tab, text=" 类别对比 ")
        
        category_columns = ('category',)
        self.compare_category_tree = ttk.Treeview(category_compare_tab, columns=[], show='headings', height=15)
        self.compare_category_tree.pack(fill=tk.BOTH, expand=True)
        
        category_scroll_y = ttk.Scrollbar(category_compare_tab, orient=tk.VERTICAL, command=self.compare_category_tree.yview)
        category_scroll_x = ttk.Scrollbar(category_compare_tab, orient=tk.HORIZONTAL, command=self.compare_category_tree.xview)
        self.compare_category_tree.configure(yscrollcommand=category_scroll_y.set, xscrollcommand=category_scroll_x.set)
        category_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        category_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

    def _refresh_all_data(self):
        self._update_month_combobox()
        self._refresh_dashboard()
        self._refresh_transactions()
        self._refresh_budget_info()
        self._refresh_stats()
        self._refresh_compare_months()

    def _update_month_combobox(self):
        available_months = self.bm.get_available_months()
        month_strings = [f"{y}年{m}月" for y, m in available_months]
        
        current_month_str = f"{self.current_year}年{self.current_month}月"
        
        if current_month_str not in month_strings:
            self.bm.set_monthly_budget(self.current_year, self.current_month, 10000.0)
            month_strings.append(current_month_str)
            available_months.append((self.current_year, self.current_month))
        
        self.month_combo['values'] = month_strings
        
        if current_month_str in month_strings:
            self.month_combo.set(current_month_str)
        elif month_strings:
            self.month_combo.set(month_strings[0])

    def _on_month_changed(self, event=None):
        selected = self.month_var.get()
        if selected:
            parts = selected.replace('年', '-').replace('月', '').split('-')
            if len(parts) >= 2:
                self.current_year = int(parts[0])
                self.current_month = int(parts[1])
                self._refresh_all_data()

    def _get_current_month_tuple(self) -> Tuple[int, int]:
        return (self.current_year, self.current_month)

    def _refresh_dashboard(self):
        year, month = self._get_current_month_tuple()
        
        summary = self.bm.get_monthly_summary(year, month)
        if summary:
            for widget in self.total_budget_card.winfo_children():
                widget.destroy()
            self._create_card_in_frame(self.total_budget_card, "总预算", 
                                      f"¥{summary.get('total_budget', 0):,.2f}", 
                                      "已设置的月度预算", "blue")
            
            for widget in self.total_expense_card.winfo_children():
                widget.destroy()
            self._create_card_in_frame(self.total_expense_card, "总支出", 
                                      f"¥{summary.get('total_expenses', 0):,.2f}", 
                                      "已消费金额", "red")
            
            remaining = summary.get('remaining_budget', 0)
            remaining_color = "green" if remaining >= 0 else "red"
            for widget in self.remaining_card.winfo_children():
                widget.destroy()
            self._create_card_in_frame(self.remaining_card, "剩余预算", 
                                      f"¥{remaining:,.2f}", 
                                      "可支配金额", remaining_color)
            
            utilization = summary.get('budget_utilization', 0)
            util_color = "purple"
            if utilization >= 90:
                util_color = "red"
            elif utilization >= 70:
                util_color = "orange"
            for widget in self.utilization_card.winfo_children():
                widget.destroy()
            self._create_card_in_frame(self.utilization_card, "预算使用率", 
                                      f"{utilization:.1f}%", 
                                      "当前使用比例", util_color)
        
        budget_status = self.bm.check_budget_status(year, month)
        status_msg = budget_status.get('message', '未知状态')
        self.status_text_label.config(text=status_msg)
        
        status = budget_status.get('status', '')
        if status == 'over_budget':
            self.status_icon_label.config(text="🔴", foreground='#e74c3c')
            self.status_text_label.config(foreground='#e74c3c')
        elif status == 'warning':
            self.status_icon_label.config(text="🟠", foreground='#e67e22')
            self.status_text_label.config(foreground='#e67e22')
        elif status == 'caution':
            self.status_icon_label.config(text="🟡", foreground='#f39c12')
            self.status_text_label.config(foreground='#f39c12')
        else:
            self.status_icon_label.config(text="🟢", foreground='#27ae60')
            self.status_text_label.config(foreground='#27ae60')
        
        for item in self.anomaly_tree.get_children():
            self.anomaly_tree.delete(item)
        
        anomalies = self.sm.detect_anomalies(year, month)
        if anomalies:
            self.anomaly_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            self.no_anomaly_label.pack_forget()
            
            for a in anomalies:
                change_color = "red" if a['percentage'] > 150 else "orange"
                self.anomaly_tree.insert('', tk.END, values=(
                    a['category'],
                    f"¥{a['current_amount']:,.2f}",
                    f"¥{a['historical_average']:,.2f}",
                    f"+{a['percentage']-100:.1f}%"
                ))
        else:
            self.anomaly_tree.pack_forget()
            self.no_anomaly_label.pack(expand=True)
        
        for item in self.category_tree.get_children():
            self.category_tree.delete(item)
        
        categories = self.bm.get_category_breakdown(year, month)
        if categories:
            total = sum(cat['total_amount'] for cat in categories)
            colors = ['#3498db', '#2ecc71', '#e74c3c', '#f39c12', '#9b59b6', 
                     '#1abc9c', '#e67e22', '#34495e', '#16a085', '#c0392b']
            
            for i, cat in enumerate(categories):
                if total > 0:
                    percentage = (cat['total_amount'] / total) * 100
                    bar_length = int(percentage / 100 * 25)
                    bar = '█' * bar_length + '░' * (25 - bar_length)
                else:
                    percentage = 0
                    bar = '░' * 25
                
                self.category_tree.insert('', tk.END, values=(
                    cat['name'],
                    f"¥{cat['total_amount']:,.2f}",
                    f"{percentage:.1f}%",
                    bar
                ))

    def _create_card_in_frame(self, frame, title, value, subtitle, color):
        for widget in frame.winfo_children():
            widget.destroy()
        
        colors = {
            "red": "#e74c3c",
            "orange": "#e67e22",
            "green": "#27ae60",
            "blue": "#3498db",
            "purple": "#9b59b6",
            "gray": "#7f8c8d"
        }
        
        color_hex = colors.get(color, colors["blue"])
        
        canvas = tk.Canvas(frame, width=4, height=100, bg=color_hex, highlightthickness=0)
        canvas.pack(side=tk.LEFT, fill=tk.Y)
        
        content_frame = ttk.Frame(frame, padding="15")
        content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        ttk.Label(content_frame, text=title, style='Subtitle.TLabel').pack(anchor=tk.W)
        value_label = ttk.Label(content_frame, text=value, style='Value.TLabel')
        value_label.pack(anchor=tk.W)
        value_label.configure(foreground=color_hex)
        if subtitle:
            ttk.Label(content_frame, text=subtitle, style='Subtitle.TLabel', foreground='#95a5a6').pack(anchor=tk.W)

    def _refresh_transactions(self):
        year, month = self._get_current_month_tuple()
        
        for item in self.transaction_tree.get_children():
            self.transaction_tree.delete(item)
        
        transactions = self.bm.get_transactions(year, month)
        for t in transactions:
            self.transaction_tree.insert('', tk.END, values=(
                t['transaction_date'],
                f"¥{t['amount']:,.2f}",
                t.get('category_name', '未分类'),
                t['description'] or '-',
                t['id']
            ))

    def _refresh_budget_info(self):
        year, month = self._get_current_month_tuple()
        
        budget = self.bm.get_monthly_summary(year, month)
        if budget:
            self.budget_entry.delete(0, tk.END)
            self.budget_entry.insert(0, f"{budget.get('total_budget', 0):.2f}")
        
        for item in self.fixed_tree.get_children():
            self.fixed_tree.delete(item)
        
        fixed_expenses = self.bm.get_fixed_expenses(year, month)
        for fe in fixed_expenses:
            self.fixed_tree.insert('', tk.END, values=(
                fe['name'],
                f"¥{fe['amount']:,.2f}",
                fe.get('category_name', '-'),
                fe['id']
            ))

    def _refresh_stats(self):
        year, month = self._get_current_month_tuple()
        
        for item in self.report_tree.get_children():
            self.report_tree.delete(item)
        
        summary = self.bm.get_monthly_summary(year, month)
        if summary:
            report_items = [
                ("📅 报告月份", f"{year}年{month}月"),
                ("💰 总预算", f"¥{summary.get('total_budget', 0):,.2f}"),
                ("📊 固定支出总额", f"¥{summary.get('total_fixed_expenses', 0):,.2f}"),
                ("🛒 日常支出总额", f"¥{summary.get('total_daily_expenses', 0):,.2f}"),
                ("📈 总支出", f"¥{summary.get('total_expenses', 0):,.2f}"),
                ("💵 剩余预算", f"¥{summary.get('remaining_budget', 0):,.2f}"),
                ("📊 预算使用率", f"{summary.get('budget_utilization', 0):.1f}%"),
            ]
            
            for metric, value in report_items:
                self.report_tree.insert('', tk.END, values=(metric, value))
        
        budget_status = self.bm.check_budget_status(year, month)
        self.report_tree.insert('', tk.END, values=("📌 预算状态", budget_status.get('message', '未知')))
        
        anomalies = self.sm.detect_anomalies(year, month)
        if anomalies:
            for a in anomalies:
                self.report_tree.insert('', tk.END, values=("⚠️ 异常预警", a['message']))
        
        for item in self.category_detail_tree.get_children():
            self.category_detail_tree.delete(item)
        
        categories = self.bm.get_category_breakdown(year, month)
        if categories:
            total = sum(cat['total_amount'] for cat in categories)
            
            for cat in categories:
                percentage = (cat['total_amount'] / total * 100) if total > 0 else 0
                self.category_detail_tree.insert('', tk.END, values=(
                    cat['name'],
                    f"¥{cat['total_amount']:,.2f}",
                    cat['transaction_count'],
                    f"{percentage:.1f}%"
                ))

    def _refresh_compare_months(self):
        available_months = self.bm.get_available_months()
        
        for cb, _, _ in self.compare_checkboxes:
            cb.destroy()
        self.compare_checkboxes.clear()
        self.compare_vars.clear()
        
        for widget in self.compare_grid.winfo_children():
            widget.destroy()
        
        for i, (year, month) in enumerate(available_months[:6]):
            var = tk.BooleanVar(value=True)
            self.compare_vars.append(var)
            cb = ttk.Checkbutton(self.compare_grid, text=f"✓ {year}年{month}月", variable=var)
            cb.grid(row=0, column=i, padx=15, pady=5)
            self.compare_checkboxes.append((cb, year, month))

    def _add_transaction(self):
        year, month = self._get_current_month_tuple()
        
        try:
            amount = float(self.amount_entry.get().strip())
            if amount <= 0:
                raise ValueError("金额必须大于0")
        except ValueError as e:
            messagebox.showerror("错误", f"请输入有效的金额: {e}")
            return
        
        description = self.desc_entry.get().strip()
        if not description:
            messagebox.showwarning("警告", "请输入消费描述")
            return
        
        category_name = self.category_var.get()
        if category_name == "自动归类":
            category_name = None
        
        transaction_date = self.date_entry.get().strip()
        
        try:
            transaction_id, actual_category = self.bm.add_transaction(
                year, month, amount, description, category_name, transaction_date
            )
            
            self.auto_category_label.config(text=f"✅ 已自动归类为: {actual_category}")
            messagebox.showinfo("成功", f"消费记录已添加\n自动归类: {actual_category}")
            
            self.amount_entry.delete(0, tk.END)
            self.desc_entry.delete(0, tk.END)
            self.category_var.set("自动归类")
            
            self._refresh_all_data()
            
        except Exception as e:
            messagebox.showerror("错误", f"添加记录失败: {e}")

    def _delete_transaction(self):
        selected = self.transaction_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要删除的记录")
            return
        
        item = selected[0]
        values = self.transaction_tree.item(item)['values']
        transaction_id = values[4]
        
        if messagebox.askyesno("确认", f"确定要删除这条记录吗？"):
            if self.bm.delete_transaction(transaction_id):
                messagebox.showinfo("成功", "记录已删除")
                self._refresh_all_data()
            else:
                messagebox.showerror("错误", "删除失败")

    def _save_budget(self):
        year, month = self._get_current_month_tuple()
        
        try:
            budget = float(self.budget_entry.get().strip())
            if budget < 0:
                raise ValueError("预算不能为负数")
        except ValueError as e:
            messagebox.showerror("错误", f"请输入有效的预算金额: {e}")
            return
        
        self.bm.update_monthly_budget(year, month, budget)
        messagebox.showinfo("成功", "预算已保存")
        self._refresh_all_data()

    def _add_fixed_expense(self):
        year, month = self._get_current_month_tuple()
        
        name = self.fixed_name_entry.get().strip()
        if not name:
            messagebox.showwarning("警告", "请输入支出名称")
            return
        
        try:
            amount = float(self.fixed_amount_entry.get().strip())
            if amount <= 0:
                raise ValueError("金额必须大于0")
        except ValueError as e:
            messagebox.showerror("错误", f"请输入有效的金额: {e}")
            return
        
        category_name = self.fixed_category_var.get() or None
        
        self.bm.add_fixed_expense(year, month, name, amount, category_name)
        messagebox.showinfo("成功", "固定支出已添加")
        
        self.fixed_name_entry.delete(0, tk.END)
        self.fixed_amount_entry.delete(0, tk.END)
        
        self._refresh_all_data()

    def _delete_fixed_expense(self):
        selected = self.fixed_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要删除的项")
            return
        
        item = selected[0]
        values = self.fixed_tree.item(item)['values']
        expense_id = values[3]
        
        if messagebox.askyesno("确认", f"确定要删除这个固定支出项吗？"):
            if self.bm.delete_fixed_expense(expense_id):
                messagebox.showinfo("成功", "固定支出已删除")
                self._refresh_all_data()
            else:
                messagebox.showerror("错误", "删除失败")

    def _generate_full_report(self):
        self._refresh_stats()
        messagebox.showinfo("成功", "报告已刷新")

    def _generate_comparison(self):
        selected_months = []
        available_months = self.bm.get_available_months()
        
        for i, (var, (year, month)) in enumerate(zip(self.compare_vars, available_months[:6])):
            if var.get():
                selected_months.append((year, month))
        
        if len(selected_months) < 2:
            messagebox.showwarning("警告", "请至少选择两个月进行对比")
            return
        
        for col in self.compare_summary_tree['columns']:
            self.compare_summary_tree.heading(col, text='')
            self.compare_summary_tree.column(col, width=0)
        
        for col in self.compare_category_tree['columns']:
            self.compare_category_tree.heading(col, text='')
            self.compare_category_tree.column(col, width=0)
        
        month_labels = [f"{y}年{m}月" for y, m in selected_months]
        summary_columns = ['metric'] + month_labels
        category_columns = ['category'] + month_labels
        
        self.compare_summary_tree['columns'] = summary_columns
        self.compare_category_tree['columns'] = category_columns
        
        self.compare_summary_tree.heading('metric', text='项目')
        self.compare_summary_tree.column('metric', width=150)
        
        self.compare_category_tree.heading('category', text='类别')
        self.compare_category_tree.column('category', width=100)
        
        for label in month_labels:
            self.compare_summary_tree.heading(label, text=label)
            self.compare_summary_tree.column(label, width=150)
            
            self.compare_category_tree.heading(label, text=label)
            self.compare_category_tree.column(label, width=150)
        
        for item in self.compare_summary_tree.get_children():
            self.compare_summary_tree.delete(item)
        
        for item in self.compare_category_tree.get_children():
            self.compare_category_tree.delete(item)
        
        summaries = []
        for year, month in selected_months:
            summary = self.bm.get_monthly_summary(year, month)
            summaries.append(summary)
        
        metrics = [
            ("💰 总预算", "total_budget"),
            ("📊 固定支出", "total_fixed_expenses"),
            ("🛒 日常支出", "total_daily_expenses"),
            ("📈 总支出", "total_expenses"),
            ("💵 剩余预算", "remaining_budget"),
            ("📊 预算使用率", "budget_utilization"),
        ]
        
        for display_name, key in metrics:
            row_values = [display_name]
            for summary in summaries:
                if summary and key in summary:
                    value = summary[key]
                    if key == "budget_utilization":
                        row_values.append(f"{value:.1f}%")
                    else:
                        row_values.append(f"¥{value:,.2f}")
                else:
                    row_values.append("--")
            self.compare_summary_tree.insert('', tk.END, values=row_values)
        
        all_categories = set()
        category_data = {}
        
        for i, (year, month) in enumerate(selected_months):
            cats = self.bm.get_category_breakdown(year, month)
            category_data[i] = {cat['name']: cat['total_amount'] for cat in cats}
            all_categories.update([cat['name'] for cat in cats])
        
        for cat_name in sorted(all_categories):
            row_values = [cat_name]
            for i in range(len(selected_months)):
                amount = category_data[i].get(cat_name, 0)
                if amount > 0:
                    row_values.append(f"¥{amount:,.2f}")
                else:
                    row_values.append("--")
            self.compare_category_tree.insert('', tk.END, values=row_values)
        
        messagebox.showinfo("成功", "对比分析已生成")

    def _export_report(self):
        year, month = self._get_current_month_tuple()
        
        default_name = f"monthly_report_{year}_{month:02d}.csv"
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                exported_path = self.sm.export_monthly_report(year, month, file_path)
                messagebox.showinfo("成功", f"报表已导出到:\n{exported_path}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {e}")

    def _regenerate_test_data(self):
        if messagebox.askyesno("确认", "这将清除所有现有数据并重新生成测试数据，确定要继续吗？"):
            db_path = os.path.join(os.path.dirname(__file__), 'budget.db')
            if os.path.exists(db_path):
                os.remove(db_path)
            
            self.db = DatabaseManager()
            self.bm = BudgetManager(self.db)
            self.sm = StatisticsManager(self.bm)
            
            generator = TestDataGenerator(self.bm)
            generator.generate_test_data(self.current_year)
            
            self.bm.delete_month_data(self.current_year, 4)
            
            messagebox.showinfo("成功", "测试数据已重新生成（4月数据已清空）")
            self._refresh_all_data()

    def _show_about(self):
        messagebox.showinfo(
            "关于",
            "月度预算管理系统 v2.0\n\n"
            "功能特点:\n"
            "• 月度预算设置与管理\n"
            "• 消费记录自动归类\n"
            "• 实时预算监控与提醒\n"
            "• 类别统计与图表分析\n"
            "• 历史数据对比分析\n"
            "• CSV报表导出功能\n\n"
            "设计特点:\n"
            "• 现代化卡片式布局\n"
            "• 表格化数据展示\n"
            "• 直观的图标指示"
        )


def main():
    root = tk.Tk()
    
    app = BudgetApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
