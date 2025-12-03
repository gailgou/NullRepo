import requests
from bs4 import BeautifulSoup
import time
import random

# 测试不同的分类ID
CATEGORIES_TO_TEST = {
    '玄幻': ['1', '1_1', 'xuannhuan'],
    '科幻': ['2', '2_1', 'kehuan'],
    '仙侠': ['4', '4_1', 'xianxia'],
    '奇幻': ['3', '3_1', 'qihuan']
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'Referer': 'https://www.qidian.com/',
    'Connection': 'keep-alive',
    'DNT': '1'
}

try:
    # 先尝试访问主页获取正常的会话
    print("正在访问主页...")
    response = requests.get('https://www.qidian.com/', headers=headers, timeout=10)
    if response.status_code == 200:
        print("主页访问成功")
    else:
        print(f"主页访问失败，状态码: {response.status_code}")
    
    time.sleep(2)
    
    # 测试不同的分类URL格式
    for category_name, ids in CATEGORIES_TO_TEST.items():
        print(f"\n测试 {category_name} 分类...")
        
        for category_id in ids:
            # 尝试不同的URL格式
            url_formats = [
                f'https://www.qidian.com/rank/yuepiao/?chn={category_id}',
                f'https://www.qidian.com/rank/yuepiao/{category_id}/',
                f'https://www.qidian.com/category/{category_id}/'
            ]
            
            for url in url_formats:
                try:
                    print(f"  尝试: {url}")
                    response = requests.get(url, headers=headers, timeout=10)
                    
                    if response.status_code == 200:
                        content_length = len(response.text)
                        print(f"  ✓ 成功，内容长度: {content_length}")
                        
                        if content_length > 1000:
                            # 检查是否包含小说相关内容
                            if '小说' in response.text or '作者' in response.text:
                                print(f"  ✓ 包含小说内容")
                                
                                # 尝试解析
                                soup = BeautifulSoup(response.text, 'html.parser')
                                
                                # 查找可能的小说标题
                                titles = soup.find_all(['h2', 'h3', 'a'], text=True, limit=5)
                                if titles:
                                    print("  找到的可能标题:")
                                    for title in titles:
                                        if len(title.get_text().strip()) > 2:
                                            print(f"    - {title.get_text().strip()}")
                        break
                        
                    else:
                        print(f"  ✗ 失败，状态码: {response.status_code}")
                        
                except Exception as e:
                    print(f"  ✗ 错误: {e}")
            
            time.sleep(random.uniform(1, 2))
            
        print("-"*30)
            
except Exception as e:
    print(f"全局错误: {e}")
