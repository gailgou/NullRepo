#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import json
import os
from dataclasses import dataclass, asdict
from typing import List, Optional
from enum import Enum
from calendar import monthrange


class Priority(Enum):
    P0 = "P0"
    P1 = "P1"
    P2 = "P2"


@dataclass
class Memo:
    id: int
    title: str
    detail: str
    created_time: str
    expected_time: str
    priority: str
    is_completed: bool


class DataManager:
    def __init__(self, data_file: str = "memos.json"):
        self.data_file = data_file
        self.memos: List[Memo] = []
        self.next_id = 1
        self.load_data()

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.memos = [Memo(**item) for item in data.get('memos', [])]
                    self.next_id = data.get('next_id', 1)
            except (json.JSONDecodeError, KeyError):
                self.memos = []
                self.next_id = 1

    def save_data(self):
        data = {
            'next_id': self.next_id,
            'memos': [asdict(memo) for memo in self.memos]
        }
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_memo(self, title: str, detail: str, expected_time: str, priority: str) -> Memo:
        memo = Memo(
            id=self.next_id,
            title=title,
            detail=detail,
            created_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            expected_time=expected_time,
            priority=priority,
            is_completed=False
        )
        self.memos.append(memo)
        self.next_id += 1
        self.save_data()
        return memo

    def delete_memo(self, memo_id: int) -> bool:
        for i, memo in enumerate(self.memos):
            if memo.id == memo_id:
                del self.memos[i]
                self.save_data()
                return True
        return False

    def update_memo(self, memo_id: int, title: str, detail: str, 
                      expected_time: str, priority: str, is_completed: bool) -> Optional[Memo]:
        for memo in self.memos:
            if memo.id == memo_id:
                memo.title = title
                memo.detail = detail
                memo.expected_time = expected_time
                memo.priority = priority
                memo.is_completed = is_completed
                self.save_data()
                return memo
        return None

    def toggle_completion(self, memo_id: int) -> Optional[Memo]:
        for memo in self.memos:
            if memo.id == memo_id:
                memo.is_completed = not memo.is_completed
                self.save_data()
                return memo
        return None

    def update_priority(self, memo_id: int, priority: str) -> Optional[Memo]:
        for memo in self.memos:
            if memo.id == memo_id:
                memo.priority = priority
                self.save_data()
                return memo
        return None

    def get_memo(self, memo_id: int) -> Optional[Memo]:
        for memo in self.memos:
            if memo.id == memo_id:
                return memo
        return None

    def get_all_memos(self) -> List[Memo]:
        return self.memos

    def get_memos_by_priority(self, ascending: bool = True) -> List[Memo]:
        priority_order = {'P0': 0, 'P1': 1, 'P2': 2}
        return sorted(self.memos, key=lambda x: priority_order.get(x.priority, 3), reverse=not ascending)

    def get_memos_by_completion(self, ascending: bool = True) -> tuple[List[Memo], List[Memo]]:
        completed = [m for m in self.memos if m.is_completed]
        uncompleted = [m for m in self.memos if not m.is_completed]
        priority_order = {'P0': 0, 'P1': 1, 'P2': 2}
        completed = sorted(completed, key=lambda x: priority_order.get(x.priority, 3), reverse=not ascending)
        uncompleted = sorted(uncompleted, key=lambda x: priority_order.get(x.priority, 3), reverse=not ascending)
        return uncompleted, completed


