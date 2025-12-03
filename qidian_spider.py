import time
import random
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException, NoSuchElementException
from fake_useragent import UserAgent
from selenium_stealth import stealth

# 配置项
BASE_URL = "https://www.qidian.com/rank/yuepiao/"
CATEGORIES = {
    "玄幻": "1",
    "科幻": "21",
    "仙侠": "2",
    "奇幻": "3"
}
RANDOM_DELAY_RANGE = (3, 8)
PAGE_LOAD_TIMEOUT = 30
WAIT_FOR_ELEMENT_TIMEOUT = 20
MAX_RETRIES = 3

def init_webdriver():
    """连接到远程调试模式的Chrome浏览器，彻底绕过selenium检测"""
    options = webdriver.ChromeOptions()
    options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    
    try:
        driver = webdriver.Chrome(options=options)
        
        print("已成功连接到远程Chrome浏览器")
        print(f"当前浏览器标题: {driver.title}")
        return driver
    except Exception as e:
        print(f"连接远程浏览器失败，请先启动Chrome调试模式: {str(e)}")
        print("请先运行: sh start_chrome.sh")
        return None

def fetch_page(driver, category, cat_id):
    """获取指定分类的月票榜页面，直接访问分类URL避免点击反爬"""
    print(f"正在爬取【{category}】分类...")
    
    try:
        # 直接访问对应分类的月票榜页面，避免点击分类标签
        category_url = f"https://www.qidian.com/rank/yuepiao/{cat_id}/"
        print(f"正在访问: {category_url}")
        driver.get(category_url)
        
        # 增加固定等待时间，确保页面完全加载
        time.sleep(10)
        
        # 输出当前页面信息用于调试
        print(f"当前页面标题: {driver.title}")
        print(f"当前页面URL: {driver.current_url}")
        
        # 检查是否需要Cloudflare验证
        if "Just a moment" in driver.title or "Cloudflare" in driver.page_source:
            print("检测到Cloudflare验证，请手动完成浏览器中的人机验证...")
            input("完成验证后按回车键继续...")
            time.sleep(5)
        
        # 等待页面完全加载
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        # 尝试查找榜单元素，使用更多可能的选择器
        rank_selectors = [
            '.rank-item', '.novel-item', '.book-item', 
            '.rank-list li', '.book-list li', '.item',
            '.g_book_list li', '.rank-view-list li',
            'li[data-rid]', '.book-info'
        ]
        
        novels_found = False
        for selector in rank_selectors:
            try:
                elements = WebDriverWait(driver, 20).until(
                    EC.presence_of_all_elements_located((By.CSS_SELECTOR, selector))
                )
                if len(elements) > 0:
                    print(f"找到榜单元素: {selector}，共 {len(elements)} 个小说")
                    novels_found = True
                    break
            except:
                continue
        
        if not novels_found:
            print(f"未找到【{category}】分类的榜单内容，保存调试页面")
            with open(f'qidian_{category}_debug.html', 'w', encoding='utf-8') as f:
                f.write(driver.page_source)
            return driver.page_source
        
        # 滚动页面加载更多内容，模拟人类滚动速度
        for i in range(5):
            driver.execute_script(f"window.scrollTo(0, document.body.scrollHeight * {i/5});")
            time.sleep(2)
        
        return driver.page_source
        
    except Exception as e:
        print(f"获取【{category}】页面出错: {str(e)}")
        return driver.page_source if driver else None

def parse_novel_list(html, category):
    """解析小说列表页面，提取小说信息，适配起点中文网真实页面结构"""
    soup = BeautifulSoup(html, 'html.parser')
    novels = []
    
    # 优先使用起点月票榜官方选择器
    rank_items = soup.select('.rank-view-list li')
    if not rank_items:
        rank_items = soup.select('.rank-list li.rank-item')
    
    if not rank_items:
        print("未能找到榜单内容，页面结构可能已更改")
        return novels
    
    print(f"找到 {len(rank_items)} 个小说条目，开始解析...")
    
    # 解析每个小说项目
    for index, item in enumerate(rank_items[:20], 1):
        try:
            # 查找小说信息主容器
            book_info = item.find('div', class_='book-mid-info')
            if not book_info:
                continue
            
            # 提取小说名称（调整优先级，优先查找title属性的a标签）
            title_tag = None
            # 方式1: 查找包含title属性的a标签（小说链接通常带有title属性）
            title_tag = book_info.find('a', title=True)
            # 方式2: 官方h4结构
            if not title_tag and book_info.find('h4'):
                title_tag = book_info.find('h4').find('a') or book_info.find('h4')
            # 方式3: 直接查找title或name类
            if not title_tag:
                title_tag = book_info.find('a', class_='title') or book_info.find('a', class_='name')
            # 方式4: 查找所有a标签中的第一个（保底方案）
            if not title_tag:
                all_links = book_info.find_all('a')
                if all_links:
                    title_tag = all_links[0]
            
            novel_name = title_tag.get_text(strip=True) if title_tag else f"未知小说_{index}"
            
            # 提取作者
            author_tag = book_info.find('p', class_='author').find('a') if book_info.find('p', class_='author') else None
            author = author_tag.get_text(strip=True) if author_tag else "未知"
            
            # 提取简介
            intro_tag = book_info.find('p', class_='intro')
            intro = intro_tag.get_text(strip=True).replace('\r\n', ' ').replace('\n', ' ') if intro_tag else "暂无简介"
            
            # 提取排名（如果有官方排名）
            rank_tag = item.find('div', class_='num')
            rank = rank_tag.get_text(strip=True) if rank_tag else str(index)
            
            novels.append({
                '平台名称': '起点中文网',
                '分类': category,
                '排名': rank,
                '小说名': novel_name,
                '作者': author,
                '小说简介': intro
            })
            print(f"已解析第 {rank} 本小说: {novel_name} - {author}")
        except Exception as e:
            print(f"解析第 {index} 本小说时出错: {str(e)}")
            continue
    
    return novels

def main():
    """主函数"""
    all_novels = []
    
    print("开始爬取起点中文网月票榜小说数据...")
    
    # 初始化浏览器驱动
    driver = init_webdriver()
    if not driver:
        print("无法初始化浏览器驱动，爬取终止")
        return
    
    try:
        first_run = True
        for category, cat_id in CATEGORIES.items():
            print(f"\n正在爬取【{category}】分类...")
            
            html = fetch_page(driver, category, cat_id)
            if not html:
                print(f"获取【{category}】分类页面失败，跳过该分类")
                continue
                
            novels = parse_novel_list(html, category)
            all_novels.extend(novels)
            print(f"成功爬取【{category}】分类 {len(novels)} 本小说")
            
            # 爬取完一个分类后增加延迟
            time.sleep(random.uniform(3, 6))
        
        if all_novels:
            # 转换为DataFrame并按分类和排名排序
            df = pd.DataFrame(all_novels)
            df['排名'] = pd.to_numeric(df['排名'], errors='coerce')
            df = df.sort_values(by=['分类', '排名'], ascending=[True, True])
            
            # 保存为CSV文件
            csv_filename = '起点中文网热门小说榜单.csv'
            try:
                df.to_csv(csv_filename, index=False, encoding='utf_8_sig')
                print(f"\n爬取完成！共获取 {len(all_novels)} 本小说数据，已保存到文件: {csv_filename}")
            except Exception as e:
                print(f"保存CSV文件失败: {str(e)}")
        else:
            print("\n未爬取到任何小说数据，请检查页面结构是否发生变化")
            
    finally:
        # 关闭浏览器
        driver.quit()
        print("\n浏览器已关闭")

if __name__ == "__main__":
    main()