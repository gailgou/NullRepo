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

class QidianCookieSpider:
    def __init__(self):
        self.session = requests.Session()
        self.novels = []
        self.categories = [
            {'name': '玄幻', 'chn': '1'},
            {'name': '科幻', 'chn': '2'}, 
            {'name': '仙侠', 'chn': '4'},
            {'name': '奇幻', 'chn': '3'}
        ]
        
        # 配置 - 请手动填写从浏览器获取的Cookie
        self.MANUAL_COOKIES = [
            # 示例格式：请替换为您从浏览器获取的真实Cookie
            # {'name': 'qidian_dian', 'value': 'your_cookie_value', 'domain': '.qidian.com'},
            # {'name': 'yuqing_session', 'value': 'your_cookie_value', 'domain': '.qidian.com'},
            # {'name': '_csrfToken', 'value': 'your_cookie_value', 'domain': '.qidian.com'},
        ]
        
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        ]
        
        # 会话初始化
        self._init_session()

    def _init_session(self):
        """初始化会话，添加Cookie和请求头"""
        self.session.headers.update({
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'DNT': '1',
            'Upgrade-Insecure-Requests': '1',
            'Referer': 'https://www.qidian.com/',
            'Host': 'www.qidian.com',
            'User-Agent': random.choice(self.user_agents)
        })
        
        # 添加手动配置的Cookie
        for cookie in self.MANUAL_COOKIES:
            self.session.cookies.set(
                cookie['name'], 
                cookie['value'], 
                domain=cookie.get('domain', '.qidian.com'),
                path=cookie.get('path', '/')
            )

    def _random_delay(self, min_delay=8, max_delay=15):
        """随机延迟"""
        delay = random.uniform(min_delay, max_delay)
        logger.info(f"等待 {delay:.2f} 秒...")
        time.sleep(delay)

    def _fetch_page(self, url, max_retries=2):
        """获取页面内容"""
        for retry in range(max_retries):
            try:
                logger.info(f"正在请求: {url}")
                
                response = self.session.get(
                    url,
                    timeout=30,
                    verify=False
                )
                
                logger.info(f"状态码: {response.status_code}")
                
                if response.status_code == 202:
                    logger.warning("被反爬机制拦截 (202)")
                    if retry < max_retries - 1:
                        self._random_delay(20, 30)
                        continue
                    return None
                
                response.raise_for_status()
                
                # 检查内容长度
                content_length = len(response.content)
                logger.info(f"内容长度: {content_length} 字节")
                
                if content_length < 5000:
                    logger.warning("内容过短，可能被反爬")
                    return None
                
                return response.text
                
            except requests.exceptions.RequestException as e:
                logger.error(f"请求失败 (尝试 {retry+1}/{max_retries}): {e}")
                if retry < max_retries - 1:
                    self._random_delay(15, 20)
                    continue
        
        return None

    def _parse_novel_list(self, html, category):
        """解析小说列表"""
        soup = BeautifulSoup(html, 'html.parser')
        novels = []
        
        logger.info("开始解析页面内容...")
        
        # 打印页面结构信息用于调试
        if logger.isEnabledFor(logging.DEBUG):
            logger.debug(f"页面标题: {soup.title.string if soup.title else '无标题'}")
            logger.debug(f"主要容器数量: {len(soup.find_all(['div', 'ul', 'li']))}")
        
        # 尝试多种选择器
        selectors = [
            'div.rank-list ul li',
            'ul.rank-list li',
            'div.book-item',
            'li.rank-item',
            'div.book-info',
            'div.main-text-wrap'  # 移动端容器
        ]
        
        for selector in selectors:
            items = soup.select(selector)
            if items:
                logger.info(f"使用选择器 '{selector}' 找到 {len(items)} 个项目")
                break
        else:
            logger.warning("未找到小说列表容器")
            # 保存页面内容用于调试
            self._save_debug_html(html, category)
            return []
        
        for item in items[:10]:
            try:
                novel_info = self._parse_novel_item(item, category)
                if novel_info:
                    novels.append(novel_info)
                    logger.info(f"已解析: {novel_info['标题']}")
            except Exception as e:
                logger.warning(f"解析项目失败: {e}")
                continue
        
        return novels

    def _parse_novel_item(self, item, category):
        """解析单个小说"""
        try:
            # 查找标题链接
            a_elem = item.find('a', href=True)
            if not a_elem:
                return None
            
            title = a_elem.get_text(strip=True)
            if not title or len(title) < 2:
                return None
            
            href = a_elem['href']
            if not href.startswith('http'):
                href = urljoin('https://www.qidian.com', href)
            
            # 查找作者
            author = ""
            author_elems = item.find_all(['a', 'span'], text=True)
            for elem in author_elems:
                text = elem.get_text(strip=True)
                if text and len(text) <= 8 and text not in title:
                    author = text
                    break
            
            # 查找类型
            novel_type = ""
            type_elems = item.find_all(['a', 'span'], class_=lambda x: x and ('tag' in x or 'type' in x))
            if type_elems:
                novel_type = type_elems[0].get_text(strip=True)
            
            return {
                '分类': category,
                '标题': title,
                '作者': author,
                '类型': novel_type,
                '字数': '',
                '简介': '',
                '链接': href
            }
            
        except Exception as e:
            logger.error(f"解析小说失败: {e}")
            return None

    def _save_debug_html(self, html, category):
        """保存调试HTML"""
        os.makedirs('debug', exist_ok=True)
        filename = os.path.join('debug', f'{category}_{int(time.time())}.html')
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html[:10000] + '\n<!-- ... 内容被截断 ... -->')
            logger.info(f"调试页面已保存到: {filename}")
        except Exception as e:
            logger.error(f"保存调试页面失败: {e}")

    def crawl_category(self, category_name, chn):
        """爬取单个分类"""
        urls = [
            f"https://www.qidian.com/rank/yuepiao/?chn={chn}",
            f"https://www.qidian.com/all?chn={chn}&orderId=3",  # 最新更新
            f"https://www.qidian.com/all?chn={chn}&orderId=1",  # 点击人气
            f"https://m.qidian.com/all?chn={chn}"  # 移动端
        ]
        
        logger.info(f"\n{'='*60}")
        logger.info(f"开始爬取 {category_name} 分类")
        logger.info(f"{'='*60}")
        
        for url in urls:
            logger.info(f"\n尝试: {url}")
            
            html = self._fetch_page(url)
            
            if html:
                novels = self._parse_novel_list(html, category_name)
                if novels:
                    self.novels.extend(novels)
                    logger.info(f"成功获取 {len(novels)} 本小说")
                    break
                else:
                    logger.warning("页面无小说数据")
            else:
                logger.warning("无法获取页面")
            
            self._random_delay(10, 15)
        else:
            logger.error(f"{category_name} 分类爬取失败")

    def save_to_csv(self):
        """保存到CSV"""
        if not self.novels:
            logger.warning("没有数据可保存")
            return
        
        os.makedirs('data', exist_ok=True)
        filename = os.path.join('data', 'qidian_novels_cookie.csv')
        
        # 去重
        seen = set()
        unique_novels = []
        for novel in self.novels:
            key = (novel['标题'], novel['链接'])
            if key not in seen:
                seen.add(key)
                unique_novels.append(novel)
        
        fieldnames = ['分类', '标题', '作者', '类型', '字数', '简介', '链接']
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                for novel in unique_novels:
                    writer.writerow(novel)
            
            logger.info(f"\n{'='*60}")
            logger.info(f"数据已保存到: {filename}")
            logger.info(f"共 {len(unique_novels)} 条记录")
            logger.info(f"{'='*60}")
            
            # 显示样本
            logger.info("\n数据样本:")
            for i, novel in enumerate(unique_novels[:5], 1):
                logger.info(f"{i}. [{novel['分类']}] {novel['标题']} - {novel['作者']}")
            
        except Exception as e:
            logger.error(f"保存失败: {e}")

    def run(self):
        """运行爬虫"""
        logger.info("起点中文网小说爬虫 (Cookie版本)")
        logger.info("=" * 60)
        
        # 检查Cookie配置
        if not self.MANUAL_COOKIES:
            logger.warning("⚠️ 警告: 未配置Cookie，爬取可能失败")
            logger.info("请按照README.md的说明获取并配置Cookie")
        else:
            logger.info(f"✅ Cookie已配置: {len(self.MANUAL_COOKIES)} 个")
        
        logger.info("=" * 60)
        
        try:
            for category in self.categories:
                self.crawl_category(category['name'], category['chn'])
                self._random_delay(15, 20)
            
            self.save_to_csv()
            
            if self.novels:
                logger.info("\n🎉 爬取成功！")
            else:
                logger.info("\n❌ 未获取到数据")
                logger.info("\n📖 解决指南:")
                logger.info("1. 从浏览器登录起点中文网")
                logger.info("2. 打开开发者工具(F12) -> Network -> 刷新页面")
                logger.info("3. 找到qidian.com的请求，复制Request Headers中的Cookie")
                logger.info("4. 将Cookie格式化为字典，添加到MANUAL_COOKIES列表")
                logger.info("5. 增加延迟时间，避免被快速识别")
                
        except Exception as e:
            logger.error(f"运行失败: {e}")
            raise
        finally:
            self.session.close()

if __name__ == "__main__":
    # 禁用SSL警告
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    try:
        spider = QidianCookieSpider()
        spider.run()
    except KeyboardInterrupt:
        logger.info("\n用户中断程序")
    except Exception as e:
        logger.error(f"程序错误: {e}")