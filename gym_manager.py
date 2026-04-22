#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
健身房会员管理工具 - 本地桌面版
基于 Python Tkinter，数据存储在 JSON 文件中
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import csv
from datetime import datetime, timedelta
from tkcalendar import DateEntry

class GymMemberManager:
    def __init__(self, root):
        self.root = root
        self.root.title("健身房会员管理系统 v1.0")
        self.root.geometry("1200x700")
        self.root.resizable(True, True)
        
        self.config = self.load_config()
        self.members = self.load_members()
        self.logs = self.load_logs()
        
        self.selected_member_id = None
        self.buttons = {}
        
        self.create_widgets()
        self.refresh_member_list()
        self.update_button_states()
        
    def load_config(self):
        config_path = os.path.join(os.path.dirname(__file__), 'config.json')
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def load_members(self):
        data_path = os.path.join(os.path.dirname(__file__), self.config['data_file'])
        if os.path.exists(data_path):
            with open(data_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def save_members(self):
        data_path = os.path.join(os.path.dirname(__file__), self.config['data_file'])
        with open(data_path, 'w', encoding='utf-8') as f:
            json.dump(self.members, f, ensure_ascii=False, indent=2)
    
    def load_logs(self):
        log_path = os.path.join(os.path.dirname(__file__), self.config['log_file'])
        if os.path.exists(log_path):
            with open(log_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def save_logs(self):
        log_path = os.path.join(os.path.dirname(__file__), self.config['log_file'])
        with open(log_path, 'w', encoding='utf-8') as f:
            json.dump(self.logs, f, ensure_ascii=False, indent=2)
    
    def add_log(self, action, member_name, details, result="成功"):
        log_entry = {
            "id": len(self.logs) + 1,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "action": action,
            "member_name": member_name,
            "details": details,
            "result": result
        }
        self.logs.insert(0, log_entry)
        self.save_logs()
        self.refresh_log_list()
    
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.create_member_management_section(left_frame)
        self.create_log_section(right_frame)
    
    def create_member_management_section(self, parent):
        title_frame = ttk.Frame(parent)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(title_frame, text="会员管理", font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        
        search_frame = ttk.Frame(parent)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="搜索:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", self.on_search)
        
        ttk.Label(search_frame, text="卡种:").pack(side=tk.LEFT, padx=(0, 5))
        self.card_type_var = tk.StringVar()
        card_types = ["全部"] + [ct['name'] for ct in self.config['card_types']]
        self.card_type_combo = ttk.Combobox(search_frame, textvariable=self.card_type_var, 
                                              values=card_types, width=15, state="readonly")
        self.card_type_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.card_type_combo.set("全部")
        self.card_type_combo.bind("<<ComboboxSelected>>", self.on_filter)
        
        ttk.Label(search_frame, text="状态:").pack(side=tk.LEFT, padx=(0, 5))
        self.status_var = tk.StringVar()
        status_options = ["全部", "正常", "即将到期", "已过期", "次数不足"]
        self.status_combo = ttk.Combobox(search_frame, textvariable=self.status_var, 
                                           values=status_options, width=15, state="readonly")
        self.status_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.status_combo.set("全部")
        self.status_combo.bind("<<ComboboxSelected>>", self.on_filter)
        
        ttk.Button(search_frame, text="重置", command=self.reset_filters).pack(side=tk.LEFT)
        
        list_frame = ttk.Frame(parent)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        columns = ("ID", "姓名", "电话", "卡种", "有效期", "剩余次数", "状态")
        self.member_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.member_tree.heading(col, text=col)
            self.member_tree.column(col, width=100, anchor=tk.CENTER)
        
        self.member_tree.column("ID", width=50)
        self.member_tree.column("姓名", width=80)
        self.member_tree.column("电话", width=120)
        self.member_tree.column("卡种", width=80)
        self.member_tree.column("有效期", width=120)
        self.member_tree.column("剩余次数", width=80)
        self.member_tree.column("状态", width=100)
        
        scrollbar_y = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.member_tree.yview)
        scrollbar_x = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.member_tree.xview)
        self.member_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.member_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.member_tree.bind("<<TreeviewSelect>>", self.on_member_select)
        
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.buttons['add'] = ttk.Button(button_frame, text="新增会员", command=self.add_member_dialog)
        self.buttons['add'].pack(side=tk.LEFT, padx=5)
        
        self.buttons['edit'] = ttk.Button(button_frame, text="编辑会员", command=self.edit_member_dialog)
        self.buttons['edit'].pack(side=tk.LEFT, padx=5)
        
        self.buttons['checkin'] = ttk.Button(button_frame, text="签到/刷卡", command=self.checkin_dialog)
        self.buttons['checkin'].pack(side=tk.LEFT, padx=5)
        
        self.buttons['renew'] = ttk.Button(button_frame, text="续费", command=self.renew_dialog)
        self.buttons['renew'].pack(side=tk.LEFT, padx=5)
        
        self.buttons['upgrade'] = ttk.Button(button_frame, text="升级卡种", command=self.upgrade_dialog)
        self.buttons['upgrade'].pack(side=tk.LEFT, padx=5)
        
        self.buttons['delete'] = ttk.Button(button_frame, text="注销会员", command=self.delete_member)
        self.buttons['delete'].pack(side=tk.LEFT, padx=5)
        
        self.buttons['export'] = ttk.Button(button_frame, text="导出会员", command=self.export_members)
        self.buttons['export'].pack(side=tk.LEFT, padx=5)
    
    def create_log_section(self, parent):
        title_frame = ttk.Frame(parent)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(title_frame, text="操作日志", font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        ttk.Button(title_frame, text="刷新日志", command=self.refresh_log_list).pack(side=tk.RIGHT)
        
        log_frame = ttk.Frame(parent)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("时间", "操作", "会员", "详情", "结果")
        self.log_tree = ttk.Treeview(log_frame, columns=columns, show="headings", height=20)
        
        for col in columns:
            self.log_tree.heading(col, text=col)
            self.log_tree.column(col, width=120, anchor=tk.CENTER)
        
        self.log_tree.column("时间", width=150)
        self.log_tree.column("详情", width=200)
        
        scrollbar_y = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_tree.yview)
        self.log_tree.configure(yscrollcommand=scrollbar_y.set)
        
        self.log_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
    
    def get_member_status(self, member):
        today = datetime.now().date()
        expiry_date = datetime.strptime(member['expiry_date'], "%Y-%m-%d").date()
        remaining_count = member['remaining_count']
        
        if expiry_date < today:
            return "已过期"
        elif (expiry_date - today).days <= 7:
            return "即将到期"
        elif remaining_count <= 0:
            return "次数不足"
        else:
            return "正常"
    
    def refresh_member_list(self):
        for item in self.member_tree.get_children():
            self.member_tree.delete(item)
        
        search_text = self.search_var.get().lower()
        card_type_filter = self.card_type_var.get()
        status_filter = self.status_var.get()
        
        for member in self.members:
            if search_text:
                if search_text not in member['name'].lower() and search_text not in member['phone']:
                    continue
            
            if card_type_filter != "全部" and member['card_type'] != card_type_filter:
                continue
            
            status = self.get_member_status(member)
            if status_filter != "全部" and status != status_filter:
                continue
            
            self.member_tree.insert("", tk.END, values=(
                member['id'],
                member['name'],
                member['phone'],
                member['card_type'],
                member['expiry_date'],
                member['remaining_count'],
                status
            ))
    
    def refresh_log_list(self):
        for item in self.log_tree.get_children():
            self.log_tree.delete(item)
        
        for log in self.logs[:50]:
            self.log_tree.insert("", tk.END, values=(
                log['timestamp'],
                log['action'],
                log['member_name'],
                log['details'],
                log['result']
            ))
    
    def on_search(self, event=None):
        self.refresh_member_list()
    
    def on_filter(self, event=None):
        self.refresh_member_list()
    
    def reset_filters(self):
        self.search_var.set("")
        self.card_type_var.set("全部")
        self.status_var.set("全部")
        self.refresh_member_list()
    
    def update_button_states(self):
        has_selection = self.selected_member_id is not None
        
        self.buttons['add']['state'] = 'normal'
        self.buttons['edit']['state'] = 'normal' if has_selection else 'disabled'
        self.buttons['checkin']['state'] = 'normal' if has_selection else 'disabled'
        self.buttons['renew']['state'] = 'normal' if has_selection else 'disabled'
        self.buttons['upgrade']['state'] = 'normal' if has_selection else 'disabled'
        self.buttons['delete']['state'] = 'normal' if has_selection else 'disabled'
        self.buttons['export']['state'] = 'normal'
    
    def on_member_select(self, event=None):
        selected_items = self.member_tree.selection()
        if selected_items:
            item = selected_items[0]
            values = self.member_tree.item(item, "values")
            if values:
                self.selected_member_id = int(values[0])
        else:
            self.selected_member_id = None
        self.update_button_states()
    
    def add_member_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("新增会员")
        dialog.geometry("400x350")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="新增会员", font=("Arial", 12, "bold")).pack(pady=10)
        
        form_frame = ttk.Frame(dialog, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(form_frame, text="姓名:").grid(row=0, column=0, sticky=tk.W, pady=5)
        name_entry = ttk.Entry(form_frame, width=30)
        name_entry.grid(row=0, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(form_frame, text="电话:").grid(row=1, column=0, sticky=tk.W, pady=5)
        phone_entry = ttk.Entry(form_frame, width=30)
        phone_entry.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(form_frame, text="卡种:").grid(row=2, column=0, sticky=tk.W, pady=5)
        card_type_var = tk.StringVar()
        card_types = [ct['name'] for ct in self.config['card_types']]
        card_type_combo = ttk.Combobox(form_frame, textvariable=card_type_var, 
                                        values=card_types, width=27, state="readonly")
        card_type_combo.grid(row=2, column=1, sticky=tk.W, pady=5)
        card_type_combo.set(card_types[0])
        
        ttk.Label(form_frame, text="有效期:").grid(row=3, column=0, sticky=tk.W, pady=5)
        today = datetime.now()
        default_expiry = today + timedelta(days=self.config['card_types'][0]['default_days'])
        expiry_date = DateEntry(form_frame, width=27, background='darkblue',
                                foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        expiry_date.set_date(default_expiry)
        expiry_date.grid(row=3, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(form_frame, text="剩余次数:").grid(row=4, column=0, sticky=tk.W, pady=5)
        count_var = tk.StringVar(value=str(self.config['card_types'][0]['default_count']))
        count_entry = ttk.Entry(form_frame, textvariable=count_var, width=30)
        count_entry.grid(row=4, column=1, sticky=tk.W, pady=5)
        
        def on_card_type_change(event=None):
            selected = card_type_var.get()
            for ct in self.config['card_types']:
                if ct['name'] == selected:
                    new_expiry = today + timedelta(days=ct['default_days'])
                    expiry_date.set_date(new_expiry)
                    count_var.set(str(ct['default_count']))
                    break
        
        card_type_combo.bind("<<ComboboxSelected>>", on_card_type_change)
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=10)
        
        def save_member():
            name = name_entry.get().strip()
            phone = phone_entry.get().strip()
            card_type = card_type_var.get()
            expiry = expiry_date.get()
            try:
                count = int(count_var.get())
            except ValueError:
                messagebox.showerror("错误", "剩余次数必须是数字")
                return
            
            if not name or not phone:
                messagebox.showerror("错误", "姓名和电话不能为空")
                return
            
            new_id = 1
            if self.members:
                new_id = max(m['id'] for m in self.members) + 1
            
            member = {
                "id": new_id,
                "name": name,
                "phone": phone,
                "card_type": card_type,
                "expiry_date": expiry,
                "remaining_count": count,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            self.members.append(member)
            self.save_members()
            self.add_log("新增会员", name, f"卡号: {new_id}, 卡种: {card_type}, 有效期: {expiry}, 次数: {count}")
            self.refresh_member_list()
            dialog.destroy()
            messagebox.showinfo("成功", "会员添加成功")
        
        ttk.Button(button_frame, text="保存", command=save_member).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=dialog.destroy).pack(side=tk.LEFT, padx=10)
    
    def edit_member_dialog(self):
        if not self.selected_member_id:
            messagebox.showwarning("提示", "请先选择一个会员")
            return
        
        member = next((m for m in self.members if m['id'] == self.selected_member_id), None)
        if not member:
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("编辑会员")
        dialog.geometry("400x350")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="编辑会员", font=("Arial", 12, "bold")).pack(pady=10)
        
        form_frame = ttk.Frame(dialog, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(form_frame, text="姓名:").grid(row=0, column=0, sticky=tk.W, pady=5)
        name_entry = ttk.Entry(form_frame, width=30)
        name_entry.insert(0, member['name'])
        name_entry.grid(row=0, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(form_frame, text="电话:").grid(row=1, column=0, sticky=tk.W, pady=5)
        phone_entry = ttk.Entry(form_frame, width=30)
        phone_entry.insert(0, member['phone'])
        phone_entry.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(form_frame, text="卡种:").grid(row=2, column=0, sticky=tk.W, pady=5)
        card_type_var = tk.StringVar()
        card_types = [ct['name'] for ct in self.config['card_types']]
        card_type_combo = ttk.Combobox(form_frame, textvariable=card_type_var, 
                                        values=card_types, width=27, state="readonly")
        card_type_combo.grid(row=2, column=1, sticky=tk.W, pady=5)
        card_type_combo.set(member['card_type'])
        
        ttk.Label(form_frame, text="有效期:").grid(row=3, column=0, sticky=tk.W, pady=5)
        expiry_date = DateEntry(form_frame, width=27, background='darkblue',
                                foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        expiry_date.set_date(datetime.strptime(member['expiry_date'], "%Y-%m-%d"))
        expiry_date.grid(row=3, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(form_frame, text="剩余次数:").grid(row=4, column=0, sticky=tk.W, pady=5)
        count_var = tk.StringVar(value=str(member['remaining_count']))
        count_entry = ttk.Entry(form_frame, textvariable=count_var, width=30)
        count_entry.grid(row=4, column=1, sticky=tk.W, pady=5)
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=10)
        
        def update_member():
            name = name_entry.get().strip()
            phone = phone_entry.get().strip()
            card_type = card_type_var.get()
            expiry = expiry_date.get()
            try:
                count = int(count_var.get())
            except ValueError:
                messagebox.showerror("错误", "剩余次数必须是数字")
                return
            
            if not name or not phone:
                messagebox.showerror("错误", "姓名和电话不能为空")
                return
            
            old_name = member['name']
            member['name'] = name
            member['phone'] = phone
            member['card_type'] = card_type
            member['expiry_date'] = expiry
            member['remaining_count'] = count
            
            self.save_members()
            self.add_log("编辑会员", old_name, f"修改为: 姓名={name}, 电话={phone}, 卡种={card_type}, 有效期={expiry}, 次数={count}")
            self.refresh_member_list()
            dialog.destroy()
            messagebox.showinfo("成功", "会员信息更新成功")
        
        ttk.Button(button_frame, text="保存", command=update_member).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=dialog.destroy).pack(side=tk.LEFT, padx=10)
    
    def checkin_dialog(self):
        if not self.selected_member_id:
            messagebox.showwarning("提示", "请先选择一个会员")
            return
        
        member = next((m for m in self.members if m['id'] == self.selected_member_id), None)
        if not member:
            return
        
        today = datetime.now().date()
        expiry_date = datetime.strptime(member['expiry_date'], "%Y-%m-%d").date()
        
        status = self.get_member_status(member)
        if status == "已过期":
            messagebox.showerror("签到失败", f"会员 {member['name']} 的会员卡已过期，请先续费")
            self.add_log("签到", member['name'], "会员卡已过期", "失败")
            return
        
        if member['remaining_count'] <= 0:
            messagebox.showerror("签到失败", f"会员 {member['name']} 的剩余次数不足，请先续费")
            self.add_log("签到", member['name'], "剩余次数不足", "失败")
            return
        
        if status == "即将到期":
            days_left = (expiry_date - today).days
            if not messagebox.askyesno("提醒", f"会员 {member['name']} 的会员卡即将在 {days_left} 天后过期，是否继续签到？"):
                return
        
        member['remaining_count'] -= 1
        self.save_members()
        self.add_log("签到", member['name'], f"剩余次数: {member['remaining_count']}")
        self.refresh_member_list()
        messagebox.showinfo("签到成功", f"会员 {member['name']} 签到成功！\n剩余次数: {member['remaining_count']}")
    
    def renew_dialog(self):
        if not self.selected_member_id:
            messagebox.showwarning("提示", "请先选择一个会员")
            return
        
        member = next((m for m in self.members if m['id'] == self.selected_member_id), None)
        if not member:
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("会员续费")
        dialog.geometry("420x380")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text=f"会员续费 - {member['name']}", font=("Arial", 12, "bold")).pack(pady=10)
        
        info_frame = ttk.Frame(dialog, padding="20")
        info_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(info_frame, text=f"当前卡种: {member['card_type']}").grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=5)
        ttk.Label(info_frame, text=f"当前有效期: {member['expiry_date']}").grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=5)
        ttk.Label(info_frame, text=f"当前剩余次数: {member['remaining_count']}").grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        ttk.Separator(info_frame, orient=tk.HORIZONTAL).grid(row=3, column=0, columnspan=2, sticky=tk.EW, pady=10)
        
        ttk.Label(info_frame, text="续费天数:").grid(row=4, column=0, sticky=tk.W, pady=5)
        days_var = tk.StringVar(value="30")
        days_combo = ttk.Combobox(info_frame, textvariable=days_var, 
                                   values=["30", "90", "180", "365"], width=27, state="readonly")
        days_combo.grid(row=4, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(info_frame, text="赠送次数:").grid(row=5, column=0, sticky=tk.W, pady=5)
        count_var = tk.StringVar(value="0")
        count_entry = ttk.Entry(info_frame, textvariable=count_var, width=30)
        count_entry.grid(row=5, column=1, sticky=tk.W, pady=5)
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=10)
        
        def perform_renew():
            try:
                days = int(days_var.get())
                extra_count = int(count_var.get())
            except ValueError:
                messagebox.showerror("错误", "天数和次数必须是数字")
                return
            
            old_expiry = member['expiry_date']
            old_count = member['remaining_count']
            
            current_expiry = datetime.strptime(member['expiry_date'], "%Y-%m-%d").date()
            today = datetime.now().date()
            
            if current_expiry < today:
                new_expiry = today + timedelta(days=days)
            else:
                new_expiry = current_expiry + timedelta(days=days)
            
            member['expiry_date'] = new_expiry.strftime("%Y-%m-%d")
            member['remaining_count'] += extra_count
            
            self.save_members()
            self.add_log("续费", member['name'], 
                        f"有效期: {old_expiry} -> {member['expiry_date']}, 次数: {old_count} -> {member['remaining_count']}")
            self.refresh_member_list()
            dialog.destroy()
            messagebox.showinfo("成功", f"续费成功！\n新有效期: {member['expiry_date']}\n剩余次数: {member['remaining_count']}")
        
        ttk.Button(button_frame, text="确认续费", command=perform_renew).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=dialog.destroy).pack(side=tk.LEFT, padx=10)
    
    def upgrade_dialog(self):
        if not self.selected_member_id:
            messagebox.showwarning("提示", "请先选择一个会员")
            return
        
        member = next((m for m in self.members if m['id'] == self.selected_member_id), None)
        if not member:
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("升级卡种")
        dialog.geometry("420x420")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text=f"升级卡种 - {member['name']}", font=("Arial", 12, "bold")).pack(pady=10)
        
        info_frame = ttk.Frame(dialog, padding="20")
        info_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(info_frame, text=f"当前卡种: {member['card_type']}").grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=5)
        ttk.Label(info_frame, text=f"当前有效期: {member['expiry_date']}").grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=5)
        ttk.Label(info_frame, text=f"当前剩余次数: {member['remaining_count']}").grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        ttk.Separator(info_frame, orient=tk.HORIZONTAL).grid(row=3, column=0, columnspan=2, sticky=tk.EW, pady=10)
        
        ttk.Label(info_frame, text="升级为:").grid(row=4, column=0, sticky=tk.W, pady=5)
        card_type_var = tk.StringVar()
        card_types = [ct['name'] for ct in self.config['card_types']]
        card_type_combo = ttk.Combobox(info_frame, textvariable=card_type_var, 
                                        values=card_types, width=27, state="readonly")
        card_type_combo.grid(row=4, column=1, sticky=tk.W, pady=5)
        card_type_combo.set(member['card_type'])
        
        ttk.Label(info_frame, text="赠送次数:").grid(row=5, column=0, sticky=tk.W, pady=5)
        extra_count_var = tk.StringVar(value="0")
        extra_count_entry = ttk.Entry(info_frame, textvariable=extra_count_var, width=29)
        extra_count_entry.grid(row=5, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(info_frame, text="(额外赠送的次数，可选)").grid(row=6, column=0, columnspan=2, sticky=tk.W, padx=5)
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=10)
        
        def perform_upgrade():
            new_card_type = card_type_var.get()
            
            try:
                extra_count = int(extra_count_var.get())
            except ValueError:
                messagebox.showerror("错误", "赠送次数必须是数字")
                return
            
            if new_card_type == member['card_type'] and extra_count == 0:
                messagebox.showwarning("提示", "请选择不同的卡种或输入赠送次数")
                return
            
            old_card_type = member['card_type']
            old_expiry = member['expiry_date']
            old_count = member['remaining_count']
            
            if new_card_type != member['card_type']:
                member['card_type'] = new_card_type
                
                for ct in self.config['card_types']:
                    if ct['name'] == new_card_type:
                        current_expiry = datetime.strptime(member['expiry_date'], "%Y-%m-%d").date()
                        today = datetime.now().date()
                        
                        if current_expiry < today:
                            new_expiry = today + timedelta(days=ct['default_days'])
                        else:
                            new_expiry = current_expiry + timedelta(days=ct['default_days'])
                        
                        member['expiry_date'] = new_expiry.strftime("%Y-%m-%d")
                        member['remaining_count'] += ct['default_count']
                        break
            
            if extra_count > 0:
                member['remaining_count'] += extra_count
            
            self.save_members()
            self.add_log("升级卡种", member['name'], 
                        f"卡种: {old_card_type} -> {member['card_type']}, 有效期: {old_expiry} -> {member['expiry_date']}, 次数: {old_count} -> {member['remaining_count']}")
            self.refresh_member_list()
            dialog.destroy()
            messagebox.showinfo("成功", f"卡种升级成功！\n新卡种: {member['card_type']}\n新有效期: {member['expiry_date']}\n剩余次数: {member['remaining_count']}")
        
        ttk.Button(button_frame, text="确认升级", command=perform_upgrade).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=dialog.destroy).pack(side=tk.LEFT, padx=10)
    
    def delete_member(self):
        if not self.selected_member_id:
            messagebox.showwarning("提示", "请先选择一个会员")
            return
        
        member = next((m for m in self.members if m['id'] == self.selected_member_id), None)
        if not member:
            return
        
        if messagebox.askyesno("确认注销", f"确定要注销会员 {member['name']} 吗？\n此操作不可恢复！"):
            member_name = member['name']
            self.members = [m for m in self.members if m['id'] != self.selected_member_id]
            self.save_members()
            self.add_log("注销会员", member_name, f"卡号: {self.selected_member_id}")
            self.selected_member_id = None
            self.refresh_member_list()
            messagebox.showinfo("成功", "会员已注销")
    
    def export_members(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")],
            initialfile="members_export.csv"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "姓名", "电话", "卡种", "有效期", "剩余次数", "状态", "创建时间"])
                
                for member in self.members:
                    status = self.get_member_status(member)
                    writer.writerow([
                        member['id'],
                        member['name'],
                        member['phone'],
                        member['card_type'],
                        member['expiry_date'],
                        member['remaining_count'],
                        status,
                        member.get('created_at', '')
                    ])
            
            self.add_log("导出会员列表", "系统", f"导出到: {file_path}, 共 {len(self.members)} 条记录")
            messagebox.showinfo("成功", f"会员列表已导出到:\n{file_path}")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {str(e)}")
            self.add_log("导出会员列表", "系统", f"导出失败: {str(e)}", "失败")


def main():
    root = tk.Tk()
    app = GymMemberManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()
