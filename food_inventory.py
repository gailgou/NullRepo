#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日常食材库存管理工具
基于Python + Tkinter开发
数据本地持久化存储
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta
import json
import os
from typing import List, Dict, Optional, Callable
from enum import Enum


class ExpiryStatus(Enum):
    NORMAL = "正常"
    NEAR_EXPIRY = "临期"
    EXPIRED = "过期"


class FoodItem:
    def __init__(self, name: str, category: str, quantity: float, unit: str, 
                 purchase_date: str, expiry_date: str, id: Optional[int] = None):
        self.id = id
        self.name = name
        self.category = category
        self.quantity = quantity
        self.unit = unit
        self.purchase_date = purchase_date
        self.expiry_date = expiry_date
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'quantity': self.quantity,
            'unit': self.unit,
            'purchase_date': self.purchase_date,
            'expiry_date': self.expiry_date
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'FoodItem':
        return cls(
            id=data.get('id'),
            name=data['name'],
            category=data['category'],
            quantity=data['quantity'],
            unit=data['unit'],
            purchase_date=data['purchase_date'],
            expiry_date=data['expiry_date']
        )
    
    def get_expiry_status(self) -> ExpiryStatus:
        today = datetime.now().date()
        try:
            expiry = datetime.strptime(self.expiry_date, "%Y-%m-%d").date()
        except ValueError:
            return ExpiryStatus.NORMAL
        
        if expiry < today:
            return ExpiryStatus.EXPIRED
        elif (expiry - today).days <= 3:
            return ExpiryStatus.NEAR_EXPIRY
        else:
            return ExpiryStatus.NORMAL
    
    def get_days_remaining(self) -> int:
        today = datetime.now().date()
        try:
            expiry = datetime.strptime(self.expiry_date, "%Y-%m-%d").date()
            return (expiry - today).days
        except ValueError:
            return 0


class DataManager:
    def __init__(self, data_file: str = "food_inventory.json"):
        self.data_file = data_file
        self.food_items: List[FoodItem] = []
        self.next_id = 1
        self.load_data()
    
    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.food_items = [FoodItem.from_dict(item) for item in data.get('items', [])]
                    if self.food_items:
                        self.next_id = max(item.id for item in self.food_items) + 1
            except (json.JSONDecodeError, KeyError):
                self.food_items = []
    
    def save_data(self):
        data = {
            'items': [item.to_dict() for item in self.food_items]
        }
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def add_food_item(self, name: str, category: str, quantity: float, unit: str,
                      purchase_date: str, expiry_date: str) -> FoodItem:
        item = FoodItem(
            id=self.next_id,
            name=name,
            category=category,
            quantity=quantity,
            unit=unit,
            purchase_date=purchase_date,
            expiry_date=expiry_date
        )
        self.food_items.append(item)
        self.next_id += 1
        self.save_data()
        return item
    
    def update_food_item(self, item_id: int, **kwargs) -> bool:
        for item in self.food_items:
            if item.id == item_id:
                for key, value in kwargs.items():
                    if hasattr(item, key):
                        setattr(item, key, value)
                self.save_data()
                return True
        return False
    
    def delete_food_item(self, item_id: int) -> bool:
        for i, item in enumerate(self.food_items):
            if item.id == item_id:
                del self.food_items[i]
                self.save_data()
                return True
        return False
    
    def get_food_item(self, item_id: int) -> Optional[FoodItem]:
        for item in self.food_items:
            if item.id == item_id:
                return item
        return None
    
    def update_quantity(self, item_id: int, amount: float, operation: str) -> bool:
        item = self.get_food_item(item_id)
        if item is None:
            return False
        
        if operation == 'consume':
            if item.quantity < amount:
                return False
            item.quantity -= amount
        elif operation == 'add':
            item.quantity += amount
        else:
            return False
        
        if item.quantity <= 0:
            item.quantity = 0
        
        self.save_data()
        return True
    
    def get_categories(self) -> List[str]:
        categories = set()
        for item in self.food_items:
            categories.add(item.category)
        return sorted(list(categories))
    
    def filter_items(self, category: Optional[str] = None, 
                     expiry_status: Optional[ExpiryStatus] = None,
                     min_quantity: Optional[float] = None,
                     max_quantity: Optional[float] = None) -> List[FoodItem]:
        filtered = self.food_items.copy()
        
        if category:
            filtered = [item for item in filtered if item.category == category]
        
        if expiry_status:
            filtered = [item for item in filtered if item.get_expiry_status() == expiry_status]
        
        if min_quantity is not None:
            filtered = [item for item in filtered if item.quantity >= min_quantity]
        
        if max_quantity is not None:
            filtered = [item for item in filtered if item.quantity <= max_quantity]
        
        return filtered
    
    def sort_items(self, items: List[FoodItem], sort_by: str, 
                   reverse: bool = False) -> List[FoodItem]:
        key_funcs = {
            'name': lambda x: x.name,
            'category': lambda x: x.category,
            'quantity': lambda x: x.quantity,
            'expiry_date': lambda x: x.get_days_remaining(),
            'purchase_date': lambda x: x.purchase_date
        }
        
        if sort_by in key_funcs:
            return sorted(items, key=key_funcs[sort_by], reverse=reverse)
        return items


