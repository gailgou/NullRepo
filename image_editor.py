import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageEnhance, ImageFilter
import os
from pillow_heif import register_heif_opener

# 注册HEIF格式支持
register_heif_opener()

class ImageEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("简易图片编辑器")
        self.root.geometry("1200x800")
        
        # 初始化变量
        self.image = None
        self.original_image = None
        self.image_path = None
        self.scale_factor = 1.0
        self.text_layer = None
        self.text_position = (0, 0)
        
        # 创建菜单栏
        self.create_menu()
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建图片显示区域
        self.create_image_area()
        
        # 创建状态栏
        self.create_status_bar()
        
        # 绑定键盘快捷键
        self.bind_shortcuts()
        
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="打开图片", command=self.open_image, accelerator="Cmd+O")
        file_menu.add_separator()
        file_menu.add_command(label="保存图片", command=self.save_image, accelerator="Cmd+S")
        file_menu.add_command(label="另存为", command=self.save_image_as, accelerator="Cmd+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit, accelerator="Cmd+Q")
        
        # 编辑菜单
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="编辑", menu=edit_menu)
        edit_menu.add_command(label="旋转90°", command=lambda: self.rotate_image(90))
        edit_menu.add_command(label="旋转180°", command=lambda: self.rotate_image(180))
        edit_menu.add_command(label="旋转270°", command=lambda: self.rotate_image(270))
        edit_menu.add_separator()
        edit_menu.add_command(label="水平翻转", command=lambda: self.flip_image("horizontal"))
        edit_menu.add_command(label="垂直翻转", command=lambda: self.flip_image("vertical"))
        edit_menu.add_separator()
        edit_menu.add_command(label="黑白滤镜", command=self.apply_bw_filter)
        edit_menu.add_separator()
        edit_menu.add_command(label="重置图片", command=self.reset_image)
        
    def create_toolbar(self):
        toolbar = ttk.Frame(self.root, padding="5")
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        # 打开图片按钮
        open_frame = ttk.LabelFrame(toolbar, text="文件", padding="5")
        open_frame.pack(side=tk.LEFT, padx=5)
        ttk.Button(open_frame, text="打开图片", command=self.open_image).pack(side=tk.LEFT, padx=2)
        
        # 旋转按钮
        rotate_frame = ttk.LabelFrame(toolbar, text="旋转", padding="5")
        rotate_frame.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(rotate_frame, text="90°", command=lambda: self.rotate_image(90)).pack(side=tk.LEFT, padx=2)
        ttk.Button(rotate_frame, text="180°", command=lambda: self.rotate_image(180)).pack(side=tk.LEFT, padx=2)
        ttk.Button(rotate_frame, text="270°", command=lambda: self.rotate_image(270)).pack(side=tk.LEFT, padx=2)
        
        # 翻转按钮
        flip_frame = ttk.LabelFrame(toolbar, text="翻转", padding="5")
        flip_frame.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(flip_frame, text="水平", command=lambda: self.flip_image("horizontal")).pack(side=tk.LEFT, padx=2)
        ttk.Button(flip_frame, text="垂直", command=lambda: self.flip_image("vertical")).pack(side=tk.LEFT, padx=2)
        
        # 滤镜按钮
        filter_frame = ttk.LabelFrame(toolbar, text="滤镜", padding="5")
        filter_frame.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(filter_frame, text="黑白", command=self.apply_bw_filter).pack(side=tk.LEFT, padx=2)
        
        # 裁剪按钮
        crop_frame = ttk.LabelFrame(toolbar, text="裁剪", padding="5")
        crop_frame.pack(side=tk.LEFT, padx=5)
        
        crop_ratios = ["原始", "1:1", "4:3", "16:9", "9:16"]
        self.crop_ratio_var = tk.StringVar(value="原始")
        crop_combo = ttk.Combobox(crop_frame, textvariable=self.crop_ratio_var, values=crop_ratios, state="readonly")
        crop_combo.pack(side=tk.LEFT, padx=2)
        ttk.Button(crop_frame, text="裁剪", command=self.crop_image).pack(side=tk.LEFT, padx=2)
        
        # 文字按钮
        text_frame = ttk.LabelFrame(toolbar, text="文字", padding="5")
        text_frame.pack(side=tk.LEFT, padx=5)
        
        self.text_var = tk.StringVar()
        text_entry = ttk.Entry(text_frame, textvariable=self.text_var, width=20)
        text_entry.pack(side=tk.LEFT, padx=2)
        ttk.Button(text_frame, text="添加文字", command=self.add_text).pack(side=tk.LEFT, padx=2)
        
        # 缩放按钮
        zoom_frame = ttk.LabelFrame(toolbar, text="缩放", padding="5")
        zoom_frame.pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(zoom_frame, text="+", command=lambda: self.zoom_image(1.2)).pack(side=tk.LEFT, padx=2)
        ttk.Button(zoom_frame, text="-", command=lambda: self.zoom_image(0.8)).pack(side=tk.LEFT, padx=2)
        ttk.Button(zoom_frame, text="重置", command=self.reset_zoom).pack(side=tk.LEFT, padx=2)
        
    def create_image_area(self):
        # 创建主容器
        main_container = ttk.Frame(self.root, padding="5")
        main_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # 创建滚动条
        v_scroll = ttk.Scrollbar(main_container, orient=tk.VERTICAL)
        h_scroll = ttk.Scrollbar(main_container, orient=tk.HORIZONTAL)
        
        # 创建画布
        self.canvas = tk.Canvas(main_container, bg="#f0f0f0", 
                                 xscrollcommand=h_scroll.set, 
                                 yscrollcommand=v_scroll.set)
        
        # 配置滚动条
        v_scroll.config(command=self.canvas.yview)
        h_scroll.config(command=self.canvas.xview)
        
        # 布局
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 绑定画布事件
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
    def create_status_bar(self):
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def bind_shortcuts(self):
        # 绑定Mac风格的快捷键
        self.root.bind("<Command-o>", lambda e: self.open_image())
        self.root.bind("<Command-s>", lambda e: self.save_image())
        self.root.bind("<Command-Shift-s>", lambda e: self.save_image_as())
        self.root.bind("<Command-q>", lambda e: self.root.quit())
        
    def open_image(self):
        # 打开文件对话框
        file_path = filedialog.askopenfilename(
            title="打开图片",
            filetypes=[
                ("图片文件", "*.jpg *.jpeg *.png *.heic *.bmp *.gif *.tiff"),
                ("所有文件", "*.*")
            ]
        )
        
        if not file_path:
            return
        
        try:
            # 打开图片
            self.image = Image.open(file_path)
            self.original_image = self.image.copy()
            self.image_path = file_path
            self.scale_factor = 1.0
            self.text_layer = None
            
            # 更新状态栏
            self.update_status(f"已打开: {os.path.basename(file_path)}")
            
            # 显示图片
            self.display_image()
            
        except Exception as e:
            messagebox.showerror("错误", f"无法打开图片: {str(e)}")
            self.update_status("打开图片失败")
            
    def display_image(self):
        if not self.image:
            return
        
        # 计算缩放后的尺寸
        width, height = self.image.size
        scaled_width = int(width * self.scale_factor)
        scaled_height = int(height * self.scale_factor)
        
        # 调整图片大小
        img_tk = ImageTk.PhotoImage(self.image.resize((scaled_width, scaled_height), Image.Resampling.LANCZOS))
        
        # 清除画布
        self.canvas.delete("all")
        
        # 显示图片
        self.canvas.create_image(0, 0, anchor=tk.NW, image=img_tk)
        
        # 保存图片引用，防止被垃圾回收
        self.canvas.image = img_tk
        
        # 更新画布滚动区域
        self.canvas.config(scrollregion=self.canvas.bbox(tk.ALL))
        
    def rotate_image(self, angle):
        if not self.image:
            messagebox.showwarning("警告", "请先打开一张图片")
            return
        
        try:
            self.image = self.image.rotate(angle, expand=True)
            self.display_image()
            self.update_status(f"图片已旋转{angle}°")
            
        except Exception as e:
            messagebox.showerror("错误", f"旋转图片失败: {str(e)}")
            
    def flip_image(self, direction):
        if not self.image:
            messagebox.showwarning("警告", "请先打开一张图片")
            return
        
        try:
            if direction == "horizontal":
                self.image = self.image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            else:
                self.image = self.image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            
            self.display_image()
            self.update_status(f"图片已{direction}翻转")
            
        except Exception as e:
            messagebox.showerror("错误", f"翻转图片失败: {str(e)}")
            
    def apply_bw_filter(self):
        if not self.image:
            messagebox.showwarning("警告", "请先打开一张图片")
            return
        
        try:
            self.image = self.image.convert("L")
            self.display_image()
            self.update_status("已应用黑白滤镜")
            
        except Exception as e:
            messagebox.showerror("错误", f"应用滤镜失败: {str(e)}")
            
    def crop_image(self):
        if not self.image:
            messagebox.showwarning("警告", "请先打开一张图片")
            return
        
        ratio = self.crop_ratio_var.get()
        if ratio == "原始":
            messagebox.showinfo("提示", "请选择裁剪比例")
            return
        
        try:
            width, height = self.image.size
            
            # 计算裁剪比例
            if ratio == "1:1":
                new_size = min(width, height)
                left = (width - new_size) // 2
                top = (height - new_size) // 2
                right = left + new_size
                bottom = top + new_size
            elif ratio == "4:3":
                if width / height > 4/3:
                    # 宽度过大，按高度计算
                    new_width = int(height * 4/3)
                    left = (width - new_width) // 2
                    top = 0
                    right = left + new_width
                    bottom = height
                else:
                    # 高度过大，按宽度计算
                    new_height = int(width * 3/4)
                    left = 0
                    top = (height - new_height) // 2
                    right = width
                    bottom = top + new_height
            elif ratio == "16:9":
                if width / height > 16/9:
                    # 宽度过大，按高度计算
                    new_width = int(height * 16/9)
                    left = (width - new_width) // 2
                    top = 0
                    right = left + new_width
                    bottom = height
                else:
                    # 高度过大，按宽度计算
                    new_height = int(width * 9/16)
                    left = 0
                    top = (height - new_height) // 2
                    right = width
                    bottom = top + new_height
            elif ratio == "9:16":
                if height / width > 16/9:
                    # 高度过大，按宽度计算
                    new_height = int(width * 16/9)
                    left = 0
                    top = (height - new_height) // 2
                    right = width
                    bottom = top + new_height
                else:
                    # 宽度过大，按高度计算
                    new_width = int(height * 9/16)
                    left = (width - new_width) // 2
                    top = 0
                    right = left + new_width
                    bottom = height
            
            # 裁剪图片
            self.image = self.image.crop((left, top, right, bottom))
            self.display_image()
            self.update_status(f"图片已裁剪为{ratio}")
            
        except Exception as e:
            messagebox.showerror("错误", f"裁剪图片失败: {str(e)}")
            
    def add_text(self):
        if not self.image:
            messagebox.showwarning("警告", "请先打开一张图片")
            return
        
        text = self.text_var.get().strip()
        if not text:
            messagebox.showwarning("警告", "请输入要添加的文字")
            return
        
        # 创建文字输入对话框
        text_dialog = tk.Toplevel(self.root)
        text_dialog.title("添加文字")
        text_dialog.geometry("300x200")
        text_dialog.transient(self.root)
        text_dialog.grab_set()
        
        # 文字内容
        ttk.Label(text_dialog, text="文字内容:").pack(pady=5)
        text_entry = ttk.Entry(text_dialog, textvariable=self.text_var, width=30)
        text_entry.pack(pady=5)
        text_entry.focus()
        
        # 字体大小
        ttk.Label(text_dialog, text="字体大小:").pack(pady=5)
        size_var = tk.IntVar(value=24)
        size_spin = ttk.Spinbox(text_dialog, from_=10, to=100, textvariable=size_var, width=10)
        size_spin.pack(pady=5)
        
        # 确定按钮
        def confirm_add_text():
            text = self.text_var.get().strip()
            if not text:
                messagebox.showwarning("警告", "请输入要添加的文字")
                return
            
            try:
                # 创建一个可编辑的图层
                text_layer = Image.new("RGBA", self.image.size, (0, 0, 0, 0))
                
                # 使用PIL的ImageDraw添加文字
                from PIL import ImageDraw, ImageFont
                draw = ImageDraw.Draw(text_layer)
                
                # 尝试使用系统字体
                try:
                    font = ImageFont.truetype("Arial.ttf", size_var.get())
                except:
                    # 如果Arial字体不可用，使用默认字体
                    font = ImageFont.load_default()
                    
                # 计算文字位置（默认居中）
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                x = (self.image.size[0] - text_width) // 2
                y = (self.image.size[1] - text_height) // 2
                
                # 添加文字（白色，不透明）
                draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))
                
                # 合并图层
                if self.image.mode != "RGBA":
                    self.image = self.image.convert("RGBA")
                
                self.image = Image.alpha_composite(self.image, text_layer)
                
                # 显示更新后的图片
                self.display_image()
                self.update_status("已添加文字")
                
                # 关闭对话框
                text_dialog.destroy()
                
            except Exception as e:
                messagebox.showerror("错误", f"添加文字失败: {str(e)}")
                
        ttk.Button(text_dialog, text="确定", command=confirm_add_text).pack(pady=10)
        
    def zoom_image(self, factor):
        if not self.image:
            messagebox.showwarning("警告", "请先打开一张图片")
            return
        
        self.scale_factor *= factor
        self.scale_factor = max(0.1, min(self.scale_factor, 5.0))  # 限制缩放范围
        self.display_image()
        self.update_status(f"图片已缩放至{int(self.scale_factor * 100)}%")
        
    def reset_zoom(self):
        if not self.image:
            messagebox.showwarning("警告", "请先打开一张图片")
            return
        
        self.scale_factor = 1.0
        self.display_image()
        self.update_status("缩放已重置")
        
    def reset_image(self):
        if not self.original_image:
            messagebox.showwarning("警告", "请先打开一张图片")
            return
        
        # 重置为原始图片
        self.image = self.original_image.copy()
        self.scale_factor = 1.0
        self.text_layer = None
        
        self.display_image()
        self.update_status("图片已重置")
        
    def save_image(self):
        if not self.image:
            messagebox.showwarning("警告", "请先打开一张图片")
            return
        
        if not self.image_path:
            # 如果没有原始路径，调用另存为
            self.save_image_as()
            return
        
        # 询问是否覆盖原文件
        result = messagebox.askyesno("确认保存", f"是否覆盖原文件 {os.path.basename(self.image_path)}?")
        if not result:
            return
        
        try:
            # 保存图片
            self.image.save(self.image_path)
            self.update_status(f"图片已保存: {os.path.basename(self.image_path)}")
            
        except Exception as e:
            messagebox.showerror("错误", f"保存图片失败: {str(e)}")
            
    def save_image_as(self):
        if not self.image:
            messagebox.showwarning("警告", "请先打开一张图片")
            return
        
        # 打开文件对话框
        file_path = filedialog.asksaveasfilename(
            title="另存为",
            defaultextension=".png",
            filetypes=[
                ("PNG图片", "*.png"),
                ("JPEG图片", "*.jpg *.jpeg"),
                ("HEIC图片", "*.heic"),
                ("BMP图片", "*.bmp"),
                ("GIF图片", "*.gif"),
                ("TIFF图片", "*.tiff"),
                ("所有文件", "*.*")
            ]
        )
        
        if not file_path:
            return
        
        try:
            # 保存图片
            self.image.save(file_path)
            self.image_path = file_path
            self.update_status(f"图片已保存: {os.path.basename(file_path)}")
            
        except Exception as e:
            messagebox.showerror("错误", f"保存图片失败: {str(e)}")
            
    def update_status(self, message):
        self.status_var.set(message)
        # 2秒后恢复为就绪状态
        self.root.after(2000, lambda: self.status_var.set("就绪"))
        
    def on_canvas_configure(self, event):
        # 当画布大小改变时，重新显示图片
        if self.image:
            self.display_image()
            
    def on_canvas_click(self, event):
        # 记录点击位置（用于文字定位等功能）
        self.text_position = (event.x, event.y)
        
if __name__ == "__main__":
    # 创建Tkinter根窗口
    root = tk.Tk()
    
    # 应用Mac风格的界面
    style = ttk.Style()
    style.theme_use("clam")  # 使用clam主题，更适合Mac系统
    
    # 创建图片编辑器实例
    app = ImageEditor(root)
    
    # 启动主循环
    root.mainloop()
