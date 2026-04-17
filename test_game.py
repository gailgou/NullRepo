import sys
sys.path.insert(0, '.')
from game import Game2040


def test_init():
    print("测试初始化...")
    game = Game2040()
    game.init_grid()
    
    non_zero_count = sum(1 for row in game.grid for cell in row if cell != 0)
    assert non_zero_count == 2, f"初始应该有2个数字，实际有{non_zero_count}个"
    
    for row in game.grid:
        for cell in row:
            if cell != 0:
                assert cell in [2, 4], f"初始数字应该是2或4，实际是{cell}"
    
    print("✓ 初始化测试通过")


def test_move_left():
    print("\n测试左移...")
    game = Game2040()
    game.grid = [
        [2, 2, 0, 0],
        [0, 2, 2, 0],
        [2, 0, 2, 0],
        [2, 0, 0, 2]
    ]
    game.score = 0
    
    moved = game.move('a')
    assert moved == True, "应该检测到移动"
    
    print("移动后的网格:")
    for row in game.grid:
        print(row)
    
    assert game.grid[0][0] == 4, f"第一行应该合并为4，实际是{game.grid[0][0]}"
    assert game.grid[1][0] == 4, f"第二行应该合并为4，实际是{game.grid[1][0]}"
    assert game.grid[2][0] == 4, f"第三行应该合并为4，实际是{game.grid[2][0]}"
    assert game.grid[3][0] == 4, f"第四行应该合并为4，实际是{game.grid[3][0]}"
    assert game.score == 16, f"得分应该是16，实际是{game.score}"
    
    print("✓ 左移测试通过")


def test_single_merge():
    print("\n测试单次合并（单次移动仅合并1次）...")
    game = Game2040()
    game.grid = [
        [2, 2, 2, 2],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0]
    ]
    game.score = 0
    
    game.move('a')
    
    print("移动后的网格:")
    for row in game.grid:
        print(row)
    
    assert game.grid[0][0] == 4, f"应该是[4,4,0,0]，实际第一格是{game.grid[0][0]}"
    assert game.grid[0][1] == 4, f"应该是[4,4,0,0]，实际第二格是{game.grid[0][1]}"
    assert game.grid[0][2] == 0, f"第三格应该是0"
    assert game.grid[0][3] == 0, f"第四格应该是0"
    assert game.score == 8, f"得分应该是8，实际是{game.score}"
    
    print("✓ 单次合并测试通过")


def test_no_move():
    print("\n测试无效移动...")
    game = Game2040()
    game.grid = [
        [2, 4, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0]
    ]
    
    moved = game.move('a')
    assert moved == False, "不应该检测到移动"
    
    print("✓ 无效移动测试通过")


def test_can_move():
    print("\n测试可移动检测...")
    game = Game2040()
    
    game.grid = [
        [2, 4, 2, 4],
        [4, 2, 4, 2],
        [2, 4, 2, 4],
        [4, 2, 4, 0]
    ]
    assert game.can_move() == True, "有空格时应该可移动"
    
    game.grid = [
        [2, 4, 2, 4],
        [4, 2, 4, 2],
        [2, 4, 2, 4],
        [4, 2, 4, 8]
    ]
    assert game.can_move() == False, "填满且无法合并时应该不可移动"
    
    game.grid = [
        [2, 2, 4, 8],
        [4, 8, 16, 32],
        [8, 16, 32, 64],
        [16, 32, 64, 128]
    ]
    assert game.can_move() == True, "有可合并数字时应该可移动"
    
    print("✓ 可移动检测测试通过")


def test_win():
    print("\n测试胜利条件...")
    game = Game2040()
    game.grid = [
        [1024, 1024, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0]
    ]
    game.won = False
    
    game.move('a')
    assert game.won == True, "应该检测到胜利"
    assert game.check_game_state() == 'win', "应该返回'win'"
    
    print("✓ 胜利条件测试通过")


def test_all_directions():
    print("\n测试所有方向...")
    game = Game2040()
    
    game.grid = [
        [0, 0, 0, 0],
        [2, 0, 0, 0],
        [0, 0, 0, 0],
        [2, 0, 0, 0]
    ]
    game.move('w')
    assert game.grid[0][0] == 4, f"上移后[0][0]应该是4，实际是{game.grid[0][0]}"
    
    game.grid = [
        [2, 0, 0, 0],
        [0, 0, 0, 0],
        [2, 0, 0, 0],
        [0, 0, 0, 0]
    ]
    game.move('s')
    assert game.grid[3][0] == 4, f"下移后[3][0]应该是4，实际是{game.grid[3][0]}"
    
    game.grid = [
        [0, 0, 2, 2],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0]
    ]
    game.move('a')
    assert game.grid[0][0] == 4, f"左移后[0][0]应该是4，实际是{game.grid[0][0]}"
    
    game.grid = [
        [2, 2, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0]
    ]
    game.move('d')
    assert game.grid[0][3] == 4, f"右移后[0][3]应该是4，实际是{game.grid[0][3]}"
    
    print("✓ 所有方向测试通过")


def run_all_tests():
    print("=" * 40)
    print("  运行 2040 游戏测试")
    print("=" * 40)
    
    test_init()
    test_move_left()
    test_single_merge()
    test_no_move()
    test_can_move()
    test_win()
    test_all_directions()
    
    print("\n" + "=" * 40)
    print("  ✓ 所有测试通过！")
    print("=" * 40)


if __name__ == "__main__":
    run_all_tests()
