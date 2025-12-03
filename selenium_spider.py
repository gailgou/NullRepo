import os
import csv
import random
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class QidianSeleniumSpider:
    def __init__(self):
        self.driver = self._init_driver()
        self.novels = []
        self.categories = [
            {'name': '玄幻', 'chn': '1'},
            {'name': '科幻', 'chn': '2'}, 
            {'name': '仙侠', 'chn': '4'},
            {'name': '奇幻', 'chn': '3'}
        ]

    def _init_driver(self):
        """初始化Chrome浏览器"""
        chrome_options = Options()
        chrome_options.add_argument('--headless')  # 无头模式
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument(f'user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{random.randint(90, 120)}.0.0.0 Safari/537.36')
        
        try:
            driver = webdriver.Chrome(options=chrome_options)
            driver.set_page_load_timeout(30)
            return driver
        except Exception as e:
            logger.error(f"无法初始化Chrome浏览器: {e}")
            raise

    def _random_delay(self):
        """随机延迟，避免被反爬"""
        delay = random.uniform(3, 6)
        logger.info(f"等待 {delay:.2f} 秒...")
        time.sleep(delay)

    def _parse_novel_item(self, item, category):
        """解析单个小说信息"""
        try:
            # 查找小说标题和链接
            title_elem = item.find_element(By.CSS_SELECTOR, 'h4 a')
            if not title_elem:
                title_elem = item.find_element(By.CSS_SELECTOR, '.book-mid-info h4 a')
            
            title = title_elem.text.strip()
            novel_url = title_elem.get_attribute('href')
            
            # 查找作者
            author_elem = item.find_element(By.CSS_SELECTOR, 'a.writer')
            if not author_elem:
                author_elem = item.find_element(By.CSS_SELECTOR, '.book-mid-info .author a')
            author = author_elem.text.strip()
            
            # 查找类型
            type_elem = item.find_element(By.CSS_SELECTOR, 'a.tag')
            if not type_elem:
                type_elem = item.find_element(By.CSS_SELECTOR, '.book-mid-info .tag a')
            novel_type = type_elem.text.strip()
            
            # 查找字数
            word_count = ""
            try:
                word_count_elem = item.find_element(By.CSS_SELECTOR, 'span.update span:nth-child(2)')
                word_count = word_count_elem.text.strip()
            except NoSuchElementException:
                pass
            
            # 查找简介
            intro = ""
            try:
                intro_elem = item.find_element(By.CSS_SELECTOR, 'p.intro')
                intro = intro_elem.text.strip()[:200]  # 只取前200字
            except NoSuchElementException:
                pass
            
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

    def _parse_detail_page(self, novel_url):
        """解析小说详情页，获取更完整的信息"""
        try:
            self.driver.get(novel_url)
            self._random_delay()
            
            # 等待页面加载
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div.book-info'))
            )
            
            # 获取完整简介
            full_intro = ""
            try:
                intro_elem = self.driver.find_element(By.CSS_SELECTOR, 'div.book-intro p')
                full_intro = intro_elem.text.strip()
            except NoSuchElementException:
                pass
            
            return {'简介': full_intro[:500]}
            
        except Exception as e:
            logger.warning(f"解析详情页失败 {novel_url}: {e}")
            return {}

    def crawl_category(self, category_name, chn):
        """爬取单个分类的小说列表"""
        url = f"https://www.qidian.com/rank/yuepiao/?chn={chn}"
        logger.info(f"\n开始爬取 {category_name} 分类...")
        logger.info(f"URL: {url}")
        
        try:
            self.driver.get(url)
            self._random_delay()
            
            # 等待页面加载
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div.rank-list ul'))
            )
            
            # 查找小说列表
            try:
                novel_list = self.driver.find_elements(By.CSS_SELECTOR, 'div.rank-list ul li')
            except NoSuchElementException:
                novel_list = self.driver.find_elements(By.CSS_SELECTOR, 'ul.rank-list li')
            
            if not novel_list:
                logger.error(f"未找到 {category_name} 分类的小说列表")
                return
            
            logger.info(f"找到 {len(novel_list)} 本小说")
            
            # 解析每本小说
            for item in novel_list[:10]:  # 只取前10本
                novel_info = self._parse_novel_item(item, category_name)
                if novel_info:
                    # 尝试获取详情页信息
                    detail_info = self._parse_detail_page(novel_info['链接'])
                    novel_info.update(detail_info)
                    self.novels.append(novel_info)
                    logger.info(f"已爬取: {novel_info['标题']} - {novel_info['作者']}")
                
                self._random_delay()
            
            logger.info(f"{category_name} 分类爬取完成，共获取 {len([n for n in self.novels if n['分类'] == category_name])} 本小说")
            
        except TimeoutException:
            logger.error(f"{category_name} 分类页面加载超时")
        except Exception as e:
            logger.error(f"爬取 {category_name} 分类失败: {e}")

    def save_to_csv(self):
        """将小说信息保存到CSV文件"""
        if not self.novels:
            logger.warning("没有小说信息可保存")
            return
        
        # 创建data目录
        os.makedirs('data', exist_ok=True)
        filename = os.path.join('data', 'qidian_novels.csv')
        
        # 按分类和标题排序
        sorted_novels = sorted(self.novels, key=lambda x: (x['分类'], x['标题']))
        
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
            
        except Exception as e:
            logger.error(f"保存CSV文件失败: {e}")

    def run(self):
        """运行爬虫"""
        logger.info("起点中文网小说爬虫 (Selenium版本)")
        logger.info("=" * 40)
        
        try:
            for category in self.categories:
                self.crawl_category(category['name'], category['chn'])
            
            if self.novels:
                self.save_to_csv()
                logger.info("\n爬取完成！")
            else:
                logger.info("\n未获取到任何小说信息")
                logger.info("\n可能的原因:")
                logger.info("1. 网站反爬机制升级")
                logger.info("2. IP地址被封锁")
                logger.info("3. 网站结构发生变化")
                logger.info("\n建议解决方案:")
                logger.info("- 使用代理IP")
                logger.info("- 增加更长的延迟")
                logger.info("- 使用Cookie池")
                logger.info("- 考虑使用VPN")
                
        except Exception as e:
            logger.error(f"爬虫运行失败: {e}")
            raise
        
        finally:
            self.driver.quit()
            logger.info("浏览器已关闭")

if __name__ == "__main__":
    try:
        spider = QidianSeleniumSpider()
        spider.run()
    except Exception as e:
        logger.error(f"程序执行失败: {e}")