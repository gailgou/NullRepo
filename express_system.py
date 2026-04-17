import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import json
import os
from typing import List, Dict, Any, Optional

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
EXPRESS_FILE = os.path.join(DATA_DIR, "express_data.json")
STATISTICS_FILE = os.path.join(DATA_DIR, "statistics.json")

class ExpressManager:
    def __init__(self):
        self.express_data: List[Dict[str, Any]] = []
        self.statistics: Dict[str, Dict[str, int]] = {}
        self.load_data()
    
    def load_data(self):
        if os.path.exists(EXPRESS_FILE):
            try:
                with open(EXPRESS_FILE, 'r', encoding='utf-8') as f:
                    self.express_data = json.load(f)
            except:
                self.express_data = []
        
        if os.path.exists(STATISTICS_FILE):
            try:
                with open(STATISTICS_FILE, 'r', encoding='utf-8') as f:
                    self.statistics = json.load(f)
            except:
                self.statistics = {}
    
    def save_data(self):
        with open(EXPRESS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.express_data, f, ensure_ascii=False, indent=2)
        
        with open(STATISTICS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.statistics, f, ensure_ascii=False, indent=2)
    
    def validate_time_format(self, time_str: str) -> Optional[datetime]:
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
            '%Y-%m-%d'
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(time_str, fmt)
                if fmt == '%Y-%m-%d':
                    dt = dt.replace(hour=datetime.now().hour,
                                    minute=datetime.now().minute,
                                    second=datetime.now().second)
                return dt
            except ValueError:
                continue
        
        return None
    
    def add_express(self, express_id: str, phone_last4: str, 
                     company: str, shelf: str, in_time_str: Optional[str] = None) -> bool:
        for express in self.express_data:
            if express['express_id'] == express_id and express['status'] == '在库':
                return False
        
        if in_time_str:
            in_time = self.validate_time_format(in_time_str)
            if in_time is None:
                return False
            in_time_str = in_time.strftime('%Y-%m-%d %H:%M:%S')
        else:
            in_time = datetime.now()
            in_time_str = in_time.strftime('%Y-%m-%d %H:%M:%S')
        
        express = {
            'express_id': express_id,
            'phone_last4': phone_last4,
            'company': company,
            'in_time': in_time_str,
            'in_date': in_time.strftime('%Y-%m-%d'),
            'shelf': shelf,
            'status': '在库',
            'out_time': None,
            'out_date': None
        }
        self.express_data.append(express)
        
        in_date = in_time.strftime('%Y-%m-%d')
        if in_date not in self.statistics:
            self.statistics[in_date] = {'in_count': 0, 'out_count': 0}
        self.statistics[in_date]['in_count'] += 1
        
        self.save_data()
        return True
    
    def get_express_by_phone(self, phone_last4: str) -> List[Dict[str, Any]]:
        return [e for e in self.express_data if e['phone_last4'] == phone_last4]
    
    def pick_up_express(self, express_id: str) -> bool:
        for express in self.express_data:
            if express['express_id'] == express_id and express['status'] == '在库':
                now = datetime.now()
                express['status'] = '已取件'
                express['out_time'] = now.strftime('%Y-%m-%d %H:%M:%S')
                express['out_date'] = now.strftime('%Y-%m-%d')
                
                today = now.strftime('%Y-%m-%d')
                if today not in self.statistics:
                    self.statistics[today] = {'in_count': 0, 'out_count': 0}
                self.statistics[today]['out_count'] += 1
                
                self.save_data()
                return True
        return False
    
    def search_express(self, status: str = '全部', 
                        start_date: Optional[str] = None,
                        end_date: Optional[str] = None,
                        company: str = '全部') -> List[Dict[str, Any]]:
        result = self.express_data
        
        if status != '全部':
            result = [e for e in result if e['status'] == status]
        
        if company != '全部':
            result = [e for e in result if e['company'] == company]
        
        if start_date:
            result = [e for e in result if e['in_date'] >= start_date]
        
        if end_date:
            result = [e for e in result if e['in_date'] <= end_date]
        
        return result
    
    def is_overdue(self, express: Dict[str, Any]) -> bool:
        if express['status'] != '在库':
            return False
        
        in_time = datetime.strptime(express['in_time'], '%Y-%m-%d %H:%M:%S')
        now = datetime.now()
        return (now - in_time) > timedelta(hours=48)
    
    def get_statistics(self, start_date: Optional[str] = None,
                        end_date: Optional[str] = None) -> Dict[str, Any]:
        total_in = 0
        total_out = 0
        daily_stats = []
        
        for date, stats in sorted(self.statistics.items()):
            if start_date and date < start_date:
                continue
            if end_date and date > end_date:
                continue
            
            total_in += stats['in_count']
            total_out += stats['out_count']
            daily_stats.append({
                'date': date,
                'in_count': stats['in_count'],
                'out_count': stats['out_count']
            })
        
        in_stock = len([e for e in self.express_data if e['status'] == '在库'])
        overdue = len([e for e in self.express_data if e['status'] == '在库' and self.is_overdue(e)])
        
        return {
            'total_in': total_in,
            'total_out': total_out,
            'in_stock': in_stock,
            'overdue': overdue,
            'daily_stats': daily_stats
        }
    
    def get_all_companies(self) -> List[str]:
        companies = set()
        for express in self.express_data:
            companies.add(express['company'])
        return sorted(list(companies))

