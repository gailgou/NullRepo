#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
猜数字游戏 - Python桌面版
功能：
- 系统生成1-100的随机数
- 用户猜数字，提示"大了/小了"
- 记录猜的次数
- 长期记录最短成绩并显示
- 支持游戏中途重新开始
"""

import tkinter as tk
from tkinter import messagebox
import random
import os
import json


class GuessGame:
    def __init__(self, root):
        self.root = root
        self.root.title("猜数字游戏")
        self.root.geometry("400x350")
        self.root.resizable(False, False)
        
        # 游戏配置
        self.min_number = 1
        self.max_number = 100
        self.target_number = 0
        self.guess_count = 0
        self.best_score = None
        
        # 数据文件路径
        self.data_file = os.path.join(os.path.dirname(__file__), "game_data.json")
        
        # 初始化界面
        self.create_widgets()
        # 加载历史成绩
        self.load_best_score()
        # 开始新游戏
        self.start_new_game()
    
    def create_widgets(self):
        # 标题
        title_label = tk.Label(
            self.root, 
            text="猜数字游戏", 
            font=("Arial", 20, "bold"),
            pady=10
        )
        title_label.pack()
        
        # 游戏说明
        instruction_label = tk.Label(
            self.root,
            text=f"我想了一个 {self.min_number} 到 {self.max_number} 之间的数字，猜猜看！",
            font=("Arial", 12),
            pady=10
        )
        instruction_label.pack()
        
        # 成绩显示框架
        score_frame = tk.Frame(self.root, pady=10)
        score_frame.pack()
        
        # 当前猜数次数
        self.count_label = tk.Label(
            score_frame,
            text="猜数次数: 0",
            font=("Arial", 12)
        )
        self.count_label.grid(row=0, column=0, padx=20)
        
        # 最佳成绩
        self.best_label = tk.Label(
            score_frame,
            text="最短记录: 无",
            font=("Arial", 12, "bold"),
            fg="red"
        )
        self.best_label.grid(row=0, column=1, padx=20)
        
        # 输入框架
        input_frame = tk.Frame(self.root, pady=10)
        input_frame.pack()
        
        tk.Label(input_frame, text="请输入数字:", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        
        self.guess_entry = tk.Entry(
            input_frame, 
            width=10, 
            font=("Arial", 14)
        )
        self.guess_entry.pack(side=tk.LEFT, padx=5)
        self.guess_entry.focus_set()
        
        # 猜数按钮
        guess_button = tk.Button(
            input_frame,
            text="猜！",
            font=("Arial", 12),
            width=8,
            command=self.make_guess
        )
        guess_button.pack(side=tk.LEFT, padx=5)
        
        # 绑定回车键
        self.guess_entry.bind('<Return>', lambda event: self.make_guess())
        
        # 提示信息
        self.hint_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 14, "bold"),
            pady=10,
            fg="blue"
        )
        self.hint_label.pack()
        
        # 按钮框架
        button_frame = tk.Frame(self.root, pady=20)
        button_frame.pack()
        
        # 重新开始按钮
        restart_button = tk.Button(
            button_frame,
            text="重新开始",
            font=("Arial", 12),
            width=12,
            command=self.start_new_game
        )
        restart_button.pack(side=tk.LEFT, padx=10)
        
        # 退出按钮
        quit_button = tk.Button(
            button_frame,
            text="退出游戏",
            font=("Arial", 12),
            width=12,
            command=self.root.quit
        )
        quit_button.pack(side=tk.LEFT, padx=10)
    
    def load_best_score(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.best_score = data.get('best_score')
                    if self.best_score is not None:
                        self.best_label.config(text=f"最短记录: {self.best_score} 次")
            except (json.JSONDecodeError, KeyError):
                pass
    
    def save_best_score(self):
        data = {'best_score': self.best_score}
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f)
        except Exception as e:
            print(f"保存成绩失败: {e}")
    
    def start_new_game(self):
        self.target_number = random.randint(self.min_number, self.max_number)
        self.guess_count = 0
        self.guess_entry.delete(0, tk.END)
        self.guess_entry.config(state=tk.NORMAL)
        self.count_label.config(text="猜数次数: 0")
        self.hint_label.config(text="游戏开始！请输入数字猜一猜！", fg="blue")
        self.guess_entry.focus_set()
    
    def make_guess(self):
        guess_str = self.guess_entry.get().strip()
        
        if not guess_str:
            self.hint_label.config(text="请输入一个数字！", fg="orange")
            return
        
        try:
            guess = int(guess_str)
        except ValueError:
            self.hint_label.config(text="请输入有效的整数！", fg="orange")
            self.guess_entry.delete(0, tk.END)
            return
        
        if guess < self.min_number or guess > self.max_number:
            self.hint_label.config(
                text=f"数字必须在 {self.min_number} 到 {self.max_number} 之间！",
                fg="orange"
            )
            self.guess_entry.delete(0, tk.END)
            return
        
        self.guess_count += 1
        self.count_label.config(text=f"猜数次数: {self.guess_count}")
        
        if guess < self.target_number:
            self.hint_label.config(text="小了！再试一次。", fg="red")
        elif guess > self.target_number:
            self.hint_label.config(text="大了！再试一次。", fg="red")
        else:
            self.win_game()
        
        self.guess_entry.delete(0, tk.END)
    
    def win_game(self):
        self.hint_label.config(
            text=f"恭喜你！猜对了！答案就是 {self.target_number}！",
            fg="green"
        )
        self.guess_entry.config(state=tk.DISABLED)
        
        # 更新最佳成绩
        if self.best_score is None or self.guess_count < self.best_score:
            self.best_score = self.guess_count
            self.best_label.config(text=f"最短记录: {self.best_score} 次")
            self.save_best_score()
            messagebox.showinfo(
                "新纪录！",
                f"太棒了！你创造了新的最短记录：{self.guess_count} 次！"
            )
        else:
            messagebox.showinfo(
                "恭喜！",
                f"你猜对了！\n猜了 {self.guess_count} 次\n当前最短记录：{self.best_score} 次"
            )


def main():
    root = tk.Tk()
    app = GuessGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
