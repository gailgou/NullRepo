import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import time
from datetime import datetime

class Minesweeper:
    def __init__(self, root):
        self.root = root
        self.root.title("扫雷游戏")
        self.root.resizable(True, True)
        self.root.minsize(400, 300)
        
        self.board_size = 10
        self.mines_count = 15
        self.buttons = []
        self.board = []
        self.revealed = []
        self.flagged = []
        self.game_over = False
        self.game_won = False
        self.start_time = None
        self.victory_times = []
        self.timer_id = None
        
        self.main_frame = None
        self.difficulty_frame = None
        self.info_frame = None
        self.canvas = None
        self.scrollbar_y = None
        self.scrollbar_x = None
        self.board_inner_frame = None
        
        self.create_menu()
        self.create_ui()
        self.center_window()
        
    def create_menu(self):
        menubar = tk.Menu(self.root)
        game_menu = tk.Menu(menubar, tearoff=0)
        game_menu.add_command(label="新游戏 (10x10)", command=lambda: self.new_game(10, 15))
        game_menu.add_command(label="中等 (15x15)", command=lambda: self.new_game(15, 35))
        game_menu.add_command(label="困难 (20x20)", command=lambda: self.new_game(20, 70))
        game_menu.add_separator()
        game_menu.add_command(label="自定义大小", command=self.custom_game)
        game_menu.add_separator()
        game_menu.add_command(label="胜利记录", command=self.show_records)
        game_menu.add_separator()
        game_menu.add_command(label="退出", command=self.root.quit)
        menubar.add_cascade(label="游戏", menu=game_menu)
        self.root.config(menu=menubar)
        
    def clear_all_frames(self):
        for widget in self.root.winfo_children():
            widget.destroy()
            
    def create_ui(self):
        self.clear_all_frames()
        
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.difficulty_frame = tk.Frame(self.main_frame)
        self.difficulty_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(self.difficulty_frame, text="初级 10×10", 
                  command=lambda: self.new_game(10, 15),
                  font=("Arial", 10), bg="#90EE90").pack(side=tk.LEFT, padx=5)
        
        tk.Button(self.difficulty_frame, text="中等 15×15", 
                  command=lambda: self.new_game(15, 35),
                  font=("Arial", 10), bg="#FFD700").pack(side=tk.LEFT, padx=5)
        
        tk.Button(self.difficulty_frame, text="困难 20×20", 
                  command=lambda: self.new_game(20, 70),
                  font=("Arial", 10), bg="#FF6347").pack(side=tk.LEFT, padx=5)
        
        tk.Button(self.difficulty_frame, text="自定义", 
                  command=self.custom_game,
                  font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        self.restart_btn = tk.Button(self.difficulty_frame, text="🔄 重新开始", 
                                      command=self.restart_game,
                                      font=("Arial", 10, "bold"), bg="#ADD8E6")
        self.restart_btn.pack(side=tk.LEFT, padx=10)
        
        self.info_frame = tk.Frame(self.main_frame)
        self.info_frame.pack(fill=tk.X, pady=5)
        
        self.mines_label = tk.Label(self.info_frame, text=f"💣 地雷: {self.mines_count}", font=("Arial", 12))
        self.mines_label.pack(side=tk.LEFT, padx=10)
        
        self.timer_label = tk.Label(self.info_frame, text="⏱ 时间: 0秒", font=("Arial", 12))
        self.timer_label.pack(side=tk.LEFT, padx=10)
        
        self.status_label = tk.Label(self.info_frame, text="游戏开始!", font=("Arial", 12), fg="green")
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        self.canvas_frame = tk.Frame(self.main_frame)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.scrollbar_y = tk.Scrollbar(self.canvas_frame, orient=tk.VERTICAL)
        self.scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.scrollbar_x = tk.Scrollbar(self.canvas_frame, orient=tk.HORIZONTAL)
        self.scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.canvas = tk.Canvas(self.canvas_frame, 
                                yscrollcommand=self.scrollbar_y.set,
                                xscrollcommand=self.scrollbar_x.set,
                                bg="#f0f0f0")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.scrollbar_y.config(command=self.canvas.yview)
        self.scrollbar_x.config(command=self.canvas.xview)
        
        self.board_inner_frame = tk.Frame(self.canvas, bg="#f0f0f0")
        self.canvas.create_window((0, 0), window=self.board_inner_frame, anchor=tk.NW)
        
        self.buttons = []
        self.board = []
        self.revealed = []
        self.flagged = []
        
        for row in range(self.board_size):
            btn_row = []
            for col in range(self.board_size):
                btn = tk.Button(
                    self.board_inner_frame, 
                    width=3, 
                    height=1, 
                    font=("Arial", 12, "bold"),
                    bg="#e0e0e0",
                    relief=tk.RAISED
                )
                btn.grid(row=row, column=col, padx=1, pady=1)
                btn.bind("<Button-1>", lambda e, r=row, c=col: self.reveal(r, c))
                btn.bind("<Button-3>", lambda e, r=row, c=col: self.toggle_flag(r, c))
                btn_row.append(btn)
            self.buttons.append(btn_row)
        
        self.board_inner_frame.update_idletasks()
        self.canvas.config(scrollregion=self.canvas.bbox("all"))
        
        self.place_mines()
        self.calculate_numbers()
        
    def place_mines(self):
        self.board = [[0 for _ in range(self.board_size)] for _ in range(self.board_size)]
        mines_placed = 0
        
        while mines_placed < self.mines_count:
            row = random.randint(0, self.board_size - 1)
            col = random.randint(0, self.board_size - 1)
            
            if self.board[row][col] != -1:
                self.board[row][col] = -1
                mines_placed += 1
        
        self.revealed = [[False for _ in range(self.board_size)] for _ in range(self.board_size)]
        self.flagged = [[False for _ in range(self.board_size)] for _ in range(self.board_size)]
        
    def calculate_numbers(self):
        for row in range(self.board_size):
            for col in range(self.board_size):
                if self.board[row][col] == -1:
                    continue
                count = 0
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = row + dr, col + dc
                        if 0 <= nr < self.board_size and 0 <= nc < self.board_size:
                            if self.board[nr][nc] == -1:
                                count += 1
                self.board[row][col] = count
                
    def reveal(self, row, col):
        if self.game_over or self.game_won:
            return
        if self.revealed[row][col] or self.flagged[row][col]:
            return
            
        if self.start_time is None:
            self.start_time = time.time()
            self.update_timer()
            
        if self.board[row][col] == -1:
            self.game_over = True
            self.reveal_all_mines()
            self.status_label.config(text="💀 游戏结束!", fg="red")
            if self.timer_id:
                self.root.after_cancel(self.timer_id)
            messagebox.showerror("游戏结束", "💥 你踩到地雷了!\n\n点击\"重新开始\"按钮继续游戏")
            return
            
        self.reveal_chain(row, col)
        self.check_win()
        
    def reveal_chain(self, row, col):
        if not (0 <= row < self.board_size and 0 <= col < self.board_size):
            return
        if self.revealed[row][col] or self.flagged[row][col]:
            return
            
        self.revealed[row][col] = True
        value = self.board[row][col]
        
        btn = self.buttons[row][col]
        btn.config(relief=tk.SUNKEN, bg="#c0c0c0")
        
        if value == 0:
            btn.config(text="·", fg="#a0a0a0")
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    self.reveal_chain(row + dr, col + dc)
        else:
            colors = {1: "blue", 2: "green", 3: "red", 4: "purple", 
                     5: "maroon", 6: "teal", 7: "black", 8: "gray"}
            btn.config(text=str(value), fg=colors.get(value, "black"))
            
    def toggle_flag(self, row, col):
        if self.game_over or self.game_won:
            return
        if self.revealed[row][col]:
            return
            
        self.flagged[row][col] = not self.flagged[row][col]
        btn = self.buttons[row][col]
        
        if self.flagged[row][col]:
            btn.config(text="🚩", fg="red")
        else:
            btn.config(text="", fg="black")
            
    def reveal_all_mines(self):
        for row in range(self.board_size):
            for col in range(self.board_size):
                if self.board[row][col] == -1:
                    self.buttons[row][col].config(text="💣", bg="#ffcccc", relief=tk.SUNKEN)
                    
    def check_win(self):
        revealed_count = 0
        for row in range(self.board_size):
            for col in range(self.board_size):
                if self.revealed[row][col]:
                    revealed_count += 1
                    
        total_safe = self.board_size * self.board_size - self.mines_count
        
        if revealed_count == total_safe:
            self.game_won = True
            if self.timer_id:
                self.root.after_cancel(self.timer_id)
                
            end_time = time.time()
            elapsed = int(end_time - self.start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            
            if minutes > 0:
                time_str = f"{minutes}分{seconds}秒"
            else:
                time_str = f"{seconds}秒"
                
            self.status_label.config(text=f"🎉 胜利! 用时: {time_str}", fg="green")
            
            record = {
                "size": f"{self.board_size}x{self.board_size}",
                "mines": self.mines_count,
                "time": elapsed,
                "time_str": time_str,
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            self.victory_times.append(record)
            
            messagebox.showinfo("恭喜!", f"🎉 你赢了!\n\n用时: {time_str}\n\n记录已保存!\n点击\"重新开始\"继续挑战")
            
    def update_timer(self):
        if self.start_time and not self.game_over and not self.game_won:
            elapsed = int(time.time() - self.start_time)
            self.timer_label.config(text=f"⏱ 时间: {elapsed}秒")
            self.timer_id = self.root.after(1000, self.update_timer)
            
    def restart_game(self):
        self.new_game(self.board_size, self.mines_count)
            
    def new_game(self, size, mines):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            
        self.board_size = size
        self.mines_count = mines
        self.game_over = False
        self.game_won = False
        self.start_time = None
        self.timer_id = None
        
        self.create_ui()
        self.center_window()
        
    def custom_game(self):
        size = simpledialog.askinteger("自定义棋盘", "请输入棋盘大小 (5-50):", 
                                       minvalue=5, maxvalue=50)
        if size is None:
            return
            
        max_mines = size * size - 1
        mines = simpledialog.askinteger("自定义地雷", f"请输入地雷数量 (1-{max_mines}):", 
                                        minvalue=1, maxvalue=max_mines)
        if mines is None:
            return
            
        self.new_game(size, mines)
        
    def show_records(self):
        if not self.victory_times:
            messagebox.showinfo("胜利记录", "还没有胜利记录，快来挑战吧!")
            return
            
        records_str = "🏆 胜利记录 🏆\n" + "=" * 40 + "\n\n"
        for i, record in enumerate(self.victory_times, 1):
            records_str += f"第{i}次胜利:\n"
            records_str += f"  棋盘: {record['size']}\n"
            records_str += f"  地雷: {record['mines']}\n"
            records_str += f"  用时: {record['time_str']}\n"
            records_str += f"  日期: {record['date']}\n"
            records_str += "-" * 30 + "\n"
            
        messagebox.showinfo("胜利记录", records_str)
        
    def center_window(self):
        self.root.update_idletasks()
        width = min(self.root.winfo_width(), self.root.winfo_screenwidth() - 100)
        height = min(self.root.winfo_height(), self.root.winfo_screenheight() - 100)
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

def main():
    root = tk.Tk()
    game = Minesweeper(root)
    root.mainloop()

if __name__ == "__main__":
    main()
