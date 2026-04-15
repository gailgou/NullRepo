#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser, simpledialog
from PIL import Image, ImageTk, ImageDraw, ImageFont
import pillow_heif
import os
import platform

pillow_heif.register_heif_opener()


class PhotoEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("图片编辑器")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)

        if platform.system() == "Darwin":
            self.root.tk.call("tk", "scaling", 2.0)
            self.bg_color = "#f5f5f7"
            self.accent_color = "#007aff"
            self.button_color = "#e8e8ed"
            self.text_color = "#1d1d1f"
        else:
            self.bg_color = "#f0f0f0"
            self.accent_color = "#0078d4"
            self.button_color = "#e0e0e0"
            self.text_color = "#000000"

        self.root.configure(bg=self.bg_color)

        self.original_image = None
        self._processed_cache = None
        self._photo_cache = None
        self.image_path = None
        self.zoom_factor = 1.0
        self.rotation_angle = 0
        self.is_flipped_horizontal = False
        self.is_flipped_vertical = False
        self.is_grayscale = False
        self.text_overlays = []
        self.crop_mode = False
        self.crop_start = None
        self.crop_rect = None
        self._crop_rect_id = None
        self._image_canvas_id = None
        self.dragging_text = None
        self.drag_offset_x = 0
        self.drag_offset_y = 0

        self._effects_dirty = True

        self.setup_menu()
        self.setup_toolbar()
        self.setup_main_area()
        self.setup_statusbar()

        self.root.bind("<Configure>", self.on_resize)
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)

    def setup_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="打开...", command=self.open_image, accelerator="Cmd+O")
        file_menu.add_separator()
        file_menu.add_command(label="保存", command=self.save_image, accelerator="Cmd+S")
        file_menu.add_command(label="另存为...", command=self.save_as_image, accelerator="Cmd+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit, accelerator="Cmd+Q")
        menubar.add_cascade(label="文件", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="撤销", command=self.undo_changes, accelerator="Cmd+Z")
        menubar.add_cascade(label="编辑", menu=edit_menu)

        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(label="放大", command=lambda: self.zoom(1.2), accelerator="Cmd++")
        view_menu.add_command(label="缩小", command=lambda: self.zoom(0.8), accelerator="Cmd+-")
        view_menu.add_command(label="适应窗口", command=self.fit_to_window, accelerator="Cmd+0")
        view_menu.add_command(label="原始大小", command=self.reset_zoom, accelerator="Cmd+1")
        menubar.add_cascade(label="视图", menu=view_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="关于", command=self.show_about)
        menubar.add_cascade(label="帮助", menu=help_menu)

        self.root.config(menu=menubar)

        self.root.bind("<Command-o>", lambda e: self.open_image())
        self.root.bind("<Command-s>", lambda e: self.save_image())
        self.root.bind("<Command-Shift-s>", lambda e: self.save_as_image())
        self.root.bind("<Command-z>", lambda e: self.undo_changes())
        self.root.bind("<Command-=>", lambda e: self.zoom(1.2))
        self.root.bind("<Command-minus>", lambda e: self.zoom(0.8))
        self.root.bind("<Command-0>", lambda e: self.fit_to_window())
        self.root.bind("<Command-1>", lambda e: self.reset_zoom())

    def setup_toolbar(self):
        toolbar_container = tk.Frame(self.root, bg=self.bg_color)
        toolbar_container.pack(fill=tk.X, padx=10, pady=8)

        style = ttk.Style()
        style.configure("Toolbar.TButton", padding=(8, 4), font=("SF Pro Display", 10))

        row1 = tk.Frame(toolbar_container, bg=self.bg_color)
        row1.pack(fill=tk.X, pady=(0, 4))

        file_section = tk.Frame(row1, bg=self.bg_color)
        file_section.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(file_section, text="打开", command=self.open_image, style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)
        ttk.Button(file_section, text="保存", command=self.save_image, style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)
        ttk.Button(file_section, text="另存为", command=self.save_as_image, style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)

        sep1 = tk.Frame(row1, bg="#d1d1d6", width=1)
        sep1.pack(side=tk.LEFT, fill=tk.Y, padx=8)

        transform_section = tk.Frame(row1, bg=self.bg_color)
        transform_section.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(transform_section, text="旋转90°", command=lambda: self.rotate(90), style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)
        ttk.Button(transform_section, text="旋转180°", command=lambda: self.rotate(180), style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)
        ttk.Button(transform_section, text="旋转270°", command=lambda: self.rotate(270), style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)
        ttk.Button(transform_section, text="水平翻转", command=self.flip_horizontal, style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)
        ttk.Button(transform_section, text="垂直翻转", command=self.flip_vertical, style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)

        sep2 = tk.Frame(row1, bg="#d1d1d6", width=1)
        sep2.pack(side=tk.LEFT, fill=tk.Y, padx=8)

        effect_section = tk.Frame(row1, bg=self.bg_color)
        effect_section.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(effect_section, text="黑白滤镜", command=self.toggle_grayscale, style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)

        row2 = tk.Frame(toolbar_container, bg=self.bg_color)
        row2.pack(fill=tk.X, pady=(4, 0))

        crop_section = tk.Frame(row2, bg=self.bg_color)
        crop_section.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(crop_section, text="裁剪", command=self.enter_crop_mode, style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)

        self.crop_var = tk.StringVar(value="自由")
        crop_options = ["自由", "1:1", "4:3", "16:9", "3:2", "2:3"]
        self.crop_combo = ttk.Combobox(crop_section, textvariable=self.crop_var, values=crop_options,
                                         state="readonly", width=6, font=("SF Pro Display", 10))
        self.crop_combo.pack(side=tk.LEFT, padx=2)

        ttk.Button(crop_section, text="应用裁剪", command=self.apply_crop, style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)
        ttk.Button(crop_section, text="取消", command=self.cancel_crop, style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)

        sep3 = tk.Frame(row2, bg="#d1d1d6", width=1)
        sep3.pack(side=tk.LEFT, fill=tk.Y, padx=8)

        text_section = tk.Frame(row2, bg=self.bg_color)
        text_section.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(text_section, text="添加文字", command=self.add_text_overlay, style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)

        sep4 = tk.Frame(row2, bg="#d1d1d6", width=1)
        sep4.pack(side=tk.LEFT, fill=tk.Y, padx=8)

        zoom_section = tk.Frame(row2, bg=self.bg_color)
        zoom_section.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(zoom_section, text="放大", command=lambda: self.zoom(1.2), style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)
        ttk.Button(zoom_section, text="缩小", command=lambda: self.zoom(0.8), style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)
        ttk.Button(zoom_section, text="适应窗口", command=self.fit_to_window, style="Toolbar.TButton").pack(side=tk.LEFT, padx=2)

    def setup_main_area(self):
        main_container = tk.Frame(self.root, bg=self.bg_color)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.canvas = tk.Canvas(main_container, bg="#e5e5ea", highlightthickness=0,
                                 cursor="crosshair")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self._placeholder_id = self.canvas.create_text(0, 0, text="请打开一张图片开始编辑",
                                                         font=("SF Pro Display", 16), fill="#8e8e93",
                                                         tags="placeholder")

    def setup_statusbar(self):
        self.statusbar = tk.Frame(self.root, bg="#e5e5ea", height=30)
        self.statusbar.pack(fill=tk.X, side=tk.BOTTOM)
        self.statusbar.pack_propagate(False)

        self.status_label = tk.Label(self.statusbar, text="就绪",
                                      font=("SF Pro Display", 11),
                                      bg="#e5e5ea", fg=self.text_color,
                                      anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, padx=10, fill=tk.X)

        self.zoom_label = tk.Label(self.statusbar, text="缩放: 100%",
                                    font=("SF Pro Display", 11),
                                    bg="#e5e5ea", fg=self.text_color,
                                    anchor=tk.E)
        self.zoom_label.pack(side=tk.RIGHT, padx=10, fill=tk.X)

        self.info_label = tk.Label(self.statusbar, text="",
                                    font=("SF Pro Display", 11),
                                    bg="#e5e5ea", fg=self.text_color)
        self.info_label.pack(side=tk.RIGHT, padx=10)

    def _invalidate_effects(self):
        self._effects_dirty = True
        self._processed_cache = None
        self._photo_cache = None

    def _get_processed_image(self):
        if self._processed_cache is None or self._effects_dirty:
            img = self.original_image.copy()

            if self.is_grayscale:
                img = img.convert("L").convert("RGBA")

            if self.is_flipped_horizontal:
                img = img.transpose(Image.FLIP_LEFT_RIGHT)

            if self.is_flipped_vertical:
                img = img.transpose(Image.FLIP_TOP_BOTTOM)

            if self.rotation_angle != 0:
                img = img.rotate(-self.rotation_angle, expand=True)

            for text_overlay in self.text_overlays:
                draw = ImageDraw.Draw(img)
                try:
                    font = ImageFont.truetype(
                        text_overlay.get("font", "/System/Library/Fonts/STHeiti Light.ttc"),
                        text_overlay.get("size", 36))
                except:
                    font = ImageFont.load_default()

                x, y = text_overlay["position"]
                color = text_overlay.get("color", (0, 0, 0, 255))

                text_width = draw.textlength(text_overlay["text"], font=font)
                ascent, descent = font.getmetrics()
                text_height = ascent + descent

                if text_overlay.get("bg_color"):
                    bg_color = text_overlay["bg_color"]
                    padding = 10
                    draw.rectangle(
                        [x - padding, y - padding, x + text_width + padding, y + text_height + padding],
                        fill=bg_color
                    )

                draw.text((x, y), text_overlay["text"], font=font, fill=color)

            self._processed_cache = img
            self._effects_dirty = False

        return self._processed_cache

    def _get_display_image(self, processed_img):
        if self.zoom_factor == 1.0:
            return processed_img

        img_width, img_height = processed_img.size
        new_width = int(img_width * self.zoom_factor)
        new_height = int(img_height * self.zoom_factor)

        if new_width < 1 or new_height < 1:
            return processed_img

        resample_method = Image.Resampling.LANCZOS if self.zoom_factor < 1 else Image.Resampling.BILINEAR
        return processed_img.resize((new_width, new_height), resample_method)

    def _get_image_bounds(self):
        processed = self._get_processed_image()
        img_width, img_height = processed.size
        display_width = int(img_width * self.zoom_factor)
        display_height = int(img_height * self.zoom_factor)

        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        center_x = canvas_width // 2
        center_y = canvas_height // 2

        left = center_x - display_width // 2
        top = center_y - display_height // 2
        right = center_x + display_width // 2
        bottom = center_y + display_height // 2

        return left, top, right, bottom, center_x, center_y

    def open_image(self):
        filetypes = [
            ("图片文件", "*.jpg *.jpeg *.png *.gif *.bmp *.tiff *.heic *.heif"),
            ("JPEG", "*.jpg *.jpeg"),
            ("PNG", "*.png"),
            ("GIF", "*.gif"),
            ("HEIC", "*.heic *.heif"),
            ("所有文件", "*.*")
        ]

        filepath = filedialog.askopenfilename(
            title="打开图片",
            filetypes=filetypes
        )

        if filepath:
            try:
                self.image_path = filepath
                img = Image.open(filepath).convert("RGBA")

                max_dimension = 2000
                width, height = img.size
                if width > max_dimension or height > max_dimension:
                    ratio = min(max_dimension / width, max_dimension / height)
                    new_width = int(width * ratio)
                    new_height = int(height * ratio)
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    self.update_status(f"已打开并压缩: {os.path.basename(filepath)} ({width}x{height} -> {new_width}x{new_height})")
                else:
                    self.update_status(f"已打开: {os.path.basename(filepath)}")

                self.original_image = img
                self.reset_all_effects()
                self.update_display()
                self.update_info_label()
            except Exception as e:
                messagebox.showerror("错误", f"无法打开图片: {str(e)}")

    def reset_all_effects(self):
        self._invalidate_effects()
        self.zoom_factor = 1.0
        self.rotation_angle = 0
        self.is_flipped_horizontal = False
        self.is_flipped_vertical = False
        self.is_grayscale = False
        self.text_overlays = []
        self.crop_mode = False
        self.crop_rect = None
        if self._crop_rect_id:
            self.canvas.delete(self._crop_rect_id)
            self._crop_rect_id = None

    def update_display(self):
        if self.original_image is None:
            return

        processed = self._get_processed_image()
        display_img = self._get_display_image(processed)

        self._photo_cache = ImageTk.PhotoImage(display_img)

        self.canvas.delete("placeholder")

        left, top, right, bottom, center_x, center_y = self._get_image_bounds()

        if self._image_canvas_id:
            self.canvas.itemconfig(self._image_canvas_id, image=self._photo_cache)
            self.canvas.coords(self._image_canvas_id, center_x, center_y)
        else:
            self._image_canvas_id = self.canvas.create_image(
                center_x, center_y, image=self._photo_cache, anchor=tk.CENTER, tags="image"
            )

        self._update_crop_rect_visual()

    def _update_crop_rect_visual(self):
        if not self.crop_mode or not self.crop_rect:
            if self._crop_rect_id:
                self.canvas.delete(self._crop_rect_id)
                self._crop_rect_id = None
            return

        cx1, cy1, cx2, cy2 = self.crop_rect
        cx1, cx2 = min(cx1, cx2), max(cx1, cx2)
        cy1, cy2 = min(cy1, cy2), max(cy1, cy2)

        if self._crop_rect_id:
            self.canvas.coords(self._crop_rect_id, cx1, cy1, cx2, cy2)
        else:
            self._crop_rect_id = self.canvas.create_rectangle(
                cx1, cy1, cx2, cy2,
                outline=self.accent_color, width=2, tags="crop_rect"
            )

    def zoom(self, factor):
        if self.original_image is None:
            return

        new_zoom = self.zoom_factor * factor
        if 0.05 <= new_zoom <= 10.0:
            self.zoom_factor = new_zoom
            self.update_display()
            self.update_zoom_label()

    def reset_zoom(self):
        self.zoom_factor = 1.0
        self.update_display()
        self.update_zoom_label()

    def fit_to_window(self):
        if self.original_image is None:
            return

        canvas_width = self.canvas.winfo_width() - 40
        canvas_height = self.canvas.winfo_height() - 40

        if canvas_width <= 0 or canvas_height <= 0:
            return

        processed = self._get_processed_image()
        img_width, img_height = processed.size

        scale_x = canvas_width / img_width
        scale_y = canvas_height / img_height
        self.zoom_factor = min(scale_x, scale_y)

        self.update_display()
        self.update_zoom_label()

    def rotate(self, angle):
        if self.original_image is None:
            return

        self.rotation_angle = (self.rotation_angle + angle) % 360
        self._invalidate_effects()
        self.update_display()
        self.update_status(f"已旋转 {angle}°")

    def flip_horizontal(self):
        if self.original_image is None:
            return

        self.is_flipped_horizontal = not self.is_flipped_horizontal
        self._invalidate_effects()
        self.update_display()
        self.update_status("已水平翻转")

    def flip_vertical(self):
        if self.original_image is None:
            return

        self.is_flipped_vertical = not self.is_flipped_vertical
        self._invalidate_effects()
        self.update_display()
        self.update_status("已垂直翻转")

    def toggle_grayscale(self):
        if self.original_image is None:
            return

        self.is_grayscale = not self.is_grayscale
        self._invalidate_effects()
        self.update_display()
        self.update_status("黑白滤镜: " + ("已开启" if self.is_grayscale else "已关闭"))

    def enter_crop_mode(self):
        if self.original_image is None:
            messagebox.showwarning("警告", "请先打开一张图片")
            return

        self.crop_mode = True
        self.crop_rect = None
        self._crop_rect_id = None
        self.update_display()
        self.update_status("裁剪模式：在图片上拖动选择裁剪区域")

    def get_crop_ratio(self):
        ratio_str = self.crop_var.get()
        if ratio_str == "自由":
            return None
        try:
            w, h = map(int, ratio_str.split(":"))
            return w / h
        except:
            return None

    def on_canvas_click(self, event):
        if self.original_image is None:
            return

        canvas_x, canvas_y = event.x, event.y
        img_left, img_top, img_right, img_bottom, _, _ = self._get_image_bounds()

        clicked_text = None
        for i, text_overlay in enumerate(self.text_overlays):
            tx, ty = text_overlay["position"]
            tx_display = int(tx * self.zoom_factor)
            ty_display = int(ty * self.zoom_factor)

            actual_tx = img_left + tx_display
            actual_ty = img_top + ty_display

            try:
                font = ImageFont.truetype(
                    text_overlay.get("font", "/System/Library/Fonts/STHeiti Light.ttc"),
                    int(text_overlay.get("size", 36) * self.zoom_factor))
            except:
                font = ImageFont.load_default()

            processed = self._get_processed_image()
            draw = ImageDraw.Draw(processed)
            text_width = draw.textlength(text_overlay["text"], font=font)
            ascent, descent = font.getmetrics()
            text_height = ascent + descent

            if actual_tx <= canvas_x <= actual_tx + text_width and \
               actual_ty <= canvas_y <= actual_ty + text_height:
                clicked_text = i
                self.drag_offset_x = canvas_x - actual_tx
                self.drag_offset_y = canvas_y - actual_ty
                break

        if clicked_text is not None:
            self.dragging_text = clicked_text
            return

        if self.crop_mode:
            if img_left <= canvas_x <= img_right and img_top <= canvas_y <= img_bottom:
                self.crop_start = (canvas_x, canvas_y)
                self.crop_rect = (canvas_x, canvas_y, canvas_x, canvas_y)
                self._update_crop_rect_visual()

    def on_canvas_drag(self, event):
        if self.dragging_text is not None:
            img_left, img_top, _, _, _, _ = self._get_image_bounds()

            new_x_display = event.x - self.drag_offset_x - img_left
            new_y_display = event.y - self.drag_offset_y - img_top

            new_x_original = int(new_x_display / self.zoom_factor)
            new_y_original = int(new_y_display / self.zoom_factor)

            processed = self._get_processed_image()
            new_x_original = max(0, min(new_x_original, processed.width))
            new_y_original = max(0, min(new_y_original, processed.height))

            self.text_overlays[self.dragging_text]["position"] = (new_x_original, new_y_original)
            self._invalidate_effects()
            self.update_display()
            return

        if self.crop_mode and self.crop_start:
            end_x, end_y = event.x, event.y
            start_x, start_y = self.crop_start
            ratio = self.get_crop_ratio()

            img_left, img_top, img_right, img_bottom, _, _ = self._get_image_bounds()

            end_x = max(img_left, min(end_x, img_right))
            end_y = max(img_top, min(end_y, img_bottom))

            if ratio:
                dx = end_x - start_x
                target_width = abs(dx)
                target_height = int(target_width / ratio)

                direction_x = 1 if dx >= 0 else -1
                final_x2 = start_x + direction_x * target_width

                final_y2 = start_y + target_height

                min_y = start_y + target_height
                max_y = start_y + target_height

                if final_y2 > img_bottom:
                    max_possible_height = img_bottom - start_y
                    if max_possible_height > 0:
                        target_width = int(max_possible_height * ratio)
                        final_x2 = start_x + direction_x * target_width
                        final_y2 = img_bottom
                    else:
                        final_y2 = img_bottom

                self.crop_rect = (start_x, start_y, final_x2, final_y2)
            else:
                self.crop_rect = (start_x, start_y, end_x, end_y)

            self._update_crop_rect_visual()

    def on_canvas_release(self, event):
        self.dragging_text = None
        self.drag_offset_x = 0
        self.drag_offset_y = 0

    def apply_crop(self):
        if not self.crop_mode or not self.crop_rect or self.original_image is None:
            return

        cx1, cy1, cx2, cy2 = self.crop_rect
        if cx1 == cx2 or cy1 == cy2:
            return

        cx1, cx2 = min(cx1, cx2), max(cx1, cx2)
        cy1, cy2 = min(cy1, cy2), max(cy1, cy2)

        img_left, img_top, _, _, _, _ = self._get_image_bounds()

        x1_relative = (cx1 - img_left) / self.zoom_factor
        y1_relative = (cy1 - img_top) / self.zoom_factor
        x2_relative = (cx2 - img_left) / self.zoom_factor
        y2_relative = (cy2 - img_top) / self.zoom_factor

        processed = self._get_processed_image()
        x1 = int(max(0, x1_relative))
        y1 = int(max(0, y1_relative))
        x2 = int(min(processed.width, x2_relative))
        y2 = int(min(processed.height, y2_relative))

        if x2 - x1 < 1 or y2 - y1 < 1:
            messagebox.showwarning("警告", "裁剪区域太小")
            return

        cropped = processed.crop((x1, y1, x2, y2))

        self.original_image = cropped.copy()
        self.reset_all_effects()
        self.update_display()
        self.update_status("已应用裁剪")

    def cancel_crop(self):
        self.crop_mode = False
        self.crop_start = None
        self.crop_rect = None
        if self._crop_rect_id:
            self.canvas.delete(self._crop_rect_id)
            self._crop_rect_id = None
        self.update_display()
        self.update_status("已取消裁剪")

    def add_text_overlay(self):
        if self.original_image is None:
            messagebox.showwarning("警告", "请先打开一张图片")
            return

        text = simpledialog.askstring("添加文字", "请输入文字内容:")
        if not text:
            return

        font_size = 36
        text_color = (0, 0, 0, 255)
        bg_color = None

        processed = self._get_processed_image()
        position = (processed.width // 2 - 50, processed.height // 2 - 20)

        self.text_overlays.append({
            "text": text,
            "position": position,
            "size": font_size,
            "color": text_color,
            "bg_color": bg_color,
            "font": "/System/Library/Fonts/STHeiti Light.ttc"
        })

        self._invalidate_effects()
        self.update_display()
        self.update_status(f"已添加文字: {text}")
        self.show_text_tools(len(self.text_overlays) - 1)

    def show_text_tools(self, index):
        if index < 0 or index >= len(self.text_overlays):
            return

        text_overlay = self.text_overlays[index]

        tools_window = tk.Toplevel(self.root)
        tools_window.title(f"文字设置 - {text_overlay['text'][:20]}")
        tools_window.geometry("300x200")
        tools_window.resizable(False, False)
        tools_window.transient(self.root)

        frame = tk.Frame(tools_window, bg=self.bg_color)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        tk.Label(frame, text="字体大小:", font=("SF Pro Display", 11)).pack(anchor=tk.W)
        size_var = tk.IntVar(value=text_overlay.get("size", 36))
        size_spin = tk.Spinbox(frame, from_=12, to=200, textvariable=size_var,
                               font=("SF Pro Display", 11), width=10)
        size_spin.pack(anchor=tk.W, pady=(5, 15))

        tk.Label(frame, text="文字颜色:", font=("SF Pro Display", 11)).pack(anchor=tk.W)

        color_frame = tk.Frame(frame, bg=self.bg_color)
        color_frame.pack(anchor=tk.W, pady=(5, 15), fill=tk.X)

        color_preview = tk.Label(color_frame, text="  ", bg="#%02x%02x%02x" % text_overlay["color"][:3],
                                  width=5, relief=tk.SUNKEN)
        color_preview.pack(side=tk.LEFT)

        def choose_color():
            color = colorchooser.askcolor(title="选择文字颜色",
                                           initialcolor="#%02x%02x%02x" % text_overlay["color"][:3])
            if color[0]:
                text_overlay["color"] = (int(color[0][0]), int(color[0][1]), int(color[0][2]), 255)
                color_preview.config(bg=color[1])
                self._invalidate_effects()
                self.update_display()

        tk.Button(color_frame, text="选择颜色", command=choose_color,
                  font=("SF Pro Display", 11)).pack(side=tk.LEFT, padx=10)

        def apply_changes():
            text_overlay["size"] = size_var.get()
            self._invalidate_effects()
            self.update_display()
            tools_window.destroy()

        button_frame = tk.Frame(frame, bg=self.bg_color)
        button_frame.pack(fill=tk.X, pady=20)

        tk.Button(button_frame, text="删除文字", command=lambda: self.delete_text(index, tools_window),
                  font=("SF Pro Display", 11), bg="#ff3b30", fg="white").pack(side=tk.LEFT)

        tk.Button(button_frame, text="应用", command=apply_changes,
                  font=("SF Pro Display", 11)).pack(side=tk.RIGHT)

    def delete_text(self, index, window):
        if 0 <= index < len(self.text_overlays):
            del self.text_overlays[index]
            self._invalidate_effects()
            self.update_display()
            self.update_status("已删除文字")
        window.destroy()

    def save_image(self):
        if self.original_image is None or self.image_path is None:
            messagebox.showwarning("警告", "没有可保存的图片")
            return

        try:
            processed = self._get_processed_image()
            if processed.mode == "RGBA":
                background = Image.new("RGB", processed.size, (255, 255, 255))
                background.paste(processed, mask=processed.split()[3])
                processed = background
            else:
                processed = processed.convert("RGB")
            processed.save(self.image_path, quality=95, exif=b"")
            self.update_status(f"已保存: {os.path.basename(self.image_path)}")
            messagebox.showinfo("成功", "图片已保存")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")

    def save_as_image(self):
        if self.original_image is None:
            messagebox.showwarning("警告", "没有可保存的图片")
            return

        filetypes = [
            ("PNG", "*.png"),
            ("JPEG", "*.jpg *.jpeg"),
            ("所有文件", "*.*")
        ]

        filepath = filedialog.asksaveasfilename(
            title="另存为",
            defaultextension=".png",
            filetypes=filetypes
        )

        if filepath:
            try:
                processed = self._get_processed_image()

                ext = os.path.splitext(filepath)[1].lower()
                if ext in [".jpg", ".jpeg"]:
                    if processed.mode == "RGBA":
                        background = Image.new("RGB", processed.size, (255, 255, 255))
                        background.paste(processed, mask=processed.split()[3])
                        processed = background
                    else:
                        processed = processed.convert("RGB")
                    processed.save(filepath, quality=95, exif=b"")
                else:
                    processed.save(filepath)

                self.image_path = filepath
                self.update_status(f"已另存为: {os.path.basename(filepath)}")
                messagebox.showinfo("成功", "图片已保存")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败: {str(e)}")

    def undo_changes(self):
        if self.original_image is not None and self.image_path:
            try:
                self.original_image = Image.open(self.image_path).convert("RGBA")
                self.reset_all_effects()
                self.update_display()
                self.update_status("已撤销到原始状态")
            except Exception as e:
                messagebox.showerror("错误", f"撤销失败: {str(e)}")

    def on_resize(self, event):
        if self.original_image is not None:
            self.update_display()

    def on_mousewheel(self, event):
        if self.original_image is None:
            return

        factor = 1.1 if event.delta > 0 else 0.9
        self.zoom(factor)

    def update_status(self, message):
        self.status_label.config(text=message)

    def update_zoom_label(self):
        self.zoom_label.config(text=f"缩放: {int(self.zoom_factor * 100)}%")

    def update_info_label(self):
        if self.original_image:
            width, height = self.original_image.size
            self.info_label.config(text=f"{width} x {height} 像素")

    def show_about(self):
        messagebox.showinfo("关于", "图片编辑器 v1.1\n\n"
                                     "支持格式: JPG, PNG, GIF, BMP, TIFF, HEIC\n\n"
                                     "功能:\n"
                                     "- 打开、预览和缩放图片\n"
                                     "- 旋转和翻转\n"
                                     "- 裁剪（支持多种比例）\n"
                                     "- 黑白滤镜\n"
                                     "- 添加文字并调整位置\n"
                                     "- 保存和另存为")


def main():
    root = tk.Tk()

    if platform.system() == "Darwin":
        try:
            from Cocoa import NSApplication, NSApplicationActivationPolicyRegular
            app = NSApplication.sharedApplication()
            app.setActivationPolicy_(NSApplicationActivationPolicyRegular)
        except ImportError:
            pass

    app = PhotoEditor(root)
    root.mainloop()


if __name__ == "__main__":
    main()
