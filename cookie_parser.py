#!/usr/bin/env python3
"""Cookie解析工具 - 将浏览器Cookie字符串转换为爬虫可用的格式"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox

class CookieParserApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cookie解析工具 - 起点中文网爬虫")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # 创建主框架
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # 标题
        title_label = ttk.Label(main_frame, text="🍪 Cookie解析工具", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        # 说明文本
        instruction_text = """将从浏览器复制的Cookie字符串粘贴到下方输入框，
工具会自动将其转换为爬虫所需的Python字典格式。

💡 使用步骤：
1. 打开浏览器登录起点中文网
2. F12 -> Network -> 刷新页面
3. 复制Request Headers中的Cookie值
4. 手动粘贴到下方输入框
5. 复制转换后的结果到cookie_spider.py中"""
        
        instruction_label = ttk.Label(main_frame, text=instruction_text, 
                                     font=('Arial', 10), justify=tk.LEFT)
        instruction_label.grid(row=1, column=0, columnspan=2, pady=(0, 10), sticky=tk.W)
        
        # 输入区域
        input_label = ttk.Label(main_frame, text="📋 原始Cookie字符串:", 
                               font=('Arial', 11, 'bold'))
        input_label.grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        
        self.input_text = scrolledtext.ScrolledText(main_frame, width=60, height=8, 
                                                  font=('Courier', 10))
        self.input_text.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        self.parse_btn = ttk.Button(button_frame, text="🔄 解析Cookie", 
                                   command=self.parse_cookie)
        self.parse_btn.pack(side=tk.LEFT, padx=5)
        
        self.clear_btn = ttk.Button(button_frame, text="🧹 清空", 
                                   command=self.clear_all)
        self.clear_btn.pack(side=tk.LEFT, padx=5)
        
        # 输出区域
        output_label = ttk.Label(main_frame, text="✨ 转换后的Python格式:", 
                                font=('Arial', 11, 'bold'))
        output_label.grid(row=5, column=0, sticky=tk.W, pady=(0, 5))
        
        self.output_text = scrolledtext.ScrolledText(main_frame, width=60, height=12, 
                                                   font=('Courier', 10))
        self.output_text.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.copy_btn = ttk.Button(main_frame, text="📋 复制结果", 
                                  command=self.copy_to_clipboard)
        self.copy_btn.grid(row=7, column=0, columnspan=2, pady=(0, 10))
        
        # 状态标签
        self.status_var = tk.StringVar(value="准备就绪")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, 
                                font=('Arial', 9))
        status_label.grid(row=8, column=0, columnspan=2)
        
        # 绑定快捷键
        self.root.bind('<Control-Return>', lambda e: self.parse_cookie())
        self.root.bind('<Escape>', lambda e: self.clear_all())
        
        # 显示欢迎信息
        self.show_welcome()
    
    def show_welcome(self):
        """显示欢迎信息"""
        welcome_text = "欢迎使用Cookie解析工具！\n\n请按照以下步骤操作：\n1. 打开浏览器访问起点中文网并登录\n2. 按F12打开开发者工具，切换到Network标签\n3. 刷新页面，找到第一个请求（通常是当前页面）\n4. 在Headers中找到Cookie字段，复制其值\n5. 粘贴到输入框，点击'解析Cookie'按钮"
        messagebox.showinfo("欢迎", welcome_text)
    
    def parse_cookie(self):
        """解析Cookie字符串"""
        cookie_str = self.input_text.get(1.0, tk.END).strip()
        
        if not cookie_str:
            messagebox.showwarning("警告", "请先输入Cookie字符串")
            return
        
        try:
            cookies = self._parse_cookie_string(cookie_str)
            python_code = self._generate_python_code(cookies)
            
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(1.0, python_code)
            
            self.status_var.set(f"成功解析 {len(cookies)} 个Cookie")
            messagebox.showinfo("成功", f"已成功解析 {len(cookies)} 个Cookie！")
            
        except Exception as e:
            messagebox.showerror("错误", f"解析失败: {str(e)}")
            self.status_var.set("解析失败")
    
    def _parse_cookie_string(self, cookie_str):
        """解析Cookie字符串为字典列表"""
        cookies = []
        
        # 处理不同的分隔符
        cookie_str = cookie_str.replace('\r\n', '; ').replace('\n', '; ')
        
        for item in cookie_str.split(';'):
            item = item.strip()
            if not item:
                continue
                
            if '=' in item:
                name, value = item.split('=', 1)
                name = name.strip()
                value = value.strip()
                
                # 跳过空值和可能的安全相关字段
                if name and value and not name.startswith('__'):
                    cookies.append({
                        'name': name,
                        'value': value,
                        'domain': '.qidian.com'
                    })
        
        return cookies
    
    def _generate_python_code(self, cookies):
        """生成Python代码格式"""
        if not cookies:
            return "# 未解析到有效的Cookie"
        
        code_lines = ["# 配置 - 已解析的Cookie", "self.MANUAL_COOKIES = ["]
        
        for cookie in cookies:
            # 处理特殊字符
            value = cookie['value'].replace("'", "\\'")
            line = f"    {{'name': '{cookie['name']}', 'value': '{value}', 'domain': '.qidian.com'}},",
            code_lines.append(line)
        
        code_lines.append("]")
        
        return '\n'.join(code_lines)
    
    def clear_all(self):
        """清空所有输入输出"""
        self.input_text.delete(1.0, tk.END)
        self.output_text.delete(1.0, tk.END)
        self.status_var.set("已清空")
    
    def copy_to_clipboard(self):
        """复制结果到剪贴板"""
        content = self.output_text.get(1.0, tk.END).strip()
        
        if not content:
            messagebox.showwarning("警告", "没有可复制的内容")
            return
        
        try:
            # 使用Tkinter的剪贴板
            self.root.clipboard_clear()
            self.root.clipboard_append(content)
            self.root.update()  # 保持剪贴板内容
            
            self.status_var.set("已复制到剪贴板")
            messagebox.showinfo("成功", "结果已复制到剪贴板！")
        except Exception as e:
            messagebox.showerror("错误", f"无法复制到剪贴板: {e}")
            self.status_var.set("复制失败")

def main():
    """主函数"""
    try:
        root = tk.Tk()
        app = CookieParserApp(root)
        root.mainloop()
    except Exception as e:
        print(f"启动失败: {e}")
        print("\n如果没有图形界面，您可以使用以下手动解析方法：")
        print("\n手动解析步骤：")
        print("1. 将Cookie字符串按分号(';')分割成多个键值对")
        print("2. 对每个键值对，按等号('=')分割成name和value")
        print("3. 按照以下格式构建Python字典：")
        print("   [")
        print("       {'name': 'cookie_name', 'value': 'cookie_value', 'domain': '.qidian.com'},")
        print("       ...")
        print("   ]")

if __name__ == "__main__":
    main()