class DateTimePicker(tk.Toplevel):
    def __init__(self, parent, callback=None, initial_datetime=None):
        super().__init__(parent)
        
        self.callback = callback
        self.result = None
        
        if initial_datetime:
            try:
                self.current_dt = datetime.strptime(initial_datetime, "%Y-%m-%d %H:%M")
            except:
                self.current_dt = datetime.now()
        else:
            self.current_dt = datetime.now()
        
        self.selected_year = self.current_dt.year
        self.selected_month = self.current_dt.month
        self.selected_day = self.current_dt.day
        self.selected_hour = self.current_dt.hour
        self.selected_minute = self.current_dt.minute
        
        self.title("选择日期时间")
        self.geometry("500x580")
        self.resizable(True, True)
        self.minsize(500, 580)
        self.transient(parent)
        
        self.setup_ui()
        self.center_window(parent)
        
        self.grab_set()
        self.wait_window()
        
    def center_window(self, parent):
        self.update_idletasks()
        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        x = parent_x + (parent_width - 500) // 2
        y = parent_y + (parent_height - 580) // 2
        
        self.geometry(f"+{x}+{y}")
        
    def setup_ui(self):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        date_frame = ttk.LabelFrame(main_frame, text="选择日期", padding="15")
        date_frame.pack(fill=tk.X, pady=(0, 15))
        
        nav_frame = ttk.Frame(date_frame)
        nav_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(nav_frame, text="<<", command=self.prev_year, width=3).pack(side=tk.LEFT, padx=5)
        ttk.Button(nav_frame, text="<", command=self.prev_month, width=3).pack(side=tk.LEFT, padx=5)
        
        self.month_year_label = ttk.Label(nav_frame, text="", font=('Arial', 14, 'bold'))
        self.month_year_label.pack(side=tk.LEFT, expand=True)
        
        ttk.Button(nav_frame, text=">", command=self.next_month, width=3).pack(side=tk.LEFT, padx=5)
        ttk.Button(nav_frame, text=">>", command=self.next_year, width=3).pack(side=tk.LEFT, padx=5)
        
        days_frame = ttk.Frame(date_frame)
        days_frame.pack(fill=tk.X)
        
        weekdays = ['日', '一', '二', '三', '四', '五', '六']
        for i, day in enumerate(weekdays):
            ttk.Label(days_frame, text=day, font=('Arial', 11, 'bold'), width=6, anchor=tk.CENTER).grid(row=0, column=i, padx=2, pady=5)
        
        self.days_buttons = []
        for row in range(1, 7):
            for col in range(7):
                btn = tk.Button(days_frame, text="", width=6, height=1, relief=tk.RAISED,
                                font=('Arial', 11),
                                command=lambda r=row, c=col: self.select_day(r, c))
                btn.grid(row=row, column=col, padx=2, pady=2)
                self.days_buttons.append((row, col, btn))
        
        time_frame = ttk.LabelFrame(main_frame, text="选择时间", padding="15")
        time_frame.pack(fill=tk.X, pady=(0, 15))
        
        time_inner = ttk.Frame(time_frame)
        time_inner.pack()
        
        ttk.Label(time_inner, text="时:", font=('Arial', 12)).pack(side=tk.LEFT)
        self.hour_var = tk.StringVar(value=f"{self.selected_hour:02d}")
        hour_frame = ttk.Frame(time_inner)
        hour_frame.pack(side=tk.LEFT, padx=10)
        ttk.Button(hour_frame, text="▲", command=self.hour_up, width=4).pack(side=tk.TOP)
        ttk.Entry(hour_frame, textvariable=self.hour_var, width=6, justify=tk.CENTER, font=('Arial', 14)).pack(side=tk.TOP, pady=3)
        ttk.Button(hour_frame, text="▼", command=self.hour_down, width=4).pack(side=tk.TOP)
        
        ttk.Label(time_inner, text="分:", font=('Arial', 12)).pack(side=tk.LEFT, padx=(20, 0))
        self.minute_var = tk.StringVar(value=f"{self.selected_minute:02d}")
        minute_frame = ttk.Frame(time_inner)
        minute_frame.pack(side=tk.LEFT, padx=10)
        ttk.Button(minute_frame, text="▲", command=self.minute_up, width=4).pack(side=tk.TOP)
        ttk.Entry(minute_frame, textvariable=self.minute_var, width=6, justify=tk.CENTER, font=('Arial', 14)).pack(side=tk.TOP, pady=3)
        ttk.Button(minute_frame, text="▼", command=self.minute_down, width=4).pack(side=tk.TOP)
        
        quick_frame = ttk.Frame(main_frame)
        quick_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Button(quick_frame, text="今天", command=self.select_today, width=10).pack(side=tk.LEFT, padx=5)
        ttk.Button(quick_frame, text="明天", command=self.select_tomorrow, width=10).pack(side=tk.LEFT, padx=5)
        ttk.Button(quick_frame, text="下周今天", command=self.select_next_week, width=10).pack(side=tk.LEFT, padx=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="确定", command=self.confirm, width=15).pack(side=tk.RIGHT, padx=10)
        ttk.Button(button_frame, text="取消", command=self.cancel, width=15).pack(side=tk.RIGHT, padx=10)
        
        self.update_calendar()
        
    def update_calendar(self):
        self.month_year_label.config(text=f"{self.selected_year}年 {self.selected_month}月")
        
        first_day_weekday, num_days = monthrange(self.selected_year, self.selected_month)
        
        for row, col, btn in self.days_buttons:
            btn.config(text="", state=tk.DISABLED, bg='#f0f0f0')
        
        day = 1
        start_index = first_day_weekday
        
        for i in range(start_index, start_index + num_days):
            row = (i // 7) + 1
            col = i % 7
            for r, c, btn in self.days_buttons:
                if r == row and c == col:
                    btn.config(text=str(day), state=tk.NORMAL, bg='#ffffff')
                    if (day == self.selected_day and 
                        self.selected_month == self.current_dt.month and 
                        self.selected_year == self.current_dt.year):
                        btn.config(bg='#90EE90')
                    day += 1
                    break
                    
    def select_day(self, row, col):
        for r, c, btn in self.days_buttons:
            if r == row and c == col:
                day_text = btn.cget('text')
                if day_text and day_text != "":
                    self.selected_day = int(day_text)
                    self.current_dt = datetime(self.selected_year, self.selected_month, self.selected_day)
                    self.update_calendar()
                break
                
    def prev_year(self):
        self.selected_year -= 1
        self.update_calendar()
        
    def next_year(self):
        self.selected_year += 1
        self.update_calendar()
        
    def prev_month(self):
        self.selected_month -= 1
        if self.selected_month < 1:
            self.selected_month = 12
            self.selected_year -= 1
        self.update_calendar()
        
    def next_month(self):
        self.selected_month += 1
        if self.selected_month > 12:
            self.selected_month = 1
            self.selected_year += 1
        self.update_calendar()
        
    def hour_up(self):
        try:
            hour = int(self.hour_var.get())
            hour = (hour + 1) % 24
            self.hour_var.set(f"{hour:02d}")
            self.selected_hour = hour
        except:
            pass
            
    def hour_down(self):
        try:
            hour = int(self.hour_var.get())
            hour = (hour - 1) % 24
            self.hour_var.set(f"{hour:02d}")
            self.selected_hour = hour
        except:
            pass
            
    def minute_up(self):
        try:
            minute = int(self.minute_var.get())
            minute = (minute + 5) % 60
            self.minute_var.set(f"{minute:02d}")
            self.selected_minute = minute
        except:
            pass
            
    def minute_down(self):
        try:
            minute = int(self.minute_var.get())
            minute = (minute - 5) % 60
            self.minute_var.set(f"{minute:02d}")
            self.selected_minute = minute
        except:
            pass
        
    def select_today(self):
        now = datetime.now()
        self.selected_year = now.year
        self.selected_month = now.month
        self.selected_day = now.day
        self.selected_hour = now.hour
        self.selected_minute = now.minute
        self.current_dt = now
        self.hour_var.set(f"{self.selected_hour:02d}")
        self.minute_var.set(f"{self.selected_minute:02d}")
        self.update_calendar()
        
    def select_tomorrow(self):
        tomorrow = datetime.now() + timedelta(days=1)
        self.selected_year = tomorrow.year
        self.selected_month = tomorrow.month
        self.selected_day = tomorrow.day
        self.selected_hour = 9
        self.selected_minute = 0
        self.current_dt = tomorrow
        self.hour_var.set(f"{self.selected_hour:02d}")
        self.minute_var.set(f"{self.selected_minute:02d}")
        self.update_calendar()
        
    def select_next_week(self):
        next_week = datetime.now() + timedelta(days=7)
        self.selected_year = next_week.year
        self.selected_month = next_week.month
        self.selected_day = next_week.day
        self.selected_hour = 9
        self.selected_minute = 0
        self.current_dt = next_week
        self.hour_var.set(f"{self.selected_hour:02d}")
        self.minute_var.set(f"{self.selected_minute:02d}")
        self.update_calendar()
        
    def confirm(self):
        try:
            hour = int(self.hour_var.get())
            minute = int(self.minute_var.get())
            hour = max(0, min(23, hour))
            minute = max(0, min(59, minute))
            
            selected_datetime = datetime(
                self.selected_year,
                self.selected_month,
                self.selected_day,
                hour,
                minute
            )
            
            self.result = selected_datetime.strftime("%Y-%m-%d %H:%M")
            
            if self.callback:
                self.callback(self.result)
            
            self.grab_release()
            self.destroy()
        except ValueError as e:
            messagebox.showerror("错误", f"日期时间无效: {e}")
            
    def cancel(self):
        self.grab_release()
        self.destroy()


class MemoDetailWindow:
    def __init__(self, parent, data_manager: DataManager, memo: Memo, on_close_callback):
        self.parent = parent
        self.data_manager = data_manager
        self.memo = memo
        self.on_close_callback = on_close_callback
        self.is_editing = False
        
        self.window = tk.Toplevel(parent)
        self.window.title("备忘录详情")
        self.window.geometry("500x480")
        self.window.resizable(False, False)
        self.window.transient(parent)
        
        self.setup_ui()
        
    def setup_ui(self):
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="标题:", font=('Arial', 12, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.title_var = tk.StringVar(value=self.memo.title)
        self.title_entry = ttk.Entry(main_frame, textvariable=self.title_var, font=('Arial', 11), width=40)
        self.title_entry.grid(row=0, column=1, pady=5, sticky=tk.W)
        self.title_entry.config(state='readonly')
        
        ttk.Label(main_frame, text="创建时间:", font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Label(main_frame, text=self.memo.created_time, font=('Arial', 10)).grid(row=1, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(main_frame, text="预计完成时间:", font=('Arial', 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        time_frame = ttk.Frame(main_frame)
        time_frame.grid(row=2, column=1, pady=5, sticky=tk.W)
        
        self.expected_var = tk.StringVar(value=self.memo.expected_time)
        self.expected_entry = ttk.Entry(time_frame, textvariable=self.expected_var, font=('Arial', 10), width=20)
        self.expected_entry.pack(side=tk.LEFT)
        self.expected_entry.config(state='readonly')
        
        self.pick_time_btn = ttk.Button(time_frame, text="选择时间", command=self.pick_datetime)
        self.pick_time_btn.pack(side=tk.LEFT, padx=5)
        self.pick_time_btn.config(state=tk.DISABLED)
        
        ttk.Label(main_frame, text="优先级:", font=('Arial', 10)).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.priority_var = tk.StringVar(value=self.memo.priority)
        self.priority_combo = ttk.Combobox(main_frame, textvariable=self.priority_var, 
                                                    values=['P0', 'P1', 'P2'], state='readonly', width=10)
        self.priority_combo.grid(row=3, column=1, pady=5, sticky=tk.W)
        self.priority_combo.config(state='disabled')
        
        ttk.Label(main_frame, text="状态:", font=('Arial', 10)).grid(row=4, column=0, sticky=tk.W, pady=5)
        self.status_var = tk.StringVar(value="已完成" if self.memo.is_completed else "未完成")
        self.status_label = ttk.Label(main_frame, text=self.status_var.get(), font=('Arial', 10))
        self.status_label.grid(row=4, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(main_frame, text="详情:", font=('Arial', 10)).grid(row=5, column=0, sticky=tk.NW, pady=5)
        detail_frame = ttk.Frame(main_frame)
        detail_frame.grid(row=5, column=1, pady=5, sticky=tk.NSEW)
        
        self.detail_text = tk.Text(detail_frame, font=('Arial', 11), width=40, height=12, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(detail_frame, orient=tk.VERTICAL, command=self.detail_text.yview)
        self.detail_text.configure(yscrollcommand=scrollbar.set)
        
        self.detail_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.detail_text.insert(tk.END, self.memo.detail)
        self.detail_text.config(state=tk.DISABLED)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=15)
        
        self.edit_button = ttk.Button(button_frame, text="编辑", command=self.toggle_edit)
        self.edit_button.pack(side=tk.LEFT, padx=5)
        
        self.toggle_status_button = ttk.Button(button_frame, text="标记完成" if not self.memo.is_completed else "标记未完成", 
                                                command=self.toggle_status)
        self.toggle_status_button.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="关闭", command=self.close_window).pack(side=tk.LEFT, padx=5)
        
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(5, weight=1)
        
    def pick_datetime(self):
        DateTimePicker(self.window, callback=self.on_datetime_selected, initial_datetime=self.expected_var.get())
        
    def on_datetime_selected(self, datetime_str):
        self.expected_var.set(datetime_str)
        
    def toggle_edit(self):
        if not self.is_editing:
            self.is_editing = True
            self.edit_button.config(text="保存")
            self.title_entry.config(state=tk.NORMAL)
            self.expected_entry.config(state=tk.NORMAL)
            self.pick_time_btn.config(state=tk.NORMAL)
            self.priority_combo.config(state='readonly')
            self.detail_text.config(state=tk.NORMAL)
        else:
            self.save_changes()
            
    def save_changes(self):
        title = self.title_var.get().strip()
        if not title:
            messagebox.showwarning("警告", "标题不能为空！")
            return
            
        detail = self.detail_text.get("1.0", tk.END).strip()
        expected_time = self.expected_var.get().strip()
        priority = self.priority_var.get()
        
        self.data_manager.update_memo(
            memo_id=self.memo.id,
            title=title,
            detail=detail,
            expected_time=expected_time,
            priority=priority,
            is_completed=self.memo.is_completed
        )
        
        self.memo = self.data_manager.get_memo(self.memo.id)
        
        self.is_editing = False
        self.edit_button.config(text="编辑")
        self.title_entry.config(state='readonly')
        self.expected_entry.config(state='readonly')
        self.pick_time_btn.config(state=tk.DISABLED)
        self.priority_combo.config(state='disabled')
        self.detail_text.config(state=tk.DISABLED)
        
        messagebox.showinfo("成功", "备忘录已更新！")
        self.on_close_callback()
        
    def toggle_status(self):
        new_status = not self.memo.is_completed
        self.data_manager.update_memo(
            memo_id=self.memo.id,
            title=self.memo.title,
            detail=self.memo.detail,
            expected_time=self.memo.expected_time,
            priority=self.memo.priority,
            is_completed=new_status
        )
        
        self.memo.is_completed = new_status
        self.status_var.set("已完成" if new_status else "未完成")
        self.status_label.config(text=self.status_var.get())
        self.toggle_status_button.config(text="标记完成" if not new_status else "标记未完成")
        
        self.on_close_callback()
        
    def close_window(self):
        self.window.destroy()


class AddMemoWindow:
    def __init__(self, parent, data_manager: DataManager, on_close_callback):
        self.parent = parent
        self.data_manager = data_manager
        self.on_close_callback = on_close_callback
        
        self.window = tk.Toplevel(parent)
        self.window.title("添加备忘录")
        self.window.geometry("480x420")
        self.window.resizable(False, False)
        self.window.transient(parent)
        
        self.setup_ui()
        
    def setup_ui(self):
        main_frame = ttk.Frame(self.window, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="标题:", font=('Arial', 11)).grid(row=0, column=0, sticky=tk.W, pady=8)
        self.title_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.title_var, font=('Arial', 11), width=35).grid(row=0, column=1, pady=8, sticky=tk.W)
        
        ttk.Label(main_frame, text="预计完成时间:", font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, pady=8)
        time_frame = ttk.Frame(main_frame)
        time_frame.grid(row=1, column=1, pady=8, sticky=tk.W)
        
        self.expected_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d %H:%M"))
        self.expected_entry = ttk.Entry(time_frame, textvariable=self.expected_var, font=('Arial', 10), width=20)
        self.expected_entry.pack(side=tk.LEFT)
        
        ttk.Button(time_frame, text="选择时间", command=self.pick_datetime).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(main_frame, text="优先级:", font=('Arial', 10)).grid(row=2, column=0, sticky=tk.W, pady=8)
        self.priority_var = tk.StringVar(value="P2")
        ttk.Combobox(main_frame, textvariable=self.priority_var, values=['P0', 'P1', 'P2'], 
                        state='readonly', width=10).grid(row=2, column=1, pady=8, sticky=tk.W)
        
        ttk.Label(main_frame, text="详情:", font=('Arial', 10)).grid(row=3, column=0, sticky=tk.NW, pady=8)
        detail_frame = ttk.Frame(main_frame)
        detail_frame.grid(row=3, column=1, pady=8, sticky=tk.NSEW)
        
        self.detail_text = tk.Text(detail_frame, font=('Arial', 11), width=35, height=10, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(detail_frame, orient=tk.VERTICAL, command=self.detail_text.yview)
        self.detail_text.configure(yscrollcommand=scrollbar.set)
        
        self.detail_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=15)
        
        ttk.Button(button_frame, text="添加", command=self.add_memo).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=self.close_window).pack(side=tk.LEFT, padx=10)
        
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
    def pick_datetime(self):
        DateTimePicker(self.window, callback=self.on_datetime_selected, initial_datetime=self.expected_var.get())
        
    def on_datetime_selected(self, datetime_str):
        self.expected_var.set(datetime_str)
        
    def add_memo(self):
        title = self.title_var.get().strip()
        if not title:
            messagebox.showwarning("警告", "标题不能为空！")
            return
            
        detail = self.detail_text.get("1.0", tk.END).strip()
        expected_time = self.expected_var.get().strip()
        priority = self.priority_var.get()
        
        self.data_manager.add_memo(
            title=title,
            detail=detail,
            expected_time=expected_time,
            priority=priority
        )
        
        messagebox.showinfo("成功", "备忘录添加成功！")
        self.on_close_callback()
        self.close_window()
        
    def close_window(self):
        self.window.destroy()


class MemoApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("桌面备忘录")
        self.root.geometry("900x650")
        self.root.resizable(True, True)
        
        self.data_manager = DataManager()
        self.sort_ascending = True
        
        self.setup_ui()
        self.refresh_memo_list()
        
    def setup_ui(self):
        style = ttk.Style()
        style.configure('Treeview', rowheight=35)
        style.configure('Treeview.Heading', font=('Arial', 11, 'bold'))
        
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(header_frame, text="桌面备忘录", font=('Arial', 16, 'bold')).pack(side=tk.LEFT)
        
        right_frame = ttk.Frame(header_frame)
        right_frame.pack(side=tk.RIGHT)
        
        self.sort_button = ttk.Button(right_frame, text="优先级: 升序 ▲", command=self.toggle_sort)
        self.sort_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.delete_button = ttk.Button(right_frame, text="删除选中", command=self.delete_selected_memo)
        self.delete_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.add_button = ttk.Button(right_frame, text="添加备忘录", command=self.open_add_window)
        self.add_button.pack(side=tk.LEFT)
        
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        uncompleted_frame = ttk.Frame(notebook, padding="5")
        notebook.add(uncompleted_frame, text="未完成")
        
        completed_frame = ttk.Frame(notebook, padding="5")
        notebook.add(completed_frame, text="已完成")
        
        self.uncompleted_tree = self.create_memo_tree(uncompleted_frame, is_completed=False)
        self.completed_tree = self.create_memo_tree(completed_frame, is_completed=True)
        
    def create_memo_tree(self, parent, is_completed=False):
        columns = ('id', 'completed', 'title', 'expected_time', 'priority', 'action')
        tree = ttk.Treeview(parent, columns=columns, show='headings', selectmode='browse')
        
        tree.heading('id', text='ID')
        tree.heading('completed', text='完成')
        tree.heading('title', text='标题')
        tree.heading('expected_time', text='预计完成时间')
        tree.heading('priority', text='优先级')
        tree.heading('action', text='操作')
        
        tree.column('id', width=50, anchor=tk.CENTER)
        tree.column('completed', width=60, anchor=tk.CENTER)
        tree.column('title', width=350, anchor=tk.W)
        tree.column('expected_time', width=150, anchor=tk.CENTER)
        tree.column('priority', width=80, anchor=tk.CENTER)
        tree.column('action', width=100, anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        tree.bind('<Button-1>', lambda e: self.on_tree_click(e, tree, is_completed))
        tree.bind('<Double-1>', lambda e: self.on_tree_double_click(e, tree))
        
        return tree
        
    def on_tree_click(self, event, tree, is_completed):
        region = tree.identify("region", event.x, event.y)
        if region == "cell":
            column = tree.identify_column(event.x)
            row_id = tree.identify_row(event.y)
            
            if row_id:
                item_values = tree.item(row_id)['values']
                if item_values:
                    memo_id = item_values[0]
                    
                    if column == '#2':
                        self.toggle_completion(memo_id)
                    elif column == '#5':
                        self.show_priority_dropdown(event, tree, row_id, memo_id)
                    elif column == '#6':
                        self.open_detail_by_id(memo_id)
                        
    def on_tree_double_click(self, event, tree):
        region = tree.identify("region", event.x, event.y)
        if region == "cell":
            row_id = tree.identify_row(event.y)
            if row_id:
                item_values = tree.item(row_id)['values']
                if item_values:
                    memo_id = item_values[0]
                    self.open_detail_by_id(memo_id)
                    
    def show_priority_dropdown(self, event, tree, row_id, memo_id):
        item_values = tree.item(row_id)['values']
        if not item_values:
            return
            
        current_priority = item_values[4]
        
        menu = tk.Menu(self.root, tearoff=0)
        for p in ['P0', 'P1', 'P2']:
            menu.add_command(label=p, command=lambda p=p, mid=memo_id: self.change_priority(mid, p))
            
        x = event.x_root
        y = event.y_root
        menu.post(x, y)
        
    def toggle_completion(self, memo_id):
        self.data_manager.toggle_completion(memo_id)
        self.refresh_memo_list()
        
    def change_priority(self, memo_id, priority):
        self.data_manager.update_priority(memo_id, priority)
        self.refresh_memo_list()
        
    def open_detail_by_id(self, memo_id):
        memo = self.data_manager.get_memo(memo_id)
        if memo:
            MemoDetailWindow(self.root, self.data_manager, memo, self.refresh_memo_list)
        
    def toggle_sort(self):
        self.sort_ascending = not self.sort_ascending
        sort_text = "优先级: 升序 ▲" if self.sort_ascending else "优先级: 降序 ▼"
        self.sort_button.config(text=sort_text)
        self.refresh_memo_list()
        
    def refresh_memo_list(self):
        for item in self.uncompleted_tree.get_children():
            self.uncompleted_tree.delete(item)
        for item in self.completed_tree.get_children():
            self.completed_tree.delete(item)
            
        uncompleted, completed = self.data_manager.get_memos_by_completion(self.sort_ascending)
        
        for memo in uncompleted:
            checkbox_text = "☐"
            priority_display = memo.priority
            
            self.uncompleted_tree.insert('', tk.END, values=(
                memo.id,
                checkbox_text,
                memo.title,
                memo.expected_time,
                priority_display,
                "查看详情"
            ), tags=(memo.priority,))
            
        for memo in completed:
            checkbox_text = "☑"
            priority_display = memo.priority
            
            self.completed_tree.insert('', tk.END, values=(
                memo.id,
                checkbox_text,
                memo.title,
                memo.expected_time,
                priority_display,
                "查看详情"
            ), tags=('completed',))
            
    def open_add_window(self):
        AddMemoWindow(self.root, self.data_manager, self.refresh_memo_list)
        
    def open_detail_from_tree(self, tree):
        selected_item = tree.selection()
        if not selected_item:
            return
            
        item_values = tree.item(selected_item[0])['values']
        if not item_values:
            return
            
        memo_id = item_values[0]
        memo = self.data_manager.get_memo(memo_id)
        if memo:
            MemoDetailWindow(self.root, self.data_manager, memo, self.refresh_memo_list)
            
    def delete_selected_memo(self):
        selected_uncompleted = self.uncompleted_tree.selection()
        selected_completed = self.completed_tree.selection()
        
        selected_item = None
        tree = None
        
        if selected_uncompleted:
            selected_item = selected_uncompleted
            tree = self.uncompleted_tree
        elif selected_completed:
            selected_item = selected_completed
            tree = self.completed_tree
            
        if not selected_item:
            messagebox.showwarning("警告", "请先选择要删除的备忘录！")
            return
            
        item_values = tree.item(selected_item[0])['values']
        if not item_values:
            return
            
        memo_id = item_values[0]
        memo_title = item_values[2]
        
        confirm = messagebox.askyesno("确认删除", f"确定要删除备忘录 \"{memo_title}\" 吗？")
        if confirm:
            self.data_manager.delete_memo(memo_id)
            self.refresh_memo_list()
            messagebox.showinfo("成功", "备忘录已删除！")
            
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = MemoApp()
    app.run()
