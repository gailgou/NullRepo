import time
import random
import csv
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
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
        # 配置Chrome浏览器选项
        self.chrome_options = Options()
        self.chrome_options.add_argument(f"user-agent={self.ua.random}")
        # 不使用无头模式，方便手动处理验证码
        self.chrome_options.add_argument("--no-sandbox")
        self.chrome_options.add_argument("--disable-dev-shm-usage")

    def get_page_content(self, url):
        """使用Selenium获取页面内容"""
        try:
            # 启动Chrome浏览器
            driver = webdriver.Chrome(options=self.chrome_options)
            driver.get(url)
            # 等待用户手动处理验证码
            print("请在浏览器中完成验证码验证，验证完成后按回车键继续...")
            input()
            # 等待页面加载完成
            time.sleep(random.uniform(3, 5))
            # 获取页面内容
            html = driver.page_source
            # 关闭浏览器
            driver.quit()
            return html
        except Exception as e:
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
            time.sleep(random.uniform(2, 4))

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
