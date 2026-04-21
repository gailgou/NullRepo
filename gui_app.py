import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from data_models import (
    ActivityManager, RegistrationManager, AttendanceManager, 
    StatisticsManager, ExportManager
)
from logger_config import log_operation

class ActivityApp:
    """校园/社团活动报名签到应用"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("校园/社团活动报名签到系统")
        self.root.geometry("1100x750")
        self.root.minsize(900, 650)
        
        self.setup_styles()
        
        self.activity_manager = ActivityManager()
        self.registration_manager = RegistrationManager(self.activity_manager)
        self.attendance_manager = AttendanceManager(self.activity_manager, self.registration_manager)
        self.statistics_manager = StatisticsManager(
            self.activity_manager, self.registration_manager, self.attendance_manager
        )
        self.export_manager = ExportManager(
            self.activity_manager, self.registration_manager, self.attendance_manager
        )
        
        self.create_widgets()
        self.refresh_activities_list()
        
        log_operation("系统启动", "活动报名签到系统已启动")
    
    def setup_styles(self):
        """设置界面样式"""
        style = ttk.Style()
        
        available_themes = style.theme_names()
        if 'clam' in available_themes:
            style.theme_use('clam')
        
        PRIMARY_COLOR = "#4A90D9"
        DANGER_COLOR = "#C62828"
        
        style.configure('TNotebook', background='#F5F5F5')
        style.configure('TNotebook.Tab', 
                       padding=[25, 15], 
                       font=('Microsoft YaHei', 11, 'bold'))
        style.map('TNotebook.Tab',
                 background=[('selected', PRIMARY_COLOR), ('!selected', '#E0E0E0')],
                 foreground=[('selected', 'white'), ('!selected', '#666666')],
                 padding=[('selected', [28, 18]), ('!selected', [25, 15])],
                 font=[('selected', ('Microsoft YaHei', 12, 'bold')), ('!selected', ('Microsoft YaHei', 11))])
        
        style.configure('TButton', 
                       padding=[12, 8], 
                       font=('Microsoft YaHei', 10))
        
        style.configure('TLabelframe', 
                       background='white',
                       borderwidth=2)
        style.configure('TLabelframe.Label', 
                       font=('Microsoft YaHei', 11, 'bold'),
                       foreground=PRIMARY_COLOR)
        
        style.configure('TLabel', 
                       font=('Microsoft YaHei', 10),
                       background='white')
        
        style.configure('TEntry', 
                       padding=[8, 8],
                       font=('Microsoft YaHei', 10))
        
        style.configure('TCombobox', 
                       padding=[8, 8],
                       font=('Microsoft YaHei', 10))
        
        style.configure('Treeview',
                       font=('Microsoft YaHei', 10),
                       rowheight=28,
                       background='white',
                       fieldbackground='white',
                       foreground='#333333')
        style.configure('Treeview.Heading',
                       font=('Microsoft YaHei', 10, 'bold'),
                       background=PRIMARY_COLOR,
                       foreground='white',
                       padding=[8, 10])
        style.map('Treeview',
                 background=[('selected', PRIMARY_COLOR)],
                 foreground=[('selected', 'white')])
        
        style.configure('TCheckbutton',
                       font=('Microsoft YaHei', 10),
                       background='white')
        
        style.configure('TRadiobutton',
                       font=('Microsoft YaHei', 10),
                       background='white')
        
        style.configure('TFrame', background='white')
        
        style.configure('Primary.TButton',
                       font=('Microsoft YaHei', 11, 'bold'),
                       padding=[20, 10],
                       background=PRIMARY_COLOR,
                       foreground='white')
        style.map('Primary.TButton',
                 background=[('active', '#357ABD'), ('!disabled', PRIMARY_COLOR)])
        
        style.configure('Success.TButton',
                       font=('Microsoft YaHei', 11, 'bold'),
                       padding=[20, 10],
                       background='#2E7D32',
                       foreground='white')
        style.map('Success.TButton',
                 background=[('active', '#1B5E20'), ('!disabled', '#2E7D32')])
        
        style.configure('Danger.TButton',
                       font=('Microsoft YaHei', 11, 'bold'),
                       padding=[20, 10],
                       background=DANGER_COLOR,
                       foreground='white')
        style.map('Danger.TButton',
                 background=[('active', '#8E0000'), ('!disabled', DANGER_COLOR)])
    
    def create_widgets(self):
        """创建界面组件"""
        self.main_frame = ttk.Frame(self.root, padding="15", style='TFrame')
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_frame = ttk.Frame(self.main_frame, style='TFrame')
        title_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = ttk.Label(title_frame, 
                                text="🎯 校园/社团活动报名签到系统",
                                font=('Microsoft YaHei', 18, 'bold'),
                                foreground='#4A90D9')
        title_label.pack()
        
        subtitle_label = ttk.Label(title_frame,
                                   text="本地JSON存储 | 纯本地运行 | 无需联网",
                                   font=('Microsoft YaHei', 10),
                                   foreground='#666666')
        subtitle_label.pack(pady=(5, 0))
        
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        self.create_activities_tab()
        self.create_registration_tab()
        self.create_attendance_tab()
        self.create_statistics_tab()
        self.create_export_tab()
        
        self.refresh_activity_combos()
        
        status_frame = tk.Frame(self.root, bg='#E0E0E0', relief=tk.SUNKEN, bd=1)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.status_var = tk.StringVar()
        self.status_var.set("✓ 系统就绪 - 欢迎使用活动报名签到系统")
        status_label = tk.Label(status_frame, 
                                textvariable=self.status_var, 
                                font=('Microsoft YaHei', 9),
                                bg='#E0E0E0',
                                fg='#666666',
                                anchor=tk.W,
                                padx=10,
                                pady=3)
        status_label.pack(fill=tk.X)
    
    def create_activities_tab(self):
        """创建活动管理标签页"""
        activities_frame = ttk.Frame(self.notebook, padding="15", style='TFrame')
        self.notebook.add(activities_frame, text="  📋 活动管理  ")
        
        btn_top_frame = ttk.Frame(activities_frame, style='TFrame')
        btn_top_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(btn_top_frame, text="✨ 创建新活动", 
                  command=self.create_activity_dialog,
                  style='Primary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_top_frame, text="🔄 刷新列表", 
                  command=self.refresh_activities_list,
                  style='TButton').pack(side=tk.LEFT, padx=5)
        
        list_frame = ttk.LabelFrame(activities_frame, text=" 活动列表 ", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        columns = ("ID", "名称", "状态", "报名/上限", "开始时间", "结束时间", "地点")
        self.activities_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)
        
        column_widths = {
            "ID": 110,
            "名称": 180,
            "状态": 80,
            "报名/上限": 100,
            "开始时间": 150,
            "结束时间": 150,
            "地点": 120
        }
        
        for col in columns:
            self.activities_tree.heading(col, text=col)
            self.activities_tree.column(col, width=column_widths[col], minwidth=60)
        
        tree_scroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.activities_tree.yview)
        self.activities_tree.configure(yscrollcommand=tree_scroll.set)
        
        self.activities_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.activities_tree.bind("<<TreeviewSelect>>", self.on_activity_select)
        
        detail_frame = ttk.LabelFrame(activities_frame, text=" 活动详情 ", padding="10")
        detail_frame.pack(fill=tk.BOTH, expand=True)
        
        detail_toolbar = ttk.Frame(detail_frame, style='TFrame')
        detail_toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(detail_toolbar, text="✏️ 编辑活动", 
                  command=self.edit_activity_dialog,
                  style='TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(detail_toolbar, text="🚫 关闭活动", 
                  command=self.close_activity,
                  style='TButton').pack(side=tk.LEFT, padx=5)
        
        self.activity_detail_text = tk.Text(detail_frame, 
                                            wrap=tk.WORD, 
                                            font=('Microsoft YaHei', 11),
                                            bg='white',
                                            fg='#333333',
                                            padx=15,
                                            pady=15,
                                            relief=tk.SOLID,
                                            bd=1,
                                            highlightbackground='#E0E0E0')
        self.activity_detail_text.pack(fill=tk.BOTH, expand=True)
        self.activity_detail_text.config(state=tk.DISABLED)
        
        self.show_activity_detail_empty()
    
    def show_activity_detail_empty(self):
        """显示空的活动详情"""
        self.activity_detail_text.config(state=tk.NORMAL)
        self.activity_detail_text.delete(1.0, tk.END)
        
        empty_text = """
