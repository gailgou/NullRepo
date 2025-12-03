import requests
import time
import random
import csv

class QsterSpider:
    def __init__(self):
        self.base_url = "https://api.qster.top/API/v2/"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "Accept-Language": "zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3",
            "Connection": "keep-alive",
            "Content-Type": "application/json; charset=UTF-8"
        }
        self.qskey = "qstertop"  # API密钥

    def get_hot_novels(self):
        """获取热门小说推荐列表"""
        try:
            url = f"{self.base_url}NovelRank?qskey={self.qskey}&format=json"
            response = requests.get(url, headers=self.headers, timeout=10, verify=False)  # 禁用SSL证书验证
            response.raise_for_status()  # 抛出HTTP错误
            data = response.json()

            if data["code"] == 1:
                return data["data"]
            else:
                print(f"API返回错误: {data['msg']}")
                return []
        except requests.exceptions.RequestException as e:
            print(f"请求失败: {e}")
            return []

    def get_novel_info(self, novel_name):
        """获取小说详情"""
        try:
            url = f"{self.base_url}NovelSearch?qskey={self.qskey}&ar={novel_name}&format=json"
            response = requests.get(url, headers=self.headers, timeout=10, verify=False)  # 禁用SSL证书验证
            response.raise_for_status()  # 抛出HTTP错误
            data = response.json()

            if data["code"] == 1:
                return data["data"][0]  # 返回第一本小说的详情
            else:
                print(f"API返回错误: {data['msg']}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"请求失败: {e}")
            return None

    def parse_novel_info(self, hot_novels):
        """解析小说信息"""
        novels = []
        for novel in hot_novels:
            # 获取小说详情
            novel_info = self.get_novel_info(novel["name"])

            if novel_info:
                novels.append({
                    "平台名称": "QsterAPI",
                    "分类": novel_info.get("type", ""),
                    "小说名": novel_info.get("name", ""),
                    "作者": novel_info.get("author", ""),
                    "小说简介": novel_info.get("intro", "")
                })

            # 随机延迟，避免反爬
            time.sleep(random.uniform(0.5, 1.5))

        return novels

    def save_to_csv(self, data, filename):
        """保存数据到CSV文件"""
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                fieldnames = ["平台名称", "分类", "小说名", "作者", "小说简介"]
                writer = csv.DictWriter(f, fieldnames=fieldnames)

                writer.writeheader()
                for item in data:
                    writer.writerow(item)

            print(f"数据已保存到 {filename}")
        except Exception as e:
            print(f"保存文件失败: {e}")

    def run(self):
        """运行爬虫"""
        print("开始获取热门小说推荐列表...")
        # 获取热门小说推荐列表
        hot_novels = self.get_hot_novels()
        if not hot_novels:
            print("热门小说推荐列表获取失败")
            return

        print(f"热门小说推荐列表获取成功，共 {len(hot_novels)} 本小说")

        # 解析小说信息
        novels = self.parse_novel_info(hot_novels)
        if novels:
            self.save_to_csv(novels, "qster_hot_novels.csv")
            print(f"所有小说信息解析完成，共 {len(novels)} 本小说")
        else:
            print("没有解析到任何小说数据")

if __name__ == "__main__":
    # 实例化爬虫
    spider = QsterSpider()
    # 运行爬虫
    spider.run()
