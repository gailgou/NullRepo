import random
import os


class Game2040:
    def __init__(self):
        self.grid = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.game_over = False
        self.won = False

    def init_grid(self):
        self.grid = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.game_over = False
        self.won = False
        for _ in range(2):
            self.add_random_tile()

    def add_random_tile(self):
        empty_cells = [(i, j) for i in range(4) for j in range(4) if self.grid[i][j] == 0]
        if not empty_cells:
            return
        i, j = random.choice(empty_cells)
        self.grid[i][j] = 2 if random.random() < 0.9 else 4

    def compress(self, row):
        new_row = [x for x in row if x != 0]
        while len(new_row) < 4:
            new_row.append(0)
        return new_row

    def merge(self, row):
        for i in range(3):
            if row[i] != 0 and row[i] == row[i + 1]:
                row[i] *= 2
                self.score += row[i]
                row[i + 1] = 0
                if row[i] == 2048:
                    self.won = True
        return row

    def move_left(self, row):
        row = self.compress(row)
        row = self.merge(row)
        row = self.compress(row)
        return row

    def move_right(self, row):
        row = row[::-1]
        row = self.move_left(row)
        row = row[::-1]
        return row

    def get_col(self, index):
        return [self.grid[i][index] for i in range(4)]

    def set_col(self, index, col):
        for i in range(4):
            self.grid[i][index] = col[i]

    def move(self, direction):
        old_grid = [row[:] for row in self.grid]
        
        if direction == 'a':
            for i in range(4):
                self.grid[i] = self.move_left(self.grid[i])
        elif direction == 'd':
            for i in range(4):
                self.grid[i] = self.move_right(self.grid[i])
        elif direction == 'w':
            for j in range(4):
                col = self.get_col(j)
                col = self.move_left(col)
                self.set_col(j, col)
        elif direction == 's':
            for j in range(4):
                col = self.get_col(j)
                col = self.move_right(col)
                self.set_col(j, col)
        
        return old_grid != self.grid

    def can_move(self):
        for i in range(4):
            for j in range(4):
                if self.grid[i][j] == 0:
                    return True
                if j < 3 and self.grid[i][j] == self.grid[i][j + 1]:
                    return True
                if i < 3 and self.grid[i][j] == self.grid[i + 1][j]:
                    return True
        return False

    def check_game_state(self):
        if self.won:
            return 'win'
        if not self.can_move():
            return 'lose'
        return 'playing'

    def display(self):
        os.system('clear' if os.name == 'posix' else 'cls')
        print("=" * 25)
        print("  2040 游戏  ")
        print(f"  得分: {self.score}")
        print("=" * 25)
        print()
        for row in self.grid:
            print("+------+------+------+------+")
            print("|", end="")
            for cell in row:
                if cell == 0:
                    print("      ", end="|")
                else:
                    print(f" {cell:^4} ", end="|")
            print()
        print("+------+------+------+------+")
        print()
        print("控制: w=上, s=下, a=左, d=右")
        print("      q=退出, r=重启")
        print()

    def play(self):
        self.init_grid()
        while True:
            self.display()
            state = self.check_game_state()
            
            if state == 'win':
                print("🎉 恭喜！你达到了 2048！")
                print("按 r 重新开始，q 退出")
            elif state == 'lose':
                print("💔 游戏结束！无法再移动了。")
                print("按 r 重新开始，q 退出")
            
            try:
                if os.name == 'posix':
                    import termios
                    import tty
                    fd = sys.stdin.fileno()
                    old_settings = termios.tcgetattr(fd)
                    try:
                        tty.setraw(fd)
                        move = sys.stdin.read(1)
                    finally:
                        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
                else:
                    import msvcrt
                    move = msvcrt.getch().decode('utf-8').lower()
            except:
                move = input("请输入移动方向: ").strip().lower()
            
            if move == 'q':
                print("再见！")
                break
            elif move == 'r':
                self.init_grid()
                continue
            
            if state != 'playing':
                continue
            
            if move in ['w', 'a', 's', 'd']:
                if self.move(move):
                    self.add_random_tile()


if __name__ == "__main__":
    import sys
    game = Game2040()
    game.play()
