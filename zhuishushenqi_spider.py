import requests
import csv
import time
import random

class ZhuishuShenqiSpider:
    def __init__(self):
        self.base_url = 'https://api.zhuishushenqi.com'
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.novels = []
        
    def get_rank_types(self):
        """获取排行榜类型"""
        url = f'{self.base_url}/ranking/gender'
        try:
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                return data['ranking']
            else:
                print(f'获取排行榜类型失败: {response.status_code}')
                return []
        except Exception as e:
            print(f'获取排行榜类型异常: {e}')
            return []
            
    def get_rank_novels(self, rank_id):
        """获取指定榜单的小说列表"""
        url = f'{self.base_url}/ranking/{rank_id}'
        try:
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                return data['ranking']['books']
            else:
                print(f'获取榜单 {rank_id} 失败: {response.status_code}')
                return []
        except Exception as e:
            print(f'获取榜单 {rank_id} 异常: {e}')
            return []
            
    def parse_novel_info(self, novel_data):
        """解析小说信息"""
        novel = {
            '平台名称': '追书神器',
            '排名': novel_data.get('rank', 0),
            '小说名': novel_data.get('title', ''),
            '作者': novel_data.get('author', ''),
            '小说简介': novel_data.get('shortIntro', '')
        }
        return novel
        
    def save_to_csv(self, filename='zhuishushenqi_novels.csv'):
        """保存小说信息到CSV文件"""
        if not self.novels:
            print('没有小说数据可以保存')
            return
            
        fieldnames = ['平台名称', '排名', '小说名', '作者', '小说简介']
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                for novel in self.novels:
                    writer.writerow(novel)
            print(f'小说数据已保存到 {filename}')
        except Exception as e:
            print(f'保存小说数据异常: {e}')
            
    def run(self, rank_ids):
        """运行爬虫"""
        print('开始爬取追书神器小说数据...')
        
        for rank_id in rank_ids:
            print(f'开始爬取榜单 {rank_id}...')
            novel_data_list = self.get_rank_novels(rank_id)
            
            if not novel_data_list:
                print(f'榜单 {rank_id} 解析失败')
                continue
                
            for novel_data in novel_data_list:
                novel = self.parse_novel_info(novel_data)
                self.novels.append(novel)
                
            print(f'榜单 {rank_id} 爬取成功，共 {len(novel_data_list)} 本小说')
            
            # 随机延迟，避免过快请求
            time.sleep(random.uniform(1, 3))
            
        if self.novels:
            self.save_to_csv()
            print(f'爬取完成，共获取 {len(self.novels)} 本小说')
        else:
            print('没有爬取到任何小说数据')
            
if __name__ == '__main__':
    spider = ZhuishuShenqiSpider()
    
    # 首先获取排行榜类型
    rank_types = spider.get_rank_types()
    if rank_types:
        print('排行榜类型:')
        for rank in rank_types:
            print(f'{rank["id"]}: {rank["title"]}')
            
    # 这里我们可以选择一些热门榜单
    # 比如: rankedlist?rankType=2 (玄幻), rankedlist?rankType=3 (科幻), rankedlist?rankType=4 (仙侠), rankedlist?rankType=5 (奇幻)
    # 但是根据追书神器API的实际情况，可能需要使用不同的rank_id
    # 这里我们先尝试使用一些常见的rank_id
    rank_ids = ['54d42d92321052167dfb75e3', '54d42d92321052167dfb75e4', '54d42d92321052167dfb75e5', '54d42d92321052167dfb75e6']
    
    spider.run(rank_ids)
