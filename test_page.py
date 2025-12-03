import requests
from bs4 import BeautifulSoup
import sys

# 测试获取页面内容
url = 'https://www.qidian.com/rank/yuepiao/?chn=1'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'Referer': 'https://www.qidian.com/',
    'Connection': 'keep-alive',
    'DNT': '1'
}

try:
    response = requests.get(url, headers=headers, timeout=10)
    response.encoding = 'utf-8'
    
    print("状态码:", response.status_code)
    print("\n页面前500字符:")
    print(response.text[:500])
    print("\n" + "="*50)
    
    # 尝试解析
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 查找可能的容器
    print("\n查找可能的容器:")
    for div in soup.find_all('div', limit=10):
        if div.get('class'):
            print(f"div class: {div.get('class')}")
    
    # 查找列表相关
    print("\n查找列表相关:")
    for ul in soup.find_all('ul', limit=10):
        if ul.get('class'):
            print(f"ul class: {ul.get('class')}")
    
    for li in soup.find_all('li', limit=10):
        if li.get('class'):
            print(f"li class: {li.get('class')}")
    
except Exception as e:
    print(f"错误: {e}")
    sys.exit(1)
