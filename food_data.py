"""
食物营养数据模块
包含常见食物的营养信息（每100克可食用部分）
"""

# 主食类
GRAINS = [
    {"name": "大米", "calories": 346, "carbs": 77.7, "fat": 0.8, "protein": 7.4, "category": "主食"},
    {"name": "小米", "calories": 361, "carbs": 75.1, "fat": 3.1, "protein": 9.0, "category": "主食"},
    {"name": "玉米", "calories": 112, "carbs": 22.8, "fat": 1.2, "protein": 4.0, "category": "主食"},
    {"name": "燕麦", "calories": 389, "carbs": 66.9, "fat": 6.9, "protein": 15.0, "category": "主食"},
    {"name": "荞麦", "calories": 337, "carbs": 73.0, "fat": 2.3, "protein": 9.3, "category": "主食"},
    {"name": "面条", "calories": 284, "carbs": 61.9, "fat": 2.3, "protein": 8.3, "category": "主食"},
    {"name": "馒头", "calories": 223, "carbs": 47.0, "fat": 1.1, "protein": 7.0, "category": "主食"},
    {"name": "面包", "calories": 312, "carbs": 58.6, "fat": 5.1, "protein": 8.3, "category": "主食"},
    {"name": "红薯", "calories": 99, "carbs": 23.1, "fat": 0.2, "protein": 1.1, "category": "主食"},
    {"name": "土豆", "calories": 81, "carbs": 17.2, "fat": 0.2, "protein": 2.6, "category": "主食"},
]

# 蔬菜类
VEGETABLES = [
    {"name": "白菜", "calories": 20, "carbs": 3.2, "fat": 0.1, "protein": 1.5, "category": "蔬菜"},
    {"name": "菠菜", "calories": 28, "carbs": 4.5, "fat": 0.3, "protein": 2.6, "category": "蔬菜"},
    {"name": "芹菜", "calories": 14, "carbs": 3.9, "fat": 0.1, "protein": 0.8, "category": "蔬菜"},
    {"name": "西兰花", "calories": 36, "carbs": 6.6, "fat": 0.4, "protein": 4.1, "category": "蔬菜"},
    {"name": "胡萝卜", "calories": 37, "carbs": 8.8, "fat": 0.2, "protein": 1.0, "category": "蔬菜"},
    {"name": "西红柿", "calories": 20, "carbs": 4.0, "fat": 0.2, "protein": 0.9, "category": "蔬菜"},
    {"name": "黄瓜", "calories": 16, "carbs": 2.9, "fat": 0.2, "protein": 0.8, "category": "蔬菜"},
    {"name": "茄子", "calories": 23, "carbs": 4.9, "fat": 0.2, "protein": 1.1, "category": "蔬菜"},
    {"name": "青椒", "calories": 22, "carbs": 5.4, "fat": 0.2, "protein": 1.0, "category": "蔬菜"},
    {"name": "洋葱", "calories": 40, "carbs": 9.0, "fat": 0.1, "protein": 1.1, "category": "蔬菜"},
    {"name": "生菜", "calories": 15, "carbs": 2.1, "fat": 0.2, "protein": 1.4, "category": "蔬菜"},
    {"name": "油菜", "calories": 23, "carbs": 3.8, "fat": 0.5, "protein": 1.8, "category": "蔬菜"},
]

