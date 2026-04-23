#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主窗口界面模块
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import Optional
from models.item import ItemStatus
from storage import StorageManager
from services import ItemService, TransactionService
from utils import Statistics


class MainWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("二手物品交易管理工具")
        self.root.geometry("1200x800")
        
        self.storage = StorageManager()
        self.item_service = ItemService(self.storage)
        self.transaction_service = TransactionService(self.storage, self.item_service)
        self.statistics = Statistics(self.item_service, self.transaction_service)
        
        self.current_status_filter = ItemStatus.ON_SALE
        self.selected_item_id: Optional[int] = None
        
        self._create_menu()
        self._create_notebook()
        self._refresh_all()

    def _create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="刷新数据", command=self._refresh_all)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self._show_about)

    def _create_notebook(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self._create_items_tab()
        self._create_transactions_tab()
        self._create_statistics_tab()

    def _create_items_tab(self):
        items_frame = ttk.Frame(self.notebook)
        self.notebook.add(items_frame, text="物品管理")
        
        filter_frame = ttk.LabelFrame(items_frame, text="筛选条件", padding=10)
        filter_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(filter_frame, text="状态:").grid(row=0, column=0, padx=5, pady=5)
        self.status_var = tk.StringVar(value="在售")
        status_combo = ttk.Combobox(filter_frame, textvariable=self.status_var, 
                                       values=["全部", "在售", "已售", "下架"], width=15)
        status_combo.grid(row=0, column=1, padx=5, pady=5)
        status_combo.bind("<<ComboboxSelected>>", self._on_status_filter_change)
        
        ttk.Label(filter_frame, text="类别:").grid(row=0, column=2, padx=5, pady=5)
        self.category_var = tk.StringVar(value="全部")
        self.category_combo = ttk.Combobox(filter_frame, textvariable=self.category_var, 
                                             width=15)
        self.category_combo.grid(row=0, column=3, padx=5, pady=5)
        self.category_combo.bind("<<ComboboxSelected>>", self._on_filter_change)
        
        ttk.Label(filter_frame, text="价格区间:").grid(row=0, column=4, padx=5, pady=5)
        ttk.Label(filter_frame, text="最低:").grid(row=0, column=5, padx=2, pady=5)
        self.min_price_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.min_price_var, width=10).grid(row=0, column=6, padx=2, pady=5)
        ttk.Label(filter_frame, text="最高:").grid(row=0, column=7, padx=2, pady=5)
        self.max_price_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.max_price_var, width=10).grid(row=0, column=8, padx=2, pady=5)
        ttk.Button(filter_frame, text="应用价格筛选", command=self._on_filter_change).grid(row=0, column=9, padx=5, pady=5)
        
        button_frame = ttk.Frame(items_frame)
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(button_frame, text="添加物品", command=self._add_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="编辑物品", command=self._edit_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除物品", command=self._delete_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="上架", command=self._put_on_sale).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="下架", command=self._put_off_sale).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="登记交易", command=self._register_transaction).pack(side=tk.LEFT, padx=5)
        
        tree_frame = ttk.Frame(items_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        columns = ("ID", "名称", "类别", "成色", "购入价", "售价", "库存", "状态", "备注")
        self.items_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")
        
        for col in columns:
            self.items_tree.heading(col, text=col)
            self.items_tree.column(col, width=100, anchor=tk.CENTER)
        
        self.items_tree.column("ID", width=50)
        self.items_tree.column("名称", width=150)
        self.items_tree.column("备注", width=200)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.items_tree.yview)
        self.items_tree.configure(yscrollcommand=scrollbar.set)
        
        self.items_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.items_tree.bind("<<TreeviewSelect>>", self._on_item_select)

    def _create_transactions_tab(self):
        transactions_frame = ttk.Frame(self.notebook)
        self.notebook.add(transactions_frame, text="交易记录")
        
        button_frame = ttk.Frame(transactions_frame)
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(button_frame, text="刷新", command=self._refresh_transactions).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除记录", command=self._delete_transaction).pack(side=tk.LEFT, padx=5)
        
        tree_frame = ttk.Frame(transactions_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        columns = ("交易ID", "物品ID", "物品名称", "买家", "成交价格", "成交时间", "备注")
        self.transactions_tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        
        for col in columns:
            self.transactions_tree.heading(col, text=col)
            self.transactions_tree.column(col, width=120, anchor=tk.CENTER)
        
        self.transactions_tree.column("交易ID", width=60)
        self.transactions_tree.column("物品ID", width=60)
        self.transactions_tree.column("物品名称", width=150)
        self.transactions_tree.column("成交时间", width=150)
        self.transactions_tree.column("备注", width=200)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.transactions_tree.yview)
        self.transactions_tree.configure(yscrollcommand=scrollbar.set)
        
        self.transactions_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_statistics_tab(self):
        style = ttk.Style()
        style.configure("Stats.TFrame", background="#f7f9fc")
        style.configure("Stats.TLabel", background="#f7f9fc")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Card.TLabel", background="#ffffff")
        style.configure("Title.TLabel", background="#f7f9fc", font=("Arial", 18, "bold"))
        style.configure("CardTitle.TLabel", background="#ffffff", font=("Arial", 11), foreground="#666666")
        style.configure("CardValue.TLabel", background="#ffffff", font=("Arial", 24, "bold"))
        style.configure("FinanceCard.TFrame", background="#ffffff")
        style.configure("FinanceCardTitle.TLabel", background="#ffffff", font=("Arial", 12), foreground="#666666")
        style.configure("FinanceCardValue.TLabel", background="#ffffff", font=("Arial", 28, "bold"))
        style.configure("TLabelframe", background="#f7f9fc")
        style.configure("TLabelframe.Label", background="#f7f9fc", font=("Arial", 11, "bold"))
        
        statistics_frame = ttk.Frame(self.notebook, padding=20, style="Stats.TFrame")
        self.notebook.add(statistics_frame, text="统计信息")
        
        main_container = ttk.Frame(statistics_frame, style="Stats.TFrame")
        main_container.pack(fill=tk.BOTH, expand=True)
        
        top_frame = ttk.Frame(main_container, style="Stats.TFrame")
        top_frame.pack(fill=tk.X, pady=(0, 25))
        
        ttk.Label(
            top_frame, 
            text="📊 数据统计概览", 
            style="Title.TLabel"
        ).pack(side=tk.LEFT)
        
        refresh_btn = ttk.Button(
            top_frame, 
            text="🔄 刷新数据", 
            command=self._refresh_statistics
        )
        refresh_btn.pack(side=tk.RIGHT)
        
        cards_frame = ttk.Frame(main_container, style="Stats.TFrame")
        cards_frame.pack(fill=tk.X, pady=(0, 25))
        
        self.total_items_label = self._create_stat_card(
            cards_frame, "总物品数", "0", "#5a86ad", 0, 0
        )
        self.on_sale_label = self._create_stat_card(
            cards_frame, "在售物品", "0", "#6ab187", 0, 1
        )
        self.sold_label = self._create_stat_card(
            cards_frame, "已售物品", "0", "#9c8bc0", 0, 2
        )
        self.off_sale_label = self._create_stat_card(
            cards_frame, "下架物品", "0", "#d4a574", 0, 3
        )
        
        finance_frame = ttk.LabelFrame(main_container, text="💰 财务统计", padding=20)
        finance_frame.pack(fill=tk.X, pady=(0, 25))
        
        finance_inner = ttk.Frame(finance_frame, style="Stats.TFrame")
        finance_inner.pack(fill=tk.X)
        
        self.total_income_label = self._create_finance_card(
            finance_inner, "总收入", "¥0.00", "#5a9a6e", 0, 0
        )
        self.avg_price_label = self._create_finance_card(
            finance_inner, "在售物品均价", "¥0.00", "#5a86ad", 0, 1
        )
        
        bottom_frame = ttk.Frame(main_container, style="Stats.TFrame")
        bottom_frame.pack(fill=tk.BOTH, expand=True)
        
        status_frame = ttk.LabelFrame(bottom_frame, text="📈 状态分布", padding=20)
        status_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))
        
        self.status_labels = {}
        statuses = ["在售", "已售", "下架"]
        colors = ["#6ab187", "#9c8bc0", "#d4a574"]
        for i, (status, color) in enumerate(zip(statuses, colors)):
            status_item_frame = ttk.Frame(status_frame, style="Stats.TFrame")
            status_item_frame.pack(fill=tk.X, pady=8)
            
            color_indicator = tk.Frame(
                status_item_frame, 
                bg=color, 
                width=16, 
                height=16,
                relief="flat"
            )
            color_indicator.pack(side=tk.LEFT, padx=(0, 12))
            
            ttk.Label(
                status_item_frame, 
                text=f"{status}:", 
                font=("Arial", 12),
                foreground="#555555"
            ).pack(side=tk.LEFT)
            
            count_label = ttk.Label(
                status_item_frame, 
                text="0 件 (0%)", 
                font=("Arial", 12, "bold"),
                foreground="#444444"
            )
            count_label.pack(side=tk.RIGHT)
            self.status_labels[status] = count_label
        
        category_frame = ttk.LabelFrame(bottom_frame, text="🏷️ 类别分布", padding=20)
        category_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(12, 0))
        
        category_inner = ttk.Frame(category_frame, style="Stats.TFrame")
        category_inner.pack(fill=tk.BOTH, expand=True)
        
        self.category_canvas = tk.Canvas(category_inner, highlightthickness=0, bg="#f7f9fc")
        scrollbar = ttk.Scrollbar(category_inner, orient="vertical", command=self.category_canvas.yview)
        self.category_scrollable_frame = ttk.Frame(self.category_canvas, style="Stats.TFrame")
        
        self.category_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.category_canvas.configure(scrollregion=self.category_canvas.bbox("all"))
        )
        
        self.category_canvas.create_window((0, 0), window=self.category_scrollable_frame, anchor="nw", width=300)
        self.category_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.category_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.no_category_label = ttk.Label(
            self.category_scrollable_frame, 
            text="暂无类别数据", 
            font=("Arial", 12),
            foreground="#999999"
        )
        self.no_category_label.pack(pady=20)

    def _create_stat_card(self, parent, title, value, color, row, column):
        card_frame = tk.Frame(parent, bg="#ffffff", padx=25, pady=18)
        card_frame.grid(row=row, column=column, padx=10, pady=10, sticky="nsew")
        
        parent.grid_columnconfigure(column, weight=1)
        
        tk.Label(
            card_frame, 
            text=title, 
            font=("Arial", 11),
            foreground="#666666",
            bg="#ffffff"
        ).pack()
        
        value_label = tk.Label(
            card_frame, 
            text=value, 
            font=("Arial", 24, "bold"),
            foreground=color,
            bg="#ffffff"
        )
        value_label.pack()
        
        return value_label

    def _create_finance_card(self, parent, title, value, color, row, column):
        card_frame = tk.Frame(parent, bg="#ffffff", padx=35, pady=22)
        card_frame.grid(row=row, column=column, padx=15, pady=10, sticky="nsew")
        
        parent.grid_columnconfigure(column, weight=1)
        
        tk.Label(
            card_frame, 
            text=title, 
            font=("Arial", 12),
            foreground="#666666",
            bg="#ffffff"
        ).pack()
        
        value_label = tk.Label(
            card_frame, 
            text=value, 
            font=("Arial", 28, "bold"),
            foreground=color,
            bg="#ffffff"
        )
        value_label.pack()
        
        return value_label

    def _refresh_all(self):
        self._refresh_categories()
        self._refresh_items()
        self._refresh_transactions()
        self._refresh_statistics()

    def _refresh_categories(self):
        categories = ["全部"] + self.item_service.get_all_categories()
        self.category_combo['values'] = categories
        self.category_var.set("全部")

    def _refresh_items(self):
        for item in self.items_tree.get_children():
            self.items_tree.delete(item)
        
        status_filter = self.status_var.get()
        category_filter = self.category_var.get()
        
        min_price = None
        max_price = None
        try:
            if self.min_price_var.get():
                min_price = float(self.min_price_var.get())
            if self.max_price_var.get():
                max_price = float(self.max_price_var.get())
        except ValueError:
            pass
        
        status = None
        if status_filter == "在售":
            status = ItemStatus.ON_SALE
        elif status_filter == "已售":
            status = ItemStatus.SOLD
        elif status_filter == "下架":
            status = ItemStatus.OFF_SALE
        
        category = None if category_filter == "全部" else category_filter
        
        items = self.item_service.filter_items(
            category=category,
            min_price=min_price,
            max_price=max_price,
            status=status
        )
        
        for item in items:
            self.items_tree.insert("", tk.END, values=(
                item.item_id,
                item.name,
                item.category,
                item.condition,
                f"¥{item.purchase_price:.2f}",
                f"¥{item.selling_price:.2f}",
                item.stock,
                item.status.value,
                item.notes
            ))

    def _refresh_transactions(self):
        for item in self.transactions_tree.get_children():
            self.transactions_tree.delete(item)
        
        transactions = self.transaction_service.get_all_transactions()
        transactions.sort(key=lambda x: x.transaction_time, reverse=True)
        
        for t in transactions:
            self.transactions_tree.insert("", tk.END, values=(
                t.transaction_id,
                t.item_id,
                t.item_name,
                t.buyer_name,
                f"¥{t.transaction_price:.2f}",
                t.transaction_time,
                t.notes
            ))

    def _refresh_statistics(self):
        stats = self.statistics.get_all_statistics()
        
        self.total_items_label.config(text=str(stats['total_count']))
        self.on_sale_label.config(text=str(stats['on_sale_count']))
        self.sold_label.config(text=str(stats['sold_count']))
        self.off_sale_label.config(text=str(stats['off_sale_count']))
        
        self.total_income_label.config(text=f"¥{stats['total_income']:.2f}")
        self.avg_price_label.config(text=f"¥{stats['on_sale_avg_price']:.2f}")
        
        for status, count in stats['status_distribution'].items():
            if stats['total_count'] > 0:
                percentage = count / stats['total_count'] * 100
            else:
                percentage = 0
            if status in self.status_labels:
                self.status_labels[status].config(text=f"{count} 件 ({percentage:.1f}%)")
        
        for widget in self.category_scrollable_frame.winfo_children():
            widget.destroy()
        
        if stats['category_distribution']:
            soft_colors = [
                '#5a86ad', '#6ab187', '#9c8bc0', '#d4a574', 
                '#88a0c6', '#7fb38f', '#b8a2d2', '#d4b896',
                '#6b9bc3', '#8bc4a1', '#a893c7', '#d4a886'
            ]
            color_index = 0
            
            for category, count in stats['category_distribution'].items():
                if stats['total_count'] > 0:
                    percentage = count / stats['total_count'] * 100
                else:
                    percentage = 0
                
                category_item_frame = ttk.Frame(self.category_scrollable_frame, style="Stats.TFrame")
                category_item_frame.pack(fill=tk.X, pady=8, padx=5)
                
                color_indicator = tk.Frame(
                    category_item_frame, 
                    bg=soft_colors[color_index % len(soft_colors)], 
                    width=16, 
                    height=16,
                    relief="flat"
                )
                color_indicator.pack(side=tk.LEFT, padx=(0, 12))
                
                tk.Label(
                    category_item_frame, 
                    text=f"{category}:", 
                    font=("Arial", 11),
                    foreground="#555555",
                    bg="#f7f9fc"
                ).pack(side=tk.LEFT)
                
                tk.Label(
                    category_item_frame, 
                    text=f"{count} 件 ({percentage:.1f}%)", 
                    font=("Arial", 11, "bold"),
                    foreground="#444444",
                    bg="#f7f9fc"
                ).pack(side=tk.RIGHT)
                
                color_index += 1
        else:
            tk.Label(
                self.category_scrollable_frame, 
                text="暂无类别数据", 
                font=("Arial", 12),
                foreground="#999999",
                bg="#f7f9fc"
            ).pack(pady=20)

    def _on_status_filter_change(self, event=None):
        self._refresh_items()

    def _on_filter_change(self, event=None):
        self._refresh_items()

    def _on_item_select(self, event=None):
        selected = self.items_tree.selection()
        if selected:
            item = self.items_tree.item(selected[0])
            self.selected_item_id = item['values'][0]
        else:
            self.selected_item_id = None

    def _add_item(self):
        dialog = ItemDialog(self.root, "添加物品")
        if dialog.result:
            try:
                self.item_service.add_item(
                    name=dialog.result['name'],
                    category=dialog.result['category'],
                    condition=dialog.result['condition'],
                    purchase_price=float(dialog.result['purchase_price']),
                    selling_price=float(dialog.result['selling_price']),
                    stock=int(dialog.result['stock']),
                    notes=dialog.result['notes']
                )
                self._refresh_all()
                messagebox.showinfo("成功", "物品添加成功！")
            except ValueError as e:
                messagebox.showerror("错误", f"输入数据无效：{e}")

    def _edit_item(self):
        if not self.selected_item_id:
            messagebox.showwarning("提示", "请先选择一个物品！")
            return
        
        item = self.item_service.get_item(self.selected_item_id)
        if not item:
            messagebox.showerror("错误", "物品不存在！")
            return
        
        dialog = ItemDialog(self.root, "编辑物品", item)
        if dialog.result:
            try:
                self.item_service.update_item(
                    self.selected_item_id,
                    name=dialog.result['name'],
                    category=dialog.result['category'],
                    condition=dialog.result['condition'],
                    purchase_price=float(dialog.result['purchase_price']),
                    selling_price=float(dialog.result['selling_price']),
                    stock=int(dialog.result['stock']),
                    notes=dialog.result['notes']
                )
                self._refresh_all()
                messagebox.showinfo("成功", "物品更新成功！")
            except ValueError as e:
                messagebox.showerror("错误", f"输入数据无效：{e}")

    def _delete_item(self):
        if not self.selected_item_id:
            messagebox.showwarning("提示", "请先选择一个物品！")
            return
        
        if messagebox.askyesno("确认", "确定要删除这个物品吗？"):
            self.item_service.delete_item(self.selected_item_id)
            self.selected_item_id = None
            self._refresh_all()
            messagebox.showinfo("成功", "物品删除成功！")

    def _put_on_sale(self):
        if not self.selected_item_id:
            messagebox.showwarning("提示", "请先选择一个物品！")
            return
        
        if self.item_service.put_on_sale(self.selected_item_id):
            self._refresh_all()
            messagebox.showinfo("成功", "物品已上架！")
        else:
            messagebox.showerror("错误", "操作失败！")

    def _put_off_sale(self):
        if not self.selected_item_id:
            messagebox.showwarning("提示", "请先选择一个物品！")
            return
        
        if self.item_service.put_off_sale(self.selected_item_id):
            self._refresh_all()
            messagebox.showinfo("成功", "物品已下架！")
        else:
            messagebox.showerror("错误", "操作失败！")

    def _register_transaction(self):
        if not self.selected_item_id:
            messagebox.showwarning("提示", "请先选择一个物品！")
            return
        
        item = self.item_service.get_item(self.selected_item_id)
        if not item:
            messagebox.showerror("错误", "物品不存在！")
            return
        
        if item.status == ItemStatus.SOLD:
            messagebox.showwarning("提示", "该物品已售出！")
            return
        
        if item.status == ItemStatus.OFF_SALE:
            messagebox.showwarning("提示", "该物品已下架，请先上架后再登记交易！")
            return
        
        dialog = TransactionDialog(self.root, "登记交易", item)
        if dialog.result:
            try:
                self.transaction_service.add_transaction(
                    item_id=self.selected_item_id,
                    buyer_name=dialog.result['buyer_name'],
                    transaction_price=float(dialog.result['transaction_price']),
                    notes=dialog.result['notes']
                )
                self._refresh_all()
                messagebox.showinfo("成功", "交易登记成功！物品已标记为已售。")
            except ValueError as e:
                messagebox.showerror("错误", f"输入数据无效：{e}")

    def _delete_transaction(self):
        selected = self.transactions_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择一条交易记录！")
            return
        
        item = self.transactions_tree.item(selected[0])
        transaction_id = item['values'][0]
        
        if messagebox.askyesno("确认", "确定要删除这条交易记录吗？\n（注意：物品状态不会自动恢复）"):
            self.transaction_service.delete_transaction(transaction_id)
            self._refresh_transactions()
            self._refresh_statistics()
            messagebox.showinfo("成功", "交易记录删除成功！")

    def _show_about(self):
        messagebox.showinfo("关于", 
            "二手物品交易管理工具 v1.0\n\n"
            "功能：\n"
            "• 物品信息录入与管理\n"
            "• 物品上架、下架、编辑、删除\n"
            "• 交易记录登记\n"
            "• 多条件筛选查询\n"
            "• 统计分析\n"
            "• 数据本地持久化"
        )


