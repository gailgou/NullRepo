import requests
import time
import random
import csv
from bs4 import BeautifulSoup
from fake_useragent import UserAgent

class QidianSpider:
    def __init__(self):
        self.base_url = "https://www.qidian.com/rank/yuepiao/"
        self.ua = UserAgent()
        self.category_map = {
            "玄幻": "xuanhuan",
            "科幻": "kehuan",
            "仙侠": "xianxia",
            "奇幻": "qihuan"
        }
        self.headers = {
            "User-Agent": self.ua.random,
            "Referer": "https://www.qidian.com/",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1"
        }
        # 免费代理IP列表
        self.proxies_list = [
            {"http": "http://127.0.0.1:8080", "https": "https://127.0.0.1:8080"},
            # 可以添加更多免费代理IP
        ]

    def get_random_proxy(self):
        """获取随机代理IP"""
        return random.choice(self.proxies_list)

    def get_page_content(self, url):
        """获取页面内容"""
        try:
            # 使用随机代理IP
            proxies = self.get_random_proxy()
            response = requests.get(url, headers=self.headers, proxies=proxies, timeout=10)
            response.raise_for_status()  # 抛出HTTP错误
            response.encoding = response.apparent_encoding
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"请求失败: {e}")
            return None

    def parse_novel_info(self, html, category):
        """解析小说信息"""
        novels = []
        try:
            soup = BeautifulSoup(html, 'html.parser')
            # 找到小说列表
            novel_list = soup.find_all('li', class_='rank-item')

            for item in novel_list:
                # 获取排名
                rank = item.find('div', class_='rank-num').text.strip()
                # 获取小说名称
                novel_name = item.find('a', class_='name').text.strip()
                # 获取作者
                author = item.find('a', class_='author').text.strip()
                # 获取小说简介
                intro = item.find('p', class_='intro').text.strip()

                novels.append({
                    "平台名称": "起点中文网",
                    "分类": category,
                    "排名": rank,
                    "小说名": novel_name,
                    "作者": author,
                    "小说简介": intro
                })

            return novels
        except Exception as e:
            print(f"解析页面失败: {e}")
            return []

    def save_to_csv(self, data, filename):
        """保存数据到CSV文件"""
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                fieldnames = ["平台名称", "分类", "排名", "小说名", "作者", "小说简介"]
                writer = csv.DictWriter(f, fieldnames=fieldnames)

                writer.writeheader()
                for item in data:
                    writer.writerow(item)

            print(f"数据已保存到 {filename}")
        except Exception as e:
            print(f"保存文件失败: {e}")

    def run(self, categories=None):
        """运行爬虫"""
        if not categories:
            categories = list(self.category_map.keys())

        all_novels = []
        for category in categories:
            if category not in self.category_map:
                print(f"无效分类: {category}")
                continue

            print(f"开始爬取 {category} 榜单...")
            # 构建分类URL
            category_url = f"{self.base_url}?chn={self.category_map[category]}"

            # 获取页面内容
            html = self.get_page_content(category_url)
            if not html:
                print(f"{category} 榜单爬取失败")
                continue

            # 解析小说信息
            novels = self.parse_novel_info(html, category)
            if novels:
                all_novels.extend(novels)
                print(f"{category} 榜单爬取成功，共 {len(novels)} 本小说")
            else:
                print(f"{category} 榜单解析失败")

            # 随机延迟，避免反爬
            time.sleep(random.uniform(1, 3))

        # 保存所有数据到CSV
        if all_novels:
            self.save_to_csv(all_novels, "qidian_hot_novels.csv")
            print(f"所有榜单爬取完成，共 {len(all_novels)} 本小说")
        else:
            print("没有爬取到任何小说数据")

if __name__ == "__main__":
    # 实例化爬虫
    spider = QidianSpider()
    # 爬取指定分类的榜单
    spider.run(categories=["玄幻", "科幻", "仙侠", "奇幻"])
