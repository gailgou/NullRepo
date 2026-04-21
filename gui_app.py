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
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        # 初始化管理器
        self.activity_manager = ActivityManager()
        self.registration_manager = RegistrationManager(self.activity_manager)
        self.attendance_manager = AttendanceManager(self.activity_manager, self.registration_manager)
        self.statistics_manager = StatisticsManager(
            self.activity_manager, self.registration_manager, self.attendance_manager
        )
        self.export_manager = ExportManager(
            self.activity_manager, self.registration_manager, self.attendance_manager
        )
        
        # 创建界面
        self.create_widgets()
        
        # 刷新活动列表
        self.refresh_activities_list()
        
        log_operation("系统启动", "活动报名签到系统已启动")
    
    def create_widgets(self):
        """创建界面组件"""
        # 创建主框架
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建标签页
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # 创建各个标签页
        self.create_activities_tab()
        self.create_registration_tab()
        self.create_attendance_tab()
        self.create_statistics_tab()
        self.create_export_tab()
        
        # 刷新所有活动下拉框
        self.refresh_activity_combos()
        
        # 状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def create_activities_tab(self):
        """创建活动管理标签页"""
        activities_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(activities_frame, text="活动管理")
        
        # 左侧：活动列表
        list_frame = ttk.LabelFrame(activities_frame, text="活动列表", padding="10")
        list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # 活动列表Treeview
        columns = ("ID", "名称", "状态", "报名/上限", "开始时间", "结束时间")
        self.activities_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.activities_tree.heading(col, text=col)
            self.activities_tree.column(col, width=100 if col == "ID" else 150)
        
        self.activities_tree.pack(fill=tk.BOTH, expand=True)
        self.activities_tree.bind("<<TreeviewSelect>>", self.on_activity_select)
        
        # 活动操作按钮
        btn_frame = ttk.Frame(list_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(btn_frame, text="创建活动", command=self.create_activity_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="编辑活动", command=self.edit_activity_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="关闭活动", command=self.close_activity).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="刷新列表", command=self.refresh_activities_list).pack(side=tk.LEFT, padx=5)
        
        # 右侧：活动详情
        detail_frame = ttk.LabelFrame(activities_frame, text="活动详情", padding="10")
        detail_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 活动详情显示
        self.activity_detail_text = tk.Text(detail_frame, wrap=tk.WORD, font=("Arial", 10))
        self.activity_detail_text.pack(fill=tk.BOTH, expand=True)
        self.activity_detail_text.config(state=tk.DISABLED)
    
    def create_registration_tab(self):
        """创建报名标签页"""
        registration_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(registration_frame, text="报名管理")
        
        # 上部分：报名表单
        form_frame = ttk.LabelFrame(registration_frame, text="学生报名", padding="10")
        form_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 活动选择
        ttk.Label(form_frame, text="选择活动:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.reg_activity_var = tk.StringVar()
        self.reg_activity_combo = ttk.Combobox(form_frame, textvariable=self.reg_activity_var, width=40)
        self.reg_activity_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=5)
        
        # 学号
        ttk.Label(form_frame, text="学号:").grid(row=0, column=2, sticky=tk.W, pady=5, padx=(20, 0))
        self.reg_student_id = ttk.Entry(form_frame, width=20)
        self.reg_student_id.grid(row=0, column=3, sticky=tk.W, pady=5, padx=5)
        
        # 姓名
        ttk.Label(form_frame, text="姓名:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.reg_student_name = ttk.Entry(form_frame, width=20)
        self.reg_student_name.grid(row=1, column=1, sticky=tk.W, pady=5, padx=5)
        
        # 班级
        ttk.Label(form_frame, text="班级:").grid(row=1, column=2, sticky=tk.W, pady=5, padx=(20, 0))
        self.reg_student_class = ttk.Entry(form_frame, width=20)
        self.reg_student_class.grid(row=1, column=3, sticky=tk.W, pady=5, padx=5)
        
        # 联系方式
        ttk.Label(form_frame, text="联系方式:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.reg_contact = ttk.Entry(form_frame, width=40)
        self.reg_contact.grid(row=2, column=1, columnspan=3, sticky=tk.W, pady=5, padx=5)
        
        # 报名按钮
        ttk.Button(form_frame, text="提交报名", command=self.submit_registration).grid(row=3, column=0, columnspan=4, pady=10)
        
        # 下部分：报名列表
        list_frame = ttk.LabelFrame(registration_frame, text="报名列表", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # 筛选活动
        filter_frame = ttk.Frame(list_frame)
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(filter_frame, text="筛选活动:").pack(side=tk.LEFT)
        self.reg_filter_activity = ttk.Combobox(filter_frame, width=40)
        self.reg_filter_activity.pack(side=tk.LEFT, padx=10)
        ttk.Button(filter_frame, text="刷新", command=self.refresh_registrations_list).pack(side=tk.LEFT)
        ttk.Button(filter_frame, text="显示全部", command=self.show_all_registrations).pack(side=tk.LEFT, padx=10)
        
        # 报名列表Treeview
        columns = ("活动名称", "学号", "姓名", "班级", "联系方式", "报名时间")
        self.registrations_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)
        
        for col in columns:
            self.registrations_tree.heading(col, text=col)
            self.registrations_tree.column(col, width=120)
        
        self.registrations_tree.pack(fill=tk.BOTH, expand=True)
    
    def create_attendance_tab(self):
        """创建签到标签页"""
        attendance_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(attendance_frame, text="签到管理")
        
        # 上部分：签到/签退操作
        action_frame = ttk.LabelFrame(attendance_frame, text="签到/签退操作", padding="10")
        action_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 活动选择
        ttk.Label(action_frame, text="选择活动:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.att_activity_var = tk.StringVar()
        self.att_activity_combo = ttk.Combobox(action_frame, textvariable=self.att_activity_var, width=40)
        self.att_activity_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=5)
        
        # 学号
        ttk.Label(action_frame, text="学号:").grid(row=0, column=2, sticky=tk.W, pady=5, padx=(20, 0))
        self.att_student_id = ttk.Entry(action_frame, width=20)
        self.att_student_id.grid(row=0, column=3, sticky=tk.W, pady=5, padx=5)
        
        # 签到/签退按钮
        btn_frame2 = ttk.Frame(action_frame)
        btn_frame2.grid(row=1, column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame2, text="签到", command=self.check_in).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame2, text="签退", command=self.check_out).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame2, text="刷新活动列表", command=self.refresh_activity_combos).pack(side=tk.LEFT, padx=10)
        
        # 下部分：签到列表
        list_frame2 = ttk.LabelFrame(attendance_frame, text="签到列表", padding="10")
        list_frame2.pack(fill=tk.BOTH, expand=True)
        
        # 筛选活动
        filter_frame2 = ttk.Frame(list_frame2)
        filter_frame2.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(filter_frame2, text="筛选活动:").pack(side=tk.LEFT)
        self.att_filter_activity = ttk.Combobox(filter_frame2, width=40)
        self.att_filter_activity.pack(side=tk.LEFT, padx=10)
        ttk.Button(filter_frame2, text="刷新", command=self.refresh_attendances_list).pack(side=tk.LEFT)
        ttk.Button(filter_frame2, text="显示全部", command=self.show_all_attendances).pack(side=tk.LEFT, padx=10)
        
        # 签到列表Treeview
        columns = ("活动名称", "学号", "姓名", "班级", "签到时间", "签退时间", "状态")
        self.attendances_tree = ttk.Treeview(list_frame2, columns=columns, show="headings", height=10)
        
        for col in columns:
            self.attendances_tree.heading(col, text=col)
            self.attendances_tree.column(col, width=120)
        
        self.attendances_tree.pack(fill=tk.BOTH, expand=True)
    
    def create_statistics_tab(self):
        """创建统计标签页"""
        statistics_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(statistics_frame, text="统计分析")
        
        # 活动选择
        select_frame = ttk.LabelFrame(statistics_frame, text="选择活动", padding="10")
        select_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(select_frame, text="活动:").pack(side=tk.LEFT)
        self.stat_activity_combo = ttk.Combobox(select_frame, width=50)
        self.stat_activity_combo.pack(side=tk.LEFT, padx=10)
        
        # 班级筛选
        ttk.Label(select_frame, text="班级筛选:").pack(side=tk.LEFT, padx=(20, 0))
        self.stat_class_combo = ttk.Combobox(select_frame, width=30)
        self.stat_class_combo.pack(side=tk.LEFT, padx=10)
        self.stat_class_combo.bind("<<ComboboxSelected>>", self.on_class_filter_change)
        
        ttk.Button(select_frame, text="查看统计", command=self.show_statistics).pack(side=tk.LEFT, padx=10)
        ttk.Button(select_frame, text="刷新", command=self.refresh_statistics_combos).pack(side=tk.LEFT, padx=5)
        
        # 统计结果显示
        result_frame = ttk.LabelFrame(statistics_frame, text="统计结果", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        self.statistics_text = tk.Text(result_frame, wrap=tk.WORD, font=("Arial", 12))
        self.statistics_text.pack(fill=tk.BOTH, expand=True)
        self.statistics_text.config(state=tk.DISABLED)
    
    def create_export_tab(self):
        """创建导出标签页"""
        export_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(export_frame, text="数据导出")
        
        # 导出区域
        export_section = ttk.LabelFrame(export_frame, text="导出数据", padding="10")
        export_section.pack(fill=tk.X, pady=(0, 20))
        
        # 活动选择
        ttk.Label(export_section, text="选择活动:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.exp_activity_combo = ttk.Combobox(export_section, width=50)
        self.exp_activity_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=10)
        
        # 导出按钮
        btn_frame3 = ttk.Frame(export_section)
        btn_frame3.grid(row=1, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame3, text="导出报名表", command=self.export_registrations).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame3, text="导出签到表", command=self.export_attendances).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame3, text="刷新活动列表", command=self.refresh_export_combos).pack(side=tk.LEFT, padx=10)
        
        # 清空数据区域
        clear_section = ttk.LabelFrame(export_frame, text="清空数据（危险操作）", padding="10")
        clear_section.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(clear_section, text="警告：此操作将清空所有活动、报名、签到数据！", foreground="red").pack(pady=10)
        
        self.clear_confirm_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(clear_section, text="我确认要清空所有数据（需勾选两次）", variable=self.clear_confirm_var, command=self.on_clear_confirm_change).pack(pady=5)
        
        self.clear_confirm_var2 = tk.BooleanVar(value=False)
        self.clear_confirm_check2 = ttk.Checkbutton(clear_section, text="再次确认：数据清空后不可恢复", variable=self.clear_confirm_var2, state=tk.DISABLED, command=self.on_clear_confirm_change)
        self.clear_confirm_check2.pack(pady=5)
        
        self.clear_button = ttk.Button(clear_section, text="清空所有数据", command=self.clear_all_data, state=tk.DISABLED)
        self.clear_button.pack(pady=10)
        
        # 日志区域
        log_section = ttk.LabelFrame(export_frame, text="操作日志", padding="10")
        log_section.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = tk.Text(log_section, wrap=tk.WORD, font=("Courier", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        btn_frame4 = ttk.Frame(log_section)
        btn_frame4.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(btn_frame4, text="刷新日志", command=self.refresh_log_display).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame4, text="打开日志文件", command=self.open_log_file).pack(side=tk.LEFT, padx=5)
    
    # ========== 辅助方法 ==========
    
    def refresh_activities_list(self):
        """刷新活动列表"""
        # 清空现有数据
        for item in self.activities_tree.get_children():
            self.activities_tree.delete(item)
        
        activities = self.activity_manager.get_all_activities()
        
        for activity in activities:
            reg_count = self.registration_manager.get_registration_count(activity["id"])
            status_text = "进行中" if activity["status"] == "active" else "已关闭"
            count_text = f"{reg_count}/{activity['max_participants']}"
            
            self.activities_tree.insert("", tk.END, values=(
                activity["id"],
                activity["name"],
                status_text,
                count_text,
                activity["start_time"],
                activity["end_time"]
            ))
        
        self.update_status("活动列表已刷新")
    
    def on_activity_select(self, event):
        """活动选择事件"""
        selection = self.activities_tree.selection()
        if not selection:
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
        
        detail = f"""活动详情
{'='*50}

活动ID: {activity['id']}
活动名称: {activity['name']}
活动状态: {'进行中' if activity['status'] == 'active' else '已关闭'}
活动地点: {activity.get('location', '未设置')}

活动描述:
{activity['description']}

人数设置:
  报名上限: {activity['max_participants']} 人
  已报名: {reg_count} 人
  剩余名额: {activity['max_participants'] - reg_count} 人

时间信息:
  开始时间: {activity['start_time']}
  结束时间: {activity['end_time']}
  创建时间: {activity['created_at']}
  更新时间: {activity['updated_at']}

签到统计:
  已签到: {check_in_count} 人
"""
        
        self.activity_detail_text.insert(tk.END, detail)
        self.activity_detail_text.config(state=tk.DISABLED)
    
    def create_activity_dialog(self):
        """创建活动对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("创建新活动")
        dialog.geometry("500x450")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 表单字段
        ttk.Label(dialog, text="活动名称:").pack(anchor=tk.W, padx=20, pady=(20, 5))
        name_entry = ttk.Entry(dialog, width=50)
        name_entry.pack(padx=20)
        
        ttk.Label(dialog, text="活动描述:").pack(anchor=tk.W, padx=20, pady=(10, 5))
        desc_text = tk.Text(dialog, width=50, height=5)
        desc_text.pack(padx=20)
        
        ttk.Label(dialog, text="活动地点:").pack(anchor=tk.W, padx=20, pady=(10, 5))
        location_entry = ttk.Entry(dialog, width=50)
        location_entry.pack(padx=20)
        
        ttk.Label(dialog, text="人数上限:").pack(anchor=tk.W, padx=20, pady=(10, 5))
        max_entry = ttk.Entry(dialog, width=20)
        max_entry.insert(0, "100")
        max_entry.pack(padx=20, anchor=tk.W)
        
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        ttk.Label(dialog, text="开始时间 (格式: YYYY-MM-DD HH:MM):").pack(anchor=tk.W, padx=20, pady=(10, 5))
        start_entry = ttk.Entry(dialog, width=30)
        start_entry.insert(0, current_time)
        start_entry.pack(padx=20, anchor=tk.W)
        
        ttk.Label(dialog, text="结束时间 (格式: YYYY-MM-DD HH:MM):").pack(anchor=tk.W, padx=20, pady=(10, 5))
        end_entry = ttk.Entry(dialog, width=30)
        end_entry.insert(0, current_time.replace(current_time.split()[1], "23:59"))
        end_entry.pack(padx=20, anchor=tk.W)
        
        def save_activity():
            name = name_entry.get().strip()
            desc = desc_text.get(1.0, tk.END).strip()
            location = location_entry.get().strip()
            max_str = max_entry.get().strip()
            start_str = start_entry.get().strip()
            end_str = end_entry.get().strip()
            
            if not name:
                messagebox.showerror("错误", "活动名称不能为空")
                return
            
            try:
                max_participants = int(max_str)
                if max_participants <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("错误", "人数上限必须是正整数")
                return
            
            try:
                start_time = datetime.strptime(start_str, "%Y-%m-%d %H:%M")
                end_time = datetime.strptime(end_str, "%Y-%m-%d %H:%M")
            except ValueError:
                messagebox.showerror("错误", "时间格式错误，请使用 YYYY-MM-DD HH:MM 格式")
                return
            
            if start_time >= end_time:
                messagebox.showerror("错误", "开始时间必须早于结束时间")
                return
            
            self.activity_manager.create_activity(
                name=name,
                description=desc,
                max_participants=max_participants,
                start_time=start_time.strftime("%Y-%m-%d %H:%M:%S"),
                end_time=end_time.strftime("%Y-%m-%d %H:%M:%S"),
                location=location
            )
            
            messagebox.showinfo("成功", "活动创建成功")
            dialog.destroy()
            self.refresh_activities_list()
            self.refresh_all_combos()
        
        ttk.Button(dialog, text="创建", command=save_activity).pack(pady=20)
    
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
        dialog.title("编辑活动")
        dialog.geometry("500x450")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 表单字段
        ttk.Label(dialog, text="活动名称:").pack(anchor=tk.W, padx=20, pady=(20, 5))
        name_entry = ttk.Entry(dialog, width=50)
        name_entry.insert(0, activity["name"])
        name_entry.pack(padx=20)
        
        ttk.Label(dialog, text="活动描述:").pack(anchor=tk.W, padx=20, pady=(10, 5))
        desc_text = tk.Text(dialog, width=50, height=5)
        desc_text.insert(tk.END, activity.get("description", ""))
        desc_text.pack(padx=20)
        
        ttk.Label(dialog, text="活动地点:").pack(anchor=tk.W, padx=20, pady=(10, 5))
        location_entry = ttk.Entry(dialog, width=50)
        location_entry.insert(0, activity.get("location", ""))
        location_entry.pack(padx=20)
        
        ttk.Label(dialog, text="人数上限:").pack(anchor=tk.W, padx=20, pady=(10, 5))
        max_entry = ttk.Entry(dialog, width=20)
        max_entry.insert(0, str(activity["max_participants"]))
        max_entry.pack(padx=20, anchor=tk.W)
        
        ttk.Label(dialog, text="开始时间 (格式: YYYY-MM-DD HH:MM):").pack(anchor=tk.W, padx=20, pady=(10, 5))
        start_entry = ttk.Entry(dialog, width=30)
        start_entry.insert(0, activity["start_time"][:16])
        start_entry.pack(padx=20, anchor=tk.W)
        
        ttk.Label(dialog, text="结束时间 (格式: YYYY-MM-DD HH:MM):").pack(anchor=tk.W, padx=20, pady=(10, 5))
        end_entry = ttk.Entry(dialog, width=30)
        end_entry.insert(0, activity["end_time"][:16])
        end_entry.pack(padx=20, anchor=tk.W)
        
        ttk.Label(dialog, text="活动状态:").pack(anchor=tk.W, padx=20, pady=(10, 5))
        status_var = tk.StringVar(value=activity["status"])
        status_frame = ttk.Frame(dialog)
        status_frame.pack(padx=20, anchor=tk.W)
        ttk.Radiobutton(status_frame, text="进行中", value="active", variable=status_var).pack(side=tk.LEFT)
        ttk.Radiobutton(status_frame, text="已关闭", value="closed", variable=status_var).pack(side=tk.LEFT, padx=20)
        
        def save_changes():
            name = name_entry.get().strip()
            desc = desc_text.get(1.0, tk.END).strip()
            location = location_entry.get().strip()
            max_str = max_entry.get().strip()
            start_str = start_entry.get().strip()
            end_str = end_entry.get().strip()
            status = status_var.get()
            
            if not name:
                messagebox.showerror("错误", "活动名称不能为空")
                return
            
            try:
                max_participants = int(max_str)
                if max_participants <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("错误", "人数上限必须是正整数")
                return
            
            try:
                start_time = datetime.strptime(start_str, "%Y-%m-%d %H:%M")
                end_time = datetime.strptime(end_str, "%Y-%m-%d %H:%M")
            except ValueError:
                messagebox.showerror("错误", "时间格式错误，请使用 YYYY-MM-DD HH:MM 格式")
                return
            
            if start_time >= end_time:
                messagebox.showerror("错误", "开始时间必须早于结束时间")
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
            
            messagebox.showinfo("成功", "活动更新成功")
            dialog.destroy()
            self.refresh_activities_list()
        
        ttk.Button(dialog, text="保存", command=save_changes).pack(pady=20)
    
    def close_activity(self):
        """关闭活动"""
        selection = self.activities_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择要关闭的活动")
            return
        
        item = self.activities_tree.item(selection[0])
        activity_id = item["values"][0]
        activity_name = item["values"][1]
        
        if messagebox.askyesno("确认", f"确定要关闭活动 \"{activity_name}\" 吗？\n关闭后将无法继续报名。"):
            if self.activity_manager.close_activity(activity_id):
                messagebox.showinfo("成功", "活动已关闭")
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
        
        # 更新报名活动选择
        self.reg_activity_combo['values'] = active_list
        self.reg_filter_activity['values'] = activity_list
        
        # 更新签到活动选择
        self.att_activity_combo['values'] = active_list
        self.att_filter_activity['values'] = activity_list
        
        # 更新统计活动选择
        self.stat_activity_combo['values'] = activity_list
        
        # 更新导出活动选择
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
            messagebox.showinfo("成功", result["message"])
            # 清空表单
            self.reg_student_id.delete(0, tk.END)
            self.reg_student_name.delete(0, tk.END)
            self.reg_student_class.delete(0, tk.END)
            self.reg_contact.delete(0, tk.END)
            self.refresh_activities_list()
            self.update_status(f"报名成功: {student_name} ({student_id})")
        else:
            messagebox.showerror("失败", result["message"])
            self.update_status(f"报名失败: {result['message']}")
    
    def refresh_registrations_list(self, activity_id=None):
        """刷新报名列表"""
        for item in self.registrations_tree.get_children():
            self.registrations_tree.delete(item)
        
        if activity_id:
            registrations = self.registration_manager.get_activity_registrations(activity_id)
            activity = self.activity_manager.get_activity(activity_id)
            activity_name = activity["name"] if activity else "未知活动"
        else:
            # 显示所有报名
            registrations = self.registration_manager.registrations
            activity_name = "全部活动"
        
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
        
        self.update_status(f"报名列表已刷新，共 {len(registrations)} 条记录")
    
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
            messagebox.showinfo("成功", f"{result['message']}\n时间: {result['time']}")
            self.att_student_id.delete(0, tk.END)
            self.refresh_activities_list()
            self.update_status(f"签到成功: 学号 {student_id}")
        else:
            messagebox.showerror("失败", result["message"])
            self.update_status(f"签到失败: {result['message']}")
    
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
            messagebox.showinfo("成功", f"{result['message']}\n时间: {result['time']}")
            self.att_student_id.delete(0, tk.END)
            self.update_status(f"签退成功: 学号 {student_id}")
        else:
            messagebox.showerror("失败", result["message"])
            self.update_status(f"签退失败: {result['message']}")
    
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
            elif check_in_time:
                status = "已签到"
            else:
                status = "未签到"
            
            self.attendances_tree.insert("", tk.END, values=(
                act_name,
                att["student_id"],
                att["student_name"],
                att["student_class"],
                check_in_time,
                check_out_time,
                status
            ))
        
        self.update_status(f"签到列表已刷新，共 {len(attendances)} 条记录")
    
    def show_all_attendances(self):
        """显示所有签到"""
        self.att_filter_activity.set("")
        self.refresh_attendances_list()
    
    def refresh_statistics_combos(self):
        """刷新统计下拉框"""
        activities = self.activity_manager.get_all_activities()
        activity_list = [f"{a['id']} - {a['name']}" for a in activities]
        self.stat_activity_combo['values'] = activity_list
    
    def on_class_filter_change(self, event):
        """班级筛选变化"""
        self.show_statistics()
    
    def show_statistics(self):
        """显示统计信息"""
        activity_selection = self.stat_activity_combo.get()
        if not activity_selection:
            messagebox.showwarning("警告", "请选择活动")
            return
        
        activity_id = activity_selection.split(" - ")[0]
        
        # 更新班级列表
        classes = self.statistics_manager.get_all_classes(activity_id)
        class_list = ["全部班级"] + classes
        self.stat_class_combo['values'] = class_list
        
        selected_class = self.stat_class_combo.get()
        if selected_class == "全部班级" or not selected_class:
            class_filter = None
        else:
            class_filter = selected_class
        
        # 获取统计信息
        stats = self.statistics_manager.get_activity_statistics(activity_id)
        if not stats["success"]:
            messagebox.showerror("错误", stats["message"])
            return
        
        # 获取班级筛选的统计
        class_stats = self.statistics_manager.get_class_statistics(activity_id, class_filter)
        
        self.statistics_text.config(state=tk.NORMAL)
        self.statistics_text.delete(1.0, tk.END)
        
        if class_filter:
            filter_info = f"\n筛选条件: 班级 = {class_filter}"
        else:
            filter_info = ""
        
        result = f"""统计报告
{'='*60}

活动名称: {stats['activity_name']}
活动ID: {activity_id}{filter_info}

【总体统计】
{'─'*40}
报名上限:    {stats['max_participants']} 人
已报名:      {stats['registration_count']} 人
已签到:      {stats['check_in_count']} 人
签到率:      {stats['check_in_rate']}%

【筛选后统计】
{'─'*40}
报名人数:    {class_stats['registration_count']} 人
签到人数:    {class_stats['check_in_count']} 人
签到率:      {class_stats['check_in_rate']}%

【参与班级列表】
{'─'*40}
"""
        
        if classes:
            for cls in classes:
                cls_stats = self.statistics_manager.get_class_statistics(activity_id, cls)
                result += f"\n  {cls}:"
                result += f" 报名: {cls_stats['registration_count']} 人"
                result += f" 签到: {cls_stats['check_in_count']} 人"
                result += f" 签到率: {cls_stats['check_in_rate']}%"
        else:
            result += "\n  暂无班级数据"
        
        result += f"\n\n{'='*60}\n"
        result += f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        self.statistics_text.insert(tk.END, result)
        self.statistics_text.config(state=tk.DISABLED)
        
        self.update_status("统计信息已更新")
    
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
        
        # 弹出保存对话框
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
            self.update_status(f"导出成功: {file_path}")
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
        
        # 弹出保存对话框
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
            self.update_status(f"导出成功: {file_path}")
        else:
            messagebox.showerror("失败", result["message"])
    
    def on_clear_confirm_change(self):
        """清空确认变化"""
        if self.clear_confirm_var.get():
            self.clear_confirm_check2.config(state=tk.NORMAL)
            # 检查第二个确认框是否也勾选了
            if self.clear_confirm_var2.get():
                self.clear_button.config(state=tk.NORMAL)
            else:
                self.clear_button.config(state=tk.DISABLED)
        else:
            self.clear_confirm_var2.set(False)
            self.clear_confirm_check2.config(state=tk.DISABLED)
            self.clear_button.config(state=tk.DISABLED)
    
    def clear_all_data(self):
        """清空所有数据"""
        # 检查双重确认
        if not self.clear_confirm_var.get() or not self.clear_confirm_var2.get():
            messagebox.showwarning("警告", "请先勾选两个确认选项")
            return
        
        # 最终确认
        if not messagebox.askyesno("最终确认", 
            "警告：此操作将删除所有活动、报名、签到数据！\n"
            "此操作不可撤销！\n\n"
            "确定要继续吗？"):
            return
        
        result = self.export_manager.clear_all_data(confirm=True)
        
        if result["success"]:
            messagebox.showinfo("成功", result["message"])
            # 重置确认选项
            self.clear_confirm_var.set(False)
            self.clear_confirm_var2.set(False)
            self.clear_confirm_check2.config(state=tk.DISABLED)
            self.clear_button.config(state=tk.DISABLED)
            # 刷新所有数据
            self.refresh_activities_list()
            self.refresh_all_combos()
            self.update_status("所有数据已清空")
        else:
            messagebox.showerror("失败", result["message"])
    
    def refresh_log_display(self):
        """刷新日志显示"""
        log_file = "activity_sign.log"
        
        try:
            if not __import__('os').path.exists(log_file):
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
            # macOS 打开文件
            subprocess.run(['open', log_file])
            self.update_status(f"已打开日志文件: {log_file}")
        except Exception as e:
            messagebox.showerror("错误", f"无法打开文件: {str(e)}")
    
    def update_status(self, message):
        """更新状态栏"""
        self.status_var.set(message)
        # 同时记录到日志
        log_operation("状态更新", message, "DEBUG")