class AddFoodDialog(tk.Toplevel):
    def __init__(self, parent, data_manager: DataManager, edit_item: Optional[FoodItem] = None):
        super().__init__(parent)
        self.parent = parent
        self.data_manager = data_manager
        self.edit_item = edit_item
        self.result = None
        
        self.title("添加食材" if edit_item is None else "编辑食材")
        self.geometry("400x350")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        self._center_window()
        
        if edit_item:
            self._fill_form()
        
        self.wait_window(self)
    
    def _center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="食材名称:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar()
        self.name_entry = ttk.Entry(main_frame, textvariable=self.name_var, width=30)
        self.name_entry.grid(row=0, column=1, sticky=tk.W, pady=5, padx=5)
        
        ttk.Label(main_frame, text="食材类别:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(main_frame, textvariable=self.category_var, width=27)
        default_categories = [
            '蔬菜类', '水果类', '肉类', '海鲜类', '乳制品', 
            '粮油类', '调料类', '饮料类', '零食类', '冷冻食品', 
            '熟食/即食', '蛋类', '豆制品', '干货类', '其他'
        ]
        existing_categories = self.data_manager.get_categories()
        all_categories = sorted(list(set(default_categories + existing_categories)))
        self.category_combo['values'] = all_categories
        self.category_combo.grid(row=1, column=1, sticky=tk.W, pady=5, padx=5)
        
        ttk.Label(main_frame, text="数量:").grid(row=2, column=0, sticky=tk.W, pady=5)
        quantity_frame = ttk.Frame(main_frame)
        quantity_frame.grid(row=2, column=1, sticky=tk.W, pady=5, padx=5)
        
        self.quantity_var = tk.DoubleVar(value=0.0)
        self.quantity_spinbox = ttk.Spinbox(quantity_frame, from_=0.0, to=9999.0, 
                                              increment=0.1, textvariable=self.quantity_var, width=10)
        self.quantity_spinbox.pack(side=tk.LEFT)
        
        ttk.Label(quantity_frame, text="单位:").pack(side=tk.LEFT, padx=(10, 5))
        self.unit_var = tk.StringVar(value="个")
        self.unit_combo = ttk.Combobox(quantity_frame, textvariable=self.unit_var, width=8)
        self.unit_combo['values'] = ['个', '斤', '千克', '克', '袋', '包', '瓶', '盒', '罐']
        self.unit_combo.pack(side=tk.LEFT)
        
        ttk.Label(main_frame, text="购入日期:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.purchase_date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.purchase_date_entry = ttk.Entry(main_frame, textvariable=self.purchase_date_var, width=30)
        self.purchase_date_entry.grid(row=3, column=1, sticky=tk.W, pady=5, padx=5)
        
        ttk.Label(main_frame, text="保质期:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.expiry_date_var = tk.StringVar()
        self.expiry_date_entry = ttk.Entry(main_frame, textvariable=self.expiry_date_var, width=30)
        self.expiry_date_entry.grid(row=4, column=1, sticky=tk.W, pady=5, padx=5)
        ttk.Label(main_frame, text="(格式: 2026-12-31)").grid(row=5, column=1, sticky=tk.W, padx=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="保存", command=self._on_save).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=self._on_cancel).pack(side=tk.LEFT, padx=10)
    
    def _fill_form(self):
        if self.edit_item:
            self.name_var.set(self.edit_item.name)
            self.category_var.set(self.edit_item.category)
            self.quantity_var.set(self.edit_item.quantity)
            self.unit_var.set(self.edit_item.unit)
            self.purchase_date_var.set(self.edit_item.purchase_date)
            self.expiry_date_var.set(self.edit_item.expiry_date)
    
    def _validate_dates(self):
        try:
            datetime.strptime(self.purchase_date_var.get(), "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("错误", "购入日期格式错误，请使用 YYYY-MM-DD 格式")
            return False
        
        try:
            datetime.strptime(self.expiry_date_var.get(), "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("错误", "保质期格式错误，请使用 YYYY-MM-DD 格式")
            return False
        
        return True
    
    def _on_save(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("错误", "请输入食材名称")
            return
        
        category = self.category_var.get().strip()
        if not category:
            messagebox.showerror("错误", "请输入食材类别")
            return
        
        try:
            quantity = self.quantity_var.get()
            if quantity < 0:
                raise ValueError
        except tk.TclError:
            messagebox.showerror("错误", "数量必须是有效的数字")
            return
        except ValueError:
            messagebox.showerror("错误", "数量不能为负数")
            return
        
        if not self._validate_dates():
            return
        
        self.result = {
            'name': name,
            'category': category,
            'quantity': quantity,
            'unit': self.unit_var.get(),
            'purchase_date': self.purchase_date_var.get(),
            'expiry_date': self.expiry_date_var.get()
        }
        
        if self.edit_item:
            self.data_manager.update_food_item(
                self.edit_item.id,
                **self.result
            )
        else:
            self.data_manager.add_food_item(**self.result)
        
        self.destroy()
    
    def _on_cancel(self):
        self.destroy()


class QuantityOperationDialog(tk.Toplevel):
    def __init__(self, parent, item: FoodItem, operation: str):
        super().__init__(parent)
        self.parent = parent
        self.item = item
        self.operation = operation
        self.result = None
        
        operation_titles = {
            'consume': '消耗食材',
            'add': '补充食材',
            'discard': '丢弃食材'
        }
        
        self.title(operation_titles.get(operation, "操作"))
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        self._center_window()
        self.wait_window(self)
    
    def _center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        info_text = f"食材: {self.item.name}\n当前库存: {self.item.quantity} {self.item.unit}"
        ttk.Label(main_frame, text=info_text, justify=tk.CENTER).pack(pady=10)
        
        operation_labels = {
            'consume': '消耗数量:',
            'add': '补充数量:',
            'discard': '丢弃数量:'
        }
        
        ttk.Label(main_frame, text=operation_labels.get(self.operation, "数量:")).pack(pady=5)
        
        self.amount_var = tk.DoubleVar(value=0.0)
        max_value = self.item.quantity if self.operation in ['consume', 'discard'] else 9999.0
        self.amount_spinbox = ttk.Spinbox(main_frame, from_=0.1, to=max_value, 
                                           increment=0.1, textvariable=self.amount_var, width=15)
        self.amount_spinbox.pack(pady=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="确认", command=self._on_confirm).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=self._on_cancel).pack(side=tk.LEFT, padx=10)
    
    def _on_confirm(self):
        try:
            amount = self.amount_var.get()
            if amount <= 0:
                raise ValueError
            
            if self.operation in ['consume', 'discard']:
                if amount > self.item.quantity:
                    messagebox.showerror("错误", "数量不能超过当前库存")
                    return
            
            self.result = amount
            self.destroy()
        except tk.TclError:
            messagebox.showerror("错误", "请输入有效的数字")
        except ValueError:
            messagebox.showerror("错误", "数量必须大于0")
    
    def _on_cancel(self):
        self.destroy()


class FoodInventoryApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("日常食材库存管理工具")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)
        
        self.data_manager = DataManager()
        
        self.sort_column = 'expiry_date'
        self.sort_reverse = False
        
        self._create_menu()
        self._create_toolbar()
        self._create_filter_frame()
        self._create_treeview()
        self._create_statusbar()
        
        self.refresh_data()
        self._check_expiry_alert()
        
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="添加食材", command=self._add_food)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self._on_close)
        
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="编辑", menu=edit_menu)
        edit_menu.add_command(label="编辑选中项", command=self._edit_selected)
        edit_menu.add_command(label="删除选中项", command=self._delete_selected)
        
        operation_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="操作", menu=operation_menu)
        operation_menu.add_command(label="消耗食材", command=self._consume_food)
        operation_menu.add_command(label="补充食材", command=self._add_quantity)
        operation_menu.add_command(label="丢弃食材", command=self._discard_food)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self._show_about)
    
    def _create_toolbar(self):
        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(toolbar, text="添加食材", command=self._add_food).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="编辑", command=self._edit_selected).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="删除", command=self._delete_selected).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=10, fill=tk.Y)
        
        ttk.Button(toolbar, text="消耗", command=self._consume_food).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="补充", command=self._add_quantity).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="丢弃", command=self._discard_food).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=10, fill=tk.Y)
        
        ttk.Button(toolbar, text="刷新", command=self.refresh_data).pack(side=tk.LEFT, padx=2)
    
    def _create_filter_frame(self):
        filter_frame = ttk.LabelFrame(self.root, text="筛选条件", padding="5")
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
        
        filter_row1 = ttk.Frame(filter_frame)
        filter_row1.pack(fill=tk.X, pady=3)
        
        ttk.Label(filter_row1, text="类别:").pack(side=tk.LEFT, padx=5)
        self.category_filter_var = tk.StringVar()
        self.category_filter_combo = ttk.Combobox(filter_row1, textvariable=self.category_filter_var, 
                                                    width=12, state='readonly')
        self.category_filter_combo.pack(side=tk.LEFT, padx=5)
        self.category_filter_combo.bind('<<ComboboxSelected>>', lambda e: self._apply_filters())
        
        ttk.Label(filter_row1, text="保质期状态:").pack(side=tk.LEFT, padx=(15, 5))
        self.expiry_filter_var = tk.StringVar()
        self.expiry_filter_combo = ttk.Combobox(filter_row1, textvariable=self.expiry_filter_var,
                                                  width=10, state='readonly')
        self.expiry_filter_combo['values'] = ['全部', '正常', '临期', '过期']
        self.expiry_filter_combo.current(0)
        self.expiry_filter_combo.pack(side=tk.LEFT, padx=5)
        self.expiry_filter_combo.bind('<<ComboboxSelected>>', lambda e: self._apply_filters())
        
        ttk.Label(filter_row1, text="数量范围:").pack(side=tk.LEFT, padx=(15, 5))
        self.min_quantity_var = tk.StringVar()
        self.min_quantity_entry = ttk.Entry(filter_row1, textvariable=self.min_quantity_var, width=8)
        self.min_quantity_entry.pack(side=tk.LEFT, padx=2)
        
        ttk.Label(filter_row1, text="-").pack(side=tk.LEFT, padx=2)
        
        self.max_quantity_var = tk.StringVar()
        self.max_quantity_entry = ttk.Entry(filter_row1, textvariable=self.max_quantity_var, width=8)
        self.max_quantity_entry.pack(side=tk.LEFT, padx=2)
        
        ttk.Button(filter_row1, text="应用数量筛选", command=self._apply_filters).pack(side=tk.LEFT, padx=10)
        ttk.Button(filter_row1, text="清除筛选", command=self._clear_filters).pack(side=tk.LEFT, padx=5)
        
        filter_row2 = ttk.Frame(filter_frame)
        filter_row2.pack(fill=tk.X, pady=3)
        
        ttk.Label(filter_row2, text="排序:").pack(side=tk.LEFT, padx=5)
        self.sort_by_var = tk.StringVar(value='保质期')
        self.sort_by_combo = ttk.Combobox(filter_row2, textvariable=self.sort_by_var,
                                           width=10, state='readonly')
        self.sort_by_combo['values'] = ['保质期', '数量', '名称', '类别', '购入日期', 'ID']
        self.sort_by_combo.pack(side=tk.LEFT, padx=5)
        self.sort_by_combo.bind('<<ComboboxSelected>>', lambda e: self._apply_sort())
        
        ttk.Label(filter_row2, text="方向:").pack(side=tk.LEFT, padx=(15, 5))
        self.sort_order_var = tk.StringVar(value='升序')
        self.sort_order_combo = ttk.Combobox(filter_row2, textvariable=self.sort_order_var,
                                              width=8, state='readonly')
        self.sort_order_combo['values'] = ['升序', '降序']
        self.sort_order_combo.pack(side=tk.LEFT, padx=5)
        self.sort_order_combo.bind('<<ComboboxSelected>>', lambda e: self._apply_sort())
    
    def _create_treeview(self):
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ('ID', '名称', '类别', '数量', '单位', '购入日期', '保质期', '状态', '剩余天数')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', selectmode='browse')
        
        self.tree.heading('ID', text='ID', command=lambda: self._sort_by('ID'))
        self.tree.heading('名称', text='名称', command=lambda: self._sort_by('名称'))
        self.tree.heading('类别', text='类别', command=lambda: self._sort_by('类别'))
        self.tree.heading('数量', text='数量', command=lambda: self._sort_by('数量'))
        self.tree.heading('单位', text='单位')
        self.tree.heading('购入日期', text='购入日期', command=lambda: self._sort_by('购入日期'))
        self.tree.heading('保质期', text='保质期', command=lambda: self._sort_by('保质期'))
        self.tree.heading('状态', text='状态')
        self.tree.heading('剩余天数', text='剩余天数')
        
        self.tree.column('ID', width=50, anchor=tk.CENTER)
        self.tree.column('名称', width=150, anchor=tk.W)
        self.tree.column('类别', width=100, anchor=tk.CENTER)
        self.tree.column('数量', width=80, anchor=tk.E)
        self.tree.column('单位', width=60, anchor=tk.CENTER)
        self.tree.column('购入日期', width=100, anchor=tk.CENTER)
        self.tree.column('保质期', width=100, anchor=tk.CENTER)
        self.tree.column('状态', width=80, anchor=tk.CENTER)
        self.tree.column('剩余天数', width=80, anchor=tk.CENTER)
        
        self.tree.tag_configure('expired', background='#FFCCCC')
        self.tree.tag_configure('near_expiry', background='#FFFFCC')
        self.tree.tag_configure('normal', background='white')
        
        scrollbar_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree.bind('<Double-1>', lambda e: self._edit_selected())
        self.tree.bind('<Delete>', lambda e: self._delete_selected())
    
    def _create_statusbar(self):
        self.statusbar = ttk.Frame(self.root)
        self.statusbar.pack(fill=tk.X, side=tk.BOTTOM, padx=10, pady=5)
        
        self.total_label = ttk.Label(self.statusbar, text="总食材数: 0")
        self.total_label.pack(side=tk.LEFT)
        
        ttk.Separator(self.statusbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=15, fill=tk.Y)
        
        self.expired_label = ttk.Label(self.statusbar, text="过期: 0", foreground='red')
        self.expired_label.pack(side=tk.LEFT)
        
        ttk.Separator(self.statusbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=15, fill=tk.Y)
        
        self.near_expiry_label = ttk.Label(self.statusbar, text="临期: 0", foreground='orange')
        self.near_expiry_label.pack(side=tk.LEFT)
    
    def _update_category_filter(self):
        categories = ['全部'] + self.data_manager.get_categories()
        self.category_filter_combo['values'] = categories
        if not self.category_filter_var.get():
            self.category_filter_combo.current(0)
    
    def _apply_filters(self):
        category = self.category_filter_var.get()
        if category == '全部' or not category:
            category = None
        
        expiry_status = self.expiry_filter_var.get()
        expiry_status_map = {
            '正常': ExpiryStatus.NORMAL,
            '临期': ExpiryStatus.NEAR_EXPIRY,
            '过期': ExpiryStatus.EXPIRED
        }
        expiry_filter = expiry_status_map.get(expiry_status)
        
        min_quantity = None
        max_quantity = None
        
        try:
            min_val = self.min_quantity_var.get().strip()
            if min_val:
                min_quantity = float(min_val)
        except ValueError:
            pass
        
        try:
            max_val = self.max_quantity_var.get().strip()
            if max_val:
                max_quantity = float(max_val)
        except ValueError:
            pass
        
        filtered_items = self.data_manager.filter_items(
            category=category,
            expiry_status=expiry_filter,
            min_quantity=min_quantity,
            max_quantity=max_quantity
        )
        
        self._display_items(filtered_items)
    
    def _clear_filters(self):
        self.category_filter_combo.current(0)
        self.expiry_filter_combo.current(0)
        self.min_quantity_var.set('')
        self.max_quantity_var.set('')
        self.sort_by_var.set('保质期')
        self.sort_order_var.set('升序')
        self.sort_column = 'expiry_date'
        self.sort_reverse = False
        self.refresh_data()
    
    def _apply_sort(self):
        sort_map = {
            'ID': 'id',
            '名称': 'name',
            '类别': 'category',
            '数量': 'quantity',
            '购入日期': 'purchase_date',
            '保质期': 'expiry_date'
        }
        
        sort_by = self.sort_by_var.get()
        sort_order = self.sort_order_var.get()
        
        if sort_by in sort_map:
            self.sort_column = sort_map[sort_by]
            self.sort_reverse = (sort_order == '降序')
            self._apply_filters()
    
    def _sort_by(self, column):
        sort_map = {
            'ID': 'id',
            '名称': 'name',
            '类别': 'category',
            '数量': 'quantity',
            '购入日期': 'purchase_date',
            '保质期': 'expiry_date'
        }
        
        reverse_sort_map = {v: k for k, v in sort_map.items()}
        
        if column in sort_map:
            new_sort = sort_map[column]
            if self.sort_column == new_sort:
                self.sort_reverse = not self.sort_reverse
            else:
                self.sort_column = new_sort
                self.sort_reverse = False
            
            if self.sort_column in reverse_sort_map:
                self.sort_by_var.set(reverse_sort_map[self.sort_column])
            self.sort_order_var.set('降序' if self.sort_reverse else '升序')
            
            self._apply_filters()
    
    def _display_items(self, items: List[FoodItem]):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        sorted_items = self.data_manager.sort_items(items, self.sort_column, self.sort_reverse)
        
        for item in sorted_items:
            status = item.get_expiry_status()
            days_remaining = item.get_days_remaining()
            
            if status == ExpiryStatus.EXPIRED:
                status_text = "过期"
                tag = 'expired'
                days_text = "已过期"
            elif status == ExpiryStatus.NEAR_EXPIRY:
                status_text = "临期"
                tag = 'near_expiry'
                days_text = f"{days_remaining}天"
            else:
                status_text = "正常"
                tag = 'normal'
                days_text = f"{days_remaining}天"
            
            self.tree.insert('', tk.END, values=(
                item.id,
                item.name,
                item.category,
                item.quantity,
                item.unit,
                item.purchase_date,
                item.expiry_date,
                status_text,
                days_text
            ), tags=(tag,))
    
    def refresh_data(self):
        self._update_category_filter()
        items = self.data_manager.food_items
        self._display_items(items)
        self._update_statusbar()
    
    def _update_statusbar(self):
        items = self.data_manager.food_items
        total = len(items)
        expired = sum(1 for item in items if item.get_expiry_status() == ExpiryStatus.EXPIRED)
        near_expiry = sum(1 for item in items if item.get_expiry_status() == ExpiryStatus.NEAR_EXPIRY)
        
        self.total_label.config(text=f"总食材数: {total}")
        self.expired_label.config(text=f"过期: {expired}")
        self.near_expiry_label.config(text=f"临期: {near_expiry}")
    
    def _check_expiry_alert(self):
        expired = [item for item in self.data_manager.food_items 
                   if item.get_expiry_status() == ExpiryStatus.EXPIRED]
        near_expiry = [item for item in self.data_manager.food_items 
                       if item.get_expiry_status() == ExpiryStatus.NEAR_EXPIRY]
        
        if expired or near_expiry:
            msg = ""
            if expired:
                msg += f"警告: 有 {len(expired)} 种食材已过期！\n"
                for item in expired[:5]:
                    msg += f"  - {item.name} (ID: {item.id})\n"
                if len(expired) > 5:
                    msg += f"  ... 还有 {len(expired) - 5} 种\n"
            
            if near_expiry:
                if msg:
                    msg += "\n"
                msg += f"提醒: 有 {len(near_expiry)} 种食材即将过期！\n"
                for item in near_expiry[:5]:
                    msg += f"  - {item.name} (剩余 {item.get_days_remaining()} 天)\n"
                if len(near_expiry) > 5:
                    msg += f"  ... 还有 {len(near_expiry) - 5} 种\n"
            
            messagebox.showwarning("保质期提醒", msg)
    
    def _get_selected_item(self) -> Optional[FoodItem]:
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("提示", "请先选择一个食材")
            return None
        
        item_values = self.tree.item(selection[0], 'values')
        if not item_values:
            return None
        
        item_id = int(item_values[0])
        return self.data_manager.get_food_item(item_id)
    
    def _add_food(self):
        AddFoodDialog(self.root, self.data_manager)
        self.refresh_data()
    
    def _edit_selected(self):
        item = self._get_selected_item()
        if item:
            AddFoodDialog(self.root, self.data_manager, edit_item=item)
            self.refresh_data()
    
    def _delete_selected(self):
        item = self._get_selected_item()
        if item:
            if messagebox.askyesno("确认删除", f"确定要删除 '{item.name}' 吗？\n此操作不可恢复。"):
                if self.data_manager.delete_food_item(item.id):
                    self.refresh_data()
    
    def _consume_food(self):
        item = self._get_selected_item()
        if item:
            if item.quantity <= 0:
                messagebox.showinfo("提示", f"'{item.name}' 库存为0，无法消耗")
                return
            
            dialog = QuantityOperationDialog(self.root, item, 'consume')
            if dialog.result is not None:
                if self.data_manager.update_quantity(item.id, dialog.result, 'consume'):
                    self.refresh_data()
    
    def _add_quantity(self):
        item = self._get_selected_item()
        if item:
            dialog = QuantityOperationDialog(self.root, item, 'add')
            if dialog.result is not None:
                if self.data_manager.update_quantity(item.id, dialog.result, 'add'):
                    self.refresh_data()
    
    def _discard_food(self):
        item = self._get_selected_item()
        if item:
            if item.quantity <= 0:
                messagebox.showinfo("提示", f"'{item.name}' 库存为0，无法丢弃")
                return
            
            dialog = QuantityOperationDialog(self.root, item, 'discard')
            if dialog.result is not None:
                if self.data_manager.update_quantity(item.id, dialog.result, 'consume'):
                    self.refresh_data()
    
    def _show_about(self):
        messagebox.showinfo(
            "关于",
            "日常食材库存管理工具 v1.0\n\n"
            "基于 Python + Tkinter 开发\n\n"
            "功能特点:\n"
            "- 食材信息添加、编辑、删除\n"
            "- 自动识别临期、过期食材\n"
            "- 支持消耗、补充、丢弃操作\n"
            "- 多条件筛选和排序\n"
            "- 数据本地持久化存储"
        )
    
    def _on_close(self):
        self.root.destroy()


def main():
    root = tk.Tk()
    
    style = ttk.Style()
    style.theme_use('clam')
    
    app = FoodInventoryApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
