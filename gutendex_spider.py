#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gutendex小说API爬虫
支持搜索小说信息并保存到CSV文件
"""

import requests
import json
import csv
import time

class GutendexSpider:
    def __init__(self):
        # Gutendex小说API接口配置
        self.api_base_url = "https://gutendex.com/books"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
        })
        
    def search_novels(self, keyword):
        """
        搜索小说
        :param keyword: 搜索关键词
        :return: 小说列表
        """
        try:
            # Gutendex小说API的搜索接口
            url = self.api_base_url
            
            # 构建请求参数
            params = {
                'search': keyword
            }
            
            print(f"正在搜索小说: {keyword}")
            response = self.session.get(url, params=params, timeout=20)
            response.raise_for_status()
            
            # 解析JSON响应
            data = response.json()
            
            if 'results' in data:
                novels = data.get('results', [])
                print(f"搜索到 {len(novels)} 本小说")
                return novels
            else:
                print(f"搜索失败: 没有找到小说结果")
                return []
                
        except requests.exceptions.RequestException as e:
            print(f"搜索请求失败: {str(e)}")
            return []
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {str(e)}")
            print(f"响应内容: {response.text}")
            return []
        except Exception as e:
            print(f"搜索发生未知错误: {str(e)}")
            return []
            
    def parse_novel_info(self, novel):
        """
        解析小说信息
        :param novel: 小说原始数据
        :return: 解析后的小说信息
        """
        # 获取作者信息
        authors = novel.get('authors', [])
        author_names = [author.get('name', '') for author in authors]
        author = ', '.join(author_names)
        
        # 获取类型信息
        subjects = novel.get('subjects', [])
        
        # 获取状态信息（Gutendex没有直接的状态信息，默认设置为"已完成"）
        status = "已完成"
        
        # 获取简介信息
        description = novel.get('description', '')
        # 移除HTML标签
        import re
        description = re.sub(r'<[^>]+>', '', description)
        
        # 获取封面信息
        formats = novel.get('formats', {})
        cover = formats.get('image/jpeg', '')
        
        # 获取最新章节信息（Gutendex没有最新章节信息，默认设置为空）
        last_chapter = ""
        
        # 获取更新时间信息（Gutendex没有更新时间信息，默认设置为空）
        update_time = ""
        
        # 获取字数信息（Gutendex没有直接的字数信息，默认设置为空）
        word_count = ""
        
        return {
            '名称': novel.get('title', ''),
            '作者': author,
            '类型': ', '.join(subjects),
            '状态': status,
            '简介': description,
            '封面': cover,
            '最新章节': last_chapter,
            '更新时间': update_time,
            '字数': word_count
        }
        
    def save_to_csv(self, novels, filename):
        """
        将小说信息保存到CSV文件
        :param novels: 小说列表
        :param filename: 文件名
        """
        if not novels:
            print("没有小说数据可以保存")
            return
            
        # 定义CSV列名
        fieldnames = ['名称', '作者', '类型', '状态', '简介', '封面', '最新章节', '更新时间', '字数']
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                # 写入表头
                writer.writeheader()
                
                # 写入数据
                for novel in novels:
                    writer.writerow(novel)
                    
            print(f"成功将 {len(novels)} 本小说信息保存到 {filename}")
            
        except Exception as e:
            print(f"保存CSV文件失败: {str(e)}")
            
    def run(self, keywords):
        """
        运行爬虫
        :param keywords: 搜索关键词列表
        """
        all_novels = []
        
        for keyword in keywords:
            # 搜索小说
            novels = self.search_novels(keyword)
            
            if novels:
                # 解析小说信息
                parsed_novels = [self.parse_novel_info(novel) for novel in novels]
                all_novels.extend(parsed_novels)
                
                # 延迟一段时间，避免请求过快
                time.sleep(2)
            else:
                # 没有搜索到小说，跳出循环
                break
                    
        # 保存到CSV文件
        if all_novels:
            self.save_to_csv(all_novels, f"gutendex_novels_{int(time.time())}.csv")
        else:
            print("没有搜索到任何小说数据")


if __name__ == "__main__":
    # 初始化爬虫
    spider = GutendexSpider()
    
    # 定义搜索关键词
    keywords = ["玄幻", "科幻", "仙侠", "奇幻"]
    
    # 运行爬虫
    spider.run(keywords)
