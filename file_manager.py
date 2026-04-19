#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import shutil
import argparse
import logging
from datetime import datetime
from collections import defaultdict

# 文件类型分类
FILE_CATEGORIES = {
    '图片': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.svg', '.ico'],
    '文档': ['.doc', '.docx', '.pdf', '.txt', '.xls', '.xlsx', '.ppt', '.pptx', '.csv', '.odt', '.ods', '.odp', '.rtf'],
    '视频': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm', '.mpeg', '.mpg', '.3gp'],
    '音频': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a'],
    '压缩包': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz'],
    '其他': []
}

class FileManager:
    def __init__(self, target_dir, recursive=False, move=True, dry_run=False):
        self.target_dir = os.path.abspath(target_dir)
        self.recursive = recursive
        self.move = move
        self.dry_run = dry_run
        self.stats = defaultdict(int)
        self.total_files = 0
        self.skipped_files = 0
        
        # 配置日志
        log_dir = os.path.join(self.target_dir, '日志')
        if not self.dry_run and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        log_file = os.path.join(log_dir, f'file_manage_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
        
        self.logger = logging.getLogger('FileManager')
        self.logger.setLevel(logging.INFO)
        
        if not self.dry_run:
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(logging.INFO)
            file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)
        
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter('%(message)s')
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        self.log_file = log_file if not self.dry_run else None

    def get_category(self, file_path):
        """根据文件扩展名获取分类"""
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()
        
        for category, extensions in FILE_CATEGORIES.items():
            if category != '其他' and ext in extensions:
                return category
        return '其他'

    def scan_files(self):
        """扫描目标文件夹中的所有文件"""
        self.logger.info("=" * 60)
        self.logger.info(f"开始扫描文件夹: {self.target_dir}")
        self.logger.info(f"是否遍历子文件夹: {self.recursive}")
        self.logger.info(f"操作模式: {'移动' if self.move else '复制'}")
        self.logger.info(f"模拟运行: {'是' if self.dry_run else '否'}")
        self.logger.info("=" * 60)
        
        files = []
        
        if self.recursive:
            for root, dirs, filenames in os.walk(self.target_dir):
                # 排除分类目录和日志目录
                dirs[:] = [d for d in dirs if d not in FILE_CATEGORIES and d != '日志']
                for filename in filenames:
                    file_path = os.path.join(root, filename)
                    if os.path.isfile(file_path):
                        # 跳过日志文件和脚本自身
                        if (os.path.dirname(file_path).endswith('日志') or 
                            file_path == os.path.abspath(__file__)):
                            self.skipped_files += 1
                            continue
                        files.append(file_path)
                        self.total_files += 1
        else:
            for item in os.listdir(self.target_dir):
                file_path = os.path.join(self.target_dir, item)
                if os.path.isfile(file_path):
                    # 跳过日志文件和脚本自身
                    if (os.path.dirname(file_path).endswith('日志') or 
                        file_path == os.path.abspath(__file__)):
                        self.skipped_files += 1
                        continue
                    files.append(file_path)
                    self.total_files += 1
        
        self.logger.info(f"扫描完成，共发现 {self.total_files} 个文件")
        if self.skipped_files > 0:
            self.logger.info(f"跳过 {self.skipped_files} 个特殊文件")
        
        return files

    def create_category_dirs(self):
        """创建分类目录"""
        if self.dry_run:
            return
        
        for category in FILE_CATEGORIES.keys():
            category_dir = os.path.join(self.target_dir, category)
            if not os.path.exists(category_dir):
                os.makedirs(category_dir)
                self.logger.info(f"创建分类目录: {category_dir}")

    def process_file(self, file_path):
        """处理单个文件"""
        category = self.get_category(file_path)
        filename = os.path.basename(file_path)
        self.stats[category] += 1
        
        target_dir = os.path.join(self.target_dir, category)
        target_path = os.path.join(target_dir, filename)
        
        # 处理文件名冲突
        counter = 1
        original_target = target_path
        while os.path.exists(target_path):
            name, ext = os.path.splitext(filename)
            target_path = os.path.join(target_dir, f"{name}_{counter}{ext}")
            counter += 1
        
        if self.dry_run:
            action = "移动" if self.move else "复制"
            self.logger.info(f"[模拟] {action}: {filename} -> {category}")
            return
        
        try:
            if self.move:
                shutil.move(file_path, target_path)
                self.logger.info(f"[移动] {filename} -> {category}")
            else:
                shutil.copy2(file_path, target_path)
                self.logger.info(f"[复制] {filename} -> {category}")
        except Exception as e:
            self.logger.error(f"处理文件失败 {filename}: {e}")
            self.stats[category] -= 1

    def process_all_files(self):
        """处理所有文件"""
        files = self.scan_files()
        
        if not files:
            self.logger.info("没有发现需要处理的文件")
            return
        
        self.create_category_dirs()
        
        self.logger.info("\n" + "=" * 60)
        self.logger.info("开始处理文件...")
        self.logger.info("=" * 60)
        
        for file_path in files:
            self.process_file(file_path)
        
        self.print_statistics()

    def print_statistics(self):
        """打印统计信息"""
        self.logger.info("\n" + "=" * 60)
        self.logger.info("操作统计")
        self.logger.info("=" * 60)
        
        processed = sum(self.stats.values())
        self.logger.info(f"总文件数: {self.total_files}")
        self.logger.info(f"已处理文件数: {processed}")
        self.logger.info(f"跳过文件数: {self.skipped_files}")
        self.logger.info("\n分类统计:")
        
        for category, count in self.stats.items():
            if count > 0:
                self.logger.info(f"  {category}: {count} 个文件")
        
        if self.log_file:
            self.logger.info(f"\n详细日志已保存至: {self.log_file}")
        
        self.logger.info("=" * 60)

def main():
    parser = argparse.ArgumentParser(
        description='文件分类管理工具 - 自动根据文件后缀分类整理文件',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用示例:
  # 处理当前目录，复制文件
  python file_manager.py -d . -c
  
  # 处理指定目录，移动文件并遍历子文件夹
  python file_manager.py -d /path/to/folder -r
  
  # 模拟运行（不实际移动文件）
  python file_manager.py -d /path/to/folder --dry-run
        '''
    )
    
    parser.add_argument(
        '-d', '--directory',
        required=True,
        help='目标文件夹路径（必需）'
    )
    
    parser.add_argument(
        '-r', '--recursive',
        action='store_true',
        default=False,
        help='遍历子文件夹中的文件（默认: False）'
    )
    
    parser.add_argument(
        '-c', '--copy',
        action='store_true',
        default=False,
        help='复制文件而不是移动文件（默认: False，即移动文件）'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        default=False,
        help='模拟运行，不实际移动或复制文件（默认: False）'
    )
    
    args = parser.parse_args()
    
    # 验证目标目录
    target_dir = args.directory
    if not os.path.exists(target_dir):
        print(f"错误: 目标目录不存在: {target_dir}")
        return 1
    
    if not os.path.isdir(target_dir):
        print(f"错误: 指定路径不是目录: {target_dir}")
        return 1
    
    # 创建文件管理器实例
    file_manager = FileManager(
        target_dir=target_dir,
        recursive=args.recursive,
        move=not args.copy,
        dry_run=args.dry_run
    )
    
    try:
        file_manager.process_all_files()
    except KeyboardInterrupt:
        print("\n操作已取消")
        return 1
    except Exception as e:
        print(f"发生错误: {e}")
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
