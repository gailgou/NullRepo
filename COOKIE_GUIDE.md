# 起点中文网爬虫 - Cookie配置指南

## 为什么需要Cookie？
起点中文网有严格的反爬机制：
- 未登录状态下频繁请求会被返回202状态码
- IP地址可能被临时封锁
- 普通请求头无法绕过高级验证

通过配置浏览器Cookie，可以模拟正常用户访问，提高爬取成功率。

## 步骤1：获取Cookie

### Chrome浏览器：
1. 打开Chrome浏览器，访问 [起点中文网](https://www.qidian.com/)
2. **登录您的起点账号**（推荐使用账号登录）
3. 按 `F12` 打开开发者工具
4. 切换到 `Network` 标签页
5. 刷新页面（按 `F5`）
6. 在请求列表中找到第一个 `qidian.com` 的请求（通常是文档请求）
7. 点击该请求，查看右侧的 `Headers` 面板
8. 找到 `Request Headers` 中的 `Cookie` 字段
9. 复制整个Cookie值（从 `qidian_dian=` 开始到最后）

### Firefox浏览器：
1. 打开Firefox浏览器，访问 [起点中文网](https://www.qidian.com/)
2. 登录账号
3. 按 `F12` 打开开发者工具
4. 切换到 `网络` 标签页
5. 刷新页面
6. 找到第一个qidian.com请求
7. 右键点击该请求 -> 复制 -> 复制请求头
8. 从复制的内容中提取Cookie部分

## 步骤2：解析Cookie

复制的Cookie格式通常是这样的：
```
qidian_dian=abc123; yuqing_session=xyz456; _csrfToken=def789; ...
```

需要将其解析为Python字典格式：
```python
[
    {'name': 'qidian_dian', 'value': 'abc123', 'domain': '.qidian.com'},
    {'name': 'yuqing_session', 'value': 'xyz456', 'domain': '.qidian.com'},
    {'name': '_csrfToken', 'value': 'def789', 'domain': '.qidian.com'},
]
```

### 自动解析工具：
可以使用以下Python代码快速解析Cookie字符串：

```python
def parse_cookie_string(cookie_str):
    cookies = []
    for item in cookie_str.split(';'):
        item = item.strip()
        if '=' in item:
            name, value = item.split('=', 1)
            cookies.append({
                'name': name.strip(),
                'value': value.strip(),
                'domain': '.qidian.com'
            })
    return cookies

# 使用示例
cookie_str = "qidian_dian=abc123; yuqing_session=xyz456; _csrfToken=def789"
cookies = parse_cookie_string(cookie_str)
print(cookies)
```

## 步骤3：配置爬虫

打开 `cookie_spider.py` 文件，找到 `MANUAL_COOKIES` 配置部分：

```python
# 配置 - 请手动填写从浏览器获取的真实Cookie
self.MANUAL_COOKIES = [
    # 示例格式：请替换为您从浏览器获取的真实Cookie
    # {'name': 'qidian_dian', 'value': 'your_cookie_value', 'domain': '.qidian.com'},
    # {'name': 'yuqing_session', 'value': 'your_cookie_value', 'domain': '.qidian.com'},
    # {'name': '_csrfToken', 'value': 'your_cookie_value', 'domain': '.qidian.com'},
]
```

将您解析后的Cookie字典添加到这个列表中。

## 步骤4：运行爬虫

```bash
# 激活虚拟环境
source venv/bin/activate

# 运行Cookie版本爬虫
python cookie_spider.py
```

## 成功率提升技巧

### 1. 使用新鲜Cookie
- Cookie会过期，建议每次运行前重新获取
- 避免使用超过24小时的Cookie

### 2. 控制爬取速度
- 已内置8-15秒的随机延迟
- 不要修改为更短的延迟
- 分类间有15-20秒延迟

### 3. 账户建议
- 使用老账号比新账号更稳定
- 可以正常阅读几章小说再获取Cookie
- 避免新注册账号立即用于爬虫

### 4. IP轮换（可选）
如果仍然被封锁，可以尝试：
- 使用代理IP服务
- 使用VPN更换IP地址
- 重启路由器获取新IP

### 5. 浏览器指纹
- 保持User-Agent与浏览器一致
- 不要频繁更换User-Agent

## 常见问题

### Q: Cookie配置后仍然返回202？
A: 
- 检查Cookie是否正确
- 尝试重新登录并获取新Cookie
- 可能IP已被封锁，换个IP试试

### Q: Cookie很快过期？
A:
- 起点的Session Cookie有效期较短
- 建议每次运行前重新获取
- 不要频繁请求，减少被检测概率

### Q: 登录后获取的Cookie也不行？
A:
- 可能账号风险较高
- 尝试在浏览器正常浏览一段时间再爬取
- 考虑使用不同的浏览器或设备

## 替代方案

如果Cookie方法仍然失败，可以尝试：

### 1. 移动端API
起点移动端反爬相对宽松，可以尝试移动端接口

### 2. 代理服务
使用专业代理IP服务（如阿布云、快代理等）

### 3. 浏览器自动化
使用Selenium或Playwright完全模拟浏览器行为

### 4. 官方API
如果有条件，可以申请起点中文网的官方API权限

## 注意事项

1. **合理爬取**：不要过于频繁请求，给服务器造成压力
2. **数据用途**：仅用于学习研究，请勿用于商业用途
3. **账号安全**：不要在不信任的脚本中使用重要账号
4. **法律合规**：遵守网站的用户协议和相关法律法规

## 技术支持

如果按照本指南操作仍然遇到问题，请检查：
1. Python环境和依赖是否正确安装
2. 网络连接是否正常
3. 浏览器是否能正常访问起点中文网
4. Cookie是否完整且没有过期

---

*本指南仅供学习交流使用，请遵守网站相关规定。*