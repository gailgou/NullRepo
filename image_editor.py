import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from PIL import Image, ImageTk, ImageDraw, ImageFont
import pyheif
import os

class ImageEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("简易图片编辑器")
        self.root.geometry("1000x700")
        
        # 设置窗口图标（如果有）
        try:
            self.root.iconbitmap("icon.ico")
        except:
            pass
        
        # 图片相关变量
        self.original_image = None
        self.current_image = None
        self.photo = None
        self.file_path = None
        self.zoom_level = 1.0
        self.adding_text = False
        self.text_positions = []
        
        # 创建菜单栏
        self.create_menu()
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建画布框架
        canvas_frame = ttk.Frame(main_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建滚动条
        self.v_scroll = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.h_scroll = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        self.h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 创建画布
        self.canvas = tk.Canvas(canvas_frame, 
                                bg="#f0f0f0",
                                yscrollcommand=self.v_scroll.set,
                                xscrollcommand=self.h_scroll.set)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.v_scroll.config(command=self.canvas.yview)
        self.h_scroll.config(command=self.canvas.xview)
        
        # 绑定鼠标事件
        self.canvas.bind("<MouseWheel>", self.zoom)
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
        # 创建状态标签
        self.status_label = ttk.Label(self.root, text="欢迎使用简易图片编辑器")
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=2)
        
        # 初始化缩放比例
        self.scale_var = tk.StringVar(value="100%")
        scale_label = ttk.Label(self.root, textvariable=self.scale_var)
        scale_label.pack(side=tk.BOTTOM, pady=2)
    
    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="打开", command=self.open_image, accelerator="Cmd+O")
        file_menu.add_command(label="保存", command=self.save_image, accelerator="Cmd+S")
        file_menu.add_command(label="另存为", command=self.save_as_image, accelerator="Cmd+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit, accelerator="Cmd+Q")
        
        # 编辑菜单
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="编辑", menu=edit_menu)
        edit_menu.add_command(label="旋转90°", command=lambda: self.rotate(90))
        edit_menu.add_command(label="旋转180°", command=lambda: self.rotate(180))
        edit_menu.add_command(label="旋转270°", command=lambda: self.rotate(270))
        edit_menu.add_separator()
        edit_menu.add_command(label="水平翻转", command=lambda: self.flip("horizontal"))
        edit_menu.add_command(label="垂直翻转", command=lambda: self.flip("vertical"))
        edit_menu.add_separator()
        edit_menu.add_command(label="黑白滤镜", command=self.apply_bw_filter)
        
        # 裁剪子菜单
        crop_menu = tk.Menu(edit_menu, tearoff=0)
        edit_menu.add_cascade(label="裁剪", menu=crop_menu)
        crop_menu.add_command(label="1:1 正方形", command=lambda: self.crop(1, 1))
        crop_menu.add_command(label="4:3 标准", command=lambda: self.crop(4, 3))
        crop_menu.add_command(label="16:9 宽屏", command=lambda: self.crop(16, 9))
        crop_menu.add_command(label="9:16 竖屏", command=lambda: self.crop(9, 16))
        crop_menu.add_command(label="3:2 照片", command=lambda: self.crop(3, 2))
        
        # 查看菜单
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="查看", menu=view_menu)
        view_menu.add_command(label="放大", command=lambda: self.zoom_in(), accelerator="Cmd++")
        view_menu.add_command(label="缩小", command=lambda: self.zoom_out(), accelerator="Cmd+-")
        view_menu.add_command(label="适应窗口", command=self.fit_to_window)
        view_menu.add_command(label="实际大小", command=self.actual_size)
        
        # 绑定快捷键
        self.root.bind("<Command-o>", lambda e: self.open_image())
        self.root.bind("<Command-s>", lambda e: self.save_image())
        self.root.bind("<Command-S>", lambda e: self.save_as_image())
        self.root.bind("<Command-q>", lambda e: self.root.quit())
        self.root.bind("<Command-+>", lambda e: self.zoom_in())
        self.root.bind("<Command-minus>", lambda e: self.zoom_out())
    
    def create_toolbar(self):
        """创建工具栏"""
        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill=tk.X, padx=5, pady=2)
        
        # 打开按钮
        open_btn = ttk.Button(toolbar, text="打开", command=self.open_image)
        open_btn.pack(side=tk.LEFT, padx=2)
        
        # 保存按钮
        save_btn = ttk.Button(toolbar, text="保存", command=self.save_image)
        save_btn.pack(side=tk.LEFT, padx=2)
        
        # 另存为按钮
        save_as_btn = ttk.Button(toolbar, text="另存为", command=self.save_as_image)
        save_as_btn.pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # 旋转按钮
        rotate_90_btn = ttk.Button(toolbar, text="旋转90°", command=lambda: self.rotate(90))
        rotate_90_btn.pack(side=tk.LEFT, padx=2)
        
        rotate_180_btn = ttk.Button(toolbar, text="旋转180°", command=lambda: self.rotate(180))
        rotate_180_btn.pack(side=tk.LEFT, padx=2)
        
        rotate_270_btn = ttk.Button(toolbar, text="旋转270°", command=lambda: self.rotate(270))
        rotate_270_btn.pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # 翻转按钮
        flip_h_btn = ttk.Button(toolbar, text="水平翻转", command=lambda: self.flip("horizontal"))
        flip_h_btn.pack(side=tk.LEFT, padx=2)
        
        flip_v_btn = ttk.Button(toolbar, text="垂直翻转", command=lambda: self.flip("vertical"))
        flip_v_btn.pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # 滤镜按钮
        bw_btn = ttk.Button(toolbar, text="黑白滤镜", command=self.apply_bw_filter)
        bw_btn.pack(side=tk.LEFT, padx=2)
        
        # 文字按钮
        text_btn = ttk.Button(toolbar, text="添加文字", command=self.toggle_text_mode)
        text_btn.pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # 裁剪按钮
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        crop_16_9_btn = ttk.Button(toolbar, text="16:9", command=lambda: self.crop(16, 9))
        crop_16_9_btn.pack(side=tk.LEFT, padx=2)
        
        crop_4_3_btn = ttk.Button(toolbar, text="4:3", command=lambda: self.crop(4, 3))
        crop_4_3_btn.pack(side=tk.LEFT, padx=2)
        
        crop_1_1_btn = ttk.Button(toolbar, text="1:1", command=lambda: self.crop(1, 1))
        crop_1_1_btn.pack(side=tk.LEFT, padx=2)
        
        # 缩放按钮
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        zoom_in_btn = ttk.Button(toolbar, text="放大", command=self.zoom_in)
        zoom_in_btn.pack(side=tk.LEFT, padx=2)
        
        zoom_out_btn = ttk.Button(toolbar, text="缩小", command=self.zoom_out)
        zoom_out_btn.pack(side=tk.LEFT, padx=2)
        
        fit_btn = ttk.Button(toolbar, text="适应窗口", command=self.fit_to_window)
        fit_btn.pack(side=tk.LEFT, padx=2)
        
        actual_btn = ttk.Button(toolbar, text="实际大小", command=self.actual_size)
        actual_btn.pack(side=tk.LEFT, padx=2)
    
    def open_image(self):
        """打开图片文件"""
        filetypes = [
            ("图片文件", "*.jpg *.jpeg *.png *.heic *.bmp *.gif *.tiff *.tif"),
            ("所有文件", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(
            title="选择图片文件",
            filetypes=filetypes
        )
        
        if file_path:
            try:
                # 处理HEIC格式
                if file_path.lower().endswith('.heic'):
                    heif_file = pyheif.read(file_path)
                    image = Image.frombytes(
                        heif_file.mode,
                        heif_file.size,
                        heif_file.data,
                        "raw",
                        heif_file.mode,
                        heif_file.stride,
                    )
                else:
                    image = Image.open(file_path)
                
                self.original_image = image.copy()
                self.current_image = image.copy()
                self.file_path = file_path
                self.zoom_level = 1.0
                self.text_positions = []
                
                self.display_image()
                self.update_status(f"已打开: {os.path.basename(file_path)}")
                
            except Exception as e:
                messagebox.showerror("错误", f"无法打开图片: {str(e)}")
    
    def save_image(self):
        """保存图片"""
        if self.current_image is None:
            messagebox.showwarning("警告", "没有图片可保存")
            return
        
        if self.file_path:
            try:
                # 应用文字
                final_image = self.apply_text()
                final_image.save(self.file_path)
                self.update_status(f"已保存: {os.path.basename(self.file_path)}")
                messagebox.showinfo("成功", "图片保存成功")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败: {str(e)}")
        else:
            self.save_as_image()
    
    def save_as_image(self):
        """另存为图片"""
        if self.current_image is None:
            messagebox.showwarning("警告", "没有图片可保存")
            return
        
        filetypes = [
            ("JPEG图片", "*.jpg *.jpeg"),
            ("PNG图片", "*.png"),
            ("BMP图片", "*.bmp"),
            ("所有文件", "*.*")
        ]
        
        file_path = filedialog.asksaveasfilename(
            title="保存图片",
            defaultextension=".png",
            filetypes=filetypes
        )
        
        if file_path:
            try:
                # 应用文字
                final_image = self.apply_text()
                final_image.save(file_path)
                self.file_path = file_path
                self.update_status(f"已保存: {os.path.basename(file_path)}")
                messagebox.showinfo("成功", "图片保存成功")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败: {str(e)}")
    
    def rotate(self, angle):
        """旋转图片"""
        if self.current_image is None:
            return
        
        try:
            self.current_image = self.current_image.rotate(angle, expand=True)
            self.display_image()
            self.update_status(f"已旋转 {angle}°")
        except Exception as e:
            messagebox.showerror("错误", f"旋转失败: {str(e)}")
    
    def flip(self, direction):
        """翻转图片"""
        if self.current_image is None:
            return
        
        try:
            if direction == "horizontal":
                self.current_image = self.current_image.transpose(Image.FLIP_LEFT_RIGHT)
            else:
                self.current_image = self.current_image.transpose(Image.FLIP_TOP_BOTTOM)
            
            self.display_image()
            self.update_status(f"已{direction}翻转")
        except Exception as e:
            messagebox.showerror("错误", f"翻转失败: {str(e)}")
    
    def crop(self, width_ratio, height_ratio):
        """裁剪图片"""
        if self.current_image is None:
            return
        
        try:
            width, height = self.current_image.size
            target_ratio = width_ratio / height_ratio
            current_ratio = width / height
            
            if current_ratio > target_ratio:
                # 按高度裁剪
                new_width = int(height * target_ratio)
                left = (width - new_width) // 2
                right = left + new_width
                box = (left, 0, right, height)
            else:
                # 按宽度裁剪
                new_height = int(width / target_ratio)
                top = (height - new_height) // 2
                bottom = top + new_height
                box = (0, top, width, bottom)
            
            self.current_image = self.current_image.crop(box)
            self.display_image()
            self.update_status(f"已裁剪为 {width_ratio}:{height_ratio}")
        except Exception as e:
            messagebox.showerror("错误", f"裁剪失败: {str(e)}")
    
    def apply_bw_filter(self):
        """应用黑白滤镜"""
        if self.current_image is None:
            return
        
        try:
            self.current_image = self.current_image.convert("L").convert("RGB")
            self.display_image()
            self.update_status("已应用黑白滤镜")
        except Exception as e:
            messagebox.showerror("错误", f"滤镜应用失败: {str(e)}")
    
    def toggle_text_mode(self):
        """切换文字添加模式"""
        self.adding_text = not self.adding_text
        if self.adding_text:
            self.update_status("文字模式: 点击图片添加文字")
            self.canvas.config(cursor="crosshair")
        else:
            self.update_status("文字模式已关闭")
            self.canvas.config(cursor="arrow")
    
    def on_canvas_click(self, event):
        """处理画布点击事件"""
        if self.adding_text and self.current_image is not None:
            # 转换画布坐标为图片坐标
            x = int(event.x / self.zoom_level)
            y = int(event.y / self.zoom_level)
            
            # 限制坐标在图片范围内
            x = max(0, min(x, self.current_image.width - 1))
            y = max(0, min(y, self.current_image.height - 1))
            
            # 获取用户输入的文字
            text = simpledialog.askstring("添加文字", "请输入文字:")
            
            if text:
                # 获取字体大小
                font_size = simpledialog.askinteger("字体大小", "请输入字体大小:", initialvalue=24, minvalue=8, maxvalue=100)
                if font_size is None:
                    font_size = 24
                
                # 获取字体颜色
                color = simpledialog.askstring("字体颜色", "请输入颜色(如: red, #FF0000):", initialvalue="white")
                if color is None:
                    color = "white"
                
                self.text_positions.append((x, y, text, font_size, color))
                self.display_image()
                self.update_status(f"已添加文字: {text}")
    
    def apply_text(self):
        """应用所有文字到图片"""
        if not self.text_positions:
            return self.current_image
        
        image = self.current_image.copy()
        draw = ImageDraw.Draw(image)
        
        for (x, y, text, font_size, color) in self.text_positions:
            try:
                # 尝试使用系统字体
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                try:
                    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
                except:
                    font = ImageFont.load_default()
            
            draw.text((x, y), text, font=font, fill=color)
        
        return image
    
    def zoom(self, event):
        """缩放图片"""
        if self.current_image is None:
            return
        
        # Mac系统的鼠标滚轮事件
        if event.delta > 0:
            self.zoom_level *= 1.1
        else:
            self.zoom_level /= 1.1
        
        # 限制缩放范围
        self.zoom_level = max(0.1, min(self.zoom_level, 5.0))
        
        self.display_image()
    
    def zoom_in(self):
        """放大图片"""
        if self.current_image is None:
            return
        
        self.zoom_level = min(self.zoom_level * 1.1, 5.0)
        self.display_image()
    
    def zoom_out(self):
        """缩小图片"""
        if self.current_image is None:
            return
        
        self.zoom_level = max(self.zoom_level / 1.1, 0.1)
        self.display_image()
    
    def fit_to_window(self):
        """适应窗口大小"""
        if self.current_image is None:
            return
        
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width == 0 or canvas_height == 0:
            return
        
        width_ratio = canvas_width / self.current_image.width
        height_ratio = canvas_height / self.current_image.height
        
        self.zoom_level = min(width_ratio, height_ratio) * 0.9  # 留一些边距
        self.display_image()
    
    def actual_size(self):
        """实际大小"""
        if self.current_image is None:
            return
        
        self.zoom_level = 1.0
        self.display_image()
    
    def display_image(self):
        """在画布上显示图片"""
        if self.current_image is None:
            return
        
        # 应用文字到显示图片
        display_image = self.apply_text()
        
        # 缩放图片
        width = int(display_image.width * self.zoom_level)
        height = int(display_image.height * self.zoom_level)
        
        if width == 0 or height == 0:
            return
        
        # 转换为Tkinter可用的格式
        self.photo = ImageTk.PhotoImage(display_image.resize((width, height), Image.Resampling.LANCZOS))
        
        # 清除画布并显示新图片
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo)
        
        # 更新滚动区域
        self.canvas.config(scrollregion=(0, 0, width, height))
        
        # 更新缩放比例显示
        self.scale_var.set(f"{int(self.zoom_level * 100)}%")
    
    def update_status(self, message):
        """更新状态栏"""
        self.status_label.config(text=message)

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageEditor(root)
    root.mainloop()