class ExpressSystem:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("快递管理系统")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        
        self.manager = ExpressManager()
        
        self.style = ttk.Style()
        self.setup_styles()
        
        self.create_main_interface()
    
    def setup_styles(self):
        self.style.theme_use('clam')
        
        self.style.configure('Treeview',
                            background='#FFFFFF',
                            foreground='#000000',
                            fieldbackground='#FFFFFF',
                            rowheight=25,
                            font=('Arial', 11))
        
        self.style.configure('Treeview.Heading',
                            background='#E8E8E8',
                            foreground='#000000',
                            font=('Arial', 11, 'bold'))
        
        self.style.map('Treeview',
                       background=[('selected', '#4A90D9')],
                       foreground=[('selected', '#FFFFFF')])
        
        self.style.configure('TNotebook',
                            background='#F0F0F0',
                            tabposition='n')
        
        self.style.configure('TNotebook.Tab',
                            background='#D8D8D8',
                            foreground='#000000',
                            padding=[15, 8],
                            font=('Arial', 12))
        
        self.style.map('TNotebook.Tab',
                       background=[('selected', '#4A90D9')],
                       foreground=[('selected', '#FFFFFF')])
        
        self.style.configure('TFrame', background='#F5F5F5')
        self.style.configure('TLabel', background='#F5F5F5', font=('Arial', 11))
        self.style.configure('TButton', padding=[10, 5], font=('Arial', 11))
        self.style.configure('TLabelframe', background='#F5F5F5')
        self.style.configure('TLabelframe.Label', background='#F5F5F5', font=('Arial', 12, 'bold'))
        
        self.style.configure('TEntry',
                            fieldbackground='#FFFFFF',
                            foreground='#000000',
                            insertcolor='#000000',
                            insertwidth=2,
                            font=('Arial', 12))
        
        self.style.map('TEntry',
                       fieldbackground=[('focus', '#FFFFFF'), ('!focus', '#FFFFFF')],
                       foreground=[('focus', '#000000'), ('!focus', '#000000')])
    
    def create_main_interface(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        self.in_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.in_frame, text="  📦 快递入库 ")
        self.create_in_tab()
        
        self.out_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.out_frame, text="  🚚 快递取件 ")
        self.create_out_tab()
        
        self.query_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.query_frame, text="  🔍 快递查询 ")
        self.create_query_tab()
        
        self.stats_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.stats_frame, text="  📊 数据统计 ")
        self.create_stats_tab()
    
    def create_in_tab(self):
        main_container = ttk.Frame(self.in_frame)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        form_container = ttk.LabelFrame(main_container, text=" 入库信息填写 ", padding="20")
        form_container.pack(fill=tk.X, pady=10)
        
        form_frame = ttk.Frame(form_container)
        form_frame.pack(pady=10)
        
        ttk.Label(form_frame, text="快递编号:").grid(row=0, column=0, sticky=tk.W, pady=12, padx=15)
        self.express_id_entry = ttk.Entry(form_frame, width=40, font=('Arial', 12))
        self.express_id_entry.grid(row=0, column=1, pady=12, padx=15)
        
        ttk.Label(form_frame, text="手机号后四位:").grid(row=1, column=0, sticky=tk.W, pady=12, padx=15)
        self.phone_entry = ttk.Entry(form_frame, width=40, font=('Arial', 12))
        self.phone_entry.grid(row=1, column=1, pady=12, padx=15)
        
        ttk.Label(form_frame, text="快递公司:").grid(row=2, column=0, sticky=tk.W, pady=12, padx=15)
        self.company_var = tk.StringVar()
        self.company_combo = ttk.Combobox(form_frame, textvariable=self.company_var, width=38, font=('Arial', 12))
        companies = ['顺丰', '中通', '圆通', '申通', '韵达', '极兔', '京东', '邮政', '其他']
        self.company_combo['values'] = companies
        self.company_combo.current(0)
        self.company_combo.grid(row=2, column=1, pady=12, padx=15)
        
        ttk.Label(form_frame, text="入库时间:").grid(row=3, column=0, sticky=tk.W, pady=12, padx=15)
        time_frame = ttk.Frame(form_frame)
        time_frame.grid(row=3, column=1, pady=12, padx=15, sticky=tk.W)
        
        self.in_time_entry = ttk.Entry(time_frame, width=25, font=('Arial', 12))
        self.in_time_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.in_time_entry.insert(0, now_str)
        
        ttk.Button(time_frame, text="当前时间", command=self.set_current_time).pack(side=tk.LEFT)
        
        time_hint = ttk.Label(form_frame, text="(格式: 2024-01-01 12:30:00，留空则使用当前时间)")
        time_hint.grid(row=4, column=1, sticky=tk.W, padx=15, pady=(0, 10))
        
        ttk.Label(form_frame, text="货架号:").grid(row=5, column=0, sticky=tk.W, pady=12, padx=15)
        self.shelf_entry = ttk.Entry(form_frame, width=40, font=('Arial', 12))
        self.shelf_entry.grid(row=5, column=1, pady=12, padx=15)
        
        btn_frame = ttk.Frame(form_container)
        btn_frame.pack(pady=20)
        
        style = ttk.Style()
        style.configure('Success.TButton', font=('Arial', 12, 'bold'), padding=[20, 8])
        style.configure('Reset.TButton', font=('Arial', 12), padding=[20, 8])
        
        ttk.Button(btn_frame, text=" ✅ 确认入库 ", command=self.do_in_express, style='Success.TButton').pack(side=tk.LEFT, padx=20)
        ttk.Button(btn_frame, text=" 🔄 清空表单 ", command=self.clear_in_form, style='Reset.TButton').pack(side=tk.LEFT, padx=20)
        
        list_container = ttk.LabelFrame(main_container, text=" 今日入库记录 ", padding="10")
        list_container.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ('express_id', 'phone_last4', 'company', 'in_time', 'shelf')
        self.in_tree = ttk.Treeview(list_container, columns=columns, show='headings', height=12)
        
        self.in_tree.heading('express_id', text='快递编号')
        self.in_tree.heading('phone_last4', text='手机号后四位')
        self.in_tree.heading('company', text='快递公司')
        self.in_tree.heading('in_time', text='入库时间')
        self.in_tree.heading('shelf', text='货架号')
        
        self.in_tree.column('express_id', width=180, anchor='center')
        self.in_tree.column('phone_last4', width=120, anchor='center')
        self.in_tree.column('company', width=120, anchor='center')
        self.in_tree.column('in_time', width=200, anchor='center')
        self.in_tree.column('shelf', width=100, anchor='center')
        
        scrollbar = ttk.Scrollbar(list_container, orient=tk.VERTICAL, command=self.in_tree.yview)
        self.in_tree.configure(yscrollcommand=scrollbar.set)
        
        self.in_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.refresh_in_list()
    
    def set_current_time(self):
        self.in_time_entry.delete(0, tk.END)
        self.in_time_entry.insert(0, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    
    def clear_in_form(self):
        self.express_id_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.shelf_entry.delete(0, tk.END)
        self.company_combo.current(0)
        self.set_current_time()
    
    def do_in_express(self):
        express_id = self.express_id_entry.get().strip()
        phone_last4 = self.phone_entry.get().strip()
        company = self.company_var.get()
        shelf = self.shelf_entry.get().strip()
        in_time_str = self.in_time_entry.get().strip()
        
        if not express_id:
            messagebox.showerror("错误", "请输入快递编号")
            self.express_id_entry.focus_set()
            return
        
        if not phone_last4 or len(phone_last4) != 4 or not phone_last4.isdigit():
            messagebox.showerror("错误", "请输入正确的手机号后四位（4位数字）")
            self.phone_entry.focus_set()
            return
        
        if not shelf:
            messagebox.showerror("错误", "请输入货架号")
            self.shelf_entry.focus_set()
            return
        
        if in_time_str:
            validated_time = self.manager.validate_time_format(in_time_str)
            if validated_time is None:
                messagebox.showerror("错误", "入库时间格式错误！\n\n请使用以下格式之一：\n- 完整格式：2024-01-01 12:30:00\n- 省略秒：2024-01-01 12:30\n- 仅日期：2024-01-01（自动使用当前时分秒）\n\n或留空使用当前时间")
                self.in_time_entry.focus_set()
                self.in_time_entry.select_range(0, tk.END)
                return
        else:
            in_time_str = None
        
        if self.manager.add_express(express_id, phone_last4, company, shelf, in_time_str):
            messagebox.showinfo("成功", "快递入库成功！")
            self.clear_in_form()
            self.refresh_in_list()
        else:
            existing = [e for e in self.manager.express_data 
                       if e['express_id'] == express_id and e['status'] == '在库']
            if existing:
                messagebox.showerror("错误", "该快递编号已存在且在库中")
            else:
                messagebox.showerror("错误", "入库失败，请检查输入信息")
    
    def refresh_in_list(self):
        for item in self.in_tree.get_children():
            self.in_tree.delete(item)
        
        today = datetime.now().strftime('%Y-%m-%d')
        today_express = [e for e in self.manager.express_data if e['in_date'] == today]
        
        for express in sorted(today_express, key=lambda x: x['in_time'], reverse=True):
            self.in_tree.insert('', tk.END, values=(
                express['express_id'],
                express['phone_last4'],
                express['company'],
                express['in_time'],
                express['shelf']
            ))
    
    def create_out_tab(self):
        main_container = ttk.Frame(self.out_frame)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        search_container = ttk.LabelFrame(main_container, text=" 快速查询 ", padding="20")
        search_container.pack(fill=tk.X, pady=10)
        
        search_frame = ttk.Frame(search_container)
        search_frame.pack(pady=10)
        
        ttk.Label(search_frame, text="手机号后四位:").pack(side=tk.LEFT, padx=15)
        self.out_phone_entry = ttk.Entry(search_frame, width=25, font=('Arial', 14))
        self.out_phone_entry.pack(side=tk.LEFT, padx=15)
        
        style = ttk.Style()
        style.configure('Primary.TButton', font=('Arial', 12, 'bold'), padding=[15, 8])
        
        ttk.Button(search_frame, text=" 🔍 查询快递 ", command=self.search_out_express, style='Primary.TButton').pack(side=tk.LEFT, padx=15)
        ttk.Button(search_frame, text=" 🔄 清空 ", command=self.clear_out_search).pack(side=tk.LEFT, padx=15)
        
        list_container = ttk.LabelFrame(main_container, text=" 待取快递列表 ", padding="10")
        list_container.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ('express_id', 'phone_last4', 'company', 'in_time', 'shelf', 'overdue')
        self.out_tree = ttk.Treeview(list_container, columns=columns, show='headings', height=15)
        
        self.out_tree.heading('express_id', text='快递编号')
        self.out_tree.heading('phone_last4', text='手机号后四位')
        self.out_tree.heading('company', text='快递公司')
        self.out_tree.heading('in_time', text='入库时间')
        self.out_tree.heading('shelf', text='货架号')
        self.out_tree.heading('overdue', text='状态')
        
        self.out_tree.column('express_id', width=180, anchor='center')
        self.out_tree.column('phone_last4', width=120, anchor='center')
        self.out_tree.column('company', width=120, anchor='center')
        self.out_tree.column('in_time', width=200, anchor='center')
        self.out_tree.column('shelf', width=100, anchor='center')
        self.out_tree.column('overdue', width=120, anchor='center')
        
        scrollbar = ttk.Scrollbar(list_container, orient=tk.VERTICAL, command=self.out_tree.yview)
        self.out_tree.configure(yscrollcommand=scrollbar.set)
        
        self.out_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.out_tree.tag_configure('overdue', foreground='#FF0000', background='#FFF0F0', font=('Arial', 11, 'bold'))
        self.out_tree.tag_configure('normal', foreground='#000000', background='#FFFFFF')
        
        btn_container = ttk.Frame(main_container)
        btn_container.pack(pady=20)
        
        style.configure('Success.TButton', font=('Arial', 12, 'bold'), padding=[20, 8])
        style.configure('Warning.TButton', font=('Arial', 12, 'bold'), padding=[20, 8])
        
        ttk.Button(btn_container, text=" ✅ 选中取件 ", command=self.do_pick_up, style='Success.TButton').pack(side=tk.LEFT, padx=30)
        ttk.Button(btn_container, text=" 📦 全部取件 ", command=self.do_pick_up_all, style='Warning.TButton').pack(side=tk.LEFT, padx=30)
        
        self.current_search_result = []
    
    def clear_out_search(self):
        self.out_phone_entry.delete(0, tk.END)
        self.current_search_result = []
        for item in self.out_tree.get_children():
            self.out_tree.delete(item)
    
    def search_out_express(self):
        phone_last4 = self.out_phone_entry.get().strip()
        
        if not phone_last4 or len(phone_last4) != 4 or not phone_last4.isdigit():
            messagebox.showerror("错误", "请输入正确的手机号后四位（4位数字）")
            return
        
        self.current_search_result = [
            e for e in self.manager.get_express_by_phone(phone_last4)
            if e['status'] == '在库'
        ]
        
        for item in self.out_tree.get_children():
            self.out_tree.delete(item)
        
        if not self.current_search_result:
            messagebox.showinfo("提示", "该手机号下没有待取快递")
            return
        
        for express in self.current_search_result:
            is_overdue = self.manager.is_overdue(express)
            tag = 'overdue' if is_overdue else 'normal'
            status_text = "⚠️ 已超时" if is_overdue else "✓ 正常"
            
            self.out_tree.insert('', tk.END, values=(
                express['express_id'],
                express['phone_last4'],
                express['company'],
                express['in_time'],
                express['shelf'],
                status_text
            ), tags=(tag,))
    
    def do_pick_up(self):
        selected = self.out_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择要取件的快递")
            return
        
        success_count = 0
        for item in selected:
            values = self.out_tree.item(item, 'values')
            express_id = values[0]
            if self.manager.pick_up_express(express_id):
                success_count += 1
        
        messagebox.showinfo("成功", f"成功取件 {success_count} 个快递")
        self.search_out_express()
    
    def do_pick_up_all(self):
        if not self.current_search_result:
            messagebox.showwarning("提示", "没有待取的快递")
            return
        
        success_count = 0
        for express in self.current_search_result:
            if self.manager.pick_up_express(express['express_id']):
                success_count += 1
        
        messagebox.showinfo("成功", f"成功取件 {success_count} 个快递")
        self.search_out_express()
    
    def create_query_tab(self):
        main_container = ttk.Frame(self.query_frame)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        filter_container = ttk.LabelFrame(main_container, text=" 筛选条件 ", padding="15")
        filter_container.pack(fill=tk.X, pady=10)
        
        row1 = ttk.Frame(filter_container)
        row1.pack(fill=tk.X, pady=8)
        
        ttk.Label(row1, text="快递状态:").pack(side=tk.LEFT, padx=15)
        self.query_status_var = tk.StringVar(value='全部')
        status_combo = ttk.Combobox(row1, textvariable=self.query_status_var, width=15, font=('Arial', 11))
        status_combo['values'] = ['全部', '在库', '已取件']
        status_combo.pack(side=tk.LEFT, padx=15)
        
        ttk.Label(row1, text="快递公司:").pack(side=tk.LEFT, padx=15)
        self.query_company_var = tk.StringVar(value='全部')
        company_combo = ttk.Combobox(row1, textvariable=self.query_company_var, width=15, font=('Arial', 11))
        companies = ['全部'] + self.manager.get_all_companies()
        if '全部' not in companies or len(companies) <= 1:
            companies = ['全部', '顺丰', '中通', '圆通', '申通', '韵达', '极兔', '京东', '邮政', '其他']
        company_combo['values'] = companies
        company_combo.pack(side=tk.LEFT, padx=15)
        
        row2 = ttk.Frame(filter_container)
        row2.pack(fill=tk.X, pady=8)
        
        ttk.Label(row2, text="入库日期从:").pack(side=tk.LEFT, padx=15)
        self.query_start_date = ttk.Entry(row2, width=15, font=('Arial', 11))
        self.query_start_date.pack(side=tk.LEFT, padx=8)
        ttk.Label(row2, text="(格式: 2024-01-01)").pack(side=tk.LEFT, padx=2)
        
        ttk.Label(row2, text="至:").pack(side=tk.LEFT, padx=20)
        self.query_end_date = ttk.Entry(row2, width=15, font=('Arial', 11))
        self.query_end_date.pack(side=tk.LEFT, padx=8)
        ttk.Label(row2, text="(格式: 2024-01-01)").pack(side=tk.LEFT, padx=2)
        
        btn_frame = ttk.Frame(filter_container)
        btn_frame.pack(pady=15)
        
        style = ttk.Style()
        style.configure('Primary.TButton', font=('Arial', 11, 'bold'), padding=[15, 6])
        
        ttk.Button(btn_frame, text=" 🔍 查询 ", command=self.do_query, style='Primary.TButton').pack(side=tk.LEFT, padx=20)
        ttk.Button(btn_frame, text=" 🔄 重置 ", command=self.reset_query).pack(side=tk.LEFT, padx=20)
        
        list_container = ttk.LabelFrame(main_container, text=" 查询结果 ", padding="10")
        list_container.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ('express_id', 'phone_last4', 'company', 'in_time', 'shelf', 'status', 'overdue')
        self.query_tree = ttk.Treeview(list_container, columns=columns, show='headings', height=18)
        
        self.query_tree.heading('express_id', text='快递编号')
        self.query_tree.heading('phone_last4', text='手机号后四位')
        self.query_tree.heading('company', text='快递公司')
        self.query_tree.heading('in_time', text='入库时间')
        self.query_tree.heading('shelf', text='货架号')
        self.query_tree.heading('status', text='状态')
        self.query_tree.heading('overdue', text='超时状态')
        
        self.query_tree.column('express_id', width=160, anchor='center')
        self.query_tree.column('phone_last4', width=110, anchor='center')
        self.query_tree.column('company', width=110, anchor='center')
        self.query_tree.column('in_time', width=180, anchor='center')
        self.query_tree.column('shelf', width=90, anchor='center')
        self.query_tree.column('status', width=90, anchor='center')
        self.query_tree.column('overdue', width=100, anchor='center')
        
        scrollbar = ttk.Scrollbar(list_container, orient=tk.VERTICAL, command=self.query_tree.yview)
        self.query_tree.configure(yscrollcommand=scrollbar.set)
        
        self.query_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.query_tree.tag_configure('overdue', foreground='#FF0000', background='#FFF0F0', font=('Arial', 11, 'bold'))
        self.query_tree.tag_configure('normal', foreground='#000000', background='#FFFFFF')
        
        self.do_query()
    
    def reset_query(self):
        self.query_status_var.set('全部')
        self.query_company_var.set('全部')
        self.query_start_date.delete(0, tk.END)
        self.query_end_date.delete(0, tk.END)
        self.do_query()
    
    def do_query(self):
        status = self.query_status_var.get()
        company = self.query_company_var.get()
        start_date = self.query_start_date.get().strip() or None
        end_date = self.query_end_date.get().strip() or None
        
        if start_date:
            try:
                datetime.strptime(start_date, '%Y-%m-%d')
            except:
                messagebox.showerror("错误", "开始日期格式错误，请使用 YYYY-MM-DD 格式")
                return
        
        if end_date:
            try:
                datetime.strptime(end_date, '%Y-%m-%d')
            except:
                messagebox.showerror("错误", "结束日期格式错误，请使用 YYYY-MM-DD 格式")
                return
        
        result = self.manager.search_express(status, start_date, end_date, company)
        
        for item in self.query_tree.get_children():
            self.query_tree.delete(item)
        
        for express in sorted(result, key=lambda x: x['in_time'], reverse=True):
            is_overdue = self.manager.is_overdue(express)
            tag = 'overdue' if is_overdue else 'normal'
            overdue_text = "⚠️ 已超时" if is_overdue and express['status'] == '在库' else "✓ 正常"
            
            self.query_tree.insert('', tk.END, values=(
                express['express_id'],
                express['phone_last4'],
                express['company'],
                express['in_time'],
                express['shelf'],
                express['status'],
                overdue_text
            ), tags=(tag,))
    
    def create_stats_tab(self):
        main_container = ttk.Frame(self.stats_frame)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        filter_container = ttk.LabelFrame(main_container, text=" 统计筛选 ", padding="15")
        filter_container.pack(fill=tk.X, pady=10)
        
        filter_frame = ttk.Frame(filter_container)
        filter_frame.pack(pady=10)
        
        ttk.Label(filter_frame, text="统计日期从:").pack(side=tk.LEFT, padx=15)
        self.stats_start_date = ttk.Entry(filter_frame, width=15, font=('Arial', 11))
        self.stats_start_date.pack(side=tk.LEFT, padx=8)
        
        ttk.Label(filter_frame, text="至:").pack(side=tk.LEFT, padx=20)
        self.stats_end_date = ttk.Entry(filter_frame, width=15, font=('Arial', 11))
        self.stats_end_date.pack(side=tk.LEFT, padx=8)
        
        style = ttk.Style()
        style.configure('Primary.TButton', font=('Arial', 11, 'bold'), padding=[15, 6])
        
        ttk.Button(filter_frame, text=" 📊 统计 ", command=self.do_statistics, style='Primary.TButton').pack(side=tk.LEFT, padx=25)
        ttk.Button(filter_frame, text=" 📈 全部统计 ", command=self.do_all_statistics).pack(side=tk.LEFT, padx=15)
        
        summary_container = ttk.LabelFrame(main_container, text=" 统计概览 ", padding="15")
        summary_container.pack(fill=tk.X, pady=10)
        
        self.stats_summary = {}
        labels = ['📦 总入库量', '🚚 总取件量', '📭 当前在库', '⚠️ 超时未取']
        
        summary_frame = ttk.Frame(summary_container)
        summary_frame.pack(pady=10)
        
        for i, label in enumerate(labels):
            card_frame = ttk.Frame(summary_frame, relief='raised', borderwidth=2)
            card_frame.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=20, pady=10)
            
            label_frame = ttk.Frame(card_frame)
            label_frame.pack(fill=tk.X, padx=30, pady=(15, 5))
            
            ttk.Label(label_frame, text=label, font=('Arial', 12)).pack()
            
            value_frame = ttk.Frame(card_frame)
            value_frame.pack(fill=tk.X, padx=30, pady=(5, 15))
            
            self.stats_summary[label] = ttk.Label(value_frame, text='0', font=('Arial', 24, 'bold'))
            self.stats_summary[label].pack()
        
        list_container = ttk.LabelFrame(main_container, text=" 每日统计明细 ", padding="10")
        list_container.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ('date', 'in_count', 'out_count', 'net_increase')
        self.stats_tree = ttk.Treeview(list_container, columns=columns, show='headings', height=18)
        
        self.stats_tree.heading('date', text='日期')
        self.stats_tree.heading('in_count', text='入库量')
        self.stats_tree.heading('out_count', text='取件量')
        self.stats_tree.heading('net_increase', text='净增')
        
        self.stats_tree.column('date', width=180, anchor='center')
        self.stats_tree.column('in_count', width=120, anchor='center')
        self.stats_tree.column('out_count', width=120, anchor='center')
        self.stats_tree.column('net_increase', width=120, anchor='center')
        
        scrollbar = ttk.Scrollbar(list_container, orient=tk.VERTICAL, command=self.stats_tree.yview)
        self.stats_tree.configure(yscrollcommand=scrollbar.set)
        
        self.stats_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.do_all_statistics()
    
    def do_all_statistics(self):
        self.stats_start_date.delete(0, tk.END)
        self.stats_end_date.delete(0, tk.END)
        self.show_statistics(None, None)
    
    def do_statistics(self):
        start_date = self.stats_start_date.get().strip() or None
        end_date = self.stats_end_date.get().strip() or None
        
        if start_date:
            try:
                datetime.strptime(start_date, '%Y-%m-%d')
            except:
                messagebox.showerror("错误", "开始日期格式错误，请使用 YYYY-MM-DD 格式")
                return
        
        if end_date:
            try:
                datetime.strptime(end_date, '%Y-%m-%d')
            except:
                messagebox.showerror("错误", "结束日期格式错误，请使用 YYYY-MM-DD 格式")
                return
        
        self.show_statistics(start_date, end_date)
    
    def show_statistics(self, start_date, end_date):
        stats = self.manager.get_statistics(start_date, end_date)
        
        self.stats_summary['📦 总入库量'].config(text=str(stats['total_in']))
        self.stats_summary['🚚 总取件量'].config(text=str(stats['total_out']))
        self.stats_summary['📭 当前在库'].config(text=str(stats['in_stock']))
        
        overdue_text = str(stats['overdue'])
        if stats['overdue'] > 0:
            self.stats_summary['⚠️ 超时未取'].config(text=overdue_text, foreground='#FF0000')
        else:
            self.stats_summary['⚠️ 超时未取'].config(text=overdue_text, foreground='#008000')
        
        for item in self.stats_tree.get_children():
            self.stats_tree.delete(item)
        
        for daily in stats['daily_stats']:
            net = daily['in_count'] - daily['out_count']
            net_text = f"+{net}" if net > 0 else str(net)
            
            tag = 'normal'
            if net < 0:
                tag = 'negative'
            
            self.stats_tree.insert('', tk.END, values=(
                daily['date'],
                daily['in_count'],
                daily['out_count'],
                net_text
            ), tags=(tag,))

def main():
    root = tk.Tk()
    app = ExpressSystem(root)
    root.mainloop()

if __name__ == '__main__':
    main()