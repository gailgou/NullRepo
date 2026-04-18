import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.font import Font
from datetime import datetime
import random
import os
from database import DatabaseManager


class RollCallApp:
    def __init__(self, root):
        self.root = root
        self.root.title("课堂点名系统")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        self.db = DatabaseManager()
        self.current_class_id = None
        self.current_class_name = None
        
        self.students = []
        self.named_students = set()
        self.is_rolling = False
        
        self._setup_styles()
        self._create_menu()
        self._create_main_layout()
        self._load_classes()
        
    def _setup_styles(self):
        style = ttk.Style()
        style.configure('Title.TLabel', font=('Microsoft YaHei', 12, 'bold'))
        style.configure('Big.TLabel', font=('Microsoft YaHei', 24, 'bold'))
        style.configure('Red.TLabel', foreground='#d32f2f')
        style.configure('Green.TLabel', foreground='#388e3c')
        style.configure('Blue.TLabel', foreground='#1976d2')
        
    def _create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="导入名单", command=self._import_dialog)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self._show_about)
        
    def _create_main_layout(self):
        self.main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self._create_left_panel()
        self._create_right_panel()
        
    def _create_left_panel(self):
        left_frame = ttk.Frame(self.main_paned, width=250)
        self.main_paned.add(left_frame, weight=1)
        
        class_label = ttk.Label(left_frame, text="班级管理", style='Title.TLabel')
        class_label.pack(pady=10)
        
        class_btn_frame = ttk.Frame(left_frame)
        class_btn_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(class_btn_frame, text="添加班级", command=self._add_class_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(class_btn_frame, text="编辑班级", command=self._edit_class_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(class_btn_frame, text="删除班级", command=self._delete_class_dialog).pack(side=tk.LEFT, padx=2)
        
        class_list_frame = ttk.LabelFrame(left_frame, text="班级列表")
        class_list_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ('id', 'name')
        self.class_tree = ttk.Treeview(class_list_frame, columns=columns, show='headings', height=10)
        self.class_tree.heading('id', text='ID')
        self.class_tree.heading('name', text='班级名称')
        self.class_tree.column('id', width=50)
        self.class_tree.column('name', width=150)
        
        scrollbar = ttk.Scrollbar(class_list_frame, orient=tk.VERTICAL, command=self.class_tree.yview)
        self.class_tree.configure(yscrollcommand=scrollbar.set)
        
        self.class_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.class_tree.bind('<<TreeviewSelect>>', self._on_class_select)
        
        stats_frame = ttk.LabelFrame(left_frame, text="班级统计")
        stats_frame.pack(fill=tk.X, pady=5)
        
        self.stats_text = tk.Text(stats_frame, height=6, width=30, state=tk.DISABLED)
        self.stats_text.pack(fill=tk.X, padx=5, pady=5)
        
        high_risk_frame = ttk.LabelFrame(left_frame, text="重点关注人员")
        high_risk_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        columns = ('student_id', 'name', 'late', 'absent')
        self.high_risk_tree = ttk.Treeview(high_risk_frame, columns=columns, show='headings', height=8)
        self.high_risk_tree.heading('student_id', text='学号')
        self.high_risk_tree.heading('name', text='姓名')
        self.high_risk_tree.heading('late', text='迟到')
        self.high_risk_tree.heading('absent', text='缺勤')
        self.high_risk_tree.column('student_id', width=60)
        self.high_risk_tree.column('name', width=60)
        self.high_risk_tree.column('late', width=40)
        self.high_risk_tree.column('absent', width=40)
        
        hr_scrollbar = ttk.Scrollbar(high_risk_frame, orient=tk.VERTICAL, command=self.high_risk_tree.yview)
        self.high_risk_tree.configure(yscrollcommand=hr_scrollbar.set)
        
        self.high_risk_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        hr_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def _create_right_panel(self):
        right_frame = ttk.Frame(self.main_paned)
        self.main_paned.add(right_frame, weight=3)
        
        self.notebook = ttk.Notebook(right_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        self._create_student_tab()
        self._create_rollcall_tab()
        
    def _create_student_tab(self):
        student_frame = ttk.Frame(self.notebook)
        self.notebook.add(student_frame, text="学生管理")
        
        toolbar = ttk.Frame(student_frame)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(toolbar, text="添加学生", command=self._add_student_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="编辑学生", command=self._edit_student_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="删除学生", command=self._delete_student_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="批量导入", command=self._import_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        sort_label = ttk.Label(toolbar, text="排序:")
        sort_label.pack(side=tk.LEFT)
        
        self.sort_var = tk.StringVar(value='student_id')
        ttk.Radiobutton(toolbar, text="学号", variable=self.sort_var, value='student_id', command=self._refresh_students).pack(side=tk.LEFT)
        ttk.Radiobutton(toolbar, text="姓名", variable=self.sort_var, value='name', command=self._refresh_students).pack(side=tk.LEFT)
        
        columns = ('id', 'student_id', 'name', 'attendance', 'late', 'absent')
        self.student_tree = ttk.Treeview(student_frame, columns=columns, show='headings')
        self.student_tree.heading('id', text='序号')
        self.student_tree.heading('student_id', text='学号')
        self.student_tree.heading('name', text='姓名')
        self.student_tree.heading('attendance', text='出勤')
        self.student_tree.heading('late', text='迟到')
        self.student_tree.heading('absent', text='缺勤')
        self.student_tree.column('id', width=50)
        self.student_tree.column('student_id', width=100)
        self.student_tree.column('name', width=100)
        self.student_tree.column('attendance', width=60)
        self.student_tree.column('late', width=60)
        self.student_tree.column('absent', width=60)
        
        student_scrollbar = ttk.Scrollbar(student_frame, orient=tk.VERTICAL, command=self.student_tree.yview)
        self.student_tree.configure(yscrollcommand=student_scrollbar.set)
        
        self.student_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        student_scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
        
    def _create_rollcall_tab(self):
        rollcall_frame = ttk.Frame(self.notebook)
        self.notebook.add(rollcall_frame, text="随机点名")
        
        display_frame = ttk.Frame(rollcall_frame)
        display_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.current_name_label = ttk.Label(display_frame, text="请选择班级开始点名", style='Big.TLabel')
        self.current_name_label.pack(expand=True)
        
        self.current_id_label = ttk.Label(display_frame, text="", style='Title.TLabel')
        self.current_id_label.pack(pady=10)
        
        self.status_label = ttk.Label(display_frame, text="")
        self.status_label.pack(pady=10)
        
        control_frame = ttk.Frame(rollcall_frame)
        control_frame.pack(fill=tk.X, padx=20, pady=20)
        
        btn_frame = ttk.Frame(control_frame)
        btn_frame.pack()
        
        self.start_btn = ttk.Button(btn_frame, text="开始点名", command=self._start_rollcall)
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        self.stop_btn = ttk.Button(btn_frame, text="停止", command=self._stop_rollcall, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=10)
        
        status_btn_frame = ttk.Frame(control_frame)
        status_btn_frame.pack(pady=20)
        
        ttk.Label(status_btn_frame, text="标记状态:").pack(side=tk.LEFT, padx=5)
        
        self.status_buttons = []
        for status in ['出勤', '缺勤', '迟到', '请假']:
            btn = ttk.Button(status_btn_frame, text=status, command=lambda s=status: self._mark_status(s))
            btn.pack(side=tk.LEFT, padx=2)
            self.status_buttons.append(btn)
        
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        info_frame = ttk.Frame(control_frame)
        info_frame.pack(fill=tk.X)
        
        self.named_count_label = ttk.Label(info_frame, text="已点名: 0 人")
        self.named_count_label.pack(side=tk.LEFT, padx=10)
        
        self.remaining_count_label = ttk.Label(info_frame, text="未点名: 0 人")
        self.remaining_count_label.pack(side=tk.LEFT, padx=10)
        
        self.finish_btn = ttk.Button(info_frame, text="结束点名", command=self._finish_rollcall)
        self.finish_btn.pack(side=tk.RIGHT, padx=10)
        
    def _load_classes(self):
        for item in self.class_tree.get_children():
            self.class_tree.delete(item)
        
        classes = self.db.get_all_classes()
        for cls in classes:
            self.class_tree.insert('', tk.END, values=(cls['id'], cls['name']))
        
        if classes:
            first_item = self.class_tree.get_children()[0]
            self.class_tree.selection_set(first_item)
            self._on_class_select(None)
            
    def _on_class_select(self, event):
        selected = self.class_tree.selection()
        if not selected:
            return
        
        item = self.class_tree.item(selected[0])
        class_id, class_name = item['values']
        
        self.current_class_id = class_id
        self.current_class_name = class_name
        
        self._refresh_students()
        self._refresh_stats()
        self._refresh_high_risk()
        
    def _refresh_students(self):
        if self.current_class_id is None:
            return
        
        sort_by = self.sort_var.get()
        self.students = self.db.get_students_by_class(self.current_class_id, sort_by)
        
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
        
        for idx, student in enumerate(self.students, 1):
            stats = self.db.get_student_attendance_stats(student['id'])
            self.student_tree.insert('', tk.END, values=(
                idx, student['student_id'], student['name'],
                stats['出勤'], stats['迟到'], stats['缺勤']
            ))
            
    def _refresh_stats(self):
        if self.current_class_id is None:
            return
        
        stats = self.db.get_class_attendance_stats(self.current_class_id)
        
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        
        text = f"班级: {self.current_class_name}\n"
        text += f"总人数: {stats['total_students']} 人\n"
        text += f"总记录: {stats['total_records']} 条\n"
        text += f"出勤率: {stats['attendance_rate']}%\n"
        text += f"迟到率: {stats['late_rate']}%\n"
        
        self.stats_text.insert(tk.END, text)
        self.stats_text.config(state=tk.DISABLED)
        
    def _refresh_high_risk(self):
        if self.current_class_id is None:
            return
        
        high_risk = self.db.get_high_risk_students(self.current_class_id)
        
        for item in self.high_risk_tree.get_children():
            self.high_risk_tree.delete(item)
        
        for student in high_risk:
            self.high_risk_tree.insert('', tk.END, values=(
                student['student_id'], student['name'],
                student['late_count'], student['absent_count']
            ))
            
    def _add_class_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("添加班级")
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="班级名称:").pack(pady=20)
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.pack(pady=5)
        
        def on_add():
            name = name_entry.get().strip()
            if not name:
                success, msg = self.db.add_class(name)
                if success:
                    messagebox.showinfo("成功", msg)
                    self._load_classes()
                    dialog.destroy()
                else:
                    messagebox.showerror("错误", msg)
        
        ttk.Button(dialog, text="确定", command=on_add).pack(pady=20)
        
    def _edit_class_dialog(self):
        selected = self.class_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择班级")
            return
        
        item = self.class_tree.item(selected[0])
        class_id, old_name = item['values']
        
        dialog = tk.Toplevel(self.root)
        dialog.title("编辑班级")
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="新班级名称:").pack(pady=20)
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.insert(0, old_name)
        name_entry.pack(pady=5)
        
        def on_edit():
            new_name = name_entry.get().strip()
            if new_name:
                success, msg = self.db.update_class(class_id, new_name)
                if success:
                    messagebox.showinfo("成功", msg)
                    self._load_classes()
                    dialog.destroy()
                else:
                    messagebox.showerror("错误", msg)
        
        ttk.Button(dialog, text="确定", command=on_edit).pack(pady=20)
        
    def _delete_class_dialog(self):
        selected = self.class_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择班级")
            return
        
        item = self.class_tree.item(selected[0])
        class_id, class_name = item['values']
        
        if messagebox.askyesno("确认删除", f"确定要删除班级 \"{class_name}\" 吗？\n这将删除该班级所有学生和考勤记录！"):
            success, msg = self.db.delete_class(class_id)
            if success:
                messagebox.showinfo("成功", msg)
                self._load_classes()
            else:
                messagebox.showerror("错误", msg)
                
    def _add_student_dialog(self):
        if self.current_class_id is None:
            messagebox.showwarning("警告", "请先选择班级")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("添加学生")
        dialog.geometry("350x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="学号:").pack(pady=5)
        id_entry = ttk.Entry(dialog, width=30)
        id_entry.pack(pady=5)
        
        ttk.Label(dialog, text="姓名:").pack(pady=5)
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.pack(pady=5)
        
        def on_add():
            student_id = id_entry.get().strip()
            name = name_entry.get().strip()
            
            if not student_id or not name:
                messagebox.showwarning("警告", "请填写完整信息")
                return
            
            success, msg = self.db.add_student(student_id, name, self.current_class_id)
            if success:
                messagebox.showinfo("成功", msg)
                self._refresh_students()
                self._refresh_stats()
                dialog.destroy()
            else:
                messagebox.showerror("错误", msg)
        
        ttk.Button(dialog, text="确定", command=on_add).pack(pady=15)
        
    def _edit_student_dialog(self):
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择学生")
            return
        
        item = self.student_tree.item(selected[0])
        idx, student_id, name, att, late, absent = item['values']
        student_db_id = self.students[idx-1]['id']
        
        dialog = tk.Toplevel(self.root)
        dialog.title("编辑学生")
        dialog.geometry("350x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="学号:").pack(pady=5)
        id_entry = ttk.Entry(dialog, width=30)
        id_entry.insert(0, student_id)
        id_entry.pack(pady=5)
        
        ttk.Label(dialog, text="姓名:").pack(pady=5)
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.insert(0, name)
        name_entry.pack(pady=5)
        
        def on_edit():
            new_student_id = id_entry.get().strip()
            new_name = name_entry.get().strip()
            
            if not new_student_id or not new_name:
                messagebox.showwarning("警告", "请填写完整信息")
                return
            
            success, msg = self.db.update_student(student_db_id, new_student_id, new_name)
            if success:
                messagebox.showinfo("成功", msg)
                self._refresh_students()
                dialog.destroy()
            else:
                messagebox.showerror("错误", msg)
        
        ttk.Button(dialog, text="确定", command=on_edit).pack(pady=15)
        
    def _delete_student_dialog(self):
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择学生")
            return
        
        item = self.student_tree.item(selected[0])
        idx, student_id, name, att, late, absent = item['values']
        student_db_id = self.students[idx-1]['id']
        
        if messagebox.askyesno("确认删除", f"确定要删除学生 \"{name}\" 吗？"):
            success, msg = self.db.delete_student(student_db_id)
            if success:
                messagebox.showinfo("成功", msg)
                self._refresh_students()
                self._refresh_stats()
            else:
                messagebox.showerror("错误", msg)
                
    def _import_dialog(self):
        if self.current_class_id is None:
            messagebox.showwarning("警告", "请先选择班级")
            return
        
        file_path = filedialog.askopenfilename(
            title="选择名单文件",
            filetypes=[
                ("文本文件", "*.txt"),
                ("CSV文件", "*.csv"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            self._import_students_from_file(file_path)
            
    def _import_students_from_file(self, file_path):
        try:
            students_data = []
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    
                    parts = line.replace(',', ' ').split()
                    if len(parts) >= 2:
                        student_id = parts[0].strip()
                        name = ' '.join(parts[1:]).strip()
                        students_data.append((student_id, name))
            
            if not students_data:
                messagebox.showwarning("警告", "文件中没有找到有效数据")
                return
            
            success, msg, imported, duplicates = self.db.batch_import_students(
                students_data, self.current_class_id
            )
            
            if success:
                messagebox.showinfo("导入结果", msg)
                self._refresh_students()
                self._refresh_stats()
            else:
                messagebox.showerror("错误", msg)
                
        except Exception as e:
            messagebox.showerror("错误", f"读取文件失败: {str(e)}")
            
    def _start_rollcall(self):
        if self.current_class_id is None:
            messagebox.showwarning("警告", "请先选择班级")
            return
        
        if not self.students:
            messagebox.showwarning("警告", "该班级没有学生")
            return
        
        if len(self.named_students) >= len(self.students):
            if messagebox.askyesno("提示", "所有学生已点名完毕，是否重新开始？"):
                self.named_students = set()
                self._update_rollcall_counts()
            else:
                return
        
        self.is_rolling = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        
        self._roll_animation()
        
    def _roll_animation(self):
        if not self.is_rolling:
            return
        
        remaining = [s for s in self.students if s['id'] not in self.named_students]
        if not remaining:
            self._stop_rollcall()
            return
        
        selected = random.choice(remaining)
        self.current_name_label.config(text=selected['name'])
        self.current_id_label.config(text=selected['student_id'])
        
        self.root.after(50, self._roll_animation)
        
    def _stop_rollcall(self):
        self.is_rolling = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        
        remaining = [s for s in self.students if s['id'] not in self.named_students]
        if remaining:
            final_selected = random.choice(remaining)
            self.current_name_label.config(text=final_selected['name'])
            self.current_name_label.config(style='Red.TLabel')
            self.current_id_label.config(text=final_selected['student_id'])
            self.status_label.config(text="请选择该学生的出勤状态")
            
            self.current_student = final_selected
        else:
            self.status_label.config(text="所有学生已点名完毕")
            
    def _mark_status(self, status):
        if not hasattr(self, 'current_student') or self.is_rolling:
            return
        
        if self.current_student['id'] in self.named_students:
            messagebox.showwarning("警告", "该学生已标记过状态")
            return
        
        today = datetime.now().strftime('%Y-%m-%d')
        success, msg = self.db.add_attendance_record(
            self.current_student['id'],
            self.current_class_id,
            today,
            status
        )
        
        if success:
            self.named_students.add(self.current_student['id'])
            self.status_label.config(text=f"已标记: {self.current_student['name']} - {status}")
            self._update_rollcall_counts()
            self._refresh_stats()
            self._refresh_high_risk()
        else:
            messagebox.showerror("错误", msg)
            
    def _update_rollcall_counts(self):
        named_count = len(self.named_students)
        remaining_count = len(self.students) - named_count
        self.named_count_label.config(text=f"已点名: {named_count} 人")
        self.remaining_count_label.config(text=f"未点名: {remaining_count} 人")
        
    def _finish_rollcall(self):
        if self.current_class_id is None:
            return
        
        if not self.students:
            messagebox.showwarning("警告", "该班级没有学生")
            return
        
        today = datetime.now().strftime('%Y-%m-%d')
        
        marked = 0
        for student in self.students:
            if student['id'] not in self.named_students:
                success, _ = self.db.add_attendance_record(
                    student['id'],
                    self.current_class_id,
                    today,
                    '出勤'
                )
                if success:
                    marked += 1
        
        messagebox.showinfo(
            "点名结束",
            f"点名结束！\n"
            f"已点名: {len(self.named_students)} 人\n"
            f"自动标记出勤: {marked} 人\n"
            f"总计: {len(self.students)} 人"
        )
        
        self.named_students = set()
        self._update_rollcall_counts()
        self._refresh_students()
        self._refresh_stats()
        
    def _show_about(self):
        messagebox.showinfo(
            "关于",
            "课堂点名系统 v1.0\n\n"
            "功能说明：\n"
            "1. 多班级管理\n"
            "2. 学生信息管理\n"
            "3. 随机点名\n"
            "4. 考勤统计\n"
            "5. 重点关注人员标记"
        )


def main():
    root = tk.Tk()
    app = RollCallApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
