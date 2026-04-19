import os
import time
from pathlib import Path
from typing import Optional, Tuple, List
from datetime import datetime

from PIL import Image, ImageDraw, ImageFont
from pillow_heif import register_heif_opener
from tqdm import tqdm

from config import SUPPORTED_FORMATS, DEFAULT_CONFIG, WATERMARK_POSITIONS, REFERENCE_SCREEN_SIZE

register_heif_opener()


class ImageProcessor:
    def __init__(self):
        self.supported_formats = SUPPORTED_FORMATS
        self.default_config = DEFAULT_CONFIG
        self.watermark_positions = WATERMARK_POSITIONS
        self.reference_screen_size = REFERENCE_SCREEN_SIZE

    def get_image_files(self, input_dir: str) -> List[Path]:
        input_path = Path(input_dir)
        if not input_path.exists():
            raise FileNotFoundError(f"输入目录不存在: {input_dir}")
        
        image_files = []
        for file_path in input_path.iterdir():
            if file_path.is_file():
                file_ext = file_path.suffix.lower()
                if file_ext in self.supported_formats:
                    image_files.append(file_path)
                else:
                    print(f"跳过非图片文件: {file_path.name}")
        
        image_files.sort()
        return image_files

    def load_image(self, file_path: Path) -> Optional[Image.Image]:
        try:
            img = Image.open(file_path)
            if img.mode == 'RGBA':
                img = img.convert('RGB')
            return img
        except Exception as e:
            print(f"无法加载图片 {file_path.name}: {str(e)}")
            return None

    def resize_image(self, img: Image.Image, scale: float) -> Image.Image:
        if scale == 1.0:
            return img
        
        original_width, original_height = img.size
        new_width = int(original_width * scale)
        new_height = int(original_height * scale)
        
        return img.resize((new_width, new_height), Image.Resampling.LANCZOS)

    def add_watermark(self, img: Image.Image, watermark_config: dict) -> Image.Image:
        text = watermark_config.get('text', '')
        if not text:
            return img
        
        position = watermark_config.get('position', 'bottom-right')
        opacity = watermark_config.get('opacity', 0.3)
        font_size_ratio = watermark_config.get('font_size', 0.05)
        color = watermark_config.get('color', (255, 255, 255))
        
        watermark_layer = Image.new('RGBA', img.size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(watermark_layer)
        
        img_width, img_height = img.size
        ref_width, ref_height = self.reference_screen_size
        
        actual_font_size = int(min(ref_width, ref_height) * font_size_ratio)
        actual_font_size = max(10, min(actual_font_size, 200))
        
        try:
            font = ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", actual_font_size)
        except:
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", actual_font_size)
            except:
                font = ImageFont.load_default()
        
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        pos_config = self.watermark_positions.get(position, self.watermark_positions['bottom-right'])
        
        if isinstance(pos_config[0], float):
            x = int(img_width * pos_config[0] - text_width / 2)
        else:
            x = pos_config[0] if pos_config[0] >= 0 else img_width + pos_config[0] - text_width
        
        if isinstance(pos_config[1], float):
            y = int(img_height * pos_config[1] - text_height / 2)
        else:
            y = pos_config[1] if pos_config[1] >= 0 else img_height + pos_config[1] - text_height
        
        rgba_color = (*color, int(255 * opacity))
        draw.text((x, y), text, font=font, fill=rgba_color)
        
        return Image.alpha_composite(img.convert('RGBA'), watermark_layer).convert('RGB')

    def generate_output_filename(self, original_path: Path, index: int, rename_config: dict) -> str:
        mode = rename_config.get('mode', 'original')
        prefix = rename_config.get('prefix', 'image_')
        start_index = rename_config.get('start_index', 1)
        
        ext = original_path.suffix.lower()
        
        if mode == 'sequence':
            return f"{prefix}{start_index + index:04d}{ext}"
        elif mode == 'time':
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            return f"{prefix}{timestamp}_{start_index + index:04d}{ext}"
        else:
            return original_path.name

    def convert_format(self, img: Image.Image, output_format: str) -> Tuple[Image.Image, str]:
        format_map = {
            'jpg': 'JPEG',
            'jpeg': 'JPEG',
            'png': 'PNG',
            'webp': 'WEBP',
            'bmp': 'BMP',
            'gif': 'GIF'
        }
        
        output_format = output_format.lower()
        if output_format == 'original':
            return img, None
        
        if output_format in format_map:
            target_format = format_map[output_format]
            if img.mode != 'RGB' and target_format in ['JPEG', 'WEBP']:
                img = img.convert('RGB')
            return img, target_format
        
        return img, None

    def process_single_image(
        self, 
        input_path: Path, 
        output_dir: Path, 
        index: int, 
        config: dict
    ) -> bool:
        img = self.load_image(input_path)
        if img is None:
            return False
        
        try:
            scale = config.get('scale', 1.0)
            img = self.resize_image(img, scale)
            
            watermark_config = config.get('watermark', {})
            img = self.add_watermark(img, watermark_config)
            
            output_format = config.get('output_format', 'original')
            img, target_format = self.convert_format(img, output_format)
            
            rename_config = config.get('rename', {})
            output_filename = self.generate_output_filename(input_path, index, rename_config)
            
            if target_format:
                ext_map = {'JPEG': '.jpg', 'PNG': '.png', 'WEBP': '.webp', 'BMP': '.bmp', 'GIF': '.gif'}
                new_ext = ext_map.get(target_format, '.jpg')
                output_filename = Path(output_filename).stem + new_ext
            
            output_path = output_dir / output_filename
            
            quality = config.get('quality', 85)
            
            if target_format == 'JPEG' or output_filename.lower().endswith(('.jpg', '.jpeg')):
                img.save(output_path, 'JPEG', quality=quality, optimize=True)
            elif target_format == 'PNG' or output_filename.lower().endswith('.png'):
                compress_level = 9 - int(quality / 11)
                compress_level = max(0, min(9, compress_level))
                img.save(output_path, 'PNG', compress_level=compress_level, optimize=True)
            elif target_format == 'WEBP' or output_filename.lower().endswith('.webp'):
                img.save(output_path, 'WEBP', quality=quality, method=6)
            else:
                img.save(output_path, quality=quality)
            
            return True
            
        except Exception as e:
            print(f"处理图片 {input_path.name} 时出错: {str(e)}")
            return False

    def batch_process(self, input_dir: str, output_dir: str, config: dict = None) -> dict:
        if config is None:
            config = self.default_config
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        image_files = self.get_image_files(input_dir)
        
        if not image_files:
            return {
                'total': 0,
                'success': 0,
                'failed': 0,
                'skipped': 0,
                'output_dir': str(output_path)
            }
        
        success_count = 0
        failed_count = 0
        
        print(f"\n开始处理图片，共 {len(image_files)} 张图片...")
        print(f"输入目录: {input_dir}")
        print(f"输出目录: {output_dir}")
        print("-" * 50)
        
        for index, image_file in enumerate(tqdm(image_files, desc="处理进度")):
            result = self.process_single_image(image_file, output_path, index, config)
            if result:
                success_count += 1
            else:
                failed_count += 1
        
        print("-" * 50)
        print(f"处理完成!")
        print(f"总计: {len(image_files)} 张")
        print(f"成功: {success_count} 张")
        print(f"失败: {failed_count} 张")
        
        return {
            'total': len(image_files),
            'success': success_count,
            'failed': failed_count,
            'skipped': 0,
            'output_dir': str(output_path)
        }