📌 请从上方列表选择一个活动查看详情

💡 提示：
   • 点击「创建新活动」可以添加新活动
   • 点击活动列表中的任意一行查看详情
   • 选中活动后可以编辑或关闭活动
"""
        self.activity_detail_text.insert(tk.END, empty_text)
        self.activity_detail_text.tag_add("title", "2.0", "2.50")
        self.activity_detail_text.tag_config("title", foreground="#4A90D9", font=('Microsoft YaHei', 12, 'bold'))
        self.activity_detail_text.config(state=tk.DISABLED)
    
    def create_registration_tab(self):
        """创建报名标签页"""
        registration_frame = ttk.Frame(self.notebook, padding="15", style='TFrame')
        self.notebook.add(registration_frame, text="  📝 报名管理  ")
        
        form_frame = ttk.LabelFrame(registration_frame, text=" 学生报名 ", padding="15")
        form_frame.pack(fill=tk.X, pady=(0, 15))
        
        form_grid = ttk.Frame(form_frame, style='TFrame')
        form_grid.pack(fill=tk.X)
        
        ttk.Label(form_grid, text="选择活动:").grid(row=0, column=0, sticky=tk.W, pady=8)
        self.reg_activity_var = tk.StringVar()
        self.reg_activity_combo = ttk.Combobox(form_grid, textvariable=self.reg_activity_var, width=45, state='readonly')
        self.reg_activity_combo.grid(row=0, column=1, sticky=tk.W, pady=8, padx=10)
        
        ttk.Label(form_grid, text="学号:").grid(row=0, column=2, sticky=tk.W, pady=8, padx=(20, 0))
        self.reg_student_id = ttk.Entry(form_grid, width=25)
        self.reg_student_id.grid(row=0, column=3, sticky=tk.W, pady=8, padx=10)
        
        ttk.Label(form_grid, text="姓名:").grid(row=1, column=0, sticky=tk.W, pady=8)
        self.reg_student_name = ttk.Entry(form_grid, width=25)
        self.reg_student_name.grid(row=1, column=1, sticky=tk.W, pady=8, padx=10)
        
        ttk.Label(form_grid, text="班级:").grid(row=1, column=2, sticky=tk.W, pady=8, padx=(20, 0))
        self.reg_student_class = ttk.Entry(form_grid, width=25)
        self.reg_student_class.grid(row=1, column=3, sticky=tk.W, pady=8, padx=10)
        
        ttk.Label(form_grid, text="联系方式:").grid(row=2, column=0, sticky=tk.W, pady=8)
        self.reg_contact = ttk.Entry(form_grid, width=60)
        self.reg_contact.grid(row=2, column=1, columnspan=3, sticky=tk.W, pady=8, padx=10)
        
        btn_reg_frame = ttk.Frame(form_frame, style='TFrame')
        btn_reg_frame.pack(fill=tk.X, pady=(15, 0))
        
        ttk.Button(btn_reg_frame, text="✅ 提交报名", 
                  command=self.submit_registration,
                  style='Success.TButton').pack(pady=5)
        
        list_frame = ttk.LabelFrame(registration_frame, text=" 报名列表 ", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        filter_frame = ttk.Frame(list_frame, style='TFrame')
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(filter_frame, text="筛选活动:").pack(side=tk.LEFT)
        self.reg_filter_activity = ttk.Combobox(filter_frame, width=45, state='readonly')
        self.reg_filter_activity.pack(side=tk.LEFT, padx=10)
        
        ttk.Button(filter_frame, text="🔄 刷新", 
                  command=self.refresh_registrations_list_by_filter,
                  style='TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(filter_frame, text="📋 显示全部", 
                  command=self.show_all_registrations,
                  style='TButton').pack(side=tk.LEFT, padx=5)
        
        columns = ("活动名称", "学号", "姓名", "班级", "联系方式", "报名时间")
        self.registrations_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=8)
        
        column_widths_reg = {
            "活动名称": 180,
            "学号": 100,
            "姓名": 80,
            "班级": 120,
            "联系方式": 120,
            "报名时间": 150
        }
        
        for col in columns:
            self.registrations_tree.heading(col, text=col)
            self.registrations_tree.column(col, width=column_widths_reg[col], minwidth=60)
        
        reg_scroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.registrations_tree.yview)
        self.registrations_tree.configure(yscrollcommand=reg_scroll.set)
        
        self.registrations_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        reg_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_attendance_tab(self):
        """创建签到标签页"""
        attendance_frame = ttk.Frame(self.notebook, padding="15", style='TFrame')
        self.notebook.add(attendance_frame, text="  ✅ 签到管理  ")
        
        action_frame = ttk.LabelFrame(attendance_frame, text=" 签到/签退操作 ", padding="15")
        action_frame.pack(fill=tk.X, pady=(0, 15))
        
        action_grid = ttk.Frame(action_frame, style='TFrame')
        action_grid.pack(fill=tk.X)
        
        ttk.Label(action_grid, text="选择活动:").grid(row=0, column=0, sticky=tk.W, pady=8)
        self.att_activity_var = tk.StringVar()
        self.att_activity_combo = ttk.Combobox(action_grid, textvariable=self.att_activity_var, width=45, state='readonly')
        self.att_activity_combo.grid(row=0, column=1, sticky=tk.W, pady=8, padx=10)
        
        ttk.Label(action_grid, text="学号:").grid(row=0, column=2, sticky=tk.W, pady=8, padx=(20, 0))
        self.att_student_id = ttk.Entry(action_grid, width=25)
        self.att_student_id.grid(row=0, column=3, sticky=tk.W, pady=8, padx=10)
        
        btn_att_frame = ttk.Frame(action_frame, style='TFrame')
        btn_att_frame.pack(fill=tk.X, pady=(15, 0))
        
        btn_att_inner = ttk.Frame(btn_att_frame, style='TFrame')
        btn_att_inner.pack()
        
        ttk.Button(btn_att_inner, text="✅ 签到", 
                  command=self.check_in,
                  style='Success.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_att_inner, text="👋 签退", 
                  command=self.check_out,
                  style='TButton').pack(side=tk.LEFT, padx=10)
        
        list_frame2 = ttk.LabelFrame(attendance_frame, text=" 签到列表 ", padding="10")
        list_frame2.pack(fill=tk.BOTH, expand=True)
        
        filter_frame2 = ttk.Frame(list_frame2, style='TFrame')
        filter_frame2.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(filter_frame2, text="筛选活动:").pack(side=tk.LEFT)
        self.att_filter_activity = ttk.Combobox(filter_frame2, width=45, state='readonly')
        self.att_filter_activity.pack(side=tk.LEFT, padx=10)
        
        ttk.Button(filter_frame2, text="🔄 刷新", 
                  command=self.refresh_attendances_list_by_filter,
                  style='TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(filter_frame2, text="📋 显示全部", 
                  command=self.show_all_attendances,
                  style='TButton').pack(side=tk.LEFT, padx=5)
        
        columns = ("活动名称", "学号", "姓名", "班级", "签到时间", "签退时间", "状态")
        self.attendances_tree = ttk.Treeview(list_frame2, columns=columns, show="headings", height=8)
        
        column_widths_att = {
            "活动名称": 180,
            "学号": 100,
            "姓名": 80,
            "班级": 100,
            "签到时间": 150,
            "签退时间": 150,
            "状态": 80
        }
        
        for col in columns:
            self.attendances_tree.heading(col, text=col)
            self.attendances_tree.column(col, width=column_widths_att[col], minwidth=60)
        
        att_scroll = ttk.Scrollbar(list_frame2, orient=tk.VERTICAL, command=self.attendances_tree.yview)
        self.attendances_tree.configure(yscrollcommand=att_scroll.set)
        
        self.attendances_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        att_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_statistics_tab(self):
        """创建统计标签页"""
        statistics_frame = ttk.Frame(self.notebook, padding="15", style='TFrame')
        self.notebook.add(statistics_frame, text="  📊 统计分析  ")
        
        select_frame = ttk.LabelFrame(statistics_frame, text=" 选择活动 ", padding="15")
        select_frame.pack(fill=tk.X, pady=(0, 15))
        
        select_inner = ttk.Frame(select_frame, style='TFrame')
        select_inner.pack(fill=tk.X)
        
        ttk.Label(select_inner, text="活动:").grid(row=0, column=0, sticky=tk.W, pady=8)
        self.stat_activity_combo = ttk.Combobox(select_inner, width=50, state='readonly')
        self.stat_activity_combo.grid(row=0, column=1, sticky=tk.W, pady=8, padx=10)
        self.stat_activity_combo.bind("<<ComboboxSelected>>", self.on_stat_activity_select)
        
        ttk.Label(select_inner, text="班级筛选:").grid(row=0, column=2, sticky=tk.W, pady=8, padx=(20, 0))
        self.stat_class_combo = ttk.Combobox(select_inner, width=30, state='readonly')
        self.stat_class_combo.grid(row=0, column=3, sticky=tk.W, pady=8, padx=10)
        self.stat_class_combo.bind("<<ComboboxSelected>>", self.on_stat_class_select)
        
        btn_stat_frame = ttk.Frame(select_frame, style='TFrame')
        btn_stat_frame.pack(fill=tk.X, pady=(15, 0))
        
        ttk.Button(btn_stat_frame, text="📊 查看统计", 
                  command=self.show_statistics,
                  style='Primary.TButton').pack(pady=5)
        
        result_frame = ttk.LabelFrame(statistics_frame, text=" 统计结果 ", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        self.statistics_text = tk.Text(result_frame, 
                                        wrap=tk.WORD, 
                                        font=('Microsoft YaHei', 11),
                                        bg='white',
                                        fg='#333333',
                                        padx=15,
                                        pady=15,
                                        relief=tk.SOLID,
                                        bd=1,
                                        highlightbackground='#E0E0E0')
        self.statistics_text.pack(fill=tk.BOTH, expand=True)
        self.statistics_text.config(state=tk.DISABLED)
        
        self.show_statistics_empty()
    
    def show_statistics_empty(self):
        """显示空的统计提示"""
        self.statistics_text.config(state=tk.NORMAL)
        self.statistics_text.delete(1.0, tk.END)
        
        empty_text = """
