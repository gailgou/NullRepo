import requests
from bs4 import BeautifulSoup
import time
import random
import csv
import logging
from typing import List, Dict, Optional

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# 小说分类映射 - 使用实际可访问的URL
CATEGORIES = {
    '玄幻': 'https://www.qidian.com/rank/yuepiao/?chn=1',
    '科幻': 'https://www.qidian.com/rank/yuepiao/?chn=2',
    '仙侠': 'https://www.qidian.com/rank/yuepiao/?chn=4',
    '奇幻': 'https://www.qidian.com/rank/yuepiao/?chn=3'
}

# 常用User-Agent列表
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15'
]

def get_headers() -> Dict[str, str]:
    """生成随机请求头"""
    return {
        'User-Agent': random.choice(USER_AGENTS),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'Referer': 'https://www.qidian.com/',
        'Connection': 'keep-alive',
        'DNT': '1'
    }

def random_delay(min_delay: float = 1, max_delay: float = 3):
    """随机延迟"""
    delay = random.uniform(min_delay, max_delay)
    time.sleep(delay)

def fetch_page(url: str) -> Optional[str]:
    """获取页面内容"""
    try:
        headers = get_headers()
        response = requests.get(url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            response.encoding = 'utf-8'
            return response.text
        else:
            logger.error(f"请求失败，状态码: {response.status_code}")
            return None
            
    except requests.RequestException as e:
        logger.error(f"请求异常: {e}")
        return None

def parse_novel_list(html: str, category: str) -> List[Dict]:
    """解析小说列表"""
    novels = []
    try:
        soup = BeautifulSoup(html, 'html.parser')
        
        # 尝试多种可能的容器选择器
        selectors = [
            'div.rank-list',
            'ul.rank-list',
            'div.book-list',
            'ul.book-list',
            'div.rank-content',
            'div.main-content'
        ]
        
        container = None
        for selector in selectors:
            container = soup.select_one(selector)
            if container:
                logger.info(f"找到容器: {selector}")
                break
        
        if not container:
            logger.error("未找到小说列表容器")
            return novels
        
        # 查找小说项
        item_selectors = [
            'li.rank-item',
            'div.book-item',
            'li.book-item',
            'div.rank-item'
        ]
        
        items = []
        for selector in item_selectors:
            items = container.select(selector)
            if items:
                logger.info(f"找到 {len(items)} 个小说项，选择器: {selector}")
                break
        
        if not items:
            logger.error("未找到小说项")
            return novels
        
        # 解析每个小说项
        for idx, item in enumerate(items, start=1):
            try:
                novel = {
                    '平台名称': '起点中文网',
                    '分类': category,
                    '排名': str(idx),
                    '小说名': '未知',
                    '作者': '未知',
                    '小说简介': '暂无简介'
                }
                
                # 提取排名
                rank_selectors = [
                    'div.rank-num',
                    'span.rank',
                    'em.rank',
                    'div.num'
                ]
                for selector in rank_selectors:
                    rank_tag = item.select_one(selector)
                    if rank_tag and rank_tag.get_text(strip=True):
                        novel['排名'] = rank_tag.get_text(strip=True)
                        break
                
                # 提取小说名和链接
                name_selectors = [
                    'a.name',
                    'h2 a',
                    'h3 a',
                    'div.book-name a'
                ]
                for selector in name_selectors:
                    name_tag = item.select_one(selector)
                    if name_tag and name_tag.get_text(strip=True):
                        novel['小说名'] = name_tag.get_text(strip=True)
                        break
                
                # 提取作者
                author_selectors = [
                    'a.author',
                    'span.author',
                    'div.author a',
                    'p.author'
                ]
                for selector in author_selectors:
                    author_tag = item.select_one(selector)
                    if author_tag and author_tag.get_text(strip=True):
                        novel['作者'] = author_tag.get_text(strip=True)
                        break
                
                novels.append(novel)
                logger.info(f"解析小说: {novel['分类']} 第{novel['排名']}名 - {novel['小说名']}")
                
            except Exception as e:
                logger.error(f"解析第{idx}个小说项失败: {e}")
                continue
        
    except Exception as e:
        logger.error(f"解析页面失败: {e}")
    
    return novels

def save_to_csv(novels: List[Dict], filename: str = 'qidian_novels.csv'):
    """保存到CSV"""
    try:
        # 按分类和排名排序
        novels_sorted = sorted(novels, key=lambda x: (x['分类'], int(x['排名']) if x['排名'].isdigit() else float('inf')))
        
        with open(filename, 'w', newline='', encoding='utf_8_sig') as csvfile:
            fieldnames = ['平台名称', '分类', '排名', '小说名', '作者', '小说简介']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            writer.writerows(novels_sorted)
        
        logger.info(f"数据已保存到 {filename}")
        print(f"\n共获取 {len(novels)} 本小说信息")
        
    except Exception as e:
        logger.error(f"保存CSV失败: {e}")

def main():
    print("起点中文网小说爬虫")
    print("="*30)
    
    all_novels = []
    
    for category, url in CATEGORIES.items():
        logger.info(f"\n开始爬取 {category} 分类...")
        logger.info(f"URL: {url}")
        
        html = fetch_page(url)
        if not html:
            logger.error(f"无法获取 {category} 分类页面")
            random_delay(2, 3)
            continue
        
        # 检查页面内容
        if len(html) < 1000:
            logger.warning(f"页面内容过短，可能被反爬机制拦截")
            logger.info(f"内容预览: {html[:200]}...")
        
        novels = parse_novel_list(html, category)
        all_novels.extend(novels)
        
        random_delay(3, 5)
    
    if all_novels:
        save_to_csv(all_novels)
    else:
        print("\n未获取到任何小说信息")
        print("\n可能的原因:")
        print("1. 网站反爬机制升级")
        print("2. IP地址被封锁")
        print("3. 网站结构发生变化")
        print("\n建议解决方案:")
        print("- 使用代理IP")
        print("- 增加更长的延迟")
        print("- 使用Cookie池")
        print("- 考虑使用selenium等工具模拟浏览器")

if __name__ == "__main__":
    main()
