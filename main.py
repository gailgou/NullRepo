import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageEnhance, ImageOps
import pyheif
import os

class ImageEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("图片编辑器")
        self.root.geometry("1200x800")
        
        # 初始化变量
        self.original_image = None
        self.current_image = None
        self.tk_image = None
        self.canvas = None
        self.image_id = None
        self.scale_factor = 1.0
        self.canvas_offset_x = 0
        self.canvas_offset_y = 0
        
        # 调节参数
        self.brightness = 1.0
        self.contrast = 1.0
        self.saturation = 1.0
        self.exposure = 1.0
        self.color_temp = 1.0
        
        # 创建UI布局
        self.create_widgets()
        
    def create_widgets(self):
        # 主框架 - 使用grid布局替代PanedWindow解决MacOS兼容性问题
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        
        # 左侧控制面板
        control_frame = tk.Frame(self.root, width=300, bg="#f5f5f5", relief=tk.SUNKEN, bd=2)
        control_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        control_frame.grid_rowconfigure(1, weight=1)
        control_frame.grid_columnconfigure(0, weight=1)
        
        # 文件操作区域
        file_frame = tk.LabelFrame(control_frame, text="文件操作", padx=5, pady=5)
        file_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        
        tk.Button(file_frame, text="打开图片", command=self.open_image, padx=5, pady=3).pack(fill=tk.X, padx=2, pady=2)
        tk.Button(file_frame, text="保存图片", command=self.save_image, padx=5, pady=3).pack(fill=tk.X, padx=2, pady=2)
        tk.Button(file_frame, text="另存为...", command=self.save_image_as, padx=5, pady=3).pack(fill=tk.X, padx=2, pady=2)
        
        # 参数调节区域
        adjust_frame = tk.LabelFrame(control_frame, text="图片调节", padx=5, pady=5)
        adjust_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        adjust_frame.grid_rowconfigure(10, weight=1)
        adjust_frame.grid_columnconfigure(0, weight=1)
        
        # 亮度调节
        tk.Label(adjust_frame, text="亮度").pack(anchor=tk.W, padx=5)
        self.brightness_scale = tk.Scale(adjust_frame, from_=0, to=2, resolution=0.1, command=self.update_brightness, orient=tk.HORIZONTAL)
        self.brightness_scale.set(1.0)
        self.brightness_scale.pack(fill=tk.X, padx=5, pady=2)
        self.brightness_label = tk.Label(adjust_frame, text="1.0", width=10)
        self.brightness_label.pack(anchor=tk.E, padx=5)
        
        # 对比度调节
        tk.Label(adjust_frame, text="对比度").pack(anchor=tk.W, padx=5, pady=(10,0))
        self.contrast_scale = tk.Scale(adjust_frame, from_=0, to=2, resolution=0.1, command=self.update_contrast, orient=tk.HORIZONTAL)
        self.contrast_scale.set(1.0)
        self.contrast_scale.pack(fill=tk.X, padx=5, pady=2)
        self.contrast_label = tk.Label(adjust_frame, text="1.0", width=10)
        self.contrast_label.pack(anchor=tk.E, padx=5)
        
        # 饱和度调节
        tk.Label(adjust_frame, text="饱和度").pack(anchor=tk.W, padx=5, pady=(10,0))
        self.saturation_scale = tk.Scale(adjust_frame, from_=0, to=2, resolution=0.1, command=self.update_saturation, orient=tk.HORIZONTAL)
        self.saturation_scale.set(1.0)
        self.saturation_scale.pack(fill=tk.X, padx=5, pady=2)
        self.saturation_label = tk.Label(adjust_frame, text="1.0", width=10)
        self.saturation_label.pack(anchor=tk.E, padx=5)
        
        # 曝光调节
        tk.Label(adjust_frame, text="曝光").pack(anchor=tk.W, padx=5, pady=(10,0))
        self.exposure_scale = tk.Scale(adjust_frame, from_=0, to=2, resolution=0.1, command=self.update_exposure, orient=tk.HORIZONTAL)
        self.exposure_scale.set(1.0)
        self.exposure_scale.pack(fill=tk.X, padx=5, pady=2)
        self.exposure_label = tk.Label(adjust_frame, text="1.0", width=10)
        self.exposure_label.pack(anchor=tk.E, padx=5)
        
        # 色温调节
        tk.Label(adjust_frame, text="色温").pack(anchor=tk.W, padx=5, pady=(10,0))
        self.color_temp_scale = tk.Scale(adjust_frame, from_=0, to=2, resolution=0.1, command=self.update_color_temp, orient=tk.HORIZONTAL)
        self.color_temp_scale.set(1.0)
        self.color_temp_scale.pack(fill=tk.X, padx=5, pady=2)
        self.color_temp_label = tk.Label(adjust_frame, text="1.0", width=10)
        self.color_temp_label.pack(anchor=tk.E, padx=5)
        
        # 重置按钮
        tk.Button(adjust_frame, text="重置参数", command=self.reset_parameters, padx=5, pady=5).pack(fill=tk.X, padx=5, pady=10)
        
        # 右侧预览区域
        preview_frame = tk.Frame(self.root, relief=tk.SUNKEN, bd=2)
        preview_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        preview_frame.grid_rowconfigure(0, weight=1)
        preview_frame.grid_columnconfigure(0, weight=1)
        
        # 画布用于显示图片
        self.canvas = tk.Canvas(preview_frame, bg="#f0f0f0")
        self.canvas.grid(row=0, column=0, sticky="nsew")
        
        # 绑定滚轮缩放事件
        self.canvas.bind("<MouseWheel>", self.zoom_image)
        # 绑定鼠标拖动事件
        self.canvas.bind("<ButtonPress-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.drag_image)
        
        self.drag_data = {"x": 0, "y": 0}
        
    def open_image(self):
        filetypes = [
            ("所有图片文件", "*.jpg;*.jpeg;*.png;*.heic;*.webp;*.bmp;*.gif"),
            ("JPEG图片", "*.jpg;*.jpeg"),
            ("PNG图片", "*.png"),
            ("HEIC图片", "*.heic"),
            ("所有文件", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(filetypes=filetypes)
        if not file_path:
            return
            
        self.current_file_path = file_path
        
        # 处理HEIC格式
        if file_path.lower().endswith(".heic"):
            heif_file = pyheif.read(file_path)
            self.original_image = Image.frombytes(
                heif_file.mode,
                heif_file.size,
                heif_file.data,
                "raw",
                heif_file.mode,
                heif_file.stride,
            )
        else:
            self.original_image = Image.open(file_path)
            
        self.current_image = self.original_image.copy()
        self.reset_parameters()
        self.display_image()
        
    def display_image(self):
        if self.current_image is None:
            return
            
        # 计算缩放后的尺寸
        width = int(self.current_image.width * self.scale_factor)
        height = int(self.current_image.height * self.scale_factor)
        
        # 缩放图片
        scaled_image = self.current_image.resize((width, height), Image.Resampling.LANCZOS)
        self.tk_image = ImageTk.PhotoImage(scaled_image)
        
        # 清空画布
        self.canvas.delete("all")
        
        # 获取画布尺寸
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        # 计算图片位置（居中显示）
        x = max(0, (canvas_width - width) // 2 + self.canvas_offset_x)
        y = max(0, (canvas_height - height) // 2 + self.canvas_offset_y)
        
        # 在画布上显示图片
        self.image_id = self.canvas.create_image(x, y, anchor=tk.NW, image=self.tk_image)
        
    def zoom_image(self, event):
        if self.current_image is None:
            return
            
        # 滚轮事件处理
        delta = event.delta
        if delta > 0:
            self.scale_factor *= 1.1
        else:
            self.scale_factor *= 0.9
            
        # 限制缩放范围
        self.scale_factor = max(0.1, min(self.scale_factor, 5.0))
        self.display_image()
        
    def start_drag(self, event):
        if self.image_id is None:
            return
            
        # 记录拖动起始位置
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y
        
    def drag_image(self, event):
        if self.image_id is None:
            return
            
        # 计算偏移量
        dx = event.x - self.drag_data["x"]
        dy = event.y - self.drag_data["y"]
        
        # 更新偏移量
        self.canvas_offset_x += dx
        self.canvas_offset_y += dy
        
        # 更新拖动起始位置
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y
        
        self.display_image()
        
    def update_brightness(self, value):
        self.brightness = float(value)
        self.brightness_label.config(text=f"{self.brightness:.1f}")
        self.apply_adjustments()
        
    def update_contrast(self, value):
        self.contrast = float(value)
        self.contrast_label.config(text=f"{self.contrast:.1f}")
        self.apply_adjustments()
        
    def update_saturation(self, value):
        self.saturation = float(value)
        self.saturation_label.config(text=f"{self.saturation:.1f}")
        self.apply_adjustments()
        
    def update_exposure(self, value):
        self.exposure = float(value)
        self.exposure_label.config(text=f"{self.exposure:.1f}")
        self.apply_adjustments()
        
    def update_color_temp(self, value):
        self.color_temp = float(value)
        self.color_temp_label.config(text=f"{self.color_temp:.1f}")
        self.apply_adjustments()
        
    def apply_adjustments(self):
        if self.original_image is None:
            return
            
        # 复制原始图片
        img = self.original_image.copy()
        
        # 应用亮度调节
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(self.brightness)
        
        # 应用对比度调节
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(self.contrast)
        
        # 应用饱和度调节
        enhancer = ImageEnhance.Color(img)
        img = enhancer.enhance(self.saturation)
        
        # 应用曝光调节
        if self.exposure != 1.0:
            img = ImageOps.autocontrast(img, cutoff=(0, int((1 - self.exposure) * 50)))
        
        # 应用色温调节
        if self.color_temp != 1.0:
            r, g, b = img.split()
            if self.color_temp > 1.0:
                # 变暖色调，增加红色通道，减少蓝色通道
                r = r.point(lambda i: i * self.color_temp)
                b = b.point(lambda i: i * (2 - self.color_temp))
            else:
                # 变冷色调，减少红色通道，增加蓝色通道
                r = r.point(lambda i: i * self.color_temp)
                b = b.point(lambda i: i * (1 / self.color_temp))
            img = Image.merge("RGB", (r, g, b))
        
        self.current_image = img
        self.display_image()
        
    def reset_parameters(self):
        self.brightness = 1.0
        self.contrast = 1.0
        self.saturation = 1.0
        self.exposure = 1.0
        self.color_temp = 1.0
        
        self.brightness_scale.set(1.0)
        self.contrast_scale.set(1.0)
        self.saturation_scale.set(1.0)
        self.exposure_scale.set(1.0)
        self.color_temp_scale.set(1.0)
        
        self.brightness_label.config(text="1.0")
        self.contrast_label.config(text="1.0")
        self.saturation_label.config(text="1.0")
        self.exposure_label.config(text="1.0")
        self.color_temp_label.config(text="1.0")
        
        self.canvas_offset_x = 0
        self.canvas_offset_y = 0
        self.scale_factor = 1.0
        
        self.apply_adjustments()
        
    def save_image(self):
        if self.current_image is None:
            messagebox.showerror("错误", "没有图片可以保存")
            return
            
        if not hasattr(self, 'current_file_path'):
            self.save_image_as()
            return
            
        try:
            # 保持原格式保存
            ext = os.path.splitext(self.current_file_path)[1].lower()
            if ext == ".heic":
                # HEIC格式需要特殊处理，保存为PNG
                self.current_image.save(self.current_file_path.replace(".heic", ".png"), "PNG")
                messagebox.showinfo("成功", f"图片已保存为PNG格式: {self.current_file_path.replace('.heic', '.png')}")
            else:
                self.current_image.save(self.current_file_path)
                messagebox.showinfo("成功", "图片已保存")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")
            
    def save_image_as(self):
        if self.current_image is None:
            messagebox.showerror("错误", "没有图片可以保存")
            return
            
        filetypes = [
            ("PNG图片", "*.png"),
            ("JPEG图片", "*.jpg"),
            ("BMP图片", "*.bmp"),
            ("WebP图片", "*.webp"),
            ("所有文件", "*.*")
        ]
        
        file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=filetypes)
        if not file_path:
            return
            
        try:
            self.current_image.save(file_path)
            self.current_file_path = file_path
            messagebox.showinfo("成功", "图片已保存")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    
    # MacOS 兼容性配置
    try:
        root.attributes('-topmost', True)
        root.update()
        root.attributes('-topmost', False)
    except:
        pass
        
    app = ImageEditor(root)
    root.mainloop()