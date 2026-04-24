import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, Any, List, Optional
from datetime import datetime
from views.ui_utils import UIUtils
from models.user import User, UserRole
from models.order import Order, OrderStatus, OrderType
from models.dish import Dish, Category, DishStatus
from utils.file_watcher import FileWatcher
from config import ORDERS_FILE

class MerchantView:
    def __init__(self, root: tk.Tk, on_back: callable = None):
        self.root = root
        self.on_back = on_back
        self.user_model = User()
        self.order_model = Order()
        self.dish_model = Dish()
        self.current_user: Optional[Dict[str, Any]] = None
        self.order_watcher: Optional[FileWatcher] = None
        
        self.show_login()
    
    def show_login(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.root.title("商家登录 - 餐饮门店系统")
        UIUtils.center_window(self.root, 400, 500)
        self.root.configure(bg="white")
        
        title_label = UIUtils.create_label(
            self.root, "商家登录", font_size=24, bold=True, bg="white"
        )
        title_label.pack(pady=40)
        
        login_frame = tk.Frame(self.root, bg="white")
        login_frame.pack(padx=40, pady=20)
        
        user_label = UIUtils.create_label(login_frame, "用户名:", bold=True, bg="white")
        user_label.grid(row=0, column=0, sticky="w", pady=10)
        
        self.username_entry = UIUtils.create_entry(login_frame, "请输入用户名", width=25)
        self.username_entry.grid(row=0, column=1, pady=10, padx=10)
        
        pwd_label = UIUtils.create_label(login_frame, "密码:", bold=True, bg="white")
        pwd_label.grid(row=1, column=0, sticky="w", pady=10)
        
        self.password_entry = UIUtils.create_entry(login_frame, "请输入密码", width=25, show="*")
        self.password_entry.grid(row=1, column=1, pady=10, padx=10)
        
        login_btn = UIUtils.create_button(
            self.root, "登 录", command=self.do_login,
            style="primary", width=15, height=2
        )
        login_btn.pack(pady=30)
        
        if self.on_back:
            back_btn = UIUtils.create_button(
                self.root, "← 返回主页", command=self.on_back,
                style="default", width=12
            )
            back_btn.pack(pady=10)
        
        hint_label = UIUtils.create_label(
            self.root, "默认账号: admin / 123456",
            font_size=11, bg="white", fg=UIUtils.LIGHT_TEXT
        )
        hint_label.pack(pady=20)
    
    def do_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if username == "请输入用户名" or not username:
            UIUtils.show_warning("请输入用户名")
            return
        
        if password == "请输入密码" or not password:
            UIUtils.show_warning("请输入密码")
            return
        
        user = self.user_model.authenticate(username, password)
        
        if user and user.get('role') == UserRole.MERCHANT:
            self.current_user = user
            self.show_main()
        else:
            UIUtils.show_error("用户名或密码错误，或无商家权限")
    
    def show_main(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        self.root.title(f"商家管理 - {self.current_user.get('name', '')} - 餐饮门店系统")
        UIUtils.center_window(self.root, 1200, 800)
        self.root.configure(bg=UIUtils.SECONDARY_COLOR)
        
        header_frame = tk.Frame(self.root, bg=UIUtils.PRIMARY_COLOR, height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        if self.on_back:
            back_btn = UIUtils.create_button(
                header_frame, "← 退出", command=self.show_login,
                style="primary", width=8
            )
            back_btn.pack(side=tk.LEFT, padx=20, pady=10)
        
        title_label = UIUtils.create_label(
            header_frame, "商家管理中心", font_size=18, bold=True,
            bg=UIUtils.PRIMARY_COLOR, fg="white"
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        user_label = UIUtils.create_label(
            header_frame, f"当前用户: {self.current_user.get('name', '')}",
            font_size=12, bg=UIUtils.PRIMARY_COLOR, fg="white"
        )
        user_label.pack(side=tk.RIGHT, padx=20, pady=10)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.create_orders_tab()
        self.create_dishes_tab()
        self.create_history_tab()
        self.create_stats_tab()
        
        self.start_order_watcher()
    
    def start_order_watcher(self):
        if self.order_watcher is None:
            self.order_watcher = FileWatcher(ORDERS_FILE, self.on_orders_updated)
            self.order_watcher.start()
    
    def on_orders_updated(self):
        self.root.after(100, self.refresh_pending_orders)
    
    def refresh_pending_orders(self):
        if hasattr(self, 'pending_tree'):
            self.load_pending_orders()
    
    def create_orders_tab(self):
        orders_frame = tk.Frame(self.notebook, bg="white")
        self.notebook.add(orders_frame, text="📋 待处理订单")
        
        left_frame = tk.Frame(orders_frame, bg="white", width=600)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        left_frame.pack_propagate(False)
        
        title_label = UIUtils.create_label(left_frame, "待接单列表", bold=True, bg="white")
        title_label.pack(anchor="w", pady=5)
        
        columns = ("order_no", "type", "customer", "time", "amount", "status")
        self.pending_tree = ttk.Treeview(left_frame, columns=columns, show="headings", height=15)
        
        self.pending_tree.heading("order_no", text="订单号")
        self.pending_tree.heading("type", text="类型")
        self.pending_tree.heading("customer", text="顾客/桌号")
        self.pending_tree.heading("time", text="下单时间")
        self.pending_tree.heading("amount", text="金额")
        self.pending_tree.heading("status", text="状态")
        
        self.pending_tree.column("order_no", width=150)
        self.pending_tree.column("type", width=70)
        self.pending_tree.column("customer", width=100)
        self.pending_tree.column("time", width=130)
        self.pending_tree.column("amount", width=80)
        self.pending_tree.column("status", width=70)
        
        self.pending_tree.pack(fill=tk.BOTH, expand=True)
        self.pending_tree.bind("<<TreeviewSelect>>", self.on_pending_order_select)
        
        right_frame = tk.Frame(orders_frame, bg="white", width=450)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=10, pady=10)
        right_frame.pack_propagate(False)
        
        detail_title = UIUtils.create_label(right_frame, "订单详情", bold=True, bg="white")
        detail_title.pack(anchor="w", pady=5)
        
        self.pending_detail_frame = tk.Frame(right_frame, bg="white")
        self.pending_detail_frame.pack(fill=tk.BOTH, expand=True)
        
        self.load_pending_orders()
    
    def load_pending_orders(self):
        for item in self.pending_tree.get_children():
            self.pending_tree.delete(item)
        
        orders = self.order_model.get_pending_orders()
        
        for order in orders:
            order_type = UIUtils.get_order_type_text(order.get('order_type', ''))
            customer = order.get('table_number', '') or order.get('customer_name', '匿名')
            time_str = order.get('created_at', '')[:19] if order.get('created_at') else ''
            
            self.pending_tree.insert("", tk.END, iid=str(order['id']), values=(
                order['order_no'],
                order_type,
                customer,
                time_str,
                f"¥{order['final_amount']:.2f}",
                UIUtils.get_status_text(order['status'])
            ))
    
    def on_pending_order_select(self, event=None):
        for widget in self.pending_detail_frame.winfo_children():
            widget.destroy()
        
        selection = self.pending_tree.selection()
        if not selection:
            return
        
        order_id = int(selection[0])
        order = self.order_model.get_order_by_id(order_id)
        
        if not order:
            return
        
        info_frame = tk.Frame(self.pending_detail_frame, bg="white")
        info_frame.pack(fill=tk.X, pady=10)
        
        UIUtils.create_label(info_frame, f"订单号: {order['order_no']}", bold=True, bg="white").pack(anchor="w")
        UIUtils.create_label(info_frame, f"类型: {UIUtils.get_order_type_text(order.get('order_type', ''))}", bg="white").pack(anchor="w")
        
        if order.get('table_number'):
            UIUtils.create_label(info_frame, f"桌号: {order['table_number']}", bg="white").pack(anchor="w")
        if order.get('customer_name'):
            UIUtils.create_label(info_frame, f"顾客: {order['customer_name']}", bg="white").pack(anchor="w")
        if order.get('customer_phone'):
            UIUtils.create_label(info_frame, f"电话: {order['customer_phone']}", bg="white").pack(anchor="w")
        
        if order.get('taste_preferences'):
            taste_label = UIUtils.create_label(
                info_frame, f"口味/忌口: {order['taste_preferences']}",
                bg="white", fg=UIUtils.WARNING_COLOR
            )
            taste_label.pack(anchor="w")
        
        if order.get('notes'):
            notes_label = UIUtils.create_label(
                info_frame, f"备注: {order['notes']}",
                bg="white", fg=UIUtils.LIGHT_TEXT
            )
            notes_label.pack(anchor="w")
        
        items_title = UIUtils.create_label(self.pending_detail_frame, "订单明细:", bold=True, bg="white")
        items_title.pack(anchor="w", pady=(10, 5))
        
        items_frame = tk.Frame(self.pending_detail_frame, bg="white")
        items_frame.pack(fill=tk.BOTH, expand=True)
        
        items_listbox = tk.Listbox(items_frame, font=("PingFang SC", 12), bg="white", height=8)
        items_listbox.pack(fill=tk.BOTH, expand=True)
        
        for item in order.get('items', []):
            name = item.get('dish_name', '')
            spec = item.get('spec_name', '')
            addons = item.get('addon_names', [])
            qty = item.get('quantity', 1)
            price = item.get('subtotal', 0)
            
            display = f"{name}"
            if spec:
                display += f" ({spec})"
            if addons:
                display += f" [+{', '.join(addons)}]"
            display += f" x{qty} - ¥{price:.2f}"
            items_listbox.insert(tk.END, display)
        
        price_frame = tk.Frame(self.pending_detail_frame, bg="white")
        price_frame.pack(fill=tk.X, pady=10)
        
        total = order.get('total_amount', 0)
        service_fee = order.get('service_fee', 0)
        package_fee = order.get('package_fee', 0)
        final = order.get('final_amount', 0)
        
        UIUtils.create_label(price_frame, f"商品金额: ¥{total:.2f}", bg="white").pack(anchor="w")
        if service_fee > 0:
            UIUtils.create_label(price_frame, f"服务费: ¥{service_fee:.2f}", bg="white").pack(anchor="w")
        if package_fee > 0:
            UIUtils.create_label(price_frame, f"打包费: ¥{package_fee:.2f}", bg="white").pack(anchor="w")
        
        final_label = UIUtils.create_label(
            price_frame, f"订单总价: ¥{final:.2f}",
            bold=True, bg="white", fg=UIUtils.PRIMARY_COLOR
        )
        final_label.pack(anchor="w", pady=5)
        
        btn_frame = tk.Frame(self.pending_detail_frame, bg="white")
        btn_frame.pack(pady=20)
        
        accept_btn = UIUtils.create_button(
            btn_frame, "接单", command=lambda: self.accept_order(order_id),
            style="success", width=10
        )
        accept_btn.pack(side=tk.LEFT, padx=10)
        
        reject_btn = UIUtils.create_button(
            btn_frame, "拒单", command=lambda: self.show_reject_dialog(order_id),
            style="danger", width=10
        )
        reject_btn.pack(side=tk.LEFT, padx=10)
    
    def accept_order(self, order_id: int):
        if not UIUtils.ask_yesno("确认接单？"):
            return
        
        try:
            self.order_model.accept_order(order_id, self.current_user.get('id'))
            UIUtils.show_info("接单成功！")
            self.load_pending_orders()
            self.refresh_history_orders()
        except Exception as e:
            UIUtils.show_error(f"接单失败: {str(e)}")
    
    def show_reject_dialog(self, order_id: int):
        dialog = tk.Toplevel(self.root)
        dialog.title("拒单原因")
        UIUtils.center_window(dialog, 400, 250)
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()
        
        UIUtils.create_label(dialog, "请填写拒单原因:", bold=True, bg="white").pack(pady=15)
        
        reason_text = UIUtils.create_text(dialog, "例如：食材不足、今日已打烊等", height=4)
        reason_text.pack(fill=tk.X, padx=20, pady=10)
        
        btn_frame = tk.Frame(dialog, bg="white")
        btn_frame.pack(pady=20)
        
        cancel_btn = UIUtils.create_button(
            btn_frame, "取消", command=dialog.destroy,
            style="default", width=10
        )
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        def do_reject():
            reason = reason_text.get("1.0", tk.END).strip()
            if reason == "例如：食材不足、今日已打烊等" or not reason:
                UIUtils.show_warning("请填写拒单原因")
                return
            
            try:
                self.order_model.reject_order(order_id, reason, self.current_user.get('id'))
                UIUtils.show_info("已拒单")
                dialog.destroy()
                self.load_pending_orders()
                self.refresh_history_orders()
            except Exception as e:
                UIUtils.show_error(f"操作失败: {str(e)}")
        
        confirm_btn = UIUtils.create_button(
            btn_frame, "确认拒单", command=do_reject,
            style="danger", width=10
        )
        confirm_btn.pack(side=tk.LEFT, padx=10)
    
    def create_dishes_tab(self):
        dishes_frame = tk.Frame(self.notebook, bg="white")
        self.notebook.add(dishes_frame, text="🍽️ 菜品管理")
        
        toolbar = tk.Frame(dishes_frame, bg="white")
        toolbar.pack(fill=tk.X, padx=10, pady=10)
        
        refresh_btn = UIUtils.create_button(
            toolbar, "刷新", command=self.load_dishes,
            style="default", width=8
        )
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        columns = ("id", "name", "category", "price", "stock", "status", "sales")
        self.dishes_tree = ttk.Treeview(dishes_frame, columns=columns, show="headings", height=20)
        
        self.dishes_tree.heading("id", text="ID")
        self.dishes_tree.heading("name", text="菜品名称")
        self.dishes_tree.heading("category", text="分类")
        self.dishes_tree.heading("price", text="价格")
        self.dishes_tree.heading("stock", text="库存")
        self.dishes_tree.heading("status", text="状态")
        self.dishes_tree.heading("sales", text="销量")
        
        self.dishes_tree.column("id", width=50)
        self.dishes_tree.column("name", width=200)
        self.dishes_tree.column("category", width=100)
        self.dishes_tree.column("price", width=80)
        self.dishes_tree.column("stock", width=80)
        self.dishes_tree.column("status", width=80)
        self.dishes_tree.column("sales", width=80)
        
        self.dishes_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.dishes_tree.bind("<<TreeviewSelect>>", self.on_dish_select)
        
        action_frame = tk.Frame(dishes_frame, bg="white")
        action_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.toggle_status_btn = UIUtils.create_button(
            action_frame, "上下架", command=self.toggle_dish_status,
            style="warning", width=10, state=tk.DISABLED
        )
        self.toggle_status_btn.pack(side=tk.LEFT, padx=5)
        
        self.update_stock_btn = UIUtils.create_button(
            action_frame, "修改库存", command=self.show_stock_dialog,
            style="primary", width=10, state=tk.DISABLED
        )
        self.update_stock_btn.pack(side=tk.LEFT, padx=5)
        
        self.load_dishes()
    
    def load_dishes(self):
        for item in self.dishes_tree.get_children():
            self.dishes_tree.delete(item)
        
        categories = {c['id']: c['name'] for c in self.dish_model.category_model.get_all_categories()}
        dishes = self.dish_model.get_all_dishes(include_off_sale=True)
        
        for dish in dishes:
            cat_name = categories.get(dish.get('category_id'), '未知')
            stock = dish.get('stock', -1)
            stock_text = "无限" if stock == -1 else str(stock)
            status = "上架" if dish.get('status') == DishStatus.ON_SALE else "下架"
            
            self.dishes_tree.insert("", tk.END, iid=str(dish['id']), values=(
                dish['id'],
                dish['name'],
                cat_name,
                f"¥{dish['price']:.2f}",
                stock_text,
                status,
                dish.get('sales_count', 0)
            ))
    
    def on_dish_select(self, event=None):
        selection = self.dishes_tree.selection()
        state = tk.NORMAL if selection else tk.DISABLED
        self.toggle_status_btn.config(state=state)
        self.update_stock_btn.config(state=state)
    
    def toggle_dish_status(self):
        selection = self.dishes_tree.selection()
        if not selection:
            return
        
        dish_id = int(selection[0])
        try:
            self.dish_model.toggle_status(dish_id)
            self.load_dishes()
            UIUtils.show_info("操作成功")
        except Exception as e:
            UIUtils.show_error(f"操作失败: {str(e)}")
    
    def show_stock_dialog(self):
        selection = self.dishes_tree.selection()
        if not selection:
            return
        
        dish_id = int(selection[0])
        dish = self.dish_model.get_dish_by_id(dish_id)
        
        if not dish:
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("修改库存")
        UIUtils.center_window(dialog, 350, 200)
        dialog.configure(bg="white")
        dialog.transient(self.root)
        dialog.grab_set()
        
        current_stock = dish.get('stock', -1)
        stock_text = "当前库存: 无限" if current_stock == -1 else f"当前库存: {current_stock}"
        
        UIUtils.create_label(dialog, f"{dish['name']}", bold=True, bg="white").pack(pady=10)
        UIUtils.create_label(dialog, stock_text, bg="white").pack(pady=5)
        
        input_frame = tk.Frame(dialog, bg="white")
        input_frame.pack(pady=10)
        
        UIUtils.create_label(input_frame, "新库存 (-1为无限):", bg="white").pack(side=tk.LEFT, padx=5)
        
        stock_var = tk.IntVar(value=current_stock)
        stock_entry = tk.Entry(input_frame, textvariable=stock_var, font=("PingFang SC", 12), width=10)
        stock_entry.pack(side=tk.LEFT, padx=5)
        
        btn_frame = tk.Frame(dialog, bg="white")
        btn_frame.pack(pady=15)
        
        cancel_btn = UIUtils.create_button(
            btn_frame, "取消", command=dialog.destroy,
            style="default", width=8
        )
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        def do_update():
            try:
                new_stock = stock_var.get()
                self.dish_model.update_dish(dish_id, stock=new_stock)
                UIUtils.show_info("库存已更新")
                dialog.destroy()
                self.load_dishes()
            except Exception as e:
                UIUtils.show_error(f"操作失败: {str(e)}")
        
        confirm_btn = UIUtils.create_button(
            btn_frame, "确认", command=do_update,
            style="primary", width=8
        )
        confirm_btn.pack(side=tk.LEFT, padx=10)
    
    def create_history_tab(self):
        history_frame = tk.Frame(self.notebook, bg="white")
        self.notebook.add(history_frame, text="📊 订单历史")
        
        filter_frame = tk.Frame(history_frame, bg="white")
        filter_frame.pack(fill=tk.X, padx=10, pady=10)
        
        UIUtils.create_label(filter_frame, "状态:", bg="white").pack(side=tk.LEFT, padx=5)
        
        status_values = ["全部", "待接单", "已接单", "已完成", "已拒单", "已取消"]
        self.history_status_var = tk.StringVar(value="全部")
        status_combo = UIUtils.create_combobox(filter_frame, status_values, textvariable=self.history_status_var, width=10)
        status_combo.pack(side=tk.LEFT, padx=5)
        
        search_btn = UIUtils.create_button(
            filter_frame, "查询", command=self.refresh_history_orders,
            style="primary", width=8
        )
        search_btn.pack(side=tk.LEFT, padx=10)
        
        columns = ("order_no", "type", "customer", "time", "amount", "status")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=20)
        
        self.history_tree.heading("order_no", text="订单号")
        self.history_tree.heading("type", text="类型")
        self.history_tree.heading("customer", text="顾客/桌号")
        self.history_tree.heading("time", text="时间")
        self.history_tree.heading("amount", text="金额")
        self.history_tree.heading("status", text="状态")
        
        self.history_tree.column("order_no", width=180)
        self.history_tree.column("type", width=80)
        self.history_tree.column("customer", width=120)
        self.history_tree.column("time", width=150)
        self.history_tree.column("amount", width=100)
        self.history_tree.column("status", width=100)
        
        self.history_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.history_tree.bind("<<TreeviewSelect>>", self.on_history_order_select)
        
        detail_frame = tk.Frame(history_frame, bg="white", height=200)
        detail_frame.pack(fill=tk.X, padx=10, pady=10)
        detail_frame.pack_propagate(False)
        
        self.history_detail_label = UIUtils.create_label(
            detail_frame, "点击订单查看详情", bg="white", fg=UIUtils.LIGHT_TEXT
        )
        self.history_detail_label.pack(anchor="center", expand=True)
        
        self.refresh_history_orders()
    
    def refresh_history_orders(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        status_filter = self.history_status_var.get()
        
        status_map = {
            "待接单": OrderStatus.PENDING,
            "已接单": OrderStatus.ACCEPTED,
            "已完成": OrderStatus.COMPLETED,
            "已拒单": OrderStatus.REJECTED,
            "已取消": OrderStatus.CANCELLED
        }
        
        if status_filter == "全部":
            orders = self.order_model.get_all_orders()
        else:
            status = status_map.get(status_filter)
            orders = self.order_model.get_orders_by_status(status) if status else []
        
        for order in orders:
            order_type = UIUtils.get_order_type_text(order.get('order_type', ''))
            customer = order.get('table_number', '') or order.get('customer_name', '匿名')
            time_str = order.get('created_at', '')[:19] if order.get('created_at') else ''
            
            self.history_tree.insert("", tk.END, iid=str(order['id']), values=(
                order['order_no'],
                order_type,
                customer,
                time_str,
                f"¥{order['final_amount']:.2f}",
                UIUtils.get_status_text(order['status'])
            ))
    
    def on_history_order_select(self, event=None):
        selection = self.history_tree.selection()
        if not selection:
            self.history_detail_label.config(text="点击订单查看详情")
            return
        
        order_id = int(selection[0])
        order = self.order_model.get_order_by_id(order_id)
        
        if not order:
            return
        
        items_text = "\n".join([
            f"{item.get('dish_name', '')} x{item.get('quantity', 1)} - ¥{item.get('subtotal', 0):.2f}"
            for item in order.get('items', [])
        ])
        
        detail_text = (
            f"订单号: {order['order_no']}\n"
            f"类型: {UIUtils.get_order_type_text(order.get('order_type', ''))}\n"
            f"状态: {UIUtils.get_status_text(order.get('status', ''))}\n"
            f"总价: ¥{order.get('final_amount', 0):.2f}\n"
            f"下单时间: {order.get('created_at', '')[:19] if order.get('created_at') else ''}\n"
            f"--- 订单明细 ---\n{items_text}"
        )
        
        if order.get('reject_reason'):
            detail_text += f"\n--- 拒单原因 ---\n{order['reject_reason']}"
        
        self.history_detail_label.config(text=detail_text, justify=tk.LEFT)
    
    def create_stats_tab(self):
        stats_frame = tk.Frame(self.notebook, bg="white")
        self.notebook.add(stats_frame, text="📈 数据统计")
        
        title_label = UIUtils.create_label(stats_frame, "经营数据统计", font_size=18, bold=True, bg="white")
        title_label.pack(pady=20)
        
        stats = self.order_model.get_statistics()
        
        cards_frame = tk.Frame(stats_frame, bg="white")
        cards_frame.pack(pady=20)
        
        card_style = {"font_size": 14, "bold": True, "bg": UIUtils.SECONDARY_COLOR}
        
        card1 = tk.Frame(cards_frame, bg=UIUtils.SECONDARY_COLOR, relief=tk.RIDGE, bd=1, width=180, height=120)
        card1.pack(side=tk.LEFT, padx=10)
        card1.pack_propagate(False)
        
        UIUtils.create_label(card1, "总订单数", **card_style).pack(pady=10)
        UIUtils.create_label(card1, f"{stats['total_orders']}", font_size=24, bold=True, bg=UIUtils.SECONDARY_COLOR, fg=UIUtils.PRIMARY_COLOR).pack()
        
        card2 = tk.Frame(cards_frame, bg=UIUtils.SECONDARY_COLOR, relief=tk.RIDGE, bd=1, width=180, height=120)
        card2.pack(side=tk.LEFT, padx=10)
        card2.pack_propagate(False)
        
        UIUtils.create_label(card2, "已完成", **card_style).pack(pady=10)
        UIUtils.create_label(card2, f"{stats['completed_orders']}", font_size=24, bold=True, bg=UIUtils.SECONDARY_COLOR, fg=UIUtils.SUCCESS_COLOR).pack()
        
        card3 = tk.Frame(cards_frame, bg=UIUtils.SECONDARY_COLOR, relief=tk.RIDGE, bd=1, width=180, height=120)
        card3.pack(side=tk.LEFT, padx=10)
        card3.pack_propagate(False)
        
        UIUtils.create_label(card3, "取消/拒单", **card_style).pack(pady=10)
        UIUtils.create_label(card3, f"{stats['cancelled_orders']}", font_size=24, bold=True, bg=UIUtils.SECONDARY_COLOR, fg=UIUtils.DANGER_COLOR).pack()
        
        card4 = tk.Frame(cards_frame, bg=UIUtils.SECONDARY_COLOR, relief=tk.RIDGE, bd=1, width=180, height=120)
        card4.pack(side=tk.LEFT, padx=10)
        card4.pack_propagate(False)
        
        UIUtils.create_label(card4, "总营收", **card_style).pack(pady=10)
        UIUtils.create_label(card4, f"¥{stats['total_revenue']:.2f}", font_size=24, bold=True, bg=UIUtils.SECONDARY_COLOR, fg=UIUtils.PRIMARY_COLOR).pack()
        
        type_frame = tk.Frame(stats_frame, bg="white")
        type_frame.pack(pady=20)
        
        UIUtils.create_label(type_frame, f"堂食订单: {stats['dine_in_orders']} 笔", bg="white").pack(anchor="w")
        UIUtils.create_label(type_frame, f"到店自取: {stats['takeaway_orders']} 笔", bg="white").pack(anchor="w")
        
        refresh_btn = UIUtils.create_button(
            stats_frame, "刷新统计", command=self.refresh_stats,
            style="primary", width=12
        )
        refresh_btn.pack(pady=20)
    
    def refresh_stats(self):
        self.notebook.forget(3)
        self.create_stats_tab()
    
    def __del__(self):
        if self.order_watcher:
            self.order_watcher.stop()
