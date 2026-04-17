import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from typing import List, Optional
from models import Task, TimeBlock
from task_manager import TaskManager
from scheduler import Scheduler
from statistics import Statistics


class AutoScheduleApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("自动排班助手")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)
        
        self.task_manager = TaskManager()
        self.scheduler = Scheduler(self.task_manager)
        self.statistics = Statistics(self.scheduler)
        
        self.selected_task_id: Optional[str] = None
        self.selected_block_index: Optional[int] = None
        
        self._setup_styles()
        self._create_widgets()
        self._refresh_all()
    
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Title.TLabel', font=('Microsoft YaHei', 14, 'bold'))
        style.configure('Header.TLabel', font=('Microsoft YaHei', 11, 'bold'))
        style.configure('Info.TLabel', font=('Microsoft YaHei', 10))
        style.configure('Completed.TLabel', foreground='#228B22')
        style.configure('Rest.TLabel', foreground='#4169E1')
        style.configure('Priority.High.TLabel', foreground='#DC143C')
        style.configure('Priority.Medium.TLabel', foreground='#FF8C00')
        style.configure('Priority.Low.TLabel', foreground='#32CD32')
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=2)
        main_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=0)
        
        left_frame = ttk.Frame(main_frame)
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(1, weight=1)
        
        right_frame = ttk.Frame(main_frame)
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)
        right_frame.rowconfigure(1, weight=1)
        
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self._create_add_task_panel(left_frame)
        self._create_task_list_panel(left_frame)
        self._create_schedule_panel(right_frame)
        self._create_statistics_panel(right_frame)
        self._create_bottom_buttons(bottom_frame)
    
    def _create_add_task_panel(self, parent):
        add_frame = ttk.LabelFrame(parent, text="添加任务", padding="10")
        add_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        add_frame.columnconfigure(1, weight=1)
        
        ttk.Label(add_frame, text="任务名称:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.name_entry = ttk.Entry(add_frame)
        self.name_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=2)
        
        ttk.Label(add_frame, text="预估时长 (小时):").grid(row=1, column=0, sticky=tk.W, pady=2)
        duration_frame = ttk.Frame(add_frame)
        duration_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=2)
        
        self.duration_var = tk.StringVar(value="1.0")
        self.duration_spinbox = ttk.Spinbox(
            duration_frame, from_=0.5, to=8.0, increment=0.5,
            textvariable=self.duration_var, width=10
        )
        self.duration_spinbox.pack(side=tk.LEFT)
        ttk.Label(duration_frame, text="小时").pack(side=tk.LEFT, padx=(5, 0))
        
        ttk.Label(add_frame, text="优先级:").grid(row=2, column=0, sticky=tk.W, pady=2)
        priority_frame = ttk.Frame(add_frame)
        priority_frame.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=2)
        
        self.priority_var = tk.IntVar(value=3)
        priorities = [
            ("P0 (最高)", 5),
            ("P1 (高)", 4),
            ("P2 (中)", 3),
            ("P3 (低)", 2),
            ("P4 (最低)", 1)
        ]
        
        for i, (text, value) in enumerate(priorities):
            rb = ttk.Radiobutton(
                priority_frame, text=text, value=value,
                variable=self.priority_var
            )
            rb.pack(side=tk.LEFT, padx=(0, 10))
        
        add_btn = ttk.Button(add_frame, text="添加任务", command=self._add_task)
        add_btn.grid(row=3, column=0, columnspan=2, pady=(10, 0))
    
    def _create_task_list_panel(self, parent):
        list_frame = ttk.LabelFrame(parent, text="今日任务列表", padding="5")
        list_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        columns = ("name", "duration", "priority", "status")
        self.task_tree = ttk.Treeview(
            list_frame, columns=columns, show="headings", height=10
        )
        
        self.task_tree.heading("name", text="任务名称")
        self.task_tree.heading("duration", text="预估时长")
        self.task_tree.heading("priority", text="优先级")
        self.task_tree.heading("status", text="状态")
        
        self.task_tree.column("name", width=150)
        self.task_tree.column("duration", width=80, anchor=tk.CENTER)
        self.task_tree.column("priority", width=80, anchor=tk.CENTER)
        self.task_tree.column("status", width=80, anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.task_tree.yview)
        self.task_tree.configure(yscrollcommand=scrollbar.set)
        
        self.task_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        btn_frame = ttk.Frame(list_frame)
        btn_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(btn_frame, text="删除选中任务", command=self._delete_task).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="清空今日任务", command=self._clear_tasks).pack(side=tk.LEFT)
        
        self.task_tree.bind('<<TreeviewSelect>>', self._on_task_select)
    
    def _create_schedule_panel(self, parent):
        schedule_frame = ttk.LabelFrame(parent, text="今日排班 (9:00-12:00, 13:00-18:00)", padding="5")
        schedule_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 5))
        schedule_frame.columnconfigure(0, weight=1)
        schedule_frame.rowconfigure(0, weight=1)
        
        columns = ("time", "content", "duration", "status")
        self.schedule_tree = ttk.Treeview(
            schedule_frame, columns=columns, show="headings", height=8
        )
        
        self.schedule_tree.heading("time", text="时间段")
        self.schedule_tree.heading("content", text="内容")
        self.schedule_tree.heading("duration", text="时长")
        self.schedule_tree.heading("status", text="状态")
        
        self.schedule_tree.column("time", width=120, anchor=tk.CENTER)
        self.schedule_tree.column("content", width=200)
        self.schedule_tree.column("duration", width=80, anchor=tk.CENTER)
        self.schedule_tree.column("status", width=80, anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(schedule_frame, orient=tk.VERTICAL, command=self.schedule_tree.yview)
        self.schedule_tree.configure(yscrollcommand=scrollbar.set)
        
        self.schedule_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        btn_frame = ttk.Frame(schedule_frame)
        btn_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(btn_frame, text="重新排班", command=self._reschedule).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="标记完成", command=self._mark_block_completed).pack(side=tk.LEFT)
        
        self.schedule_tree.bind('<<TreeviewSelect>>', self._on_block_select)
    
    def _create_statistics_panel(self, parent):
        stats_frame = ttk.LabelFrame(parent, text="今日统计", padding="10")
        stats_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 0))
        
        self.stats_text = tk.Text(stats_frame, height=6, wrap=tk.WORD, font=('Microsoft YaHei', 10))
        self.stats_text.pack(fill=tk.BOTH, expand=True)
    
    def _create_bottom_buttons(self, parent):
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="刷新数据", command=self._refresh_all).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(btn_frame, text="退出", command=self.root.quit).pack(side=tk.RIGHT)
    
    def _add_task(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("警告", "请输入任务名称")
            return
        
        try:
            duration = float(self.duration_var.get())
            if duration <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("警告", "请输入有效的预估时长")
            return
        
        priority = self.priority_var.get()
        
        try:
            task = self.task_manager.add_task(name, duration, priority)
            messagebox.showinfo("成功", f"任务 '{name}' 添加成功！")
            
            self.name_entry.delete(0, tk.END)
            self.duration_var.set("1.0")
            self.priority_var.set(3)
            
            self._refresh_all()
        except ValueError as e:
            messagebox.showerror("错误", str(e))
    
    def _delete_task(self):
        if self.selected_task_id:
            task = self.task_manager.get_task(self.selected_task_id)
            if task:
                if messagebox.askyesno("确认", f"确定要删除任务 '{task.name}' 吗？"):
                    self.task_manager.remove_task(self.selected_task_id)
                    self.selected_task_id = None
                    self._refresh_all()
        else:
            messagebox.showwarning("警告", "请先选择一个任务")
    
    def _clear_tasks(self):
        if self.task_manager.get_all_tasks():
            if messagebox.askyesno("确认", "确定要清空今日所有任务吗？"):
                self.task_manager.clear_today_tasks()
                self.selected_task_id = None
                self._refresh_all()
        else:
            messagebox.showinfo("提示", "今日没有任务")
    
    def _reschedule(self):
        self.scheduler.generate_schedule()
        self._refresh_schedule()
        self._refresh_statistics()
        messagebox.showinfo("成功", "排班已重新生成！")
    
    def _mark_block_completed(self):
        if self.selected_block_index is not None:
            if self.scheduler.mark_block_completed(self.selected_block_index):
                self._refresh_all()
                messagebox.showinfo("成功", "任务已标记为完成！")
            else:
                messagebox.showwarning("警告", "无法标记休息时间为完成")
        else:
            messagebox.showwarning("警告", "请先选择一个时间块")
    
    def _on_task_select(self, event):
        selection = self.task_tree.selection()
        if selection:
            item = selection[0]
            self.selected_task_id = self.task_tree.item(item, "values")[4] if len(self.task_tree.item(item, "values")) > 4 else None
    
    def _on_block_select(self, event):
        selection = self.schedule_tree.selection()
        if selection:
            item = selection[0]
            values = self.schedule_tree.item(item, "values")
            if len(values) > 4:
                self.selected_block_index = int(values[4])
    
    def _get_priority_text(self, priority: int) -> str:
        texts = {5: "P0", 4: "P1", 3: "P2", 2: "P3", 1: "P4"}
        return texts.get(priority, "未知")
    
    def _refresh_all(self):
        self._refresh_task_list()
        self._refresh_schedule()
        self._refresh_statistics()
    
    def _refresh_task_list(self):
        for item in self.task_tree.get_children():
            self.task_tree.delete(item)
        
        tasks = self.task_manager.get_all_tasks()
        for task in tasks:
            status = "已完成" if task.is_completed else "进行中"
            self.task_tree.insert(
                "", tk.END,
                values=(
                    task.name,
                    f"{task.estimated_duration:.1f}小时",
                    self._get_priority_text(task.priority),
                    status,
                    task.id
                ),
                tags=("completed",) if task.is_completed else ()
            )
    
    def _refresh_schedule(self):
        for item in self.schedule_tree.get_children():
            self.schedule_tree.delete(item)
        
        schedule = self.scheduler.get_schedule()
        for i, block in enumerate(schedule):
            time_str = f"{block.start_time.strftime('%H:%M')}-{block.end_time.strftime('%H:%M')}"
            duration_str = f"{block.duration:.1f}小时"
            
            if block.is_rest:
                content = "休息"
                status = "-"
                tags = ("rest",)
            else:
                content = block.task.name if block.task else "未知"
                status = "已完成" if block.is_completed else "进行中"
                tags = ("completed",) if block.is_completed else ()
            
            self.schedule_tree.insert(
                "", tk.END,
                values=(time_str, content, duration_str, status, i),
                tags=tags
            )
    
    def _refresh_statistics(self):
        self.stats_text.delete(1.0, tk.END)
        
        stats = self.statistics.get_formatted_stats()
        stats_text = f"""
任务总数: {stats['total_tasks']} 个    已完成: {stats['completed_tasks']} 个
总时长: {stats['total_duration']}    已完成: {stats['completed_duration']}
工作饱和度: {stats['work_saturation']}
完成率: {stats['completion_rate']}
休息时间: {stats['rest_time']}
"""
        self.stats_text.insert(tk.END, stats_text.strip())


def main():
    root = tk.Tk()
    app = AutoScheduleApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
