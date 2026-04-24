import tkinter as tk
from tkinter import ttk
from views.ui_utils import UIUtils
from views.customer_view import CustomerView
from views.merchant_view import MerchantView
from models.user import User
from models.dish import Dish
from config import ensure_data_dir

class MainApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("餐饮门店系统")
        self.root.resizable(False, False)
        
        ensure_data_dir()
        self.init_default_data()
        
        self.show_main_menu()
    
    def init_default_data(self):
        user_model = User()
        dish_model = Dish()
        
        user_model.create_default_merchant()
        dish_model.create_default_data()
    
    def show_main_menu(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        UIUtils.center_window(self.root, 500, 400)
        self.root.configure(bg="white")
        
        title_label = UIUtils.create_label(
            self.root, "餐饮门店系统", font_size=28, bold=True, bg="white"
        )
        title_label.pack(pady=40)
        
        subtitle_label = UIUtils.create_label(
            self.root, "线下门店本地管理系统", font_size=14,
            bg="white", fg=UIUtils.LIGHT_TEXT
        )
        subtitle_label.pack(pady=10)
        
        btn_frame = tk.Frame(self.root, bg="white")
        btn_frame.pack(pady=40)
        
        customer_btn = UIUtils.create_button(
            btn_frame, "👤 顾客点餐", command=self.open_customer_view,
            style="primary", width=18, height=2
        )
        customer_btn.pack(pady=10)
        
        merchant_btn = UIUtils.create_button(
            btn_frame, "🏪 商家管理", command=self.open_merchant_view,
            style="success", width=18, height=2
        )
        merchant_btn.pack(pady=10)
        
        info_label = UIUtils.create_label(
            self.root, "数据保存在本地 data/ 目录下",
            font_size=11, bg="white", fg=UIUtils.LIGHT_TEXT
        )
        info_label.pack(pady=20)
    
    def open_customer_view(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        CustomerView(self.root, on_back=self.show_main_menu)
    
    def open_merchant_view(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        MerchantView(self.root, on_back=self.show_main_menu)
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = MainApp()
    app.run()
