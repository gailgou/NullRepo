import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from excel_processor import ExcelProcessor
import pandas as pd


class ExcelToolApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Excel 处理工具")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 600)
        
        self.processor = ExcelProcessor()
        self.filtered_data = None
        
        self.create_widgets()
        
    def create_widgets(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.file_tab = ttk.Frame(self.notebook)
        self.clean_tab = ttk.Frame(self.notebook)
        self.stats_tab = ttk.Frame(self.notebook)
        self.filter_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.file_tab, text="文件读取")
        self.notebook.add(self.clean_tab, text="数据清洗")
        self.notebook.add(self.stats_tab, text="数据统计")
        self.notebook.add(self.filter_tab, text="数据筛选")
        
        self.create_file_tab()
        self.create_clean_tab()
        self.create_stats_tab()
        self.create_filter_tab()
        
        self.status_var = tk.StringVar(value="就绪")
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def create_file_tab(self):
        input_frame = ttk.LabelFrame(self.file_tab, text="文件选择", padding=10)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(input_frame, text="文件路径:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.file_path_var = tk.StringVar()
        self.file_entry = ttk.Entry(input_frame, textvariable=self.file_path_var, width=80)
        self.file_entry.grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)
        
        self.browse_btn = ttk.Button(input_frame, text="浏览", command=self.browse_file)
        self.browse_btn.grid(row=0, column=2, padx=5, pady=5)
        
        ttk.Label(input_frame, text="选择Sheet:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.sheet_var = tk.StringVar()
        self.sheet_combo = ttk.Combobox(input_frame, textvariable=self.sheet_var, state="readonly")
        self.sheet_combo.grid(row=1, column=1, padx=5, pady=5, sticky=tk.EW)
        
        self.load_btn = ttk.Button(input_frame, text="加载数据", command=self.load_data, state=tk.DISABLED)
        self.load_btn.grid(row=1, column=2, padx=5, pady=5)
        
        input_frame.columnconfigure(1, weight=1)
        
        info_frame = ttk.LabelFrame(self.file_tab, text="文件信息", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.info_label = ttk.Label(info_frame, text="未加载文件")
        self.info_label.pack(anchor=tk.W)
        
        preview_frame = ttk.LabelFrame(self.file_tab, text="数据预览（前20行）", padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ("#",)
        self.preview_tree = ttk.Treeview(preview_frame, columns=columns, show="headings")
        self.preview_tree.heading("#", text="序号")
        self.preview_tree.column("#", width=50)
        
        scrollbar_y = ttk.Scrollbar(preview_frame, orient=tk.VERTICAL, command=self.preview_tree.yview)
        scrollbar_x = ttk.Scrollbar(preview_frame, orient=tk.HORIZONTAL, command=self.preview_tree.xview)
        self.preview_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.preview_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
    def create_clean_tab(self):
        clean_frame = ttk.LabelFrame(self.clean_tab, text="数据清洗操作", padding=10)
        clean_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(clean_frame, text="删除空行", command=self.remove_empty_rows).pack(side=tk.LEFT, padx=10, pady=5)
        ttk.Button(clean_frame, text="删除重复行", command=self.remove_duplicates).pack(side=tk.LEFT, padx=10, pady=5)
        ttk.Button(clean_frame, text="删除含emoji的行", command=self.remove_emoji_rows).pack(side=tk.LEFT, padx=10, pady=5)
        
        result_frame = ttk.LabelFrame(self.clean_tab, text="操作结果", padding=10)
        result_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.clean_result_label = ttk.Label(result_frame, text="请先加载数据")
        self.clean_result_label.pack(anchor=tk.W)
        
        preview_frame = ttk.LabelFrame(self.clean_tab, text="当前数据预览", padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ("#",)
        self.clean_tree = ttk.Treeview(preview_frame, columns=columns, show="headings")
        self.clean_tree.heading("#", text="序号")
        self.clean_tree.column("#", width=50)
        
        scrollbar_y = ttk.Scrollbar(preview_frame, orient=tk.VERTICAL, command=self.clean_tree.yview)
        scrollbar_x = ttk.Scrollbar(preview_frame, orient=tk.HORIZONTAL, command=self.clean_tree.xview)
        self.clean_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.clean_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        export_frame = ttk.Frame(self.clean_tab)
        export_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(export_frame, text="导出当前数据", command=lambda: self.export_data("clean")).pack(side=tk.RIGHT)
        
    def create_stats_tab(self):
        select_frame = ttk.LabelFrame(self.stats_tab, text="选择统计列", padding=10)
        select_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(select_frame, text="选择列:").pack(side=tk.LEFT, padx=5)
        self.stats_column_var = tk.StringVar()
        self.stats_combo = ttk.Combobox(select_frame, textvariable=self.stats_column_var, state="readonly", width=30)
        self.stats_combo.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(select_frame, text="计算统计", command=self.calculate_stats).pack(side=tk.LEFT, padx=10)
        
        result_frame = ttk.LabelFrame(self.stats_tab, text="统计结果", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ("指标", "值")
        self.stats_tree = ttk.Treeview(result_frame, columns=columns, show="headings", height=8)
        self.stats_tree.heading("指标", text="指标")
        self.stats_tree.heading("值", text="值")
        self.stats_tree.column("指标", width=150)
        self.stats_tree.column("值", width=300)
        
        self.stats_tree.pack(fill=tk.BOTH, expand=True)
        
        self.stats_result_label = ttk.Label(result_frame, text="请选择列并计算统计")
        self.stats_result_label.pack(pady=10)
        
    def create_filter_tab(self):
        condition_frame = ttk.LabelFrame(self.filter_tab, text="筛选条件", padding=10)
        condition_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.condition_frames = []
        self.conditions_container = ttk.Frame(condition_frame)
        self.conditions_container.pack(fill=tk.X)
        
        self.add_condition_btn = ttk.Button(condition_frame, text="添加条件", command=self.add_condition)
        self.add_condition_btn.pack(side=tk.LEFT, padx=5, pady=10)
        
        self.remove_condition_btn = ttk.Button(condition_frame, text="删除最后条件", command=self.remove_last_condition)
        self.remove_condition_btn.pack(side=tk.LEFT, padx=5, pady=10)
        
        ttk.Label(condition_frame, text="提示：多个条件为 AND 关系").pack(side=tk.LEFT, padx=20)
        
        action_frame = ttk.Frame(condition_frame)
        action_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(action_frame, text="筛选数据", command=self.filter_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="重置条件", command=self.reset_conditions).pack(side=tk.LEFT, padx=5)
        
        result_frame = ttk.LabelFrame(self.filter_tab, text="筛选结果", padding=10)
        result_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.filter_result_label = ttk.Label(result_frame, text="请设置筛选条件")
        self.filter_result_label.pack(anchor=tk.W)
        
        preview_frame = ttk.LabelFrame(self.filter_tab, text="筛选结果预览", padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ("#",)
        self.filter_tree = ttk.Treeview(preview_frame, columns=columns, show="headings")
        self.filter_tree.heading("#", text="序号")
        self.filter_tree.column("#", width=50)
        
        scrollbar_y = ttk.Scrollbar(preview_frame, orient=tk.VERTICAL, command=self.filter_tree.yview)
        scrollbar_x = ttk.Scrollbar(preview_frame, orient=tk.HORIZONTAL, command=self.filter_tree.xview)
        self.filter_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.filter_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        export_frame = ttk.Frame(self.filter_tab)
        export_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(export_frame, text="导出筛选结果", command=lambda: self.export_data("filter")).pack(side=tk.RIGHT)
        
    def browse_file(self):
        file_path = filedialog.askopenfilename(
            title="选择Excel文件",
            filetypes=[("Excel文件", "*.xlsx"), ("所有文件", "*.*")]
        )
        if file_path:
            self.file_path_var.set(file_path)
            result = self.processor.get_sheet_names(file_path)
            if result['success']:
                self.sheet_combo['values'] = result['sheet_names']
                if result['sheet_names']:
                    self.sheet_combo.set(result['sheet_names'][0])
                self.load_btn['state'] = tk.NORMAL
                self.status_var.set(f"已选择文件: {file_path}")
            else:
                messagebox.showerror("错误", f"无法读取文件: {result['error']}")
                
    def load_data(self):
        file_path = self.file_path_var.get()
        sheet_name = self.sheet_var.get()
        
        if not file_path:
            messagebox.showwarning("警告", "请先选择文件")
            return
        
        self.status_var.set("正在加载数据...")
        self.root.update()
        
        result = self.processor.read_excel(file_path, sheet_name if sheet_name else None)
        
        if result['success']:
            self.info_label.config(text=f"Sheet: {result['sheet_name']}, 列数: {len(result['columns'])}, 行数: {result['row_count']}")
            self.update_preview_trees()
            self.update_stats_combo()
            self.clean_result_label.config(text=f"已加载 {result['row_count']} 行数据")
            self.filter_result_label.config(text="请设置筛选条件")
            self.filtered_data = None
            
            self.reset_conditions()
            for i in range(2):
                self.add_condition()
            
            self.status_var.set(f"数据加载成功: {result['row_count']} 行")
            messagebox.showinfo("成功", f"数据加载成功！\n共 {result['row_count']} 行数据")
        else:
            messagebox.showerror("错误", f"加载数据失败: {result['error']}")
            self.status_var.set("数据加载失败")
            
    def update_preview_trees(self):
        preview_result = self.processor.get_preview(20)
        if not preview_result['success']:
            return
        
        columns = preview_result['columns']
        data = preview_result['data']
        
        for tree in [self.preview_tree, self.clean_tree]:
            for item in tree.get_children():
                tree.delete(item)
            
            old_cols = list(tree['columns'])
            tree['columns'] = ("#",) + tuple(columns)
            
            tree.heading("#", text="序号")
            tree.column("#", width=50)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=100, anchor=tk.W)
        
        for idx, row in enumerate(data, 1):
            values = [idx] + [row.get(col, "") for col in columns]
            self.preview_tree.insert("", tk.END, values=values)
            self.clean_tree.insert("", tk.END, values=values)
            
    def update_stats_combo(self):
        preview_result = self.processor.get_preview(1)
        if preview_result['success']:
            self.stats_combo['values'] = preview_result['columns']
            if preview_result['columns']:
                self.stats_combo.set(preview_result['columns'][0])
                
    def remove_empty_rows(self):
        if self.processor.df is None:
            messagebox.showwarning("警告", "请先加载数据")
            return
        
        result = self.processor.remove_empty_rows()
        if result['success']:
            self.clean_result_label.config(
                text=f"删除空行完成：原 {result['original_count']} 行，删除 {result['removed_count']} 行，剩余 {result['new_count']} 行"
            )
            self.update_preview_trees()
            self.status_var.set(f"已删除 {result['removed_count']} 个空行")
        else:
            messagebox.showerror("错误", result['error'])
            
    def remove_duplicates(self):
        if self.processor.df is None:
            messagebox.showwarning("警告", "请先加载数据")
            return
        
        result = self.processor.remove_duplicates()
        if result['success']:
            self.clean_result_label.config(
                text=f"删除重复行完成：原 {result['original_count']} 行，删除 {result['removed_count']} 行，剩余 {result['new_count']} 行"
            )
            self.update_preview_trees()
            self.status_var.set(f"已删除 {result['removed_count']} 个重复行")
        else:
            messagebox.showerror("错误", result['error'])
            
    def remove_emoji_rows(self):
        if self.processor.df is None:
            messagebox.showwarning("警告", "请先加载数据")
            return
        
        result = self.processor.remove_emoji_rows()
        if result['success']:
            self.clean_result_label.config(
                text=f"删除含emoji行完成：原 {result['original_count']} 行，删除 {result['removed_count']} 行，剩余 {result['new_count']} 行"
            )
            self.update_preview_trees()
            self.status_var.set(f"已删除 {result['removed_count']} 个含emoji的行")
        else:
            messagebox.showerror("错误", result['error'])
            
    def calculate_stats(self):
        if self.processor.df is None:
            messagebox.showwarning("警告", "请先加载数据")
            return
        
        column = self.stats_column_var.get()
        if not column:
            messagebox.showwarning("警告", "请选择要统计的列")
            return
        
        self.status_var.set("正在计算统计...")
        self.root.update()
        
        result = self.processor.statistics(column)
        
        for item in self.stats_tree.get_children():
            self.stats_tree.delete(item)
        
        if result['success']:
            stats_data = [
                ("统计列", result['column']),
                ("总行数", result['total_count']),
                ("有效数值行数", result['valid_count']),
                ("求和", f"{result['sum']:.4f}"),
                ("平均值", f"{result['mean']:.4f}"),
                ("最大值", f"{result['max']:.4f}"),
                ("最小值", f"{result['min']:.4f}")
            ]
            
            for metric, value in stats_data:
                self.stats_tree.insert("", tk.END, values=(metric, value))
            
            self.stats_result_label.config(text="统计计算完成")
            self.status_var.set(f"统计完成: {column}")
        else:
            self.stats_result_label.config(text=f"错误: {result['error']}")
            messagebox.showerror("错误", result['error'])
            self.status_var.set("统计计算失败")
            
    def add_condition(self):
        preview_result = self.processor.get_preview(1)
        columns = preview_result['columns'] if preview_result['success'] else []
        
        frame = ttk.Frame(self.conditions_container)
        frame.pack(fill=tk.X, pady=2)
        
        col_var = tk.StringVar()
        col_combo = ttk.Combobox(frame, textvariable=col_var, values=columns, state="readonly", width=20)
        col_combo.pack(side=tk.LEFT, padx=5)
        
        operators = ["==", "!=", ">", ">=", "<", "<=", "contains", "starts_with", "ends_with"]
        op_var = tk.StringVar(value="==")
        op_combo = ttk.Combobox(frame, textvariable=op_var, values=operators, state="readonly", width=15)
        op_combo.pack(side=tk.LEFT, padx=5)
        
        val_var = tk.StringVar()
        val_entry = ttk.Entry(frame, textvariable=val_var, width=30)
        val_entry.pack(side=tk.LEFT, padx=5)
        
        self.condition_frames.append({
            'frame': frame,
            'col_var': col_var,
            'col_combo': col_combo,
            'op_var': op_var,
            'val_var': val_var
        })
        
    def remove_last_condition(self):
        if len(self.condition_frames) > 0:
            last = self.condition_frames.pop()
            last['frame'].destroy()
            
    def reset_conditions(self):
        for cond in self.condition_frames:
            cond['frame'].destroy()
        self.condition_frames = []
        self.filtered_data = None
        
        for item in self.filter_tree.get_children():
            self.filter_tree.delete(item)
            
    def filter_data(self):
        if self.processor.df is None:
            messagebox.showwarning("警告", "请先加载数据")
            return
        
        conditions = []
        for cond in self.condition_frames:
            col = cond['col_var'].get()
            op = cond['op_var'].get()
            val = cond['val_var'].get()
            
            if col and val:
                conditions.append({
                    'column': col,
                    'operator': op,
                    'value': val
                })
        
        if not conditions:
            messagebox.showwarning("警告", "请设置至少一个筛选条件")
            return
        
        self.status_var.set("正在筛选数据...")
        self.root.update()
        
        result = self.processor.filter_data(conditions)
        
        if result['success']:
            self.filtered_data = result['data']
            self.filter_result_label.config(
                text=f"筛选完成：原 {result['original_count']} 行，筛选后 {result['filtered_count']} 行"
            )
            
            self.update_filter_tree(result['data'])
            self.status_var.set(f"筛选完成: {result['filtered_count']} 行")
        else:
            messagebox.showerror("错误", result['error'])
            self.status_var.set("筛选失败")
            
    def update_filter_tree(self, df: pd.DataFrame):
        for item in self.filter_tree.get_children():
            self.filter_tree.delete(item)
        
        if df is None or len(df) == 0:
            return
        
        columns = list(df.columns)
        self.filter_tree['columns'] = ("#",) + tuple(columns)
        
        self.filter_tree.heading("#", text="序号")
        self.filter_tree.column("#", width=50)
        
        for col in columns:
            self.filter_tree.heading(col, text=col)
            self.filter_tree.column(col, width=100, anchor=tk.W)
        
        for idx, (_, row) in enumerate(df.head(20).iterrows(), 1):
            values = [idx] + [row.get(col, "") for col in columns]
            self.filter_tree.insert("", tk.END, values=values)
            
    def export_data(self, data_type: str):
        if data_type == "filter":
            if self.filtered_data is None:
                messagebox.showwarning("警告", "请先筛选数据")
                return
            df_to_export = self.filtered_data
        else:
            if self.processor.df is None:
                messagebox.showwarning("警告", "请先加载数据")
                return
            df_to_export = self.processor.df
        
        file_path = filedialog.asksaveasfilename(
            title="保存Excel文件",
            defaultextension=".xlsx",
            filetypes=[("Excel文件", "*.xlsx"), ("所有文件", "*.*")]
        )
        
        if file_path:
            self.status_var.set("正在导出数据...")
            self.root.update()
            
            result = self.processor.export_excel(file_path, df_to_export)
            
            if result['success']:
                messagebox.showinfo("成功", f"数据导出成功！\n共 {result['row_count']} 行数据")
                self.status_var.set(f"导出成功: {result['row_count']} 行")
            else:
                messagebox.showerror("错误", f"导出失败: {result['error']}")
                self.status_var.set("导出失败")


def main():
    root = tk.Tk()
    app = ExcelToolApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
