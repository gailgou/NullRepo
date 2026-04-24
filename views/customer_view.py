import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, Any, List, Optional
from decimal import Decimal
from views.ui_utils import UIUtils
from models.dish import Dish, Category
from models.order import Order, OrderType

class CartItem:
    def __init__(self, dish_id: int, dish_name: str, quantity: int,
                 spec_id: int = None, spec_name: str = "",
                 addon_ids: List[int] = None, addon_names: List[str] = None,
                 unit_price: float = 0.0):
        self.dish_id = dish_id
        self.dish_name = dish_name
        self.quantity = quantity
        self.spec_id = spec_id
        self.spec_name = spec_name
        self.addon_ids = addon_ids or []
        self.addon_names = addon_names or []
        self.unit_price = unit_price
    
    @property
    def subtotal(self) -> float:
        return float(Decimal(str(self.unit_price)) * Decimal(str(self.quantity)))
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'dish_id': self.dish_id,
            'quantity': self.quantity,
            'spec_id': self.spec_id,
            'addon_ids': self.addon_ids
        }
    
    def __str__(self) -> str:
        parts = [self.dish_name]
        if self.spec_name:
            parts.append(f"({self.spec_name})")
        if self.addon_names:
            parts.append(f"[+{', '.join(self.addon_names)}]")
        return " ".join(parts)