📊 统计分析

请从上方选择一个活动，然后点击「查看统计」按钮

💡 可查看的统计信息：
   • 报名人数统计
   • 签到人数统计
   • 签到率计算
   • 按班级筛选统计
   • 各班级报名和签到情况
"""
        self.statistics_text.insert(tk.END, empty_text)
        self.statistics_text.tag_add("title", "2.0", "2.10")
        self.statistics_text.tag_config("title", foreground="#4A90D9", font=('Microsoft YaHei', 14, 'bold'))
        self.statistics_text.config(state=tk.DISABLED)
    
    def create_export_tab(self):
        """创建导出标签页"""
        export_frame = ttk.Frame(self.notebook, padding="15", style='TFrame')
        self.notebook.add(export_frame, text="  💾 数据导出  ")
        
        export_section = ttk.LabelFrame(export_frame, text=" 导出数据 ", padding="15")
        export_section.pack(fill=tk.X, pady=(0, 15))
        
        export_inner = ttk.Frame(export_section, style='TFrame')
        export_inner.pack(fill=tk.X)
        
        ttk.Label(export_inner, text="选择活动:").grid(row=0, column=0, sticky=tk.W, pady=8)
        self.exp_activity_combo = ttk.Combobox(export_inner, width=50, state='readonly')
        self.exp_activity_combo.grid(row=0, column=1, sticky=tk.W, pady=8, padx=10)
        
        btn_exp_frame = ttk.Frame(export_section, style='TFrame')
        btn_exp_frame.pack(fill=tk.X, pady=(15, 0))
        
        btn_exp_inner = ttk.Frame(btn_exp_frame, style='TFrame')
        btn_exp_inner.pack()
        
        ttk.Button(btn_exp_inner, text="📝 导出报名表", 
                  command=self.export_registrations,
                  style='Primary.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_exp_inner, text="✅ 导出签到表", 
                  command=self.export_attendances,
                  style='Success.TButton').pack(side=tk.LEFT, padx=10)
        
        clear_section = ttk.LabelFrame(export_frame, text=" 清空数据 ", padding="15")
        clear_section.pack(fill=tk.X, pady=(0, 15))
        
        clear_inner = ttk.Frame(clear_section, style='TFrame')
        clear_inner.pack(fill=tk.X)
        
        warning_label = ttk.Label(clear_inner, 
                                  text="⚠️  警告：清空数据将删除所有活动、报名、签到数据！此操作不可撤销！",
                                  font=('Microsoft YaHei', 10, 'bold'),
                                  foreground='#C62828')
        warning_label.pack(pady=10)
        
        ttk.Button(clear_inner, text="🗑️  清空所有数据", 
                  command=self.clear_all_data,
                  style='Danger.TButton').pack(pady=10)
        
        log_section = ttk.LabelFrame(export_frame, text=" 操作日志 ", padding="10")
        log_section.pack(fill=tk.BOTH, expand=True)
        
        log_toolbar = ttk.Frame(log_section, style='TFrame')
        log_toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(log_toolbar, text="📋 activity_sign.log", 
                 font=('Microsoft YaHei', 10, 'bold'),
                 foreground='#4A90D9').pack(side=tk.LEFT)
        
        ttk.Button(log_toolbar, text="🔄 刷新日志", 
                  command=self.refresh_log_display,
                  style='TButton').pack(side=tk.RIGHT, padx=5)
        ttk.Button(log_toolbar, text="📂 打开日志文件", 
                  command=self.open_log_file,
                  style='TButton').pack(side=tk.RIGHT, padx=5)
        
        self.log_text = tk.Text(log_section, 
                                wrap=tk.WORD, 
                                font=('Consolas', 9),
                                bg='#F5F5F5',
                                fg='#333333',
                                padx=10,
                                pady=10,
                                relief=tk.SOLID,
                                bd=1,
                                highlightbackground='#E0E0E0')
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        self.refresh_log_display()
    
    def on_stat_activity_select(self, event):
        """统计页面活动选择变化"""
        activity_selection = self.stat_activity_combo.get()
        if activity_selection:
            activity_id = activity_selection.split(" - ")[0]
            classes = self.statistics_manager.get_all_classes(activity_id)
            class_list = ["全部班级"] + classes
            self.stat_class_combo['values'] = class_list
            self.stat_class_combo.set("全部班级")
    
    def on_stat_class_select(self, event):
        """统计页面班级选择变化"""
        pass
    
    def refresh_activities_list(self):
        """刷新活动列表"""
        for item in self.activities_tree.get_children():
            self.activities_tree.delete(item)
        
        activities = self.activity_manager.get_all_activities()
        
        for activity in activities:
            reg_count = self.registration_manager.get_registration_count(activity["id"])
            status_text = "进行中" if activity["status"] == "active" else "已关闭"
            count_text = f"{reg_count}/{activity['max_participants']}"
            
            tag = "active" if activity["status"] == "active" else "closed"
            
            self.activities_tree.insert("", tk.END, values=(
                activity["id"],
                activity["name"],
                status_text,
                count_text,
                activity["start_time"],
                activity["end_time"],
                activity.get("location", "")
            ), tags=(tag,))
        
        self.activities_tree.tag_configure("active", foreground='#2E7D32')
        self.activities_tree.tag_configure("closed", foreground='#9E9E9E')
        
        self.update_status(f"✓ 活动列表已刷新，共 {len(activities)} 个活动")
    
    def on_activity_select(self, event):
        """活动选择事件"""
        selection = self.activities_tree.selection()
        if not selection:
            self.show_activity_detail_empty()
            return
        
        item = self.activities_tree.item(selection[0])
        activity_id = item["values"][0]
        
        activity = self.activity_manager.get_activity(activity_id)
        if activity:
            self.show_activity_detail(activity)
    
    def show_activity_detail(self, activity):
        """显示活动详情"""
        self.activity_detail_text.config(state=tk.NORMAL)
        self.activity_detail_text.delete(1.0, tk.END)
        
        reg_count = self.registration_manager.get_registration_count(activity["id"])
        check_in_count = self.attendance_manager.get_check_in_count(activity["id"])
        remaining = activity['max_participants'] - reg_count
        
        status_text = "🟢 进行中" if activity["status"] == "active" else "⚪ 已关闭"
        
        detail = f"""📋 活动详情