# 肉蛋类
MEAT_EGGS = [
    {"name": "瘦猪肉", "calories": 143, "carbs": 1.5, "fat": 6.2, "protein": 20.3, "category": "肉蛋"},
    {"name": "瘦牛肉", "calories": 106, "carbs": 1.2, "fat": 2.3, "protein": 20.2, "category": "肉蛋"},
    {"name": "瘦羊肉", "calories": 118, "carbs": 0.2, "fat": 3.9, "protein": 20.5, "category": "肉蛋"},
    {"name": "鸡肉", "calories": 167, "carbs": 1.3, "fat": 9.4, "protein": 19.3, "category": "肉蛋"},
    {"name": "鸭肉", "calories": 240, "carbs": 0.2, "fat": 19.7, "protein": 15.5, "category": "肉蛋"},
    {"name": "鸡蛋", "calories": 143, "carbs": 2.8, "fat": 8.8, "protein": 13.3, "category": "肉蛋"},
    {"name": "鸭蛋", "calories": 180, "carbs": 3.1, "fat": 13.0, "protein": 12.6, "category": "肉蛋"},
    {"name": "鹌鹑蛋", "calories": 160, "carbs": 2.1, "fat": 11.1, "protein": 12.8, "category": "肉蛋"},
    {"name": "猪肝", "calories": 129, "carbs": 5.0, "fat": 3.5, "protein": 19.3, "category": "肉蛋"},
    {"name": "猪腰", "calories": 96, "carbs": 1.4, "fat": 3.2, "protein": 15.4, "category": "肉蛋"},
]

# 鱼虾类
FISH_SEAFOOD = [
    {"name": "草鱼", "calories": 113, "carbs": 0.0, "fat": 5.2, "protein": 16.6, "category": "鱼虾"},
    {"name": "鲤鱼", "calories": 109, "carbs": 0.5, "fat": 4.1, "protein": 17.6, "category": "鱼虾"},
    {"name": "鲫鱼", "calories": 108, "carbs": 3.8, "fat": 2.7, "protein": 17.1, "category": "鱼虾"},
    {"name": "鲈鱼", "calories": 105, "carbs": 0.0, "fat": 3.4, "protein": 18.6, "category": "鱼虾"},
    {"name": "三文鱼", "calories": 208, "carbs": 0.0, "fat": 13.0, "protein": 22.3, "category": "鱼虾"},
    {"name": "虾", "calories": 93, "carbs": 2.8, "fat": 0.8, "protein": 18.6, "category": "鱼虾"},
    {"name": "蟹", "calories": 103, "carbs": 2.3, "fat": 2.6, "protein": 17.5, "category": "鱼虾"},
    {"name": "鱿鱼", "calories": 75, "carbs": 0.0, "fat": 0.8, "protein": 17.0, "category": "鱼虾"},
    {"name": "墨鱼", "calories": 83, "carbs": 3.4, "fat": 0.9, "protein": 15.2, "category": "鱼虾"},
    {"name": "海带", "calories": 12, "carbs": 2.1, "fat": 0.1, "protein": 1.2, "category": "鱼虾"},
]

# 豆类及豆制品
BEANS = [
    {"name": "黄豆", "calories": 359, "carbs": 34.2, "fat": 16.0, "protein": 35.0, "category": "豆类"},
    {"name": "黑豆", "calories": 381, "carbs": 33.6, "fat": 15.9, "protein": 36.0, "category": "豆类"},
    {"name": "绿豆", "calories": 316, "carbs": 62.0, "fat": 0.8, "protein": 21.6, "category": "豆类"},
    {"name": "红豆", "calories": 309, "carbs": 63.4, "fat": 0.6, "protein": 20.2, "category": "豆类"},
    {"name": "豆腐", "calories": 81, "carbs": 4.2, "fat": 3.7, "protein": 8.1, "category": "豆类"},
    {"name": "豆腐干", "calories": 140, "carbs": 10.7, "fat": 3.6, "protein": 16.2, "category": "豆类"},
    {"name": "豆浆", "calories": 16, "carbs": 1.1, "fat": 0.7, "protein": 1.8, "category": "豆类"},
    {"name": "腐竹", "calories": 459, "carbs": 22.3, "fat": 21.7, "protein": 44.6, "category": "豆类"},
]

# 奶类及奶制品
DAIRY = [
    {"name": "牛奶", "calories": 54, "carbs": 3.4, "fat": 3.2, "protein": 3.0, "category": "奶类"},
    {"name": "酸奶", "calories": 72, "carbs": 9.3, "fat": 2.7, "protein": 2.5, "category": "奶类"},
    {"name": "奶酪", "calories": 328, "carbs": 3.5, "fat": 23.5, "protein": 25.7, "category": "奶类"},
    {"name": "奶粉", "calories": 484, "carbs": 51.7, "fat": 21.2, "protein": 20.1, "category": "奶类"},
]

