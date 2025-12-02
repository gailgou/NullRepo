import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from PIL import Image, ImageTk, ImageOps, ImageDraw, ImageFont
import os
from pillow_heif import register_heif_opener

# 注册HEIC格式支持
register_heif_opener()

class ImageEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("简易图片编辑器")
        self.root.geometry("1200x800")
        
        # 适配Mac系统风格
        try:
            self.root.tk.call('tk', 'scaling', 2.0)
        except:
            pass
        
        # 初始化变量
        self.original_image = None
        self.edited_image = None
        self.tk_image = None
        self.image_path = None
        self.scale = 1.0
        self.offset_x = 0
        self.offset_y = 0
        
        # 创建菜单栏
        self.create_menu()
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建画布区域
        self.canvas_frame = ttk.Frame(root)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(self.canvas_frame, bg="#f0f0f0", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # 绑定滚轮缩放事件
        self.canvas.bind('<MouseWheel>', self.zoom)
        self.canvas.bind('<ButtonPress-1>', self.start_drag)
        self.canvas.bind('<B1-Motion>', self.drag_image)
        
        # 状态条
        self.status_bar = ttk.Label(root, text="就绪", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.drag_data = {"x": 0, "y": 0}

    def create_menu(self):
        menubar = tk.Menu(self.root)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="打开", command=self.open_image, accelerator="Cmd+O")
        file_menu.add_separator()
        file_menu.add_command(label="保存", command=self.save_image, accelerator="Cmd+S")
        file_menu.add_command(label="另存为", command=self.save_as_image, accelerator="Cmd+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        menubar.add_cascade(label="文件", menu=file_menu)
        
        # 编辑菜单
        edit_menu = tk.Menu(menubar, tearoff=0)
        
        rotate_menu = tk.Menu(edit_menu, tearoff=0)
        rotate_menu.add_command(label="顺时针90°", command=lambda: self.rotate_image(90))
        rotate_menu.add_command(label="顺时针180°", command=lambda: self.rotate_image(180))
        rotate_menu.add_command(label="顺时针270°", command=lambda: self.rotate_image(270))
        edit_menu.add_cascade(label="旋转", menu=rotate_menu)
        
        flip_menu = tk.Menu(edit_menu, tearoff=0)
        flip_menu.add_command(label="水平翻转", command=lambda: self.flip_image(True))
        flip_menu.add_command(label="垂直翻转", command=lambda: self.flip_image(False))
        edit_menu.add_cascade(label="翻转", menu=flip_menu)
        
        crop_menu = tk.Menu(edit_menu, tearoff=0)
        crop_menu.add_command(label="1:1 正方形", command=lambda: self.crop_image(1,1))
        crop_menu.add_command(label="4:3 标准", command=lambda: self.crop_image(4,3))
        crop_menu.add_command(label="16:9 宽屏", command=lambda: self.crop_image(16,9))
        crop_menu.add_command(label="9:16 竖屏", command=lambda: self.crop_image(9,16))
        edit_menu.add_cascade(label="裁剪比例", menu=crop_menu)
        
        edit_menu.add_separator()
        edit_menu.add_command(label="黑白滤镜", command=self.apply_bw_filter)
        edit_menu.add_command(label="添加文字", command=self.add_text)
        edit_menu.add_command(label="重置缩放", command=self.reset_zoom)
        
        menubar.add_cascade(label="编辑", menu=edit_menu)
        
        self.root.config(menu=menubar)
        
        # 快捷键绑定
        self.root.bind('<Command-o>', lambda e: self.open_image())
        self.root.bind('<Command-s>', lambda e: self.save_image())
        self.root.bind('<Command-S>', lambda e: self.save_as_image())

    def create_toolbar(self):
        toolbar = ttk.Frame(self.root, padding=5)
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        ttk.Button(toolbar, text="打开", command=self.open_image).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="保存", command=self.save_image).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=2)
        
        # 旋转翻转工具组
        ttk.Button(toolbar, text="旋转90°", command=lambda: self.rotate_image(90)).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="旋转180°", command=lambda: self.rotate_image(180)).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="旋转270°", command=lambda: self.rotate_image(270)).pack(side=tk.LEFT, padx=2)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=4, pady=2)
        ttk.Button(toolbar, text="水平翻转", command=lambda: self.flip_image(True)).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="垂直翻转", command=lambda: self.flip_image(False)).pack(side=tk.LEFT, padx=2)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=2)
        ttk.Button(toolbar, text="黑白", command=self.apply_bw_filter).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=2)
        
        # 裁剪工具组
        ttk.Button(toolbar, text="裁剪1:1", command=lambda: self.crop_image(1,1)).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="裁剪4:3", command=lambda: self.crop_image(4,3)).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="裁剪16:9", command=lambda: self.crop_image(16,9)).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="裁剪9:16", command=lambda: self.crop_image(9,16)).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=2)
        
        # 缩放工具组
        ttk.Button(toolbar, text="放大", command=lambda: self.zoom_by_factor(1.1)).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="缩小", command=lambda: self.zoom_by_factor(0.9)).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="重置缩放", command=self.reset_zoom).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=2)
        
        ttk.Button(toolbar, text="添加文字", command=self.add_text).pack(side=tk.LEFT, padx=2)

    def open_image(self):
        filetypes = [
            ("所有图片文件", "*.jpg *.jpeg *.png *.heic *.webp *.gif"),
            ("JPEG图片", "*.jpg *.jpeg"),
            ("PNG图片", "*.png"),
            ("HEIC图片", "*.heic"),
            ("所有文件", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(filetypes=filetypes)
        if not file_path:
            return
            
        try:
            self.image_path = file_path
            self.original_image = Image.open(file_path).convert("RGBA")
            self.edited_image = self.original_image.copy()
            self.scale = 1.0
            self.offset_x = 0
            self.offset_y = 0
            self.text_items = []
            self.display_image()
            self.status_bar.config(text=f"已打开: {os.path.basename(file_path)}")
        except Exception as e:
            messagebox.showerror("错误", f"无法打开图片: {str(e)}")

    def display_image(self):
        if not self.edited_image:
            return
            
        # 计算缩放后的尺寸
        width = int(self.edited_image.width * self.scale)
        height = int(self.edited_image.height * self.scale)
        
        if width == 0 or height ==0:
            return
            
        resized_image = self.edited_image.resize((width, height), Image.Resampling.LANCZOS)
        self.tk_image = ImageTk.PhotoImage(resized_image)
        
        # 清空画布
        self.canvas.delete("all")
        
        # 计算居中位置
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        x = (canvas_width - width) // 2 + self.offset_x
        y = (canvas_height - height) // 2 + self.offset_y
        
        self.canvas.create_image(x, y, anchor=tk.NW, image=self.tk_image)
        


    def zoom(self, event):
        if not self.edited_image:
            return
            
        # Mac滚轮事件处理
        if event.delta > 0:
            self.scale *= 1.1
        else:
            self.scale *= 0.9
            
        self.scale = max(0.1, min(self.scale, 10.0))
        self.display_image()
        self.status_bar.config(text=f"缩放比例: {int(self.scale * 100)}%")
    
    def zoom_by_factor(self, factor):
        if not self.edited_image:
            messagebox.showwarning("提示", "请先打开一张图片")
            return
            
        self.scale *= factor
        self.scale = max(0.1, min(self.scale, 10.0))
        self.display_image()
        self.status_bar.config(text=f"缩放比例: {int(self.scale * 100)}%")

    def start_drag(self, event):
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y

    def drag_image(self, event):
        if not self.edited_image:
            return
            
        dx = event.x - self.drag_data["x"]
        dy = event.y - self.drag_data["y"]
        
        self.offset_x += dx
        self.offset_y += dy
        
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y
        
        self.display_image()

    def reset_zoom(self):
        self.scale = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self.display_image()

    def rotate_image(self, angle):
        if not self.edited_image:
            messagebox.showwarning("提示", "请先打开一张图片")
            return
            
        self.edited_image = self.edited_image.rotate(angle, expand=True)
        self.reset_zoom()
        self.status_bar.config(text=f"已旋转 {angle}°")

    def flip_image(self, horizontal):
        if not self.edited_image:
            messagebox.showwarning("提示", "请先打开一张图片")
            return
            
        if horizontal:
            self.edited_image = ImageOps.mirror(self.edited_image)
            self.status_bar.config(text="已水平翻转")
        else:
            self.edited_image = ImageOps.flip(self.edited_image)
            self.status_bar.config(text="已垂直翻转")
        self.reset_zoom()

    def crop_image(self, target_width, target_height):
        if not self.edited_image:
            messagebox.showwarning("提示", "请先打开一张图片")
            return
            
        img_width, img_height = self.edited_image.size
        current_ratio = img_width / img_height
        target_ratio = target_width / target_height
        
        if current_ratio > target_ratio:
            # 按高度裁剪
            new_width = int(img_height * target_ratio)
            left = (img_width - new_width) // 2
            right = left + new_width
            box = (left, 0, right, img_height)
        else:
            # 按宽度裁剪
            new_height = int(img_width / target_ratio)
            top = (img_height - new_height) // 2
            bottom = top + new_height
            box = (0, top, img_width, bottom)
            
        self.edited_image = self.edited_image.crop(box)
        self.reset_zoom()
        self.status_bar.config(text=f"已裁剪为 {target_width}:{target_height}")

    def apply_bw_filter(self):
        if not self.edited_image:
            messagebox.showwarning("提示", "请先打开一张图片")
            return
            
        # 转为灰度图并保留alpha通道
        gray = ImageOps.grayscale(self.edited_image)
        self.edited_image = Image.merge("RGBA", (gray, gray, gray, self.edited_image.getchannel('A')))
        self.display_image()
        self.status_bar.config(text="已应用黑白滤镜")

    def add_text(self):
        if not self.edited_image:
            messagebox.showwarning("提示", "请先打开一张图片")
            return
            
        text = simpledialog.askstring("添加文字", "请输入要添加的文字:")
        if not text:
            return
            
        try:
            size = simpledialog.askinteger("文字大小", "请输入文字大小:", initialvalue=24, minvalue=8, maxvalue=128)
            if not size:
                size =24
            
            # 让用户选择文字位置
            x = simpledialog.askinteger("文字位置X", "请输入X坐标 (从左上角开始):", initialvalue=20, minvalue=0, maxvalue=self.edited_image.width-100)
            if not x:
                x =20
                
            y = simpledialog.askinteger("文字位置Y", "请输入Y坐标 (从左上角开始):", initialvalue=20, minvalue=0, maxvalue=self.edited_image.height-50)
            if not y:
                y =20
                
            # 绘制到图片上
            draw = ImageDraw.Draw(self.edited_image)
            try:
                font = ImageFont.truetype("Helvetica.ttc", size)
            except:
                font = ImageFont.load_default(size)
                
            draw.text((x, y), text, fill="white", font=font)
            
            self.display_image()
            self.status_bar.config(text="已添加文字")
            
        except Exception as e:
            messagebox.showerror("错误", f"添加文字失败: {str(e)}")

    def save_image(self):
        if not self.edited_image:
            messagebox.showwarning("提示", "没有可保存的图片")
            return
            
        if not self.image_path:
            self.save_as_image()
            return
            
        try:
            # 如果是透明图片则保存为PNG
            if self.edited_image.mode == "RGBA":
                if self.image_path.lower().endswith(("jpg", "jpeg")):
                    # JPG不支持透明通道，转为RGB
                    rgb_image = self.edited_image.convert("RGB")
                    rgb_image.save(self.image_path, quality=95)
                else:
                    self.edited_image.save(self.image_path)
            else:
                self.edited_image.save(self.image_path, quality=95)
                
            self.status_bar.config(text=f"已保存到: {os.path.basename(self.image_path)}")
            messagebox.showinfo("成功", "图片已保存")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")

    def save_as_image(self):
        if not self.edited_image:
            messagebox.showwarning("提示", "没有可保存的图片")
            return
            
        filetypes = [
            ("PNG图片", "*.png"),
            ("JPEG图片", "*.jpg"),
            ("HEIC图片", "*.heic"),
            ("所有文件", "*.*")
        ]
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=filetypes
        )
        
        if not file_path:
            return
            
        try:
            if file_path.lower().endswith(("jpg", "jpeg")) and self.edited_image.mode == "RGBA":
                # JPG不支持透明通道，转为白色背景
                background = Image.new("RGB", self.edited_image.size, (255, 255, 255))
                background.paste(self.edited_image, mask=self.edited_image.getchannel('A'))
                background.save(file_path, quality=95)
            else:
                self.edited_image.save(file_path)
                
            self.image_path = file_path
            self.status_bar.config(text=f"已另存为: {os.path.basename(file_path)}")
            messagebox.showinfo("成功", "图片已另存为")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageEditor(root)
    root.mainloop()