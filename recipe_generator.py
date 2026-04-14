"""
食谱生成模块
负责根据营养目标生成一日三餐的食谱
"""

import random
from food_data import (
    FOOD_BY_CATEGORY,
    NUTRIENT_CALORIES,
)


class RecipeGenerator:
    """食谱生成器类"""

    def __init__(self):
        self.food_by_category = FOOD_BY_CATEGORY

    def select_random_foods(self, category, count=1):
        """
        从指定类别中随机选择食物

        参数:
            category: 食物类别
            count: 选择数量

        返回:
            食物列表
        """
        foods = self.food_by_category.get(category, [])
        if not foods:
            return []
        return random.sample(foods, min(count, len(foods)))

    def calculate_food_nutrition(self, food, weight):
        """
        计算指定重量食物的营养成分

        参数:
            food: 食物字典
            weight: 重量 (克)

        返回:
            营养成分字典
        """
        factor = weight / 100.0
        return {
            'calories': food['calories'] * factor,
            'carbs': food['carbs'] * factor,
            'fat': food['fat'] * factor,
            'protein': food['protein'] * factor,
        }

    def generate_meal_recipe(self, meal_name, nutrient_targets, meal_calories):
        """
        生成单餐食谱

        参数:
            meal_name: 餐名 ('早餐', '午餐', '晚餐')
            nutrient_targets: 营养素目标
            meal_calories: 该餐的热量目标

        返回:
            食谱字典
        """
        recipe = {
            'meal_name': meal_name,
            'target_calories': meal_calories,
            'foods': [],
            'total_nutrition': {
                'calories': 0,
                'carbs': 0,
                'fat': 0,
                'protein': 0,
            }
        }

        # 根据餐名选择不同的食物组合策略
        if meal_name == '早餐':
            recipe = self._generate_breakfast(recipe, nutrient_targets, meal_calories)
        elif meal_name == '午餐':
            recipe = self._generate_lunch(recipe, nutrient_targets, meal_calories)
        else:  # 晚餐
            recipe = self._generate_dinner(recipe, nutrient_targets, meal_calories)

        return recipe

    def _generate_breakfast(self, recipe, nutrient_targets, meal_calories):
        """
        生成早餐食谱
        早餐通常包含：主食 + 奶类/蛋类 + 可选水果
        """
        remaining_calories = meal_calories

        # 1. 选择主食 (约占40-50%热量)
        grain = self.select_random_foods('主食', 1)[0]
        grain_calories = remaining_calories * random.uniform(0.4, 0.5)
        grain_weight = (grain_calories / grain['calories']) * 100
        grain_weight = round(grain_weight, 1)

        grain_nutrition = self.calculate_food_nutrition(grain, grain_weight)
        recipe['foods'].append({
            'name': grain['name'],
            'weight': grain_weight,
            'nutrition': grain_nutrition,
            'category': grain['category']
        })
        recipe['total_nutrition']['calories'] += grain_nutrition['calories']
        recipe['total_nutrition']['carbs'] += grain_nutrition['carbs']
        recipe['total_nutrition']['fat'] += grain_nutrition['fat']
        recipe['total_nutrition']['protein'] += grain_nutrition['protein']
        remaining_calories -= grain_nutrition['calories']

        # 2. 选择奶类或蛋类 (约占30-40%热量)
        if random.choice([True, False]):
            # 选择奶类
            dairy = self.select_random_foods('奶类', 1)[0]
            dairy_calories = remaining_calories * random.uniform(0.6, 0.8)
            dairy_weight = (dairy_calories / dairy['calories']) * 100
            dairy_weight = round(dairy_weight, 1)

            dairy_nutrition = self.calculate_food_nutrition(dairy, dairy_weight)
            recipe['foods'].append({
                'name': dairy['name'],
                'weight': dairy_weight,
                'nutrition': dairy_nutrition,
                'category': dairy['category']
            })
            recipe['total_nutrition']['calories'] += dairy_nutrition['calories']
            recipe['total_nutrition']['carbs'] += dairy_nutrition['carbs']
            recipe['total_nutrition']['fat'] += dairy_nutrition['fat']
            recipe['total_nutrition']['protein'] += dairy_nutrition['protein']
            remaining_calories -= dairy_nutrition['calories']
        else:
            # 选择蛋类
            egg = self.select_random_foods('肉蛋', 1)[0]
            # 确保选择的是蛋类
            egg_candidates = [f for f in self.food_by_category['肉蛋'] if '蛋' in f['name']]
            if egg_candidates:
                egg = random.choice(egg_candidates)

            egg_calories = remaining_calories * random.uniform(0.4, 0.6)
            egg_weight = (egg_calories / egg['calories']) * 100
            egg_weight = round(egg_weight, 1)

            egg_nutrition = self.calculate_food_nutrition(egg, egg_weight)
            recipe['foods'].append({
                'name': egg['name'],
                'weight': egg_weight,
                'nutrition': egg_nutrition,
                'category': egg['category']
            })
            recipe['total_nutrition']['calories'] += egg_nutrition['calories']
            recipe['total_nutrition']['carbs'] += egg_nutrition['carbs']
            recipe['total_nutrition']['fat'] += egg_nutrition['fat']
            recipe['total_nutrition']['protein'] += egg_nutrition['protein']
            remaining_calories -= egg_nutrition['calories']

        # 3. 可选水果 (如果还有剩余热量)
        if remaining_calories > 50:
            fruit = self.select_random_foods('水果', 1)[0]
            fruit_calories = min(remaining_calories, 100)
            fruit_weight = (fruit_calories / fruit['calories']) * 100
            fruit_weight = round(fruit_weight, 1)

            fruit_nutrition = self.calculate_food_nutrition(fruit, fruit_weight)
            recipe['foods'].append({
                'name': fruit['name'],
                'weight': fruit_weight,
                'nutrition': fruit_nutrition,
                'category': fruit['category']
            })
            recipe['total_nutrition']['calories'] += fruit_nutrition['calories']
            recipe['total_nutrition']['carbs'] += fruit_nutrition['carbs']
            recipe['total_nutrition']['fat'] += fruit_nutrition['fat']
            recipe['total_nutrition']['protein'] += fruit_nutrition['protein']

        return recipe

    def _generate_lunch(self, recipe, nutrient_targets, meal_calories):
        """
        生成午餐食谱
        午餐通常包含：主食 + 蔬菜 + 肉类/鱼虾 + 可选豆类
        """
        remaining_calories = meal_calories

        # 1. 选择主食 (约占35-45%热量)
        grain = self.select_random_foods('主食', 1)[0]
        grain_calories = remaining_calories * random.uniform(0.35, 0.45)
        grain_weight = (grain_calories / grain['calories']) * 100
        grain_weight = round(grain_weight, 1)

        grain_nutrition = self.calculate_food_nutrition(grain, grain_weight)
        recipe['foods'].append({
            'name': grain['name'],
            'weight': grain_weight,
            'nutrition': grain_nutrition,
            'category': grain['category']
        })
        recipe['total_nutrition']['calories'] += grain_nutrition['calories']
        recipe['total_nutrition']['carbs'] += grain_nutrition['carbs']
        recipe['total_nutrition']['fat'] += grain_nutrition['fat']
        recipe['total_nutrition']['protein'] += grain_nutrition['protein']
        remaining_calories -= grain_nutrition['calories']

        # 2. 选择蔬菜 (约占15-25%热量)
        vegetable = self.select_random_foods('蔬菜', 1)[0]
        veg_calories = remaining_calories * random.uniform(0.15, 0.25)
        veg_weight = (veg_calories / vegetable['calories']) * 100
        veg_weight = round(veg_weight, 1)

        veg_nutrition = self.calculate_food_nutrition(vegetable, veg_weight)
        recipe['foods'].append({
            'name': vegetable['name'],
            'weight': veg_weight,
            'nutrition': veg_nutrition,
            'category': vegetable['category']
        })
        recipe['total_nutrition']['calories'] += veg_nutrition['calories']
        recipe['total_nutrition']['carbs'] += veg_nutrition['carbs']
        recipe['total_nutrition']['fat'] += veg_nutrition['fat']
        recipe['total_nutrition']['protein'] += veg_nutrition['protein']
        remaining_calories -= veg_nutrition['calories']

        # 3. 选择肉类或鱼虾 (约占30-40%热量)
        if random.choice([True, False]):
            # 选择肉类
            meat = self.select_random_foods('肉蛋', 1)[0]
            # 确保选择的是肉类而非蛋类
            meat_candidates = [f for f in self.food_by_category['肉蛋'] if '蛋' not in f['name']]
            if meat_candidates:
                meat = random.choice(meat_candidates)

            meat_calories = remaining_calories * random.uniform(0.7, 0.9)
            meat_weight = (meat_calories / meat['calories']) * 100
            meat_weight = round(meat_weight, 1)

            meat_nutrition = self.calculate_food_nutrition(meat, meat_weight)
            recipe['foods'].append({
                'name': meat['name'],
                'weight': meat_weight,
                'nutrition': meat_nutrition,
                'category': meat['category']
            })
            recipe['total_nutrition']['calories'] += meat_nutrition['calories']
            recipe['total_nutrition']['carbs'] += meat_nutrition['carbs']
            recipe['total_nutrition']['fat'] += meat_nutrition['fat']
            recipe['total_nutrition']['protein'] += meat_nutrition['protein']
            remaining_calories -= meat_nutrition['calories']
        else:
            # 选择鱼虾
            seafood = self.select_random_foods('鱼虾', 1)[0]
            seafood_calories = remaining_calories * random.uniform(0.7, 0.9)
            seafood_weight = (seafood_calories / seafood['calories']) * 100
            seafood_weight = round(seafood_weight, 1)

            seafood_nutrition = self.calculate_food_nutrition(seafood, seafood_weight)
            recipe['foods'].append({
                'name': seafood['name'],
                'weight': seafood_weight,
                'nutrition': seafood_nutrition,
                'category': seafood['category']
            })
            recipe['total_nutrition']['calories'] += seafood_nutrition['calories']
            recipe['total_nutrition']['carbs'] += seafood_nutrition['carbs']
            recipe['total_nutrition']['fat'] += seafood_nutrition['fat']
            recipe['total_nutrition']['protein'] += seafood_nutrition['protein']
            remaining_calories -= seafood_nutrition['calories']

        # 4. 可选豆类 (如果还有剩余热量)
        if remaining_calories > 50:
            bean = self.select_random_foods('豆类', 1)[0]
            bean_calories = min(remaining_calories, 100)
            bean_weight = (bean_calories / bean['calories']) * 100
            bean_weight = round(bean_weight, 1)

            bean_nutrition = self.calculate_food_nutrition(bean, bean_weight)
            recipe['foods'].append({
                'name': bean['name'],
                'weight': bean_weight,
                'nutrition': bean_nutrition,
                'category': bean['category']
            })
            recipe['total_nutrition']['calories'] += bean_nutrition['calories']
            recipe['total_nutrition']['carbs'] += bean_nutrition['carbs']
            recipe['total_nutrition']['fat'] += bean_nutrition['fat']
            recipe['total_nutrition']['protein'] += bean_nutrition['protein']

        return recipe

    def _generate_dinner(self, recipe, nutrient_targets, meal_calories):
        """
        生成晚餐食谱
        晚餐通常比午餐清淡，包含：主食 + 蔬菜 + 少量肉类/鱼虾
        """
        remaining_calories = meal_calories

        # 1. 选择主食 (约占30-40%热量)
        grain = self.select_random_foods('主食', 1)[0]
        grain_calories = remaining_calories * random.uniform(0.3, 0.4)
        grain_weight = (grain_calories / grain['calories']) * 100
        grain_weight = round(grain_weight, 1)

        grain_nutrition = self.calculate_food_nutrition(grain, grain_weight)
        recipe['foods'].append({
            'name': grain['name'],
            'weight': grain_weight,
            'nutrition': grain_nutrition,
            'category': grain['category']
        })
        recipe['total_nutrition']['calories'] += grain_nutrition['calories']
        recipe['total_nutrition']['carbs'] += grain_nutrition['carbs']
        recipe['total_nutrition']['fat'] += grain_nutrition['fat']
        recipe['total_nutrition']['protein'] += grain_nutrition['protein']
        remaining_calories -= grain_nutrition['calories']

        # 2. 选择蔬菜 (约占25-35%热量)
        vegetable = self.select_random_foods('蔬菜', 1)[0]
        veg_calories = remaining_calories * random.uniform(0.25, 0.35)
        veg_weight = (veg_calories / vegetable['calories']) * 100
        veg_weight = round(veg_weight, 1)

        veg_nutrition = self.calculate_food_nutrition(vegetable, veg_weight)
        recipe['foods'].append({
            'name': vegetable['name'],
            'weight': veg_weight,
            'nutrition': veg_nutrition,
            'category': vegetable['category']
        })
        recipe['total_nutrition']['calories'] += veg_nutrition['calories']
        recipe['total_nutrition']['carbs'] += veg_nutrition['carbs']
        recipe['total_nutrition']['fat'] += veg_nutrition['fat']
        recipe['total_nutrition']['protein'] += veg_nutrition['protein']
        remaining_calories -= veg_nutrition['calories']

        # 3. 选择肉类或鱼虾 (约占25-35%热量，比午餐少)
        if random.choice([True, False]):
            # 选择肉类
            meat = self.select_random_foods('肉蛋', 1)[0]
            meat_candidates = [f for f in self.food_by_category['肉蛋'] if '蛋' not in f['name']]
            if meat_candidates:
                meat = random.choice(meat_candidates)

            meat_calories = remaining_calories * random.uniform(0.6, 0.8)
            meat_weight = (meat_calories / meat['calories']) * 100
            meat_weight = round(meat_weight, 1)

            meat_nutrition = self.calculate_food_nutrition(meat, meat_weight)
            recipe['foods'].append({
                'name': meat['name'],
                'weight': meat_weight,
                'nutrition': meat_nutrition,
                'category': meat['category']
            })
            recipe['total_nutrition']['calories'] += meat_nutrition['calories']
            recipe['total_nutrition']['carbs'] += meat_nutrition['carbs']
            recipe['total_nutrition']['fat'] += meat_nutrition['fat']
            recipe['total_nutrition']['protein'] += meat_nutrition['protein']
            remaining_calories -= meat_nutrition['calories']
        else:
            # 选择鱼虾
            seafood = self.select_random_foods('鱼虾', 1)[0]
            seafood_calories = remaining_calories * random.uniform(0.6, 0.8)
            seafood_weight = (seafood_calories / seafood['calories']) * 100
            seafood_weight = round(seafood_weight, 1)

            seafood_nutrition = self.calculate_food_nutrition(seafood, seafood_weight)
            recipe['foods'].append({
                'name': seafood['name'],
                'weight': seafood_weight,
                'nutrition': seafood_nutrition,
                'category': seafood['category']
            })
            recipe['total_nutrition']['calories'] += seafood_nutrition['calories']
            recipe['total_nutrition']['carbs'] += seafood_nutrition['carbs']
            recipe['total_nutrition']['fat'] += seafood_nutrition['fat']
            recipe['total_nutrition']['protein'] += seafood_nutrition['protein']
            remaining_calories -= seafood_nutrition['calories']

        return recipe

    def generate_daily_recipe(self, nutrition_data):
        """
        生成一日三餐食谱

        参数:
            nutrition_data: 营养计算结果

        返回:
            完整的一日食谱
        """
        daily_recipe = {
            'meals': [],
            'total_nutrition': {
                'calories': 0,
                'carbs': 0,
                'fat': 0,
                'protein': 0,
            }
        }

        # 为每一餐生成食谱
        for meal_name in ['早餐', '午餐', '晚餐']:
            meal_calories = nutrition_data['meal_calories'][meal_name]
            meal_nutrient_targets = nutrition_data['meal_nutrient_targets'][meal_name]

            meal_recipe = self.generate_meal_recipe(
                meal_name,
                meal_nutrient_targets,
                meal_calories
            )

            daily_recipe['meals'].append(meal_recipe)

            # 累加总营养
            daily_recipe['total_nutrition']['calories'] += meal_recipe['total_nutrition']['calories']
            daily_recipe['total_nutrition']['carbs'] += meal_recipe['total_nutrition']['carbs']
            daily_recipe['total_nutrition']['fat'] += meal_recipe['total_nutrition']['fat']
            daily_recipe['total_nutrition']['protein'] += meal_recipe['total_nutrition']['protein']

        return daily_recipe
