import requests
from bs4 import BeautifulSoup
import time
import random
import logging
import csv
from typing import List, Dict, Optional

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('qidian_spider.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 小说分类映射
CATEGORIES = {
    '玄幻': '1',
    '科幻': '2',
    '仙侠': '4',
    '奇幻': '3'
}

# 常用User-Agent列表
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0'
]

class QidianSpider:
    def __init__(self):
        self.session = requests.Session()
        self.base_url = 'https://www.qidian.com/rank/yuepiao/'
        self.timeout = 10
        
    def _get_headers(self) -> Dict[str, str]:
        """生成随机请求头"""
        return {
            'User-Agent': random.choice(USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
            'Referer': 'https://www.qidian.com/',
            'Connection': 'keep-alive',
            'DNT': '1'
        }
    
    def _random_delay(self, min_delay: float = 1, max_delay: float = 3):
        """随机延迟，避免被反爬"""
        delay = random.uniform(min_delay, max_delay)
        logger.info(f"随机延迟 {delay:.2f} 秒")
        time.sleep(delay)
    
    def _fetch_page(self, url: str) -> Optional[str]:
        """获取页面内容"""
        try:
            headers = self._get_headers()
            # 增加重试机制
            for retry in range(3):
                response = self.session.get(url, headers=headers, timeout=self.timeout)
                
                if response.status_code == 200:
                    response.encoding = 'utf-8'
                    return response.text
                elif response.status_code == 202:
                    logger.warning(f"请求被限制，正在重试 ({retry+1}/3)...")
                    self._random_delay(3, 5)
                else:
                    response.raise_for_status()
            
            logger.error(f"请求页面失败，多次重试后仍返回202: {url}")
            return None
            
        except requests.RequestException as e:
            logger.error(f"请求页面失败: {url}, 错误: {e}")
            return None
    
    def _parse_novel_list(self, html: str, category: str) -> List[Dict]:
        """解析小说列表页面"""
        novels = []
        try:
            soup = BeautifulSoup(html, 'html.parser')
            rank_list = soup.find('div', class_='rank-list')
            if not rank_list:
                logger.error("未找到小说列表容器")
                return novels
            
            items = rank_list.find_all('li', class_='rank-item')
            logger.info(f"找到 {len(items)} 本小说")
            
            for idx, item in enumerate(items, start=1):
                try:
                    # 获取排名
                    rank_tag = item.find('div', class_='rank-num')
                    rank = rank_tag.get_text(strip=True) if rank_tag else str(idx)
                    
                    # 获取小说名和链接
                    name_tag = item.find('a', class_='name')
                    if not name_tag:
                        continue
                    novel_name = name_tag.get_text(strip=True)
                    novel_url = 'https:' + name_tag['href'] if name_tag['href'].startswith('//') else name_tag['href']
                    
                    # 获取作者
                    author_tag = item.find('a', class_='author')
                    author = author_tag.get_text(strip=True) if author_tag else '未知'
                    
                    # 获取简介（需要进入详情页）
                    intro = self._get_novel_intro(novel_url)
                    
                    novels.append({
                        '平台名称': '起点中文网',
                        '分类': category,
                        '排名': rank,
                        '小说名': novel_name,
                        '作者': author,
                        '小说简介': intro
                    })
                    
                    logger.info(f"已爬取: {category} 第{rank}名 - {novel_name}")
                    self._random_delay(0.5, 1.5)
                    
                except Exception as e:
                    logger.error(f"解析小说信息失败，索引: {idx}, 错误: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"解析小说列表页面失败，错误: {e}")
        
        return novels
    
    def _get_novel_intro(self, novel_url: str) -> str:
        """获取小说简介"""
        try:
            html = self._fetch_page(novel_url)
            if not html:
                return '获取简介失败'
            
            soup = BeautifulSoup(html, 'lxml')
            intro_tag = soup.find('div', class_='book-intro')
            if intro_tag:
                intro = intro_tag.get_text(strip=True).replace('\n', ' ').replace('\r', '')
                return intro[:500]  # 限制简介长度
            
            return '暂无简介'
            
        except Exception as e:
            logger.error(f"获取小说简介失败: {novel_url}, 错误: {e}")
            return '获取简介失败'
    
    def crawl_category(self, category: str, category_id: str) -> List[Dict]:
        """爬取指定分类的小说"""
        logger.info(f"开始爬取 {category} 分类...")
        
        # 构造分类页面URL
        category_url = f"{self.base_url}?chn={category_id}"
        
        html = self._fetch_page(category_url)
        if not html:
            logger.error(f"无法获取 {category} 分类页面")
            return []
        
        return self._parse_novel_list(html, category)
    
    def crawl_all_categories(self) -> List[Dict]:
        """爬取所有指定分类的小说"""
        all_novels = []
        
        for category, category_id in CATEGORIES.items():
            novels = self.crawl_category(category, category_id)
            all_novels.extend(novels)
            self._random_delay(3, 6)
        
        return all_novels
    
    def save_to_csv(self, novels: List[Dict], filename: str = 'qidian_novels.csv'):
        """保存数据到CSV文件"""
        try:
            # 按分类和排名排序
            novels_sorted = sorted(novels, key=lambda x: (x['分类'], int(x['排名']) if x['排名'].isdigit() else float('inf')))
            
            # 写入CSV
            with open(filename, 'w', newline='', encoding='utf_8_sig') as csvfile:
                fieldnames = ['平台名称', '分类', '排名', '小说名', '作者', '小说简介']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                writer.writerows(novels_sorted)
            
            logger.info(f"数据已成功保存到 {filename}")
            print(f"\n爬取完成！共获取 {len(novels)} 本小说信息，已保存到 {filename}")
            
        except Exception as e:
            logger.error(f"保存CSV文件失败，错误: {e}")

def main():
    print("=" * 50)
    print("起点中文网热门小说爬虫")
    print("=" * 50)
    
    spider = QidianSpider()
    
    try:
        # 爬取所有分类
        all_novels = spider.crawl_all_categories()
        
        if not all_novels:
            print("\n未获取到任何小说信息，请检查网络连接或网站结构是否发生变化。")
            return
        
        # 保存到CSV
        spider.save_to_csv(all_novels)
        
    except KeyboardInterrupt:
        print("\n用户终止了爬取进程。")
    except Exception as e:
        logger.error(f"爬虫运行失败，错误: {e}")
        print(f"\n爬虫运行失败: {e}")

if __name__ == "__main__":
    main()
