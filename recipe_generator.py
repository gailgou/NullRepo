"""
食谱生成模块
负责根据营养目标生成一日三餐的食谱
严格按照能量比例搭配：碳水50-60%、脂肪20-30%、蛋白质10-20%
"""

import random
from food_data import (
    FOOD_BY_CATEGORY,
    NUTRIENT_CALORIES,
    NUTRIENT_RANGES,
)


class RecipeGenerator:
    """食谱生成器类"""

    def __init__(self):
        self.food_by_category = FOOD_BY_CATEGORY
        self.nutrient_calories = NUTRIENT_CALORIES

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

    def calculate_weight_for_target(self, food, target_amount, nutrient_type='carbs'):
        """
        根据目标营养素量计算需要的食物重量

        参数:
            food: 食物字典
            target_amount: 目标量（克）
            nutrient_type: 营养素类型 ('carbs', 'fat', 'protein', 'calories')

        返回:
            需要的食物重量（克）
        """
        if nutrient_type == 'calories':
            if food['calories'] <= 0:
                return 0
            return (target_amount / food['calories']) * 100
        else:
            nutrient_per_100g = food.get(nutrient_type, 0)
            if nutrient_per_100g <= 0:
                return 0
            return (target_amount / nutrient_per_100g) * 100

    def generate_meal_recipe(self, meal_name, nutrient_targets, meal_calories):
        """
        生成单餐食谱

        参数:
            meal_name: 餐名 ('早餐', '午餐', '晚餐')
            nutrient_targets: 营养素目标（包含每种营养素的克数目标）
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

        # 获取营养素目标（克数）
        carbs_target = nutrient_targets['碳水化合物']['grams']
        fat_target = nutrient_targets['脂肪']['grams']
        protein_target = nutrient_targets['蛋白质']['grams']

        # 根据餐名选择不同的食物组合策略
        if meal_name == '早餐':
            recipe = self._generate_breakfast_nutrient_based(
                recipe, carbs_target, fat_target, protein_target, meal_calories
            )
        elif meal_name == '午餐':
            recipe = self._generate_lunch_nutrient_based(
                recipe, carbs_target, fat_target, protein_target, meal_calories
            )
        else:
            recipe = self._generate_dinner_nutrient_based(
                recipe, carbs_target, fat_target, protein_target, meal_calories
            )

        return recipe

    def _add_food_to_recipe(self, recipe, food, weight):
        """
        添加食物到食谱

        参数:
            recipe: 食谱字典
            food: 食物字典
            weight: 重量（克）

        返回:
            更新后的食谱
        """
        if weight <= 0:
            return recipe

        weight = round(weight, 1)
        nutrition = self.calculate_food_nutrition(food, weight)

        recipe['foods'].append({
            'name': food['name'],
            'weight': weight,
            'nutrition': nutrition,
            'category': food['category']
        })

        recipe['total_nutrition']['calories'] += nutrition['calories']
        recipe['total_nutrition']['carbs'] += nutrition['carbs']
        recipe['total_nutrition']['fat'] += nutrition['fat']
        recipe['total_nutrition']['protein'] += nutrition['protein']

        return recipe

    def _generate_breakfast_nutrient_based(self, recipe, carbs_target, fat_target, protein_target, total_calories):
        """
        基于营养素目标生成早餐食谱
        早餐：主食（碳水） + 奶类/蛋类（蛋白质+脂肪） + 可选水果 + 油脂补充
        """
        remaining_carbs = carbs_target
        remaining_fat = fat_target
        remaining_protein = protein_target

        # 1. 选择主食（主要提供碳水）- 约70-80%的碳水
        grain = self.select_random_foods('主食', 1)[0]
        grain_carbs = remaining_carbs * random.uniform(0.7, 0.8)
        grain_weight = self.calculate_weight_for_target(grain, grain_carbs, 'carbs')
        grain_nutrition = self.calculate_food_nutrition(grain, grain_weight)

        recipe = self._add_food_to_recipe(recipe, grain, grain_weight)
        remaining_carbs -= grain_nutrition['carbs']
        remaining_fat -= grain_nutrition['fat']
        remaining_protein -= grain_nutrition['protein']

        # 2. 选择奶类或蛋类（提供蛋白质和脂肪）
        if random.choice([True, False]):
            # 选择奶类
            dairy = self.select_random_foods('奶类', 1)[0]
            # 奶类提供约40-60%的剩余蛋白质
            dairy_protein = max(0, remaining_protein * random.uniform(0.4, 0.6))
            dairy_weight = self.calculate_weight_for_target(dairy, dairy_protein, 'protein')
            dairy_nutrition = self.calculate_food_nutrition(dairy, dairy_weight)

            recipe = self._add_food_to_recipe(recipe, dairy, dairy_weight)
            remaining_carbs -= dairy_nutrition['carbs']
            remaining_fat -= dairy_nutrition['fat']
            remaining_protein -= dairy_nutrition['protein']
        else:
            # 选择蛋类
            egg_candidates = [f for f in self.food_by_category['肉蛋'] if '蛋' in f['name']]
            if egg_candidates:
                egg = random.choice(egg_candidates)
                # 蛋类提供约30-50%的剩余蛋白质
                egg_protein = max(0, remaining_protein * random.uniform(0.3, 0.5))
                egg_weight = self.calculate_weight_for_target(egg, egg_protein, 'protein')
                egg_nutrition = self.calculate_food_nutrition(egg, egg_weight)

                recipe = self._add_food_to_recipe(recipe, egg, egg_weight)
                remaining_carbs -= egg_nutrition['carbs']
                remaining_fat -= egg_nutrition['fat']
                remaining_protein -= egg_nutrition['protein']

        # 3. 可选水果（补充碳水）
        if remaining_carbs > 10 and random.choice([True, False]):
            fruit = self.select_random_foods('水果', 1)[0]
            fruit_carbs = min(remaining_carbs * random.uniform(0.3, 0.5), 30)
            fruit_weight = self.calculate_weight_for_target(fruit, fruit_carbs, 'carbs')
            fruit_nutrition = self.calculate_food_nutrition(fruit, fruit_weight)

            recipe = self._add_food_to_recipe(recipe, fruit, fruit_weight)
            remaining_carbs -= fruit_nutrition['carbs']
            remaining_fat -= fruit_nutrition['fat']
            remaining_protein -= fruit_nutrition['protein']

        # 4. 补充脂肪（使用油脂）- 确保不超过目标
        if remaining_fat > 2:
            oil = self.select_random_foods('油脂', 1)[0]
            # 只补充剩余脂肪的80-90%，确保不超过目标
            oil_fat = remaining_fat * random.uniform(0.8, 0.9)
            oil_weight = self.calculate_weight_for_target(oil, oil_fat, 'fat')
            # 限制油脂用量
            oil_weight = min(oil_weight, 25)
            oil_nutrition = self.calculate_food_nutrition(oil, oil_weight)

            recipe = self._add_food_to_recipe(recipe, oil, oil_weight)
            remaining_fat -= oil_nutrition['fat']

        return recipe

    def _generate_lunch_nutrient_based(self, recipe, carbs_target, fat_target, protein_target, total_calories):
        """
        基于营养素目标生成午餐食谱
        午餐：主食（碳水） + 蔬菜 + 肉类/鱼虾（蛋白质） + 油脂补充
        """
        remaining_carbs = carbs_target
        remaining_fat = fat_target
        remaining_protein = protein_target

        # 1. 选择主食（主要提供碳水）- 约75-85%的碳水
        grain = self.select_random_foods('主食', 1)[0]
        grain_carbs = remaining_carbs * random.uniform(0.75, 0.85)
        grain_weight = self.calculate_weight_for_target(grain, grain_carbs, 'carbs')
        grain_nutrition = self.calculate_food_nutrition(grain, grain_weight)

        recipe = self._add_food_to_recipe(recipe, grain, grain_weight)
        remaining_carbs -= grain_nutrition['carbs']
        remaining_fat -= grain_nutrition['fat']
        remaining_protein -= grain_nutrition['protein']

        # 2. 选择蔬菜（低热量，补充纤维和少量碳水）
        vegetable = self.select_random_foods('蔬菜', 1)[0]
        # 蔬菜提供约10-20%的剩余碳水
        veg_carbs = max(0, remaining_carbs * random.uniform(0.1, 0.2))
        veg_weight = self.calculate_weight_for_target(vegetable, veg_carbs, 'carbs')
        # 蔬菜至少100克
        veg_weight = max(veg_weight, 100)
        veg_nutrition = self.calculate_food_nutrition(vegetable, veg_weight)

        recipe = self._add_food_to_recipe(recipe, vegetable, veg_weight)
        remaining_carbs -= veg_nutrition['carbs']
        remaining_fat -= veg_nutrition['fat']
        remaining_protein -= veg_nutrition['protein']

        # 3. 选择肉类或鱼虾（主要提供蛋白质）
        if random.choice([True, False]):
            # 选择肉类
            meat_candidates = [f for f in self.food_by_category['肉蛋'] if '蛋' not in f['name']]
            if meat_candidates:
                meat = random.choice(meat_candidates)
                # 肉类提供约70-85%的剩余蛋白质
                meat_protein = max(0, remaining_protein * random.uniform(0.7, 0.85))
                meat_weight = self.calculate_weight_for_target(meat, meat_protein, 'protein')
                meat_nutrition = self.calculate_food_nutrition(meat, meat_weight)

                recipe = self._add_food_to_recipe(recipe, meat, meat_weight)
                remaining_carbs -= meat_nutrition['carbs']
                remaining_fat -= meat_nutrition['fat']
                remaining_protein -= meat_nutrition['protein']
        else:
            # 选择鱼虾
            seafood = self.select_random_foods('鱼虾', 1)[0]
            # 鱼虾提供约70-85%的剩余蛋白质
            seafood_protein = max(0, remaining_protein * random.uniform(0.7, 0.85))
            seafood_weight = self.calculate_weight_for_target(seafood, seafood_protein, 'protein')
            seafood_nutrition = self.calculate_food_nutrition(seafood, seafood_weight)

            recipe = self._add_food_to_recipe(recipe, seafood, seafood_weight)
            remaining_carbs -= seafood_nutrition['carbs']
            remaining_fat -= seafood_nutrition['fat']
            remaining_protein -= seafood_nutrition['protein']

        # 4. 可选豆类（补充蛋白质和碳水）
        if remaining_protein > 5 and random.choice([True, False]):
            bean = self.select_random_foods('豆类', 1)[0]
            bean_protein = min(remaining_protein * random.uniform(0.3, 0.5), 20)
            bean_weight = self.calculate_weight_for_target(bean, bean_protein, 'protein')
            bean_nutrition = self.calculate_food_nutrition(bean, bean_weight)

            recipe = self._add_food_to_recipe(recipe, bean, bean_weight)
            remaining_carbs -= bean_nutrition['carbs']
            remaining_fat -= bean_nutrition['fat']
            remaining_protein -= bean_nutrition['protein']

        # 5. 补充脂肪（使用油脂）- 确保不超过目标
        if remaining_fat > 2:
            oil = self.select_random_foods('油脂', 1)[0]
            # 只补充剩余脂肪的80-90%，确保不超过目标
            oil_fat = remaining_fat * random.uniform(0.8, 0.9)
            oil_weight = self.calculate_weight_for_target(oil, oil_fat, 'fat')
            # 限制油脂用量
            oil_weight = min(oil_weight, 35)
            oil_nutrition = self.calculate_food_nutrition(oil, oil_weight)

            recipe = self._add_food_to_recipe(recipe, oil, oil_weight)
            remaining_fat -= oil_nutrition['fat']

        return recipe

    def _generate_dinner_nutrient_based(self, recipe, carbs_target, fat_target, protein_target, total_calories):
        """
        基于营养素目标生成晚餐食谱
        晚餐：主食（碳水，比午餐少） + 蔬菜 + 少量肉类/鱼虾（蛋白质） + 油脂补充
        """
        remaining_carbs = carbs_target
        remaining_fat = fat_target
        remaining_protein = protein_target

        # 1. 选择主食（主要提供碳水，比午餐少）- 约70-80%的碳水
        grain = self.select_random_foods('主食', 1)[0]
        grain_carbs = remaining_carbs * random.uniform(0.7, 0.8)
        grain_weight = self.calculate_weight_for_target(grain, grain_carbs, 'carbs')
        grain_nutrition = self.calculate_food_nutrition(grain, grain_weight)

        recipe = self._add_food_to_recipe(recipe, grain, grain_weight)
        remaining_carbs -= grain_nutrition['carbs']
        remaining_fat -= grain_nutrition['fat']
        remaining_protein -= grain_nutrition['protein']

        # 2. 选择蔬菜（比午餐多）
        vegetable = self.select_random_foods('蔬菜', 1)[0]
        # 蔬菜提供约15-25%的剩余碳水
        veg_carbs = max(0, remaining_carbs * random.uniform(0.15, 0.25))
        veg_weight = self.calculate_weight_for_target(vegetable, veg_carbs, 'carbs')
        # 蔬菜至少150克
        veg_weight = max(veg_weight, 150)
        veg_nutrition = self.calculate_food_nutrition(vegetable, veg_weight)

        recipe = self._add_food_to_recipe(recipe, vegetable, veg_weight)
        remaining_carbs -= veg_nutrition['carbs']
        remaining_fat -= veg_nutrition['fat']
        remaining_protein -= veg_nutrition['protein']

        # 3. 选择肉类或鱼虾（比午餐少）
        if random.choice([True, False]):
            # 选择肉类
            meat_candidates = [f for f in self.food_by_category['肉蛋'] if '蛋' not in f['name']]
            if meat_candidates:
                meat = random.choice(meat_candidates)
                # 肉类提供约60-75%的剩余蛋白质（比午餐少）
                meat_protein = max(0, remaining_protein * random.uniform(0.6, 0.75))
                meat_weight = self.calculate_weight_for_target(meat, meat_protein, 'protein')
                meat_nutrition = self.calculate_food_nutrition(meat, meat_weight)

                recipe = self._add_food_to_recipe(recipe, meat, meat_weight)
                remaining_carbs -= meat_nutrition['carbs']
                remaining_fat -= meat_nutrition['fat']
                remaining_protein -= meat_nutrition['protein']
        else:
            # 选择鱼虾
            seafood = self.select_random_foods('鱼虾', 1)[0]
            # 鱼虾提供约60-75%的剩余蛋白质
            seafood_protein = max(0, remaining_protein * random.uniform(0.6, 0.75))
            seafood_weight = self.calculate_weight_for_target(seafood, seafood_protein, 'protein')
            seafood_nutrition = self.calculate_food_nutrition(seafood, seafood_weight)

            recipe = self._add_food_to_recipe(recipe, seafood, seafood_weight)
            remaining_carbs -= seafood_nutrition['carbs']
            remaining_fat -= seafood_nutrition['fat']
            remaining_protein -= seafood_nutrition['protein']

        # 4. 补充脂肪（使用油脂，比午餐少）- 确保不超过目标
        if remaining_fat > 2:
            oil = self.select_random_foods('油脂', 1)[0]
            # 只补充剩余脂肪的75-85%，确保不超过目标
            oil_fat = remaining_fat * random.uniform(0.75, 0.85)
            oil_weight = self.calculate_weight_for_target(oil, oil_fat, 'fat')
            # 限制油脂用量
            oil_weight = min(oil_weight, 25)
            oil_nutrition = self.calculate_food_nutrition(oil, oil_weight)

            recipe = self._add_food_to_recipe(recipe, oil, oil_weight)
            remaining_fat -= oil_nutrition['fat']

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