# 油脂类
OILS = [
    {"name": "花生油", "calories": 899, "carbs": 0.0, "fat": 99.9, "protein": 0.0, "category": "油脂"},
    {"name": "大豆油", "calories": 899, "carbs": 0.0, "fat": 99.9, "protein": 0.0, "category": "油脂"},
    {"name": "橄榄油", "calories": 899, "carbs": 0.0, "fat": 99.9, "protein": 0.0, "category": "油脂"},
    {"name": "玉米油", "calories": 899, "carbs": 0.0, "fat": 99.9, "protein": 0.0, "category": "油脂"},
]

# 水果类
FRUITS = [
    {"name": "苹果", "calories": 52, "carbs": 13.8, "fat": 0.2, "protein": 0.2, "category": "水果"},
    {"name": "香蕉", "calories": 89, "carbs": 22.8, "fat": 0.3, "protein": 1.1, "category": "水果"},
    {"name": "橙子", "calories": 47, "carbs": 11.1, "fat": 0.2, "protein": 0.8, "category": "水果"},
    {"name": "梨", "calories": 44, "carbs": 11.3, "fat": 0.2, "protein": 0.4, "category": "水果"},
    {"name": "葡萄", "calories": 43, "carbs": 10.3, "fat": 0.2, "protein": 0.5, "category": "水果"},
    {"name": "西瓜", "calories": 30, "carbs": 7.5, "fat": 0.1, "protein": 0.6, "category": "水果"},
    {"name": "草莓", "calories": 32, "carbs": 7.1, "fat": 0.2, "protein": 1.0, "category": "水果"},
    {"name": "猕猴桃", "calories": 56, "carbs": 14.5, "fat": 0.6, "protein": 0.8, "category": "水果"},
]

# 坚果类
NUTS = [
    {"name": "花生", "calories": 567, "carbs": 21.7, "fat": 48.0, "protein": 26.2, "category": "坚果"},
    {"name": "核桃", "calories": 627, "carbs": 19.1, "fat": 58.8, "protein": 14.9, "category": "坚果"},
    {"name": "杏仁", "calories": 579, "carbs": 19.7, "fat": 50.6, "protein": 21.3, "category": "坚果"},
    {"name": "腰果", "calories": 559, "carbs": 41.6, "fat": 36.7, "protein": 17.3, "category": "坚果"},
]

# 所有食物汇总
ALL_FOODS = GRAINS + VEGETABLES + MEAT_EGGS + FISH_SEAFOOD + BEANS + DAIRY + FRUITS + NUTS

# 按类别分类的食物字典
FOOD_BY_CATEGORY = {
    "主食": GRAINS,
    "蔬菜": VEGETABLES,
    "肉蛋": MEAT_EGGS,
    "鱼虾": FISH_SEAFOOD,
    "豆类": BEANS,
    "奶类": DAIRY,
    "水果": FRUITS,
    "坚果": NUTS,
    "油脂": OILS,
}

# 劳动强度系数
ACTIVITY_LEVELS = {
    "轻体力劳动": 1.375,
    "中体力劳动": 1.55,
    "重体力劳动": 1.725,
}

# 模式系数
MODE_COEFFICIENTS = {
    "正常": 1.0,
    "减重": 0.8,
}

# 三餐热量占比
MEAL_RATIOS = {
    "早餐": 0.3,
    "午餐": 0.4,
    "晚餐": 0.3,
}

# 营养素配比范围（百分比）
NUTRIENT_RANGES = {
    "碳水化合物": (50, 60),
    "脂肪": (20, 30),
    "蛋白质": (10, 20),
}

# 每克营养素提供的热量（千卡）
NUTRIENT_CALORIES = {
    "碳水化合物": 4,
    "脂肪": 9,
    "蛋白质": 4,
}
