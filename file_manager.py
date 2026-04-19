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
    '图片': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.svg', '.ico', '.heic', '.heif'],
    '文档': ['.doc', '.docx', '.pdf', '.txt', '.xls', '.xlsx', '.ppt', '.pptx', '.csv', '.odt', '.ods', '.odp', '.rtf'],
    '视频': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm', '.mpeg', '.mpg', '.3gp'],
    '压缩包': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz'],
    '其他': []
}

class FileManager:
    def __init__(self, target_dir, recursive=False, move=True, dry_run=False):
        self.target_dir = os.path.abspath(target_dir)
        self.recursive = recursive
        self.move = move
        self.dry_run = dry_run
        self.total_stats = defaultdict(int)
        self.total_files = 0
        self.skipped_files = 0
        
        # 配置日志 - 日志文件放在脚本所在目录
        script_dir = os.path.dirname(os.path.abspath(__file__))
        log_file = os.path.join(script_dir, f'file_manage_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
        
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

    def scan_dir_files(self, dir_path):
        """扫描单个文件夹中的文件（不包括子文件夹）"""
        files = []
        for item in os.listdir(dir_path):
            file_path = os.path.join(dir_path, item)
            if os.path.isfile(file_path):
                if file_path == os.path.abspath(__file__):
                    self.skipped_files += 1
                    continue
                files.append(file_path)
                self.total_files += 1
        return files

    def get_dirs_to_process(self):
        """获取需要处理的所有文件夹路径"""
        dirs_to_process = [self.target_dir]
        
        if self.recursive:
            for root, dirs, filenames in os.walk(self.target_dir):
                for subdir in dirs:
                    subdir_path = os.path.join(root, subdir)
                    # 排除已经是分类文件夹的目录
                    if subdir not in FILE_CATEGORIES:
                        dirs_to_process.append(subdir_path)
        
        # 去重并按深度排序（先处理深层目录，再处理浅层）
        dirs_to_process = sorted(set(dirs_to_process), key=lambda x: x.count(os.sep), reverse=True)
        return dirs_to_process

    def process_single_dir(self, dir_path):
        """处理单个文件夹中的文件"""
        files = self.scan_dir_files(dir_path)
        
        if not files:
            return
        
        self.logger.info(f"\n处理文件夹: {dir_path}")
        self.logger.info("-" * 60)
        
        # 统计该文件夹中各类文件的数量
        dir_stats = defaultdict(int)
        files_by_category = defaultdict(list)
        
        for file_path in files:
            category = self.get_category(file_path)
            dir_stats[category] += 1
            files_by_category[category].append(file_path)
        
        # 只创建有文件的分类文件夹
        for category in dir_stats.keys():
            if dir_stats[category] > 0:
                category_dir = os.path.join(dir_path, category)
                if not os.path.exists(category_dir):
                    if self.dry_run:
                        self.logger.info(f"[模拟] 创建分类目录: {category_dir}")
                    else:
                        os.makedirs(category_dir)
                        self.logger.info(f"创建分类目录: {category_dir}")
        
        # 处理文件
        for category, file_paths in files_by_category.items():
            for file_path in file_paths:
                self.process_file(file_path, dir_path, category)
                self.total_stats[category] += 1
        
        # 显示该文件夹的统计
        self.logger.info(f"该文件夹处理完成: {sum(dir_stats.values())} 个文件")

    def process_file(self, file_path, source_dir, category):
        """处理单个文件"""
        filename = os.path.basename(file_path)
        target_dir = os.path.join(source_dir, category)
        target_path = os.path.join(target_dir, filename)
        
        # 处理文件名冲突
        counter = 1
        while os.path.exists(target_path):
            name, ext = os.path.splitext(filename)
            target_path = os.path.join(target_dir, f"{name}_{counter}{ext}")
            counter += 1
        
        if self.dry_run:
            action = "移动" if self.move else "复制"
            relative_path = os.path.relpath(file_path, self.target_dir)
            self.logger.info(f"[模拟] {action}: {relative_path} -> {category}/")
            return
        
        try:
            if self.move:
                shutil.move(file_path, target_path)
                self.logger.info(f"[移动] {filename} -> {category}/")
            else:
                shutil.copy2(file_path, target_path)
                self.logger.info(f"[复制] {filename} -> {category}/")
        except Exception as e:
            self.logger.error(f"处理文件失败 {filename}: {e}")
            self.total_stats[category] -= 1

    def process_all_files(self):
        """处理所有文件"""
        self.logger.info("=" * 60)
        self.logger.info(f"开始处理文件夹: {self.target_dir}")
        self.logger.info(f"是否遍历子文件夹: {self.recursive}")
        self.logger.info(f"操作模式: {'移动' if self.move else '复制'}")
        self.logger.info(f"模拟运行: {'是' if self.dry_run else '否'}")
        self.logger.info("=" * 60)
        
        # 获取所有需要处理的文件夹
        dirs_to_process = self.get_dirs_to_process()
        
        if not dirs_to_process:
            self.logger.info("没有发现需要处理的文件夹")
            return
        
        # 处理每个文件夹
        for dir_path in dirs_to_process:
            self.process_single_dir(dir_path)
        
        self.print_statistics()

    def print_statistics(self):
        """打印统计信息"""
        self.logger.info("\n" + "=" * 60)
        self.logger.info("总体操作统计")
        self.logger.info("=" * 60)
        
        processed = sum(self.total_stats.values())
        self.logger.info(f"总文件数: {self.total_files}")
        self.logger.info(f"已处理文件数: {processed}")
        self.logger.info(f"跳过文件数: {self.skipped_files}")
        self.logger.info("\n分类统计:")
        
        for category, count in self.total_stats.items():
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
使用说明:
- 只在当前文件夹内部分类，不会跨文件夹移动文件
- 使用 -r 参数时，每个子文件夹独立处理，文件只在该文件夹内分类
- 只创建有对应文件的分类文件夹，不会创建空文件夹
- 日志文件保存在脚本所在目录，不会污染目标文件夹

使用示例:
  # 处理当前目录
  python file_manager.py -d .
  
  # 处理指定目录
  python file_manager.py -d /path/to/folder
  
  # 遍历子文件夹，每个文件夹独立处理
  python file_manager.py -d /path/to/folder -r
  
  # 复制文件而不是移动文件
  python file_manager.py -d /path/to/folder -c
  
  # 模拟运行（不实际移动文件，先预览效果）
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
        help='遍历子文件夹，每个文件夹独立处理（默认: False）'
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
