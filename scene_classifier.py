#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
多类别场景识别桌面程序
识别类别：人像、动物、室内、街道、森林
使用 Tkinter 做界面，Pillow 预处理图片
"""

import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageOps, ImageStat
import os
import math


class ImagePreprocessor:
    """图像预处理类 - 使用 Pillow"""
    
    def __init__(self, target_size=(224, 224)):
        self.target_size = target_size
    
    def load_image(self, image_path):
        """加载图片"""
        try:
            img = Image.open(image_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            return img
        except Exception as e:
            raise ValueError(f"无法加载图片: {e}")
    
    def resize_image(self, img):
        """调整图片大小"""
        return img.resize(self.target_size, Image.Resampling.LANCZOS)
    
    def normalize(self, img):
        """归一化处理"""
        return ImageOps.autocontrast(img)
    
    def get_color_features(self, img):
        """提取颜色特征"""
        stat = ImageStat.Stat(img)
        r, g, b = stat.mean
        return {
            'r_mean': r,
            'g_mean': g,
            'b_mean': b,
            'r_std': stat.stddev[0],
            'g_std': stat.stddev[1],
            'b_std': stat.stddev[2]
        }
    
    def get_brightness(self, img):
        """计算图片亮度"""
        grayscale = img.convert('L')
        stat = ImageStat.Stat(grayscale)
        return stat.mean[0]
    
    def get_contrast(self, img):
        """计算图片对比度"""
        grayscale = img.convert('L')
        stat = ImageStat.Stat(grayscale)
        return stat.stddev[0]
    
    def get_green_ratio(self, img):
        """计算绿色像素比例（用于检测森林场景）"""
        pixels = list(img.getdata())
        green_count = 0
        total = len(pixels)
        
        for r, g, b in pixels:
            if g > r + 20 and g > b + 20:
                green_count += 1
        
        return green_count / total if total > 0 else 0
    
    def get_skin_ratio(self, img):
        """计算肤色像素比例（用于检测人像）"""
        pixels = list(img.getdata())
        skin_count = 0
        total = len(pixels)
        
        for r, g, b in pixels:
            if (r > 95 and g > 40 and b > 20 and 
                r > g and r > b and 
                abs(r - g) > 15):
                skin_count += 1
        
        return skin_count / total if total > 0 else 0
    
    def get_gray_ratio(self, img):
        """计算灰度/中性色比例（用于检测街道、室内）"""
        pixels = list(img.getdata())
        gray_count = 0
        total = len(pixels)
        
        for r, g, b in pixels:
            max_val = max(r, g, b)
            min_val = min(r, g, b)
            if max_val - min_val < 30:
                gray_count += 1
        
        return gray_count / total if total > 0 else 0


class SimpleClassifier:
    """优化的分类器 - 基于启发式规则，支持证件照等人像场景"""
    
    def __init__(self):
        self.classes = ['人像', '动物', '室内', '街道', '森林']
        self.class_indices = {cls: idx for idx, cls in enumerate(self.classes)}
    
    def _is_skin_color(self, r, g, b):
        """判断是否为肤色"""
        if r > 95 and g > 40 and b > 20:
            if r > g and r > b:
                if abs(r - g) > 15:
                    return True
        return False
    
    def _is_white_or_light_gray(self, r, g, b, brightness):
        """判断是否为白色或浅灰色（证件照背景）"""
        avg = (r + g + b) / 3
        if avg > 180:
            max_diff = max(abs(r - g), abs(r - b), abs(g - b))
            if max_diff < 30:
                return True
        return False
    
    def classify(self, features):
        """
        基于特征进行分类 - 优化版本
        策略：人像具有最高优先级，因为证件照等场景背景可能是白色/灰色
        返回: 预测类别, 各类别置信度
        """
        scores = {cls: 0.0 for cls in self.classes}
        evidence = {cls: [] for cls in self.classes}
        
        green_ratio = features.get('green_ratio', 0)
        skin_ratio = features.get('skin_ratio', 0)
        gray_ratio = features.get('gray_ratio', 0)
        brightness = features.get('brightness', 128)
        contrast = features.get('contrast', 50)
        color_features = features.get('color_features', {})
        
        r_mean = color_features.get('r_mean', 128)
        g_mean = color_features.get('g_mean', 128)
        b_mean = color_features.get('b_mean', 128)
        r_std = color_features.get('r_std', 30)
        g_std = color_features.get('g_std', 30)
        b_std = color_features.get('b_std', 30)
        
        color_std_avg = (r_std + g_std + b_std) / 3
        
        is_white_background = False
        if brightness > 180:
            if gray_ratio > 0.5:
                if color_std_avg < 40:
                    is_white_background = True
        
        has_skin = False
        if skin_ratio > 0.015:
            has_skin = True
        
        has_significant_skin = False
        if skin_ratio > 0.05:
            has_significant_skin = True
        
        is_likely_portrait = False
        if has_skin:
            if is_white_background:
                is_likely_portrait = True
                evidence['人像'].append("证件照特征：肤色 + 白色/浅灰背景")
            elif skin_ratio > 0.03:
                is_likely_portrait = True
                evidence['人像'].append(f"肤色比例: {skin_ratio:.3f}")
        
        has_green = False
        if green_ratio > 0.12 and g_mean > r_mean + 10 and g_mean > b_mean + 10:
            has_green = True
            evidence['森林'].append(f"绿色像素比例: {green_ratio:.3f}")
        
        is_gray_scene = False
        if gray_ratio > 0.35:
            if not has_significant_skin and not has_green:
                is_gray_scene = True
        
        if is_likely_portrait:
            base_score = 0.4
            if is_white_background:
                base_score = 0.6
            if skin_ratio > 0.08:
                base_score += 0.2
            elif skin_ratio > 0.05:
                base_score += 0.1
            elif skin_ratio > 0.03:
                base_score += 0.05
            
            scores['人像'] = min(base_score, 0.85)
        
        elif has_skin:
            scores['人像'] = 0.25 + skin_ratio * 2
        
        if has_green:
            if not is_likely_portrait:
                forest_score = 0.5 + green_ratio * 0.5
                scores['森林'] = min(forest_score, 0.8)
        
        if is_gray_scene:
            if not has_significant_skin:
                if contrast > 50 and brightness > 110:
                    street_evidence = f"高对比度({contrast:.1f}) + 中等亮度({brightness:.1f})"
                    evidence['街道'].append(street_evidence)
                    scores['街道'] = 0.5
                elif contrast < 45 or brightness < 100:
                    indoor_evidence = f"低对比度({contrast:.1f}) 或 低亮度({brightness:.1f})"
                    evidence['室内'].append(indoor_evidence)
                    scores['室内'] = 0.45
        
        if not has_green and not has_skin and not is_gray_scene:
            if r_mean > 80 and g_mean > 60 and b_mean < 110:
                if g_mean > b_mean and r_mean > b_mean:
                    scores['动物'] = 0.35
        
        max_score = max(scores.values())
        
        if max_score == 0:
            scores = {
                '人像': 0.2,
                '动物': 0.2,
                '室内': 0.2,
                '街道': 0.2,
                '森林': 0.2
            }
        else:
            if is_likely_portrait:
                pass
            elif has_skin:
                for cls in ['室内', '街道', '森林']:
                    if scores[cls] > 0:
                        scores[cls] *= 0.5
            
            if has_green and not is_likely_portrait:
                for cls in ['室内', '街道']:
                    if scores[cls] > 0:
                        scores[cls] *= 0.6
            
            total = sum(scores.values())
            if total > 0:
                scores = {k: v / total for k, v in scores.items()}
        
        if scores['人像'] < 0.05:
            scores['人像'] = 0.05
        if scores['动物'] < 0.05:
            scores['动物'] = 0.05
        if scores['室内'] < 0.08:
            scores['室内'] = 0.08
        if scores['街道'] < 0.08:
            scores['街道'] = 0.08
        if scores['森林'] < 0.08:
            scores['森林'] = 0.08
        
        total = sum(scores.values())
        scores = {k: v / total for k, v in scores.items()}
        
        predicted_class = max(scores, key=scores.get)
        confidence = scores[predicted_class]
        
        return predicted_class, confidence, scores


class SceneClassifierApp:
    """场景识别应用程序 - Tkinter GUI"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("多类别场景识别程序")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        self.preprocessor = ImagePreprocessor()
        self.classifier = SimpleClassifier()
        
        self.current_image_path = None
        self.current_image = None
        self.photo = None
        
        self._create_widgets()
        
    def _create_widgets(self):
        """创建界面组件"""
        self.main_frame = tk.Frame(self.root, padx=20, pady=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.top_frame = tk.Frame(self.main_frame)
        self.top_frame.pack(fill=tk.X, side=tk.TOP)
        
        self.title_label = tk.Label(
            self.top_frame, 
            text="多类别场景识别程序",
            font=("Arial", 20, "bold")
        )
        self.title_label.pack(pady=(0, 10))
        
        self.subtitle_label = tk.Label(
            self.top_frame,
            text="支持识别: 人像、动物、室内、街道、森林",
            font=("Arial", 12),
            fg="gray"
        )
        self.subtitle_label.pack(pady=(0, 20))
        
        self.button_frame = tk.Frame(self.top_frame)
        self.button_frame.pack(pady=10)
        
        self.select_btn = tk.Button(
            self.button_frame,
            text="选择图片",
            command=self._select_image,
            font=("Arial", 14),
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        self.select_btn.pack(side=tk.LEFT, padx=10)
        
        self.classify_btn = tk.Button(
            self.button_frame,
            text="一键识别",
            command=self._classify_image,
            font=("Arial", 14),
            bg="#2196F3",
            fg="white",
            padx=20,
            pady=10,
            cursor="hand2",
            state=tk.DISABLED
        )
        self.classify_btn.pack(side=tk.LEFT, padx=10)
        
        self.bottom_frame = tk.Frame(self.main_frame)
        self.bottom_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.result_frame = tk.LabelFrame(
            self.bottom_frame,
            text="识别结果",
            font=("Arial", 12),
            padx=10,
            pady=10
        )
        self.result_frame.pack(fill=tk.X, pady=10)
        
        self.result_labels = {}
        classes = ['人像', '动物', '室内', '街道', '森林']
        
        for i, cls in enumerate(classes):
            frame = tk.Frame(self.result_frame)
            frame.pack(fill=tk.X, pady=2)
            
            label = tk.Label(
                frame,
                text=f"{cls}:",
                font=("Arial", 12),
                width=8,
                anchor=tk.W
            )
            label.pack(side=tk.LEFT)
            
            confidence_label = tk.Label(
                frame,
                text="0.00%",
                font=("Arial", 12),
                width=10,
                anchor=tk.W
            )
            confidence_label.pack(side=tk.LEFT)
            
            bar_frame = tk.Frame(frame, bg="#e0e0e0", height=20, width=300)
            bar_frame.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
            bar_frame.pack_propagate(False)
            
            bar = tk.Frame(bar_frame, bg="#2196F3", width=0)
            bar.pack(side=tk.LEFT, fill=tk.Y)
            
            self.result_labels[cls] = {
                'confidence': confidence_label,
                'bar': bar,
                'bar_frame': bar_frame
            }
        
        self.status_label = tk.Label(
            self.bottom_frame,
            text="就绪",
            font=("Arial", 10),
            fg="gray",
            anchor=tk.W
        )
        self.status_label.pack(fill=tk.X, pady=(10, 0))
        
        self.middle_frame = tk.Frame(self.main_frame)
        self.middle_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.image_frame = tk.LabelFrame(
            self.middle_frame,
            text="图片预览",
            font=("Arial", 12),
            padx=10,
            pady=10
        )
        self.image_frame.pack(fill=tk.BOTH, expand=True)
        
        self.image_container = tk.Frame(self.image_frame)
        self.image_container.pack(fill=tk.BOTH, expand=True)
        self.image_container.pack_propagate(False)
        
        self.image_label = tk.Label(
            self.image_container,
            text="请选择一张图片",
            font=("Arial", 14),
            fg="gray"
        )
        self.image_label.pack(expand=True)
        
    def _select_image(self):
        """选择图片文件"""
        filetypes = (
            ("图片文件", "*.jpg *.jpeg *.png *.bmp *.gif"),
            ("所有文件", "*.*")
        )
        
        filepath = filedialog.askopenfilename(
            title="选择图片",
            filetypes=filetypes
        )
        
        if filepath:
            self.current_image_path = filepath
            self._load_and_display_image(filepath)
            self.classify_btn.config(state=tk.NORMAL)
            self._update_status(f"已加载: {os.path.basename(filepath)}")
            self._clear_results()
    
    def _load_and_display_image(self, filepath):
        """加载并显示图片"""
        try:
            img = Image.open(filepath)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            self.current_image = img
            
            display_size = (400, 300)
            img.thumbnail(display_size, Image.Resampling.LANCZOS)
            
            self.photo = ImageTk.PhotoImage(img)
            self.image_label.config(image=self.photo, text="")
            
        except Exception as e:
            messagebox.showerror("错误", f"无法加载图片: {e}")
            self._update_status("加载图片失败")
    
    def _classify_image(self):
        """一键识别"""
        if not self.current_image_path or not self.current_image:
            messagebox.showwarning("警告", "请先选择一张图片")
            return
        
        try:
            self._update_status("正在预处理图片...")
            self.root.update()
            
            features = self._extract_features(self.current_image)
            
            self._update_status("正在识别...")
            self.root.update()
            
            predicted_class, confidence, all_scores = self.classifier.classify(features)
            
            self._display_results(all_scores, predicted_class)
            self._update_status(f"识别完成: {predicted_class}")
            
        except Exception as e:
            messagebox.showerror("错误", f"识别过程中出错: {e}")
            self._update_status("识别失败")
    
    def _extract_features(self, img):
        """提取图片特征"""
        resized_img = self.preprocessor.resize_image(img)
        normalized_img = self.preprocessor.normalize(resized_img)
        
        features = {
            'color_features': self.preprocessor.get_color_features(normalized_img),
            'brightness': self.preprocessor.get_brightness(normalized_img),
            'contrast': self.preprocessor.get_contrast(normalized_img),
            'green_ratio': self.preprocessor.get_green_ratio(normalized_img),
            'skin_ratio': self.preprocessor.get_skin_ratio(normalized_img),
            'gray_ratio': self.preprocessor.get_gray_ratio(normalized_img)
        }
        
        return features
    
    def _display_results(self, scores, predicted_class):
        """显示识别结果"""
        for cls, data in self.result_labels.items():
            confidence = scores.get(cls, 0)
            percentage = confidence * 100
            
            data['confidence'].config(text=f"{percentage:.2f}%")
            
            if cls == predicted_class:
                data['confidence'].config(fg="#4CAF50", font=("Arial", 12, "bold"))
                data['bar'].config(bg="#4CAF50")
            else:
                data['confidence'].config(fg="black", font=("Arial", 12))
                data['bar'].config(bg="#2196F3")
            
            bar_width = int(confidence * 300)
            data['bar'].config(width=bar_width)
    
    def _clear_results(self):
        """清除结果显示"""
        for cls, data in self.result_labels.items():
            data['confidence'].config(text="0.00%", fg="black", font=("Arial", 12))
            data['bar'].config(width=0, bg="#2196F3")
    
    def _update_status(self, message):
        """更新状态信息"""
        self.status_label.config(text=message)
        self.root.update()


def main():
    """主函数"""
    root = tk.Tk()
    
    try:
        root.tk.call('tk', 'scaling', 1.0)
    except:
        pass
    
    app = SceneClassifierApp(root)
    
    root.mainloop()


if __name__ == "__main__":
    main()
