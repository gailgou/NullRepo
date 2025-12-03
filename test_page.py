import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent

url = "https://www.qidian.com/rank/yuepiao/"
headers = {
    'User-Agent': UserAgent().random,
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.8,en;q=0.5',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
}

response = requests.get(url, headers=headers)
response.encoding = 'utf-8'

# 保存页面内容到文件
with open('qidian_page.html', 'w', encoding='utf-8') as f:
    f.write(response.text)

print("页面已保存到 qidian_page.html，请查看当前页面结构")

# 尝试解析页面
soup = BeautifulSoup(response.text, 'html.parser')
print("\n页面中所有的div类名:")
div_classes = set()
for div in soup.find_all('div'):
    if 'class' in div.attrs:
        div_classes.update(div['class'])

for cls in sorted(div_classes):
    print(f"  - {cls}")