class CustomerView:
    def __init__(self, root: tk.Tk, on_back: callable = None):
        self.root = root
        self.on_back = on_back
        self.dish_model = Dish()
        self.order_model = Order()
        self.cart: List[CartItem] = []
        self.current_category_id: Optional[int] = None
        self.selected_dish: Optional[Dict[str, Any]] = None
        
        self.setup_ui()
        self.load_categories()
    
    def setup_ui(self):
        self.root.title("顾客点餐 - 餐饮门店系统")
        UIUtils.center_window(self.root, 1200, 800)
        self.root.configure(bg=UIUtils.SECONDARY_COLOR)
        
        header_frame = tk.Frame(self.root, bg=UIUtils.PRIMARY_COLOR, height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        if self.on_back:
            back_btn = UIUtils.create_button(
                header_frame, "← 返回", command=self.on_back,
                style="primary", width=8
            )
            back_btn.pack(side=tk.LEFT, padx=20, pady=10)
        
        title_label = UIUtils.create_label(
            header_frame, "欢迎光临", font_size=20, bold=True,
            bg=UIUtils.PRIMARY_COLOR, fg="white"
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        order_type_frame = tk.Frame(header_frame, bg=UIUtils.PRIMARY_COLOR)
        order_type_frame.pack(side=tk.RIGHT, padx=20, pady=10)
        
        self.order_type_var = tk.StringVar(value=OrderType.DINE_IN)
        
        dine_in_rb = tk.Radiobutton(
            order_type_frame, text="堂食", variable=self.order_type_var,
            value=OrderType.DINE_IN, font=("PingFang SC", 13),
            bg=UIUtils.PRIMARY_COLOR, fg="white", selectcolor=UIUtils.PRIMARY_COLOR,
            activebackground=UIUtils.PRIMARY_COLOR, activeforeground="white"
        )
        dine_in_rb.pack(side=tk.LEFT, padx=10)
        
        takeaway_rb = tk.Radiobutton(
            order_type_frame, text="到店自取", variable=self.order_type_var,
            value=OrderType.TAKEAWAY, font=("PingFang SC", 13),
            bg=UIUtils.PRIMARY_COLOR, fg="white", selectcolor=UIUtils.PRIMARY_COLOR,
            activebackground=UIUtils.PRIMARY_COLOR, activeforeground="white"
        )
        takeaway_rb.pack(side=tk.LEFT, padx=10)
        
        main_frame = tk.Frame(self.root, bg=UIUtils.SECONDARY_COLOR)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        left_frame = tk.Frame(main_frame, bg="white", width=200)
        left_frame.pack(side=tk.LEFT, fill=tk.Y)
        left_frame.pack_propagate(False)
        
        cat_title = UIUtils.create_label(left_frame, "菜品分类", bold=True, bg="white")
        cat_title.pack(pady=10)
        
        self.category_listbox = tk.Listbox(
            left_frame, font=("PingFang SC", 13),
            bg="white", fg=UIUtils.TEXT_COLOR,
            selectbackground=UIUtils.PRIMARY_COLOR,
            selectforeground="white", relief=tk.FLAT,
            highlightthickness=0, cursor="hand2"
        )
        self.category_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.category_listbox.bind("<<ListboxSelect>>", self.on_category_select)
        
        center_frame = tk.Frame(main_frame, bg="white")
        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        
        menu_title = UIUtils.create_label(center_frame, "菜单", bold=True, bg="white")
        menu_title.pack(pady=10)
        
        self.dish_canvas = tk.Canvas(center_frame, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(center_frame, orient=tk.VERTICAL, command=self.dish_canvas.yview)
        
        self.dish_frame = tk.Frame(self.dish_canvas, bg="white")
        self.dish_frame.bind(
            "<Configure>",
            lambda e: self.dish_canvas.configure(scrollregion=self.dish_canvas.bbox("all"))
        )
        
        self.dish_canvas.create_window((0, 0), window=self.dish_frame, anchor="nw")
        self.dish_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.dish_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        right_frame = tk.Frame(main_frame, bg="white", width=350)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=False)
        right_frame.pack_propagate(True)
        
        cart_title = UIUtils.create_label(right_frame, "购物车", bold=True, bg="white")
        cart_title.pack(pady=10)
        
        cart_content = tk.Frame(right_frame, bg="white")
        cart_content.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.cart_listbox = tk.Listbox(
            cart_content, font=("PingFang SC", 12),
            bg="white", fg=UIUtils.TEXT_COLOR,
            selectbackground=UIUtils.SECONDARY_COLOR,
            selectforeground=UIUtils.TEXT_COLOR, relief=tk.FLAT,
            highlightthickness=0
        )
        self.cart_listbox.pack(fill=tk.BOTH, expand=True)
        
        price_frame = tk.Frame(right_frame, bg="white")
        price_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.total_label = UIUtils.create_label(
            price_frame, "合计: ¥0.00", font_size=16, bold=True,
            bg="white", fg=UIUtils.PRIMARY_COLOR
        )
        self.total_label.pack(side=tk.RIGHT)
        
        checkout_btn = UIUtils.create_button(
            right_frame, "去结算", command=self.checkout,
            style="primary", height=2
        )
        checkout_btn.pack(fill=tk.X, padx=10, pady=10)
    
    def load_categories(self):
        self.category_listbox.delete(0, tk.END)
        self.category_listbox.insert(tk.END, "全部菜品")
        
        categories = self.dish_model.category_model.get_all_categories()
        self.category_ids = [None] + [cat['id'] for cat in categories]
        
        for cat in categories:
            self.category_listbox.insert(tk.END, cat['name'])
        
        self.category_listbox.selection_set(0)
        self.load_dishes()
    
    def load_dishes(self):
        for widget in self.dish_frame.winfo_children():
            widget.destroy()
        
        if self.current_category_id is None:
            dishes = self.dish_model.get_all_dishes()
        else:
            dishes = self.dish_model.get_dishes_by_category(self.current_category_id)
        
        row = 0
        col = 0
        max_cols = 2
        
        for dish in dishes:
            dish_frame = tk.Frame(
                self.dish_frame, bg="white", relief=tk.RIDGE, bd=1
            )
            dish_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
            name_label = UIUtils.create_label(
                dish_frame, dish['name'], bold=True, bg="white"
            )
            name_label.pack(anchor="w", padx=10, pady=5)
            
            if dish.get('description'):
                desc_label = UIUtils.create_label(
                    dish_frame, dish['description'], font_size=11,
                    bg="white", fg=UIUtils.LIGHT_TEXT
                )
                desc_label.pack(anchor="w", padx=10)
            
            stock = dish.get('stock', -1)
            stock_text = "库存充足" if stock == -1 else f"库存: {stock}"
            stock_label = UIUtils.create_label(
                dish_frame, stock_text, font_size=11,
                bg="white", fg=UIUtils.SUCCESS_COLOR if stock != 0 else UIUtils.DANGER_COLOR
            )
            stock_label.pack(anchor="w", padx=10, pady=5)
            
            price_label = UIUtils.create_label(
                dish_frame, f"¥{dish['price']:.2f}", font_size=14, bold=True,
                bg="white", fg=UIUtils.PRIMARY_COLOR
            )
            price_label.pack(side=tk.LEFT, padx=10, pady=5)
            
            add_btn = UIUtils.create_button(
                dish_frame, "+ 选择", command=lambda d=dish: self.select_dish(d),
                style="primary", width=8
            )
            add_btn.pack(side=tk.RIGHT, padx=10, pady=5)
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
        
        for i in range(max_cols):
            self.dish_frame.grid_columnconfigure(i, weight=1)
    
    def on_category_select(self, event=None):
        selection = self.category_listbox.curselection()
        if selection:
            index = selection[0]
            self.current_category_id = self.category_ids[index]
            self.load_dishes()
    
    def select_dish(self, dish: Dict[str, Any]):
        self.selected_dish = dish
        self.show_dish_detail()
    
    def show_dish_detail(self):
        if not self.selected_dish:
            return
        
        detail_window = tk.Toplevel(self.root)
        detail_window.title("选择菜品")
        UIUtils.center_window(detail_window, 550, 650)
        detail_window.minsize(500, 550)
        detail_window.configure(bg="white")
        detail_window.transient(self.root)
        detail_window.grab_set()
        
        dish = self.selected_dish
        
        header_frame = tk.Frame(detail_window, bg=UIUtils.PRIMARY_LIGHT)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        name_label = UIUtils.create_label(
            header_frame, dish['name'], font_size=18, bold=True,
            bg=UIUtils.PRIMARY_LIGHT, fg=UIUtils.PRIMARY_COLOR
        )
        name_label.pack(pady=15, padx=20)
        
        if dish.get('description'):
            desc_label = UIUtils.create_label(
                detail_window, dish['description'], font_size=12,
                bg="white", fg=UIUtils.LIGHT_TEXT
            )
            desc_label.pack(pady=5, padx=20)
        
        price_label = UIUtils.create_label(
            detail_window, f"¥{dish['price']:.2f}", font_size=20, bold=True,
            bg="white", fg=UIUtils.DANGER_COLOR
        )
        price_label.pack(pady=10)
        
        self.selected_spec_id = None
        self.selected_addon_ids = []
        
        content_canvas = tk.Canvas(detail_window, bg="white", highlightthickness=0)
        content_scrollbar = ttk.Scrollbar(detail_window, orient=tk.VERTICAL, command=content_canvas.yview)
        
        content_frame = tk.Frame(content_canvas, bg="white")
        content_frame.bind(
            "<Configure>",
            lambda e: content_canvas.configure(scrollregion=content_canvas.bbox("all"))
        )
        
        content_canvas.create_window((0, 0), window=content_frame, anchor="nw", width=520)
        content_canvas.configure(yscrollcommand=content_scrollbar.set)
        
        content_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(15, 0))
        content_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        specs = dish.get('specs', [])
        if specs:
            spec_frame = tk.Frame(content_frame, bg="white")
            spec_frame.pack(fill=tk.X, padx=10, pady=10)
            
            spec_title = UIUtils.create_label(spec_frame, "规格:", bold=True, bg="white")
            spec_title.pack(anchor="w")
            
            self.spec_var = tk.StringVar(value="")
            
            for spec in specs:
                spec_rb = tk.Radiobutton(
                    spec_frame, text=f"{spec['name']} - ¥{spec['price']:.2f}",
                    variable=self.spec_var, value=str(spec['id']),
                    font=("PingFang SC", 13), bg="white",
                    selectcolor=UIUtils.PRIMARY_LIGHT,
                    command=lambda sid=spec['id']: self._on_spec_select(sid)
                )
                spec_rb.pack(anchor="w", pady=5)
            
            if specs:
                self.spec_var.set(str(specs[0]['id']))
                self.selected_spec_id = specs[0]['id']
        
        addons = dish.get('addons', [])
        if addons:
            addon_frame = tk.Frame(content_frame, bg="white")
            addon_frame.pack(fill=tk.X, padx=10, pady=10)
            
            addon_title = UIUtils.create_label(addon_frame, "加料:", bold=True, bg="white")
            addon_title.pack(anchor="w")
            
            self.addon_vars = {}
            for addon in addons:
                var = tk.BooleanVar()
                self.addon_vars[addon['id']] = var
                addon_cb = tk.Checkbutton(
                    addon_frame, text=f"{addon['name']} +¥{addon['price']:.2f}",
                    variable=var, font=("PingFang SC", 13), bg="white",
                    selectcolor=UIUtils.PRIMARY_LIGHT,
                    command=lambda aid=addon['id'], v=var: self._on_addon_toggle(aid, v)
                )
                addon_cb.pack(anchor="w", pady=5)
        
        qty_frame = tk.Frame(content_frame, bg="white")
        qty_frame.pack(pady=20)
        
        qty_label = UIUtils.create_label(qty_frame, "数量:", bold=True, bg="white", font_size=14)
        qty_label.pack(side=tk.LEFT, padx=10)
        
        self.quantity_var = tk.IntVar(value=1)
        
        minus_btn = UIUtils.create_button(
            qty_frame, "-", command=lambda: self._adjust_quantity(-1),
            style="default", width=4
        )
        minus_btn.pack(side=tk.LEFT, padx=5)
        
        qty_entry = tk.Entry(
            qty_frame, textvariable=self.quantity_var, font=("PingFang SC", 16),
            width=6, justify="center", relief=tk.SOLID, bd=1
        )
        qty_entry.pack(side=tk.LEFT, padx=5)
        
        plus_btn = UIUtils.create_button(
            qty_frame, "+", command=lambda: self._adjust_quantity(1),
            style="default", width=4
        )
        plus_btn.pack(side=tk.LEFT, padx=5)
        
        btn_frame = tk.Frame(detail_window, bg=UIUtils.SECONDARY_COLOR)
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=(10, 0))
        
        cancel_btn = UIUtils.create_button(
            btn_frame, "取消", command=detail_window.destroy,
            style="default", width=12
        )
        cancel_btn.pack(side=tk.LEFT, padx=20, pady=15)
        
        add_btn = UIUtils.create_button(
            btn_frame, "加入购物车", command=lambda: self._add_to_cart(detail_window),
            style="primary", width=14
        )
        add_btn.pack(side=tk.RIGHT, padx=20, pady=15)
    
    def _on_spec_select(self, spec_id: int):
        self.selected_spec_id = spec_id
    
    def _on_addon_toggle(self, addon_id: int, var: tk.BooleanVar):
        if var.get():
            if addon_id not in self.selected_addon_ids:
                self.selected_addon_ids.append(addon_id)
        else:
            if addon_id in self.selected_addon_ids:
                self.selected_addon_ids.remove(addon_id)
    
    def _adjust_quantity(self, delta: int):
        new_val = self.quantity_var.get() + delta
        if new_val >= 1:
            self.quantity_var.set(new_val)
    
    def _add_to_cart(self, window: tk.Toplevel):
        if not self.selected_dish:
            return
        
        dish = self.selected_dish
        quantity = self.quantity_var.get()
        
        unit_price = self.dish_model.calculate_item_price(
            dish['id'], self.selected_spec_id, self.selected_addon_ids
        )
        
        spec_name = ""
        if self.selected_spec_id:
            specs = dish.get('specs', [])
            for spec in specs:
                if spec.get('id') == self.selected_spec_id:
                    spec_name = spec.get('name', '')
                    break
        
        addon_names = []
        if self.selected_addon_ids:
            addons = dish.get('addons', [])
            for addon_id in self.selected_addon_ids:
                for addon in addons:
                    if addon.get('id') == addon_id:
                        addon_names.append(addon.get('name', ''))
                        break
        
        cart_item = CartItem(
            dish_id=dish['id'],
            dish_name=dish['name'],
            quantity=quantity,
            spec_id=self.selected_spec_id,
            spec_name=spec_name,
            addon_ids=self.selected_addon_ids.copy(),
            addon_names=addon_names,
            unit_price=unit_price
        )
        
        self.cart.append(cart_item)
        self.update_cart_display()
        window.destroy()
        
        UIUtils.show_info(f"已添加: {cart_item} x{quantity}")
    
    def update_cart_display(self):
        self.cart_listbox.delete(0, tk.END)
        
        total = Decimal("0.00")
        for item in self.cart:
            display_text = f"{item} x{item.quantity} - ¥{item.subtotal:.2f}"
            self.cart_listbox.insert(tk.END, display_text)
            total += Decimal(str(item.subtotal))
        
        self.total_label.config(text=f"合计: ¥{float(total):.2f}")
    
    def checkout(self):
        if not self.cart:
            UIUtils.show_warning("购物车为空，请先添加菜品")
            return
        
        checkout_window = tk.Toplevel(self.root)
        checkout_window.title("确认订单")
        UIUtils.center_window(checkout_window, 580, 700)
        checkout_window.minsize(550, 600)
        checkout_window.configure(bg="white")
        checkout_window.transient(self.root)
        checkout_window.grab_set()
        
        title_label = UIUtils.create_label(
            checkout_window, "确认订单", font_size=18, bold=True, bg="white"
        )
        title_label.pack(pady=15)
        
        order_type = self.order_type_var.get()
        type_text = UIUtils.get_order_type_text(order_type)
        type_label = UIUtils.create_label(
            checkout_window, f"就餐方式: {type_text}", font_size=14, bg="white"
        )
        type_label.pack(pady=5)
        
        items_frame = tk.Frame(checkout_window, bg="white")
        items_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        items_title = UIUtils.create_label(items_frame, "订单明细:", bold=True, bg="white")
        items_title.pack(anchor="w")
        
        items_listbox = tk.Listbox(
            items_frame, font=("PingFang SC", 11),
            bg="white", fg=UIUtils.TEXT_COLOR,
            height=8
        )
        items_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        
        total_amount = Decimal("0.00")
        for item in self.cart:
            display_text = f"{item} x{item.quantity} - ¥{item.subtotal:.2f}"
            items_listbox.insert(tk.END, display_text)
            total_amount += Decimal(str(item.subtotal))
        
        info_frame = tk.Frame(checkout_window, bg="white")
        info_frame.pack(fill=tk.X, padx=20, pady=10)
        
        if order_type == OrderType.DINE_IN:
            table_label = UIUtils.create_label(info_frame, "桌号:", bold=True, bg="white")
            table_label.grid(row=0, column=0, sticky="w", pady=5)
            
            self.table_entry = UIUtils.create_entry(info_frame, "请输入桌号")
            self.table_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=10)
        else:
            name_label = UIUtils.create_label(info_frame, "姓名:", bold=True, bg="white")
            name_label.grid(row=0, column=0, sticky="w", pady=5)
            
            self.name_entry = UIUtils.create_entry(info_frame, "请输入姓名")
            self.name_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=10)
            
            phone_label = UIUtils.create_label(info_frame, "电话:", bold=True, bg="white")
            phone_label.grid(row=1, column=0, sticky="w", pady=5)
            
            self.phone_entry = UIUtils.create_entry(info_frame, "请输入联系电话")
            self.phone_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=10)
        
        info_frame.grid_columnconfigure(1, weight=1)
        
        taste_label = UIUtils.create_label(checkout_window, "口味/忌口:", bold=True, bg="white")
        taste_label.pack(anchor="w", padx=20)
        
        self.taste_text = UIUtils.create_text(
            checkout_window, "如：少辣、不吃香菜等", height=2
        )
        self.taste_text.pack(fill=tk.X, padx=20, pady=5)
        
        notes_label = UIUtils.create_label(checkout_window, "备注:", bold=True, bg="white")
        notes_label.pack(anchor="w", padx=20, pady=(10, 0))
        
        self.notes_text = UIUtils.create_text(
            checkout_window, "其他特殊要求", height=2
        )
        self.notes_text.pack(fill=tk.X, padx=20, pady=5)
        
        from config import SERVICE_FEE_RATE, TAKEAWAY_PACKAGE_FEE
        
        service_fee = total_amount * Decimal(str(SERVICE_FEE_RATE)) if order_type == OrderType.DINE_IN else Decimal("0.00")
        package_fee = Decimal(str(TAKEAWAY_PACKAGE_FEE)) if order_type == OrderType.TAKEAWAY else Decimal("0.00")
        final_amount = total_amount + service_fee + package_fee
        
        price_frame = tk.Frame(checkout_window, bg="white")
        price_frame.pack(fill=tk.X, padx=20, pady=10)
        
        if order_type == OrderType.DINE_IN:
            fee_label = UIUtils.create_label(
                price_frame, f"服务费(10%): ¥{float(service_fee):.2f}",
                font_size=12, bg="white", fg=UIUtils.LIGHT_TEXT
            )
            fee_label.pack(anchor="w")
        else:
            fee_label = UIUtils.create_label(
                price_frame, f"打包费: ¥{float(package_fee):.2f}",
                font_size=12, bg="white", fg=UIUtils.LIGHT_TEXT
            )
            fee_label.pack(anchor="w")
        
        total_label = UIUtils.create_label(
            price_frame, f"订单总价: ¥{float(final_amount):.2f}",
            font_size=16, bold=True, bg="white", fg=UIUtils.PRIMARY_COLOR
        )
        total_label.pack(anchor="w", pady=5)
        
        btn_frame = tk.Frame(checkout_window, bg="white")
        btn_frame.pack(pady=20)
        
        cancel_btn = UIUtils.create_button(
            btn_frame, "取消", command=checkout_window.destroy,
            style="default", width=10
        )
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        submit_btn = UIUtils.create_button(
            btn_frame, "确认下单", command=lambda: self._submit_order(
                checkout_window, order_type, float(final_amount)
            ),
            style="primary", width=12
        )
        submit_btn.pack(side=tk.LEFT, padx=10)
    
    def _submit_order(self, window: tk.Toplevel, order_type: str, final_amount: float):
        customer_name = ""
        customer_phone = ""
        table_number = ""
        
        if order_type == OrderType.DINE_IN:
            table_number = self.table_entry.get().strip()
            if table_number == "请输入桌号" or not table_number:
                UIUtils.show_warning("请输入桌号")
                return
        else:
            customer_name = self.name_entry.get().strip()
            if customer_name == "请输入姓名" or not customer_name:
                UIUtils.show_warning("请输入姓名")
                return
            
            customer_phone = self.phone_entry.get().strip()
            if customer_phone == "请输入联系电话" or not customer_phone:
                UIUtils.show_warning("请输入联系电话")
                return
        
        taste = self.taste_text.get("1.0", tk.END).strip()
        if taste == "如：少辣、不吃香菜等":
            taste = ""
        
        notes = self.notes_text.get("1.0", tk.END).strip()
        if notes == "其他特殊要求":
            notes = ""
        
        order_items = [item.to_dict() for item in self.cart]
        
        try:
            order = self.order_model.create_order(
                order_type=order_type,
                items=order_items,
                customer_name=customer_name,
                customer_phone=customer_phone,
                table_number=table_number,
                notes=notes,
                taste_preferences=taste
            )
            
            self.cart.clear()
            self.update_cart_display()
            window.destroy()
            
            UIUtils.show_info(f"下单成功！\n订单号: {order['order_no']}\n请等待商家接单")
        except Exception as e:
            UIUtils.show_error(f"下单失败: {str(e)}")
