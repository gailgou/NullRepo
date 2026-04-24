import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable, Any, Dict

class UIUtils:
    PRIMARY_COLOR = "#E64340"
    SECONDARY_COLOR = "#F5F5F5"
    TEXT_COLOR = "#333333"
    LIGHT_TEXT = "#666666"
    SUCCESS_COLOR = "#52C41A"
    WARNING_COLOR = "#FAAD14"
    DANGER_COLOR = "#F5222D"
    
    @staticmethod
    def center_window(window: tk.Toplevel, width: int, height: int):
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        window.geometry(f"{width}x{height}+{x}+{y}")
    
    @staticmethod
    def create_label(parent, text: str, font_size: int = 14, 
                     bold: bool = False, **kwargs) -> tk.Label:
        font = ("PingFang SC", font_size, "bold" if bold else "normal")
        if 'fg' not in kwargs:
            kwargs['fg'] = UIUtils.TEXT_COLOR
        return tk.Label(parent, text=text, font=font, **kwargs)
    
    @staticmethod
    def create_button(parent, text: str, command: Callable = None,
                      style: str = "primary", **kwargs) -> tk.Button:
        if style == "primary":
            bg = UIUtils.PRIMARY_COLOR
            fg = "white"
            active_bg = "#C41E3A"
        elif style == "success":
            bg = UIUtils.SUCCESS_COLOR
            fg = "white"
            active_bg = "#389E0D"
        elif style == "danger":
            bg = UIUtils.DANGER_COLOR
            fg = "white"
            active_bg = "#CF1322"
        elif style == "warning":
            bg = UIUtils.WARNING_COLOR
            fg = "white"
            active_bg = "#D48806"
        else:
            bg = UIUtils.SECONDARY_COLOR
            fg = UIUtils.TEXT_COLOR
            active_bg = "#E0E0E0"
        
        font = ("PingFang SC", 13, "bold")
        return tk.Button(
            parent, text=text, font=font,
            bg=bg, fg=fg, activebackground=active_bg,
            relief=tk.FLAT, cursor="hand2",
            command=command, **kwargs
        )
    
    @staticmethod
    def create_entry(parent, placeholder: str = "", **kwargs) -> tk.Entry:
        entry = tk.Entry(parent, font=("PingFang SC", 13), **kwargs)
        
        if placeholder:
            entry.insert(0, placeholder)
            entry.config(fg=UIUtils.LIGHT_TEXT)
            
            def on_focus_in(event):
                if entry.get() == placeholder:
                    entry.delete(0, tk.END)
                    entry.config(fg=UIUtils.TEXT_COLOR)
            
            def on_focus_out(event):
                if not entry.get():
                    entry.insert(0, placeholder)
                    entry.config(fg=UIUtils.LIGHT_TEXT)
            
            entry.bind("<FocusIn>", on_focus_in)
            entry.bind("<FocusOut>", on_focus_out)
        
        return entry
    
    @staticmethod
    def create_text(parent, placeholder: str = "", height: int = 4, **kwargs) -> tk.Text:
        text = tk.Text(parent, font=("PingFang SC", 13), height=height, **kwargs)
        
        if placeholder:
            text.insert("1.0", placeholder)
            text.config(fg=UIUtils.LIGHT_TEXT)
            
            def on_focus_in(event):
                if text.get("1.0", tk.END).strip() == placeholder:
                    text.delete("1.0", tk.END)
                    text.config(fg=UIUtils.TEXT_COLOR)
            
            def on_focus_out(event):
                if not text.get("1.0", tk.END).strip():
                    text.insert("1.0", placeholder)
                    text.config(fg=UIUtils.LIGHT_TEXT)
            
            text.bind("<FocusIn>", on_focus_in)
            text.bind("<FocusOut>", on_focus_out)
        
        return text
    
    @staticmethod
    def create_combobox(parent, values: list, **kwargs) -> ttk.Combobox:
        combo = ttk.Combobox(parent, values=values, font=("PingFang SC", 13), 
                              state="readonly", **kwargs)
        return combo
    
    @staticmethod
    def show_info(message: str, title: str = "提示"):
        messagebox.showinfo(title, message)
    
    @staticmethod
    def show_warning(message: str, title: str = "警告"):
        messagebox.showwarning(title, message)
    
    @staticmethod
    def show_error(message: str, title: str = "错误"):
        messagebox.showerror(title, message)
    
    @staticmethod
    def ask_yesno(message: str, title: str = "确认") -> bool:
        return messagebox.askyesno(title, message)
    
    @staticmethod
    def get_status_color(status: str) -> str:
        from models.order import OrderStatus
        status_colors = {
            OrderStatus.PENDING: UIUtils.WARNING_COLOR,
            OrderStatus.ACCEPTED: UIUtils.PRIMARY_COLOR,
            OrderStatus.PREPARING: "#1890FF",
            OrderStatus.READY: UIUtils.SUCCESS_COLOR,
            OrderStatus.COMPLETED: UIUtils.SUCCESS_COLOR,
            OrderStatus.REJECTED: UIUtils.DANGER_COLOR,
            OrderStatus.CANCELLED: UIUtils.LIGHT_TEXT
        }
        return status_colors.get(status, UIUtils.LIGHT_TEXT)
    
    @staticmethod
    def get_order_type_text(order_type: str) -> str:
        from models.order import OrderType
        type_texts = {
            OrderType.DINE_IN: "堂食",
            OrderType.TAKEAWAY: "到店自取"
        }
        return type_texts.get(order_type, order_type)
    
    @staticmethod
    def get_status_text(status: str) -> str:
        from models.order import OrderStatus
        status_texts = {
            OrderStatus.PENDING: "待接单",
            OrderStatus.ACCEPTED: "已接单",
            OrderStatus.PREPARING: "制作中",
            OrderStatus.READY: "已完成",
            OrderStatus.COMPLETED: "已完成",
            OrderStatus.REJECTED: "已拒单",
            OrderStatus.CANCELLED: "已取消"
        }
        return status_texts.get(status, status)