class ItemDialog:
    def __init__(self, parent, title, item=None):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x450")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        frame = ttk.Frame(self.dialog, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="名称:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_var = tk.StringVar(value=item.name if item else "")
        ttk.Entry(frame, textvariable=self.name_var, width=30).grid(row=0, column=1, pady=5)
        
        ttk.Label(frame, text="类别:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.category_var = tk.StringVar(value=item.category if item else "")
        ttk.Entry(frame, textvariable=self.category_var, width=30).grid(row=1, column=1, pady=5)
        
        ttk.Label(frame, text="成色:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.condition_var = tk.StringVar(value=item.condition if item else "")
        ttk.Entry(frame, textvariable=self.condition_var, width=30).grid(row=2, column=1, pady=5)
        
        ttk.Label(frame, text="购入价:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.purchase_price_var = tk.StringVar(value=str(item.purchase_price) if item else "0")
        ttk.Entry(frame, textvariable=self.purchase_price_var, width=30).grid(row=3, column=1, pady=5)
        
        ttk.Label(frame, text="售价:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.selling_price_var = tk.StringVar(value=str(item.selling_price) if item else "0")
        ttk.Entry(frame, textvariable=self.selling_price_var, width=30).grid(row=4, column=1, pady=5)
        
        ttk.Label(frame, text="库存:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.stock_var = tk.StringVar(value=str(item.stock) if item else "1")
        ttk.Entry(frame, textvariable=self.stock_var, width=30).grid(row=5, column=1, pady=5)
        
        ttk.Label(frame, text="备注:").grid(row=6, column=0, sticky=tk.NW, pady=5)
        self.notes_text = tk.Text(frame, width=30, height=4)
        self.notes_text.grid(row=6, column=1, pady=5)
        if item and item.notes:
            self.notes_text.insert(tk.END, item.notes)
        
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=7, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="确定", command=self._on_ok).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=self.dialog.destroy).pack(side=tk.LEFT, padx=10)
        
        self.dialog.wait_window()

    def _on_ok(self):
        name = self.name_var.get().strip()
        category = self.category_var.get().strip()
        condition = self.condition_var.get().strip()
        purchase_price = self.purchase_price_var.get().strip()
        selling_price = self.selling_price_var.get().strip()
        stock = self.stock_var.get().strip()
        notes = self.notes_text.get(1.0, tk.END).strip()
        
        if not name:
            messagebox.showwarning("提示", "请输入物品名称！")
            return
        if not category:
            messagebox.showwarning("提示", "请输入物品类别！")
            return
        if not condition:
            messagebox.showwarning("提示", "请输入物品成色！")
            return
        
        self.result = {
            'name': name,
            'category': category,
            'condition': condition,
            'purchase_price': purchase_price,
            'selling_price': selling_price,
            'stock': stock,
            'notes': notes
        }
        self.dialog.destroy()


class TransactionDialog:
    def __init__(self, parent, title, item):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x350")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        frame = ttk.Frame(self.dialog, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text=f"物品: {item.name}").grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=5)
        ttk.Label(frame, text=f"当前售价: ¥{item.selling_price:.2f}").grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        ttk.Label(frame, text="买家姓名:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.buyer_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.buyer_var, width=30).grid(row=2, column=1, pady=5)
        
        ttk.Label(frame, text="成交价格:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.price_var = tk.StringVar(value=str(item.selling_price))
        ttk.Entry(frame, textvariable=self.price_var, width=30).grid(row=3, column=1, pady=5)
        
        ttk.Label(frame, text="备注:").grid(row=4, column=0, sticky=tk.NW, pady=5)
        self.notes_text = tk.Text(frame, width=30, height=4)
        self.notes_text.grid(row=4, column=1, pady=5)
        
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="确定", command=self._on_ok).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=self.dialog.destroy).pack(side=tk.LEFT, padx=10)
        
        self.dialog.wait_window()

    def _on_ok(self):
        buyer_name = self.buyer_var.get().strip()
        transaction_price = self.price_var.get().strip()
        notes = self.notes_text.get(1.0, tk.END).strip()
        
        if not buyer_name:
            messagebox.showwarning("提示", "请输入买家姓名！")
            return
        if not transaction_price:
            messagebox.showwarning("提示", "请输入成交价格！")
            return
        
        self.result = {
            'buyer_name': buyer_name,
            'transaction_price': transaction_price,
            'notes': notes
        }
        self.dialog.destroy()