{'═'*60}

📌 基本信息
{'─'*50}
  活动ID:      {activity['id']}
  活动名称:    {activity['name']}
  活动状态:    {status_text}
  活动地点:    {activity.get('location', '未设置')}

📝 活动描述
{'─'*50}
  {activity['description'] if activity.get('description') else '暂无描述'}

👥 人数信息
{'─'*50}
  报名上限:    {activity['max_participants']} 人
  已报名:      {reg_count} 人
  剩余名额:    {remaining} 人

⏰ 时间信息
{'─'*50}
  开始时间:    {activity['start_time']}
  结束时间:    {activity['end_time']}
  创建时间:    {activity['created_at']}
  更新时间:    {activity['updated_at']}

✅ 签到统计
{'─'*50}
  已签到:      {check_in_count} 人
  签到率:      {(check_in_count/reg_count*100 if reg_count > 0 else 0):.1f}%

{'═'*60}
"""
        
        self.activity_detail_text.insert(tk.END, detail)
        self.activity_detail_text.tag_add("title", "1.0", "1.10")
        self.activity_detail_text.tag_config("title", foreground="#4A90D9", font=('Microsoft YaHei', 13, 'bold'))
        self.activity_detail_text.config(state=tk.DISABLED)
    
    def create_activity_dialog(self):
        """创建活动对话框 - 统一使用ttk组件"""
        dialog = tk.Toplevel(self.root)
        dialog.title("✨ 创建新活动")
        
        dialog_width = 650
        dialog_height = 720
        
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width // 2) - (dialog_width // 2)
        y = (screen_height // 2) - (dialog_height // 2)
        
        dialog.geometry(f'{dialog_width}x{dialog_height}+{x}+{y}')
        dialog.minsize(dialog_width, dialog_height)
        
        dialog.transient(self.root)
        dialog.grab_set()
        
        main_container = ttk.Frame(dialog, padding="20", style='TFrame')
        main_container.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_container, 
                                text="✨ 创建新活动",
                                font=('Microsoft YaHei', 16, 'bold'),
                                foreground='#4A90D9')
        title_label.pack(pady=(0, 15))
        
        separator = ttk.Separator(main_container, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X, pady=(0, 15))
        
        form_frame = ttk.Frame(main_container, style='TFrame')
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        fields = [
            ("活动名称:", 'entry', 50),
            ("活动描述:", 'text', 3),
            ("活动地点:", 'entry', 50),
            ("人数上限:", 'entry', 20),
        ]
        
        widgets = {}
        
        for i, (label, widget_type, width) in enumerate(fields):
            label_widget = ttk.Label(form_frame, text=label)
            label_widget.grid(row=i*2, column=0, sticky=tk.W, pady=(10, 2))
            
            if widget_type == 'entry':
                widget = ttk.Entry(form_frame, width=width)
                widget.grid(row=i*2+1, column=0, sticky=tk.W, pady=(0, 5))
                widgets[label] = widget
            elif widget_type == 'text':
                widget = tk.Text(form_frame, width=65, height=5, 
                                font=('Microsoft YaHei', 10),
                                bg='white',
                                fg='#333333',
                                insertbackground='#333333',
                                selectbackground='#4A90D9',
                                selectforeground='white',
                                relief=tk.SOLID, 
                                bd=1,
                                highlightbackground='#E0E0E0',
                                highlightcolor='#4A90D9',
                                highlightthickness=1,
                                padx=8,
                                pady=6)
                widget.grid(row=i*2+1, column=0, sticky=tk.W, pady=(0, 5))
                widgets[label] = widget
        
        name_entry = widgets["活动名称:"]
        desc_text = widgets["活动描述:"]
        location_entry = widgets["活动地点:"]
        max_entry = widgets["人数上限:"]
        max_entry.insert(0, "100")
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        time_label = ttk.Label(form_frame, text="活动时间:")
        time_label.grid(row=8, column=0, sticky=tk.W, pady=(10, 2))
        
        time_frame = ttk.Frame(form_frame, style='TFrame')
        time_frame.grid(row=9, column=0, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(time_frame, text="开始时间:").pack(side=tk.LEFT)
        start_entry = ttk.Entry(time_frame, width=20)
        start_entry.insert(0, current_time)
        start_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(time_frame, text="  至  ").pack(side=tk.LEFT)
        
        ttk.Label(time_frame, text="结束时间:").pack(side=tk.LEFT)
        end_entry = ttk.Entry(time_frame, width=20)
        default_end = current_time.replace(current_time.split()[1], "23:59")
        end_entry.insert(0, default_end)
        end_entry.pack(side=tk.LEFT, padx=5)
        
        hint_label = ttk.Label(form_frame, 
                              text="💡 时间格式: YYYY-MM-DD HH:MM (如: 2024-01-15 14:30)",
                              font=('Microsoft YaHei', 9),
                              foreground='#666666')
        hint_label.grid(row=10, column=0, sticky=tk.W, pady=(5, 0))
        
        btn_frame = ttk.Frame(main_container, style='TFrame')
        btn_frame.pack(fill=tk.X, pady=(20, 0))
        
        def save_activity():
            name = name_entry.get().strip()
            desc = desc_text.get(1.0, tk.END).strip()
            location = location_entry.get().strip()
            max_str = max_entry.get().strip()
            start_str = start_entry.get().strip()
            end_str = end_entry.get().strip()
            
            if not name:
                messagebox.showerror("错误", "活动名称不能为空", parent=dialog)
                return
            
            try:
                max_participants = int(max_str)
                if max_participants <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("错误", "人数上限必须是正整数", parent=dialog)
                return
            
            try:
                start_time = datetime.strptime(start_str, "%Y-%m-%d %H:%M")
                end_time = datetime.strptime(end_str, "%Y-%m-%d %H:%M")
            except ValueError:
                messagebox.showerror("错误", "时间格式错误，请使用 YYYY-MM-DD HH:MM 格式", parent=dialog)
                return
            
            if start_time >= end_time:
                messagebox.showerror("错误", "开始时间必须早于结束时间", parent=dialog)
                return
            
            self.activity_manager.create_activity(
                name=name,
                description=desc,
                max_participants=max_participants,
                start_time=start_time.strftime("%Y-%m-%d %H:%M:%S"),
                end_time=end_time.strftime("%Y-%m-%d %H:%M:%S"),
                location=location
            )
            
            messagebox.showinfo("成功", "🎉 活动创建成功！", parent=dialog)
            dialog.destroy()
            self.refresh_activities_list()
            self.refresh_all_combos()
        
        def cancel():
            dialog.destroy()
        
        ttk.Button(btn_frame, text="取消", command=cancel).pack(side=tk.RIGHT, padx=10)
        ttk.Button(btn_frame, text="✅ 创建活动", 
                  command=save_activity,
                  style='Primary.TButton').pack(side=tk.RIGHT, padx=10)
    
    def edit_activity_dialog(self):
        """编辑活动对话框"""
        selection = self.activities_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择要编辑的活动")
            return
        
        item = self.activities_tree.item(selection[0])
        activity_id = item["values"][0]
        
        activity = self.activity_manager.get_activity(activity_id)
        if not activity:
            messagebox.showerror("错误", "活动不存在")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("✏️ 编辑活动")
        
        dialog_width = 680
        dialog_height = 780
        
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        x = (screen_width // 2) - (dialog_width // 2)
        y = (screen_height // 2) - (dialog_height // 2)
        
        dialog.geometry(f'{dialog_width}x{dialog_height}+{x}+{y}')
        dialog.minsize(dialog_width, dialog_height)
        
        dialog.transient(self.root)
        dialog.grab_set()
        
        main_container = ttk.Frame(dialog, padding="20", style='TFrame')
        main_container.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_container, 
                                text="✏️ 编辑活动",
                                font=('Microsoft YaHei', 16, 'bold'),
                                foreground='#4A90D9')
        title_label.pack(pady=(0, 5))
        
        subtitle_label = ttk.Label(main_container,
                                   text=f"编辑: {activity['name']}",
                                   font=('Microsoft YaHei', 10),
                                   foreground='#666666')
        subtitle_label.pack(pady=(0, 10))
        
        separator = ttk.Separator(main_container, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X, pady=(0, 15))
        
        form_frame = ttk.Frame(main_container, style='TFrame')
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(form_frame, text="活动名称:").grid(row=0, column=0, sticky=tk.W, pady=(10, 2))
        name_entry = ttk.Entry(form_frame, width=50)
        name_entry.insert(0, activity["name"])
        name_entry.grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(form_frame, text="活动描述:").grid(row=2, column=0, sticky=tk.W, pady=(10, 2))
        desc_text = tk.Text(form_frame, width=65, height=5, 
                            font=('Microsoft YaHei', 10),
                            bg='white',
                            fg='#333333',
                            insertbackground='#333333',
                            selectbackground='#4A90D9',
                            selectforeground='white',
                            relief=tk.SOLID, 
                            bd=1,
                            highlightbackground='#E0E0E0',
                            highlightcolor='#4A90D9',
                            highlightthickness=1,
                            padx=8,
                            pady=6)
        desc_text.insert(tk.END, activity.get("description", ""))
        desc_text.grid(row=3, column=0, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(form_frame, text="活动地点:").grid(row=4, column=0, sticky=tk.W, pady=(10, 2))
        location_entry = ttk.Entry(form_frame, width=50)
        location_entry.insert(0, activity.get("location", ""))
        location_entry.grid(row=5, column=0, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(form_frame, text="人数上限:").grid(row=6, column=0, sticky=tk.W, pady=(10, 2))
        max_entry = ttk.Entry(form_frame, width=20)
        max_entry.insert(0, str(activity["max_participants"]))
        max_entry.grid(row=7, column=0, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(form_frame, text="活动时间:").grid(row=8, column=0, sticky=tk.W, pady=(10, 2))
        
        time_frame = ttk.Frame(form_frame, style='TFrame')
        time_frame.grid(row=9, column=0, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(time_frame, text="开始时间:").pack(side=tk.LEFT)
        start_entry = ttk.Entry(time_frame, width=20)
        start_entry.insert(0, activity["start_time"][:16])
        start_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(time_frame, text="  至  ").pack(side=tk.LEFT)
        
        ttk.Label(time_frame, text="结束时间:").pack(side=tk.LEFT)
        end_entry = ttk.Entry(time_frame, width=20)
        end_entry.insert(0, activity["end_time"][:16])
        end_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(form_frame, text="活动状态:").grid(row=10, column=0, sticky=tk.W, pady=(10, 2))
        status_var = tk.StringVar(value=activity["status"])
        
        status_frame = ttk.Frame(form_frame, style='TFrame')
        status_frame.grid(row=11, column=0, sticky=tk.W, pady=(0, 5))
        
        ttk.Radiobutton(status_frame, text="🟢 进行中", value="active", variable=status_var).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Radiobutton(status_frame, text="⚪ 已关闭", value="closed", variable=status_var).pack(side=tk.LEFT)
        
        hint_label = ttk.Label(form_frame, 
                              text="💡 提示: 关闭活动后将无法继续报名，但可以重新开启",
                              font=('Microsoft YaHei', 9),
                              foreground='#666666')
        hint_label.grid(row=12, column=0, sticky=tk.W, pady=(5, 0))
        
        btn_frame = ttk.Frame(main_container, style='TFrame')
        btn_frame.pack(fill=tk.X, pady=(20, 0))
        
        def save_changes():
            name = name_entry.get().strip()
            desc = desc_text.get(1.0, tk.END).strip()
            location = location_entry.get().strip()
            max_str = max_entry.get().strip()
            start_str = start_entry.get().strip()
            end_str = end_entry.get().strip()
            status = status_var.get()
            
            if not name:
                messagebox.showerror("错误", "活动名称不能为空", parent=dialog)
                return
            
            try:
                max_participants = int(max_str)
                if max_participants <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("错误", "人数上限必须是正整数", parent=dialog)
                return
            
            try:
                start_time = datetime.strptime(start_str, "%Y-%m-%d %H:%M")
                end_time = datetime.strptime(end_str, "%Y-%m-%d %H:%M")
            except ValueError:
                messagebox.showerror("错误", "时间格式错误，请使用 YYYY-MM-DD HH:MM 格式", parent=dialog)
                return
            
            if start_time >= end_time:
                messagebox.showerror("错误", "开始时间必须早于结束时间", parent=dialog)
                return
            
            self.activity_manager.edit_activity(
                activity_id,
                name=name,
                description=desc,
                max_participants=max_participants,
                start_time=start_time.strftime("%Y-%m-%d %H:%M:%S"),
                end_time=end_time.strftime("%Y-%m-%d %H:%M:%S"),
                location=location,
                status=status
            )
            
            messagebox.showinfo("成功", "🎉 活动更新成功！", parent=dialog)
            dialog.destroy()
            self.refresh_activities_list()
        
        def cancel():
            dialog.destroy()
        
        ttk.Button(btn_frame, text="取消", command=cancel).pack(side=tk.RIGHT, padx=10)
        ttk.Button(btn_frame, text="💾 保存更改", 
                  command=save_changes,
                  style='Primary.TButton').pack(side=tk.RIGHT, padx=10)
    
    def close_activity(self):
        """关闭活动"""
        selection = self.activities_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择要关闭的活动")
            return
        
        item = self.activities_tree.item(selection[0])
        activity_id = item["values"][0]
        activity_name = item["values"][1]
        
        if messagebox.askyesno("确认", f"确定要关闭活动 \"{activity_name}\" 吗？\n\n关闭后将无法继续报名。\n可以通过编辑活动重新开启。"):
            if self.activity_manager.close_activity(activity_id):
                messagebox.showinfo("成功", f"活动 \"{activity_name}\" 已关闭")
                self.refresh_activities_list()
                self.refresh_all_combos()
            else:
                messagebox.showerror("错误", "关闭活动失败")
    
    def refresh_activity_combos(self):
        """刷新所有活动下拉框"""
        activities = self.activity_manager.get_all_activities()
        active_activities = [a for a in activities if a["status"] == "active"]
        
        activity_list = [f"{a['id']} - {a['name']}" for a in activities]
        active_list = [f"{a['id']} - {a['name']}" for a in active_activities]
        
        self.reg_activity_combo['values'] = active_list
        self.reg_filter_activity['values'] = ["全部活动"] + activity_list
        
        self.att_activity_combo['values'] = active_list
        self.att_filter_activity['values'] = ["全部活动"] + activity_list
        
        self.stat_activity_combo['values'] = activity_list
        
        self.exp_activity_combo['values'] = activity_list
    
    def refresh_all_combos(self):
        """刷新所有下拉框"""
        self.refresh_activity_combos()
    
    def submit_registration(self):
        """提交报名"""
        activity_selection = self.reg_activity_var.get()
        if not activity_selection:
            messagebox.showwarning("警告", "请选择活动")
            return
        
        activity_id = activity_selection.split(" - ")[0]
        
        student_id = self.reg_student_id.get().strip()
        student_name = self.reg_student_name.get().strip()
        student_class = self.reg_student_class.get().strip()
        contact = self.reg_contact.get().strip()
        
        if not all([student_id, student_name, student_class]):
            messagebox.showwarning("警告", "学号、姓名、班级为必填项")
            return
        
        result = self.registration_manager.register(
            activity_id=activity_id,
            student_id=student_id,
            student_name=student_name,
            student_class=student_class,
            contact=contact
        )
        
        if result["success"]:
            messagebox.showinfo("成功", f"🎉 {result['message']}")
            self.reg_student_id.delete(0, tk.END)
            self.reg_student_name.delete(0, tk.END)
            self.reg_student_class.delete(0, tk.END)
            self.reg_contact.delete(0, tk.END)
            self.refresh_activities_list()
            self.update_status(f"✓ 报名成功: {student_name} ({student_id})")
        else:
            messagebox.showerror("失败", f"❌ {result['message']}")
            self.update_status(f"✗ 报名失败: {result['message']}")
    
    def refresh_registrations_list_by_filter(self):
        """根据筛选刷新报名列表"""
        filter_selection = self.reg_filter_activity.get()
        if filter_selection and filter_selection != "全部活动":
            activity_id = filter_selection.split(" - ")[0]
            self.refresh_registrations_list(activity_id)
        else:
            self.refresh_registrations_list()
    
    def refresh_registrations_list(self, activity_id=None):
        """刷新报名列表"""
        for item in self.registrations_tree.get_children():
            self.registrations_tree.delete(item)
        
        if activity_id:
            registrations = self.registration_manager.get_activity_registrations(activity_id)
        else:
            registrations = self.registration_manager.registrations
        
        for reg in registrations:
            activity = self.activity_manager.get_activity(reg["activity_id"])
            act_name = activity["name"] if activity else "未知活动"
            
            self.registrations_tree.insert("", tk.END, values=(
                act_name,
                reg["student_id"],
                reg["student_name"],
                reg["student_class"],
                reg.get("contact", ""),
                reg["registered_at"]
            ))
        
        self.update_status(f"✓ 报名列表已刷新，共 {len(registrations)} 条记录")
    
    def show_all_registrations(self):
        """显示所有报名"""
        self.reg_filter_activity.set("")
        self.refresh_registrations_list()
    
    def check_in(self):
        """签到"""
        activity_selection = self.att_activity_var.get()
        if not activity_selection:
            messagebox.showwarning("警告", "请选择活动")
            return
        
        activity_id = activity_selection.split(" - ")[0]
        student_id = self.att_student_id.get().strip()
        
        if not student_id:
            messagebox.showwarning("警告", "请输入学号")
            return
        
        result = self.attendance_manager.check_in(activity_id, student_id)
        
        if result["success"]:
            messagebox.showinfo("成功", f"✅ {result['message']}\n\n时间: {result['time']}")
            self.att_student_id.delete(0, tk.END)
            self.refresh_activities_list()
            self.update_status(f"✓ 签到成功: 学号 {student_id}")
        else:
            messagebox.showerror("失败", f"❌ {result['message']}")
            self.update_status(f"✗ 签到失败: {result['message']}")
    
    def check_out(self):
        """签退"""
        activity_selection = self.att_activity_var.get()
        if not activity_selection:
            messagebox.showwarning("警告", "请选择活动")
            return
        
        activity_id = activity_selection.split(" - ")[0]
        student_id = self.att_student_id.get().strip()
        
        if not student_id:
            messagebox.showwarning("警告", "请输入学号")
            return
        
        result = self.attendance_manager.check_out(activity_id, student_id)
        
        if result["success"]:
            messagebox.showinfo("成功", f"👋 {result['message']}\n\n时间: {result['time']}")
            self.att_student_id.delete(0, tk.END)
            self.update_status(f"✓ 签退成功: 学号 {student_id}")
        else:
            messagebox.showerror("失败", f"❌ {result['message']}")
            self.update_status(f"✗ 签退失败: {result['message']}")
    
    def refresh_attendances_list_by_filter(self):
        """根据筛选刷新签到列表"""
        filter_selection = self.att_filter_activity.get()
        if filter_selection and filter_selection != "全部活动":
            activity_id = filter_selection.split(" - ")[0]
            self.refresh_attendances_list(activity_id)
        else:
            self.refresh_attendances_list()
    
    def refresh_attendances_list(self, activity_id=None):
        """刷新签到列表"""
        for item in self.attendances_tree.get_children():
            self.attendances_tree.delete(item)
        
        if activity_id:
            attendances = self.attendance_manager.get_activity_attendances(activity_id)
        else:
            attendances = self.attendance_manager.attendances
        
        for att in attendances:
            activity = self.activity_manager.get_activity(att["activity_id"])
            act_name = activity["name"] if activity else "未知活动"
            
            check_in_time = att.get("check_in_time", "")
            check_out_time = att.get("check_out_time", "")
            
            if check_out_time:
                status = "已签退"
                tag = "checked_out"
            elif check_in_time:
                status = "已签到"
                tag = "checked_in"
            else:
                status = "未签到"
                tag = "not_checked"
            
            self.attendances_tree.insert("", tk.END, values=(
                act_name,
                att["student_id"],
                att["student_name"],
                att["student_class"],
                check_in_time,
                check_out_time,
                status
            ), tags=(tag,))
        
        self.attendances_tree.tag_configure("checked_in", foreground='#2E7D32')
        self.attendances_tree.tag_configure("checked_out", foreground='#1565C0')
        self.attendances_tree.tag_configure("not_checked", foreground='#9E9E9E')
        
        self.update_status(f"✓ 签到列表已刷新，共 {len(attendances)} 条记录")
    
    def show_all_attendances(self):
        """显示所有签到"""
        self.att_filter_activity.set("")
        self.refresh_attendances_list()
    
    def refresh_statistics_combos(self):
        """刷新统计下拉框"""
        activities = self.activity_manager.get_all_activities()
        activity_list = [f"{a['id']} - {a['name']}" for a in activities]
        self.stat_activity_combo['values'] = activity_list
    
    def show_statistics(self):
        """显示统计信息"""
        activity_selection = self.stat_activity_combo.get()
        if not activity_selection:
            messagebox.showwarning("警告", "请选择活动")
            return
        
        activity_id = activity_selection.split(" - ")[0]
        
        classes = self.statistics_manager.get_all_classes(activity_id)
        class_list = ["全部班级"] + classes
        self.stat_class_combo['values'] = class_list
        
        selected_class = self.stat_class_combo.get()
        if selected_class == "全部班级" or not selected_class:
            class_filter = None
        else:
            class_filter = selected_class
        
        stats = self.statistics_manager.get_activity_statistics(activity_id)
        if not stats["success"]:
            messagebox.showerror("错误", stats["message"])
            return
        
        class_stats = self.statistics_manager.get_class_statistics(activity_id, class_filter)
        
        self.statistics_text.config(state=tk.NORMAL)
        self.statistics_text.delete(1.0, tk.END)
        
        if class_filter:
            filter_info = f"\n筛选条件: 班级 = {class_filter}"
        else:
            filter_info = ""
        
        result = f"""📊 统计报告

