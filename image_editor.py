import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk, ImageEnhance, ImageColor
import os
import re
import pyheif

class ImageEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("图片编辑器")
        self.root.geometry("1200x800")
        
        # 图片相关变量
        self.original_image = None
        self.current_image = None
        self.image_path = None
        self.zoom_level = 1.0
        
        # 编辑参数
        self.brightness = 1.0
        self.contrast = 1.0
        self.saturation = 1.0
        self.exposure = 1.0
        self.temperature = 6500  # 色温范围 1000-10000
        
        self.setup_ui()
        
    def setup_ui(self):
        # 创建主框架
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 左侧控制面板
        control_panel = tk.Frame(main_frame, width=300, bg="#f0f0f0")
        control_panel.pack(side=tk.LEFT, fill=tk.Y)
        control_panel.pack_propagate(False)
        
        # 右侧图片显示区域
        image_frame = tk.Frame(main_frame, bg="#ffffff")
        image_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 创建画布
        self.canvas = tk.Canvas(image_frame, bg="#f5f5f5")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # 绑定鼠标滚轮事件
        self.canvas.bind("<MouseWheel>", self.zoom_image)
        self.canvas.bind("<Button-1>", self.pan_image)
        
        # 控制面板内容
        self.create_control_panel(control_panel)
        
    def create_control_panel(self, parent):
        # 标题
        title_label = tk.Label(parent, text="图片编辑器", font=("Arial", 16, "bold"), bg="#f0f0f0")
        title_label.pack(pady=20)
        
        # 文件操作
        file_frame = tk.LabelFrame(parent, text="文件操作", font=("Arial", 12), bg="#f0f0f0")
        file_frame.pack(fill=tk.X, padx=10, pady=10)
        
        open_btn = tk.Button(file_frame, text="打开图片", command=self.open_image, width=15, font=("Arial", 10))
        open_btn.pack(pady=5, padx=10)
        
        save_btn = tk.Button(file_frame, text="保存图片", command=self.save_image, width=15, font=("Arial", 10))
        save_btn.pack(pady=5, padx=10)
        
        save_as_btn = tk.Button(file_frame, text="另存为", command=self.save_image_as, width=15, font=("Arial", 10))
        save_as_btn.pack(pady=5, padx=10)
        
        # 图片调整
        adjust_frame = tk.LabelFrame(parent, text="图片调整", font=("Arial", 12), bg="#f0f0f0")
        adjust_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # 亮度
        self.brightness_scale = self.create_scale(adjust_frame, "亮度", 0.0, 2.0, 1.0, self.adjust_brightness)
        
        # 对比度
        self.contrast_scale = self.create_scale(adjust_frame, "对比度", 0.0, 2.0, 1.0, self.adjust_contrast)
        
        # 饱和度
        self.saturation_scale = self.create_scale(adjust_frame, "饱和度", 0.0, 2.0, 1.0, self.adjust_saturation)
        
        # 曝光
        self.exposure_scale = self.create_scale(adjust_frame, "曝光", 0.0, 2.0, 1.0, self.adjust_exposure)
        
        # 色温
        self.temperature_scale = self.create_scale(adjust_frame, "色温 (K)", 1000, 10000, 6500, self.adjust_temperature)
        
        # 重置按钮
        reset_btn = tk.Button(parent, text="重置所有调整", command=self.reset_all, width=20, font=("Arial", 10))
        reset_btn.pack(pady=10, padx=10)
        
    def create_scale(self, parent, label, from_, to, default, command):
        frame = tk.Frame(parent, bg="#f0f0f0")
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        label = tk.Label(frame, text=label, width=12, font=("Arial", 10), bg="#f0f0f0")
        label.pack(side=tk.LEFT)
        
        scale = tk.Scale(frame, from_=from_, to=to, resolution=0.01 if from_ < 100 else 1, 
                          orient=tk.HORIZONTAL, command=command, bg="#f0f0f0")
        scale.set(default)
        scale.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        return scale
        
    def open_image(self):
        file_path = filedialog.askopenfilename(
            title="选择图片文件",
            filetypes=[
                ("图片文件", "*.jpg;*.jpeg;*.png;*.heic;*.bmp;*.gif;*.tiff"),
                ("JPG文件", "*.jpg;*.jpeg"),
                ("PNG文件", "*.png"),
                ("HEIC文件", "*.heic"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            try:
                # 检查是否为HEIC文件
                if file_path.lower().endswith('.heic'):
                    # 打开HEIC文件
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
                    # 打开其他格式图片
                    self.original_image = Image.open(file_path)
                
                self.current_image = self.original_image.copy()
                self.image_path = file_path
                
                # 重置所有参数
                self.reset_all()
                
                # 显示图片
                self.display_image()
                
            except Exception as e:
                messagebox.showerror("错误", f"无法打开图片文件: {str(e)}")
                
    def display_image(self):
        if self.current_image is None:
            return
        
        # 获取画布尺寸
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width == 1 or canvas_height == 1:
            # 等待画布尺寸稳定
            self.root.after(100, self.display_image)
            return
        
        # 计算缩放后的图片尺寸
        original_width, original_height = self.current_image.size
        scaled_width = int(original_width * self.zoom_level)
        scaled_height = int(original_height * self.zoom_level)
        
        # 调整图片大小以适应画布
        max_width = canvas_width - 100
        max_height = canvas_height - 100
        
        if scaled_width > max_width or scaled_height > max_height:
            scale_factor = min(max_width / scaled_width, max_height / scaled_height)
            scaled_width = int(scaled_width * scale_factor)
            scaled_height = int(scaled_height * scale_factor)
        
        # 缩放图片
        resized_image = self.current_image.resize((scaled_width, scaled_height), Image.Resampling.LANCZOS)
        
        # 转换为Tkinter图片对象
        self.tk_image = ImageTk.PhotoImage(resized_image)
        
        # 清除画布
        self.canvas.delete("all")
        
        # 计算图片位置（居中）
        x = (canvas_width - scaled_width) // 2
        y = (canvas_height - scaled_height) // 2
        
        # 显示图片
        self.canvas.create_image(x, y, anchor=tk.NW, image=self.tk_image)
        
    def zoom_image(self, event):
        if self.current_image is None:
            return
        
        # 鼠标滚轮事件：向上滚动放大，向下滚动缩小
        if event.delta > 0:
            self.zoom_level *= 1.1
        else:
            self.zoom_level /= 1.1
        
        # 限制缩放范围
        self.zoom_level = max(0.1, min(self.zoom_level, 10.0))
        
        # 重新显示图片
        self.display_image()
        
    def pan_image(self, event):
        # 简单的平移功能，需要更复杂的实现
        pass
        
    def adjust_brightness(self, value):
        self.brightness = float(value)
        self.apply_adjustments()
        
    def adjust_contrast(self, value):
        self.contrast = float(value)
        self.apply_adjustments()
        
    def adjust_saturation(self, value):
        self.saturation = float(value)
        self.apply_adjustments()
        
    def adjust_exposure(self, value):
        self.exposure = float(value)
        self.apply_adjustments()
        
    def adjust_temperature(self, value):
        self.temperature = int(value)
        self.apply_adjustments()
        
    def apply_adjustments(self):
        if self.original_image is None:
            return
        
        # 重置为原始图片
        self.current_image = self.original_image.copy()
        
        # 调整亮度
        enhancer = ImageEnhance.Brightness(self.current_image)
        self.current_image = enhancer.enhance(self.brightness)
        
        # 调整对比度
        enhancer = ImageEnhance.Contrast(self.current_image)
        self.current_image = enhancer.enhance(self.contrast)
        
        # 调整饱和度
        enhancer = ImageEnhance.Color(self.current_image)
        self.current_image = enhancer.enhance(self.saturation)
        
        # 调整曝光（模拟）
        if self.exposure != 1.0:
            enhancer = ImageEnhance.Brightness(self.current_image)
            self.current_image = enhancer.enhance(self.exposure)
        
        # 调整色温
        if self.temperature != 6500:
            self.current_image = self.adjust_image_temperature(self.current_image, self.temperature)
        
        # 重新显示图片
        self.display_image()
        
    def adjust_image_temperature(self, image, temperature):
        # 调整图片色温
        # 参考：https://stackoverflow.com/questions/5919663/how-to-change-image-color-temperature-with-python-pil
        
        # 将温度转换为RGB比例
        # 温度范围：1000-10000 K
        
        temp = temperature / 100.0
        
        # 计算红色通道
        if temp <= 66:
            red = 255
        else:
            red = temp - 60
            red = 329.698727446 * (red ** -0.1332047592)
            red = max(0, min(red, 255))
        
        # 计算绿色通道
        if temp <= 66:
            green = temp
            green = 99.4708025861 * math.log(green) - 161.1195681661
        else:
            green = temp - 60
            green = 288.1221695283 * (green ** -0.0755148492)
        green = max(0, min(green, 255))
        
        # 计算蓝色通道
        if temp >= 66:
            blue = 255
        else:
            if temp <= 19:
                blue = 0
            else:
                blue = temp - 10
                blue = 138.5177312231 * math.log(blue) - 305.0447927307
                blue = max(0, min(blue, 255))
        
        # 创建滤镜
        r, g, b = int(red), int(green), int(blue)
        
        # 应用滤镜到图片
        img = image.convert("RGB")
        pixels = img.load()
        
        for i in range(img.width):
            for j in range(img.height):
                pr, pg, pb = pixels[i, j]
                
                # 混合原始颜色和滤镜颜色
                pr = min(255, int(pr * r / 255))
                pg = min(255, int(pg * g / 255))
                pb = min(255, int(pb * b / 255))
                
                pixels[i, j] = (pr, pg, pb)
        
        return img
        
    def reset_all(self):
        # 重置所有调整参数
        self.brightness = 1.0
        self.contrast = 1.0
        self.saturation = 1.0
        self.exposure = 1.0
        self.temperature = 6500
        self.zoom_level = 1.0
        
        # 更新滑杆位置
        self.brightness_scale.set(self.brightness)
        self.contrast_scale.set(self.contrast)
        self.saturation_scale.set(self.saturation)
        self.exposure_scale.set(self.exposure)
        self.temperature_scale.set(self.temperature)
        
        # 重新应用调整
        if self.original_image is not None:
            self.apply_adjustments()
        
    def save_image(self):
        if self.current_image is None:
            messagebox.showwarning("警告", "没有可保存的图片")
            return
        
        try:
            # 保存图片，覆盖原始文件
            self.current_image.save(self.image_path)
            messagebox.showinfo("成功", "图片已保存")
        except Exception as e:
            messagebox.showerror("错误", f"保存图片失败: {str(e)}")
            
    def save_image_as(self):
        if self.current_image is None:
            messagebox.showwarning("警告", "没有可保存的图片")
            return
        
        # 选择保存路径
        file_path = filedialog.asksaveasfilename(
            title="保存图片",
            defaultextension=".jpg",
            filetypes=[
                ("JPG文件", "*.jpg;*.jpeg"),
                ("PNG文件", "*.png"),
                ("BMP文件", "*.bmp"),
                ("GIF文件", "*.gif"),
                ("TIFF文件", "*.tiff"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            try:
                # 保存图片
                self.current_image.save(file_path)
                self.image_path = file_path
                messagebox.showinfo("成功", "图片已保存")
            except Exception as e:
                messagebox.showerror("错误", f"保存图片失败: {str(e)}")

if __name__ == "__main__":
    import math
    
    root = tk.Tk()
    app = ImageEditor(root)
    
    # 当窗口大小改变时重新显示图片
    root.bind("<Configure>", lambda e: app.display_image())
    
    root.mainloop()
