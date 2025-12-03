#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
客源API小说搜索爬虫
支持搜索小说信息并保存到CSV文件
"""

import requests
import json
import csv
import time

class QsterNovelSpider:
    def __init__(self):
        # 客源API小说搜索接口配置
        self.api_base_url = "https://api.qster.top/API/v2"
        self.qskey = "qstertop"  # 客源API的免费qskey
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
        })
        
    def search_novels(self, novel_name):
        """
        搜索小说
        :param novel_name: 小说名或关键词
        :return: 小说列表
        """
        try:
            # 客源API小说搜索接口
            url = f"{self.api_base_url}/NovelSearch"
            
            # 构建请求参数
            params = {
                'qskey': self.qskey,
                'ar': novel_name
            }
            
            print(f"正在搜索小说: {novel_name}")
            response = self.session.get(url, params=params, timeout=20, verify=False)
            response.raise_for_status()
            
            # 解析JSON响应
            data = response.json()
            
            if data.get('code') == 0:
                novels = data.get('data', [])
                print(f"搜索到 {len(novels)} 本小说")
                return novels
            else:
                print(f"搜索失败: {data.get('msg')}")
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
        return {
            '名称': novel.get('bookname', ''),
            '作者': novel.get('author', ''),
            '类型': novel.get('type', ''),
            '状态': novel.get('status', ''),
            '简介': novel.get('intro', ''),
            '封面': novel.get('cover', ''),
            '最新章节': novel.get('lastchapter', ''),
            '更新时间': novel.get('updatetime', ''),
            '字数': novel.get('wordcount', '')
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
            
    def run(self, novel_names):
        """
        运行爬虫
        :param novel_names: 小说名或关键词列表
        """
        all_novels = []
        
        for novel_name in novel_names:
            # 搜索小说
            novels = self.search_novels(novel_name)
            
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
            self.save_to_csv(all_novels, f"qster_novels_{int(time.time())}.csv")
        else:
            print("没有搜索到任何小说数据")


if __name__ == "__main__":
    # 初始化爬虫
    spider = QsterNovelSpider()
    
    # 定义搜索小说名或关键词
    novel_names = ["玄幻", "科幻", "仙侠", "奇幻"]
    
    # 运行爬虫
    spider.run(novel_names)