{'═'*60}

活动名称: {stats['activity_name']}
活动ID: {activity_id}{filter_info}

【总体统计】
{'─'*50}
  报名上限:    {stats['max_participants']} 人
  已报名:      {stats['registration_count']} 人
  已签到:      {stats['check_in_count']} 人
  签到率:      {stats['check_in_rate']}%

【筛选后统计】
{'─'*50}
  报名人数:    {class_stats['registration_count']} 人
  签到人数:    {class_stats['check_in_count']} 人
  签到率:      {class_stats['check_in_rate']}%

【参与班级列表】
{'─'*50}
"""
        
        if classes:
            for cls in classes:
                cls_stats = self.statistics_manager.get_class_statistics(activity_id, cls)
                result += f"\n  📚 {cls}:"
                result += f"  报名: {cls_stats['registration_count']} 人"
                result += f"  签到: {cls_stats['check_in_count']} 人"
                result += f"  签到率: {cls_stats['check_in_rate']}%"
        else:
            result += "\n  📭 暂无班级数据"
        
        result += f"\n\n{'═'*60}\n"
        result += f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        self.statistics_text.insert(tk.END, result)
        self.statistics_text.tag_add("title", "1.0", "1.10")
        self.statistics_text.tag_config("title", foreground="#4A90D9", font=('Microsoft YaHei', 14, 'bold'))
        self.statistics_text.config(state=tk.DISABLED)
        
        self.update_status("✓ 统计信息已更新")
    
    def refresh_export_combos(self):
        """刷新导出下拉框"""
        activities = self.activity_manager.get_all_activities()
        activity_list = [f"{a['id']} - {a['name']}" for a in activities]
        self.exp_activity_combo['values'] = activity_list
    
    def export_registrations(self):
        """导出报名表"""
        activity_selection = self.exp_activity_combo.get()
        if not activity_selection:
            messagebox.showwarning("警告", "请选择活动")
            return
        
        activity_id = activity_selection.split(" - ")[0]
        activity = self.activity_manager.get_activity(activity_id)
        
        default_name = f"报名表_{activity['name']}_{datetime.now().strftime('%Y%m%d')}.csv"
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        
        if not file_path:
            return
        
        result = self.export_manager.export_registrations(activity_id, file_path)
        
        if result["success"]:
            messagebox.showinfo("成功", f"{result['message']}\n文件: {file_path}")
            self.update_status(f"✓ 导出成功: {file_path}")
        else:
            messagebox.showerror("失败", result["message"])
    
    def export_attendances(self):
        """导出签到表"""
        activity_selection = self.exp_activity_combo.get()
        if not activity_selection:
            messagebox.showwarning("警告", "请选择活动")
            return
        
        activity_id = activity_selection.split(" - ")[0]
        activity = self.activity_manager.get_activity(activity_id)
        
        default_name = f"签到表_{activity['name']}_{datetime.now().strftime('%Y%m%d')}.csv"
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        
        if not file_path:
            return
        
        result = self.export_manager.export_attendances(activity_id, file_path)
        
        if result["success"]:
            messagebox.showinfo("成功", f"{result['message']}\n文件: {file_path}")
            self.update_status(f"✓ 导出成功: {file_path}")
        else:
            messagebox.showerror("失败", result["message"])
    
    def clear_all_data(self):
        """清空所有数据 - 简化为弹窗确认"""
        if not messagebox.askyesno("⚠️  确认清空数据", 
            "警告：此操作将删除所有活动、报名、签到数据！\n\n"
            "此操作不可撤销！\n\n"
            "确定要继续吗？"):
            return
        
        if not messagebox.askyesno("⚠️  最终确认", 
            "再次确认：您确定要清空所有数据吗？\n\n"
            "此操作将删除：\n"
            "  • 所有活动信息\n"
            "  • 所有报名记录\n"
            "  • 所有签到记录\n\n"
            "点击「是」将永久删除所有数据！"):
            return
        
        result = self.export_manager.clear_all_data(confirm=True)
        
        if result["success"]:
            messagebox.showinfo("成功", "所有数据已清空")
            self.refresh_activities_list()
            self.refresh_all_combos()
            self.update_status("✓ 所有数据已清空")
        else:
            messagebox.showerror("失败", result["message"])
    
    def refresh_log_display(self):
        """刷新日志显示"""
        log_file = "activity_sign.log"
        
        try:
            import os
            if not os.path.exists(log_file):
                self.log_text.config(state=tk.NORMAL)
                self.log_text.delete(1.0, tk.END)
                self.log_text.insert(tk.END, "日志文件不存在，暂无操作记录。")
                self.log_text.config(state=tk.DISABLED)
                return
            
            with open(log_file, "r", encoding="utf-8") as f:
                content = f.read()
            
            self.log_text.config(state=tk.NORMAL)
            self.log_text.delete(1.0, tk.END)
            self.log_text.insert(tk.END, content)
            self.log_text.see(tk.END)
            self.log_text.config(state=tk.DISABLED)
            
        except Exception as e:
            self.log_text.config(state=tk.NORMAL)
            self.log_text.delete(1.0, tk.END)
            self.log_text.insert(tk.END, f"读取日志失败: {str(e)}")
            self.log_text.config(state=tk.DISABLED)
    
    def open_log_file(self):
        """打开日志文件"""
        import subprocess
        import os
        
        log_file = os.path.abspath("activity_sign.log")
        
        if not os.path.exists(log_file):
            messagebox.showinfo("提示", "日志文件不存在")
            return
        
        try:
            subprocess.run(['open', log_file])
            self.update_status(f"✓ 已打开日志文件: {log_file}")
        except Exception as e:
            messagebox.showerror("错误", f"无法打开文件: {str(e)}")
    
    def update_status(self, message):
        """更新状态栏"""
        self.status_var.set(message)
        log_operation("状态更新", message, "DEBUG")
