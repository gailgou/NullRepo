#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os
from dataclasses import dataclass, asdict
from typing import List, Optional
from enum import Enum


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

    def get_memo(self, memo_id: int) -> Optional[Memo]:
        for memo in self.memos:
            if memo.id == memo_id:
                return memo
        return None

    def get_all_memos(self) -> List[Memo]:
        return self.memos

    def get_memos_by_priority(self) -> List[Memo]:
        priority_order = {'P0': 0, 'P1': 1, 'P2': 2}
        return sorted(self.memos, key=lambda x: priority_order.get(x.priority, 3))

    def get_memos_by_completion(self) -> tuple[List[Memo], List[Memo]]:
        completed = [m for m in self.memos if m.is_completed]
        uncompleted = [m for m in self.memos if not m.is_completed]
        priority_order = {'P0': 0, 'P1': 1, 'P2': 2}
        completed = sorted(completed, key=lambda x: priority_order.get(x.priority, 3))
        uncompleted = sorted(uncompleted, key=lambda x: priority_order.get(x.priority, 3))
        return uncompleted, completed


class MemoDetailWindow:
    def __init__(self, parent, data_manager: DataManager, memo: Memo, on_close_callback):
        self.parent = parent
        self.data_manager = data_manager
        self.memo = memo
        self.on_close_callback = on_close_callback
        self.is_editing = False
        
        self.window = tk.Toplevel(parent)
        self.window.title("备忘录详情")
        self.window.geometry("500x450")
        self.window.resizable(False, False)
        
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
        self.expected_var = tk.StringVar(value=self.memo.expected_time)
        self.expected_entry = ttk.Entry(main_frame, textvariable=self.expected_var, font=('Arial', 10), width=30)
        self.expected_entry.grid(row=2, column=1, pady=5, sticky=tk.W)
        self.expected_entry.config(state='readonly')
        
        ttk.Label(main_frame, text="优先级:", font=('Arial', 10)).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.priority_var = tk.StringVar(value=self.memo.priority)
        self.priority_combo = ttk.Combobox(main_frame, textvariable=self.priority_var, 
                                                    values=['P0', 'P1', 'P2'], state='readonly', width=10)
        self.priority_combo.grid(row=3, column=1, pady=5, sticky=tk.W)
        self.priority_combo.config(state='disabled')
        
        ttk.Label(main_frame, text="状态:", font=('Arial', 10)).grid(row=4, column=0, sticky=tk.W, pady=5)
        self.status_var = tk.StringVar(value="已完成" if self.memo.is_completed else "未完成")
        self.status_label = ttk.Label(main_frame, textvariable=self.status_var.get(), font=('Arial', 10))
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
        
    def toggle_edit(self):
        if not self.is_editing:
            self.is_editing = True
            self.edit_button.config(text="保存")
            self.title_entry.config(state=tk.NORMAL)
            self.expected_entry.config(state=tk.NORMAL)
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
        self.window.geometry("450x400")
        self.window.resizable(False, False)
        
        self.setup_ui()
        
    def setup_ui(self):
        main_frame = ttk.Frame(self.window, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="标题:", font=('Arial', 11)).grid(row=0, column=0, sticky=tk.W, pady=8)
        self.title_var = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.title_var, font=('Arial', 11), width=35).grid(row=0, column=1, pady=8, sticky=tk.W)
        
        ttk.Label(main_frame, text="预计完成时间:", font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, pady=8)
        self.expected_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d %H:%M"))
        ttk.Entry(main_frame, textvariable=self.expected_var, font=('Arial', 10), width=25).grid(row=1, column=1, pady=8, sticky=tk.W)
        ttk.Label(main_frame, text="(格式: YYYY-MM-DD HH:MM)", font=('Arial', 8)).grid(row=2, column=1, sticky=tk.W)
        
        ttk.Label(main_frame, text="优先级:", font=('Arial', 10)).grid(row=3, column=0, sticky=tk.W, pady=8)
        self.priority_var = tk.StringVar(value="P2")
        ttk.Combobox(main_frame, textvariable=self.priority_var, values=['P0', 'P1', 'P2'], 
                        state='readonly', width=10).grid(row=3, column=1, pady=8, sticky=tk.W)
        
        ttk.Label(main_frame, text="详情:", font=('Arial', 10)).grid(row=4, column=0, sticky=tk.NW, pady=8)
        detail_frame = ttk.Frame(main_frame)
        detail_frame.grid(row=4, column=1, pady=8, sticky=tk.NSEW)
        
        self.detail_text = tk.Text(detail_frame, font=('Arial', 11), width=35, height=10, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(detail_frame, orient=tk.VERTICAL, command=self.detail_text.yview)
        self.detail_text.configure(yscrollcommand=scrollbar.set)
        
        self.detail_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=15)
        
        ttk.Button(button_frame, text="添加", command=self.add_memo).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=self.close_window).pack(side=tk.LEFT, padx=10)
        
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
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
        self.root.geometry("700x600")
        self.root.resizable(True, True)
        
        self.data_manager = DataManager()
        
        self.setup_ui()
        self.refresh_memo_list()
        
    def setup_ui(self):
        style = ttk.Style()
        style.configure('Treeview', rowheight=30)
        style.configure('Treeview.Heading', font=('Arial', 11, 'bold'))
        
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(header_frame, text="桌面备忘录", font=('Arial', 16, 'bold')).pack(side=tk.LEFT)
        
        self.add_button = ttk.Button(header_frame, text="添加备忘录", command=self.open_add_window)
        self.add_button.pack(side=tk.RIGHT)
        
        self.delete_button = ttk.Button(header_frame, text="删除选中", command=self.delete_selected_memo)
        self.delete_button.pack(side=tk.RIGHT, padx=(0, 10))
        
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        uncompleted_frame = ttk.Frame(notebook, padding="5")
        notebook.add(uncompleted_frame, text="未完成")
        
        completed_frame = ttk.Frame(notebook, padding="5")
        notebook.add(completed_frame, text="已完成")
        
        self.uncompleted_tree = self.create_memo_tree(uncompleted_frame)
        self.completed_tree = self.create_memo_tree(completed_frame)
        
        self.uncompleted_tree.bind('<Double-1>', lambda e: self.open_detail_from_tree(self.uncompleted_tree))
        self.completed_tree.bind('<Double-1>', lambda e: self.open_detail_from_tree(self.completed_tree))
        
    def create_memo_tree(self, parent):
        columns = ('id', 'title', 'expected_time', 'priority')
        tree = ttk.Treeview(parent, columns=columns, show='headings', selectmode='browse')
        
        tree.heading('id', text='ID')
        tree.heading('title', text='标题')
        tree.heading('expected_time', text='预计完成时间')
        tree.heading('priority', text='优先级')
        
        tree.column('id', width=50, anchor=tk.CENTER)
        tree.column('title', width=300, anchor=tk.W)
        tree.column('expected_time', width=150, anchor=tk.CENTER)
        tree.column('priority', width=80, anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        return tree
        
    def refresh_memo_list(self):
        for item in self.uncompleted_tree.get_children():
            self.uncompleted_tree.delete(item)
        for item in self.completed_tree.get_children():
            self.completed_tree.delete(item)
            
        uncompleted, completed = self.data_manager.get_memos_by_completion()
        
        priority_colors = {
            'P0': '#FF6B6B',
            'P1': '#FFD93D',
            'P2': '#6BCB77'
        }
        
        for memo in uncompleted:
            color = priority_colors.get(memo.priority, '#FFFFFF')
            self.uncompleted_tree.insert('', tk.END, values=(
                memo.id,
                memo.title,
                memo.expected_time,
                memo.priority
            ), tags=(memo.priority,))
            
        for memo in completed:
            self.completed_tree.insert('', tk.END, values=(
                memo.id,
                memo.title,
                memo.expected_time,
                memo.priority
            ))
            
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
        memo_title = item_values[1]
        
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
