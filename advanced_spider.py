import os
import csv
import random
import time
import requests
from bs4 import BeautifulSoup
import logging
import json
from urllib.parse import urljoin

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class QidianAdvancedSpider:
    def __init__(self):
        self.session = requests.Session()
        self.novels = []
        self.categories = [
            {'name': '玄幻', 'chn': '1'},
            {'name': '科幻', 'chn': '2'}, 
            {'name': '仙侠', 'chn': '4'},
            {'name': '奇幻', 'chn': '3'}
        ]
        
        # 高级反爬配置
        self.proxies = self._load_proxies()
        self.cookies = self._load_cookies()
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:118.0) Gecko/20100101 Firefox/118.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15'
        ]
        
        # 会话初始化
        self._init_session()

    def _load_proxies(self):
        """加载代理IP列表"""
        # 这里可以从文件或API加载代理
        # 格式: {'http': 'http://proxy:port', 'https': 'https://proxy:port'}
        return []

    def _load_cookies(self):
        """加载Cookie列表"""
        # 这里可以从浏览器导出或Cookie池加载
        # 格式: [{'name': 'cookie_name', 'value': 'cookie_value', 'domain': '.qidian.com'}, ...]
        return []

    def _init_session(self):
        """初始化会话，添加通用配置"""
        self.session.headers.update({
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'DNT': '1',
            'Upgrade-Insecure-Requests': '1',
            'Referer': 'https://www.qidian.com/',
        })
        
        # 添加Cookie到会话
        for cookie in self.cookies:
            self.session.cookies.set(
                cookie['name'], 
                cookie['value'], 
                domain=cookie.get('domain', '.qidian.com'),
                path=cookie.get('path', '/')
            )

    def _get_random_headers(self):
        """生成随机请求头"""
        headers = self.session.headers.copy()
        headers['User-Agent'] = random.choice(self.user_agents)
        headers['X-Forwarded-For'] = f"{random.randint(1, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}"
        return headers

    def _get_random_proxy(self):
        """获取随机代理"""
        if self.proxies:
            return random.choice(self.proxies)
        return None

    def _random_delay(self, min_delay=5, max_delay=10):
        """随机延迟，避免被反爬"""
        delay = random.uniform(min_delay, max_delay)
        logger.info(f"等待 {delay:.2f} 秒...")
        time.sleep(delay)

    def _fetch_page(self, url, max_retries=3):
        """获取页面内容，支持重试和代理"""
        for retry in range(max_retries):
            try:
                headers = self._get_random_headers()
                proxy = self._get_random_proxy()
                
                logger.info(f"正在请求: {url}")
                if proxy:
                    logger.info(f"使用代理: {proxy['http']}")
                
                response = self.session.get(
                    url,
                    headers=headers,
                    proxies=proxy,
                    timeout=30,
                    verify=False
                )
                
                response.raise_for_status()
                
                # 检查是否是有效内容
                if len(response.content) < 1000:
                    logger.warning("返回内容过短，可能被反爬")
                    if retry < max_retries - 1:
                        self._random_delay(10, 15)
                        continue
                    return None
                
                logger.info(f"请求成功，状态码: {response.status_code}")
                return response.text
                
            except requests.exceptions.RequestException as e:
                logger.error(f"请求失败 (尝试 {retry+1}/{max_retries}): {e}")
                if retry < max_retries - 1:
                    self._random_delay(15, 20)
                    continue
        
        return None

    def _parse_novel_list(self, html, category):
        """解析小说列表页面"""
        soup = BeautifulSoup(html, 'html.parser')
        novels = []
        
        # 多种可能的选择器
        selectors = [
            'div.rank-list ul li',
            'ul.rank-list li',
            'div.book-item',
            'li.rank-item',
            'div.book-info'
        ]
        
        for selector in selectors:
            items = soup.select(selector)
            if items:
                logger.info(f"使用选择器 '{selector}' 找到 {len(items)} 个小说项")
                break
        else:
            logger.warning("未找到小说列表")
            return []
        
        for item in items[:15]:  # 只取前15本
            try:
                novel_info = self._parse_novel_item(item, category)
                if novel_info:
                    novels.append(novel_info)
                    logger.info(f"已解析: {novel_info['标题']} - {novel_info['作者']}")
            except Exception as e:
                logger.warning(f"解析小说项失败: {e}")
                continue
        
        return novels

    def _parse_novel_item(self, item, category):
        """解析单个小说信息"""
        try:
            # 查找标题和链接
            title_elem = item.find('h4', recursive=True)
            if not title_elem:
                title_elem = item.find('div', class_=lambda x: x and 'book-mid-info' in x, recursive=True)
            
            if title_elem:
                a_elem = title_elem.find('a', href=True)
            else:
                a_elem = item.find('a', href=True, recursive=True)
            
            if not a_elem:
                return None
            
            title = a_elem.get_text(strip=True)
            novel_url = urljoin('https://www.qidian.com', a_elem['href'])
            
            # 查找作者
            author = ""
            author_elem = item.find('a', class_=lambda x: x and ('writer' in x or 'author' in x), recursive=True)
            if not author_elem:
                author_elem = item.find('span', class_=lambda x: x and ('author' in x or 'writer' in x), recursive=True)
            if author_elem:
                author = author_elem.get_text(strip=True)
            
            # 查找类型
            novel_type = ""
            type_elem = item.find('a', class_='tag', recursive=True)
            if not type_elem:
                type_elem = item.find('span', class_='tag', recursive=True)
            if type_elem:
                novel_type = type_elem.get_text(strip=True)
            
            # 查找字数
            word_count = ""
            word_elem = item.find('span', string=lambda x: x and ('字' in x or '万字' in x), recursive=True)
            if word_elem:
                word_count = word_elem.get_text(strip=True)
            
            # 查找简介
            intro = ""
            intro_elem = item.find('p', class_='intro', recursive=True)
            if intro_elem:
                intro = intro_elem.get_text(strip=True)[:200]
            
            return {
                '分类': category,
                '标题': title,
                '作者': author,
                '类型': novel_type,
                '字数': word_count,
                '简介': intro,
                '链接': novel_url
            }
            
        except Exception as e:
            logger.error(f"解析小说信息失败: {e}")
            return None

    def crawl_category(self, category_name, chn):
        """爬取单个分类"""
        # 尝试不同的URL格式
        url_formats = [
            f"https://www.qidian.com/rank/yuepiao/?chn={chn}",
            f"https://www.qidian.com/rank/click/?chn={chn}",
            f"https://www.qidian.com/rank/recom/?chn={chn}",
            f"https://www.qidian.com/all?chn={chn}",
            f"https://m.qidian.com/majax/rank/list?rankId=2&chn={chn}"  # 移动端API
        ]
        
        logger.info(f"\n开始爬取 {category_name} 分类...")
        
        for i, url in enumerate(url_formats, 1):
            logger.info(f"尝试URL {i}/{len(url_formats)}: {url}")
            
            html = self._fetch_page(url)
            
            if not html:
                continue
            
            # 检查是否是API响应
            if url.endswith('.json') or 'ajax' in url:
                try:
                    data = json.loads(html)
                    novels = self._parse_api_data(data, category_name)
                except json.JSONDecodeError:
                    novels = self._parse_novel_list(html, category_name)
            else:
                novels = self._parse_novel_list(html, category_name)
            
            if novels:
                self.novels.extend(novels)
                logger.info(f"{category_name} 分类爬取完成，共获取 {len(novels)} 本小说")
                break
            else:
                logger.warning(f"URL {url} 未找到小说数据")
                self._random_delay(8, 12)
        else:
            logger.error(f"{category_name} 分类爬取失败")

    def _parse_api_data(self, data, category):
        """解析API返回的JSON数据"""
        novels = []
        try:
            # 尝试不同的API数据结构
            if isinstance(data, dict):
                # 移动端API格式
                if 'data' in data and 'list' in data['data']:
                    items = data['data']['list']
                elif 'list' in data:
                    items = data['list']
                else:
                    items = []
            else:
                items = data
            
            for item in items[:15]:
                if isinstance(item, dict):
                    novel_info = {
                        '分类': category,
                        '标题': item.get('bookName', ''),
                        '作者': item.get('authorName', ''),
                        '类型': item.get('categoryName', ''),
                        '字数': f"{item.get('wordCount', 0)//10000}万字" if item.get('wordCount') else '',
                        '简介': item.get('intro', '')[:200],
                        '链接': f"https://www.qidian.com/book/{item.get('bookId', '')}.html" if item.get('bookId') else ''
                    }
                    if novel_info['title'] and novel_info['author']:
                        novels.append(novel_info)
                        logger.info(f"已解析API数据: {novel_info['标题']} - {novel_info['作者']}")
            
        except Exception as e:
            logger.error(f"解析API数据失败: {e}")
        
        return novels

    def save_to_csv(self):
        """将小说信息保存到CSV文件"""
        if not self.novels:
            logger.warning("没有小说信息可保存")
            return
        
        # 创建data目录
        os.makedirs('data', exist_ok=True)
        filename = os.path.join('data', 'qidian_novels_advanced.csv')
        
        # 去重并排序
        seen = set()
        unique_novels = []
        for novel in self.novels:
            key = (novel['标题'], novel['作者'])
            if key not in seen:
                seen.add(key)
                unique_novels.append(novel)
        
        sorted_novels = sorted(unique_novels, key=lambda x: (x['分类'], x['标题']))
        
        fieldnames = ['分类', '标题', '作者', '类型', '字数', '简介', '链接']
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                for novel in sorted_novels:
                    # 确保所有字段都存在
                    row = {field: novel.get(field, '') for field in fieldnames}
                    writer.writerow(row)
            
            logger.info(f"小说信息已保存到 {filename}，共 {len(sorted_novels)} 条记录")
            
            # 显示保存的数据样本
            logger.info("\n数据样本:")
            for i, novel in enumerate(sorted_novels[:5], 1):
                logger.info(f"{i}. [{novel['分类']}] {novel['标题']} - {novel['作者']}")
            
        except Exception as e:
            logger.error(f"保存CSV文件失败: {e}")

    def run(self):
        """运行爬虫"""
        logger.info("起点中文网小说爬虫 (高级版本)")
        logger.info("=" * 40)
        logger.info("特性: 多URL尝试、代理支持、Cookie支持、智能解析")
        logger.info("=" * 40)
        
        try:
            for category in self.categories:
                self.crawl_category(category['name'], category['chn'])
                self._random_delay(10, 15)
            
            if self.novels:
                self.save_to_csv()
                logger.info("\n爬取完成！")
            else:
                logger.info("\n未获取到任何小说信息")
                logger.info("\n建议增强方案:")
                logger.info("1. 添加代理IP到 _load_proxies() 方法")
                logger.info("2. 从浏览器导出Cookie添加到 _load_cookies() 方法")
                logger.info("3. 增加更长的延迟时间")
                logger.info("4. 使用VPN更换IP地址")
                logger.info("5. 考虑使用付费代理服务")
                
        except Exception as e:
            logger.error(f"爬虫运行失败: {e}")
            raise
        
        finally:
            self.session.close()
            logger.info("会话已关闭")

if __name__ == "__main__":
    # 禁用SSL警告
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    try:
        spider = QidianAdvancedSpider()
        spider.run()
    except Exception as e:
        logger.error(f"程序执行失败: {e}")