#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
聚合数据小说API爬虫
支持根据书库号和小说名查询小说信息
"""

import requests
import json
import csv
import time

class JuheNovelSpider:
    def __init__(self):
        # 聚合数据小说API接口需要申请API密钥
        # 这里使用的是示例密钥，实际使用时需要替换为自己的密钥
        self.api_key = "demo"
        self.api_base_url = "http://japi.juhe.cn/book"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
        })
        
    def search_novels(self, novel_name):
        """
        搜索小说
        :param novel_name: 小说名
        :return: 小说列表
        """
        try:
            # 聚合数据小说API的小说搜索接口
            url = f"{self.api_base_url}/bookname.from"
            
            # 构建请求参数
            params = {
                'key': self.api_key,
                'bookname': novel_name
            }
            
            print(f"正在搜索小说: {novel_name}")
            response = self.session.get(url, params=params, timeout=20)
            response.raise_for_status()
            
            # 解析JSON响应
            data = response.json()
            
            if data.get('error_code') == 0:
                novels = data.get('result', [])
                print(f"搜索到 {len(novels)} 本小说")
                return novels
            else:
                print(f"搜索失败: {data.get('reason')}")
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
            
    def get_novel_detail(self, book_id):
        """
        获取小说详情
        :param book_id: 小说ID
        :return: 小说详情
        """
        try:
            # 聚合数据小说API的小说详情接口
            url = f"{self.api_base_url}/details.get"
            
            # 构建请求参数
            params = {
                'key': self.api_key,
                'book_id': book_id
            }
            
            print(f"正在获取小说详情: {book_id}")
            response = self.session.get(url, params=params, timeout=20)
            response.raise_for_status()
            
            # 解析JSON响应
            data = response.json()
            
            if data.get('error_code') == 0:
                novel_detail = data.get('result', {})
                print(f"成功获取小说详情: {novel_detail.get('book_name')}")
                return novel_detail
            else:
                print(f"获取详情失败: {data.get('reason')}")
                return {}
                
        except requests.exceptions.RequestException as e:
            print(f"详情请求失败: {str(e)}")
            return {}
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {str(e)}")
            print(f"响应内容: {response.text}")
            return {}
        except Exception as e:
            print(f"获取详情发生未知错误: {str(e)}")
            return {}
            
    def parse_novel_info(self, novel):
        """
        解析小说信息
        :param novel: 小说原始数据
        :return: 解析后的小说信息
        """
        return {
            '名称': novel.get('book_name', ''),
            '作者': novel.get('author', ''),
            '类型': novel.get('category', ''),
            '状态': novel.get('serial_status', ''),
            '简介': novel.get('summary', ''),
            '封面': novel.get('cover', ''),
            '最新章节': novel.get('last_chapter', ''),
            '更新时间': novel.get('update_time', ''),
            '字数': novel.get('word_count', '')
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
        :param novel_names: 小说名列表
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
            self.save_to_csv(all_novels, f"juhe_novels_{int(time.time())}.csv")
        else:
            print("没有搜索到任何小说数据")


if __name__ == "__main__":
    # 初始化爬虫
    spider = JuheNovelSpider()
    
    # 定义搜索小说名
    novel_names = ["玄幻", "科幻", "仙侠", "奇幻"]
    
    # 运行爬虫
    spider.run(novel_names)
