"""
营养计算模块
负责计算每日所需热量、营养素配比等
"""

import random
from food_data import (
    ACTIVITY_LEVELS,
    MODE_COEFFICIENTS,
    MEAL_RATIOS,
    NUTRIENT_RANGES,
    NUTRIENT_CALORIES,
)


class NutritionCalculator:
    """营养计算器类"""

    def __init__(self):
        pass

    def calculate_bmr(self, weight, height, age, gender):
        """
        计算基础代谢率 (BMR)
        使用 Mifflin-St Jeor 公式

        参数:
            weight: 体重 (kg)
            height: 身高 (cm)
            age: 年龄 (岁)
            gender: 性别 ('男' 或 '女')

        返回:
            基础代谢率 (千卡/天)
        """
        if gender == '男':
            bmr = 10 * weight + 6.25 * height - 5 * age + 5
        else:
            bmr = 10 * weight + 6.25 * height - 5 * age - 161

        return bmr

    def calculate_daily_expenditure(self, bmr, activity_level):
        """
        计算每日总能量消耗 (TDEE)

        参数:
            bmr: 基础代谢率
            activity_level: 劳动强度 ('轻体力劳动', '中体力劳动', '重体力劳动')

        返回:
            每日总能量消耗 (千卡/天)
        """
        activity_coefficient = ACTIVITY_LEVELS.get(activity_level, 1.375)
        return bmr * activity_coefficient

    def calculate_target_intake(self, daily_expenditure, mode):
        """
        计算目标摄入热量

        参数:
            daily_expenditure: 每日总能量消耗
            mode: 模式 ('正常' 或 '减重')

        返回:
            目标摄入热量 (千卡/天)
        """
        mode_coefficient = MODE_COEFFICIENTS.get(mode, 1.0)
        return daily_expenditure * mode_coefficient

    def calculate_meal_calories(self, target_intake):
        """
        计算三餐的热量分配

        参数:
            target_intake: 目标摄入热量

        返回:
            字典，包含三餐的热量
        """
        meal_calories = {}
        for meal, ratio in MEAL_RATIOS.items():
            meal_calories[meal] = target_intake * ratio

        return meal_calories

    def calculate_nutrient_targets(self, total_calories):
        """
        计算营养素目标（碳水化合物、脂肪、蛋白质）

        参数:
            total_calories: 总热量

        返回:
            字典，包含各营养素的目标热量和克数
        """
        nutrient_targets = {}

        for nutrient, (min_pct, max_pct) in NUTRIENT_RANGES.items():
            # 在范围内随机选择一个百分比
            target_pct = random.uniform(min_pct, max_pct)
            target_calories = total_calories * (target_pct / 100)
            target_grams = target_calories / NUTRIENT_CALORIES[nutrient]

            nutrient_targets[nutrient] = {
                'percentage': target_pct,
                'calories': target_calories,
                'grams': target_grams
            }

        return nutrient_targets

    def calculate_meal_nutrient_targets(self, meal_calories):
        """
        计算每餐的营养素目标

        参数:
            meal_calories: 三餐的热量分配

        返回:
            字典，包含每餐的营养素目标
        """
        meal_nutrient_targets = {}

        for meal, calories in meal_calories.items():
            meal_nutrient_targets[meal] = self.calculate_nutrient_targets(calories)

        return meal_nutrient_targets

    def calculate_full_nutrition(self, weight, height, age, gender, activity_level, mode):
        """
        计算完整的营养方案

        参数:
            weight: 体重 (kg)
            height: 身高 (cm)
            age: 年龄 (岁)
            gender: 性别 ('男' 或 '女')
            activity_level: 劳动强度
            mode: 模式 ('正常' 或 '减重')

        返回:
            字典，包含完整的营养计算结果
        """
        bmr = self.calculate_bmr(weight, height, age, gender)
        daily_expenditure = self.calculate_daily_expenditure(bmr, activity_level)
        target_intake = self.calculate_target_intake(daily_expenditure, mode)
        meal_calories = self.calculate_meal_calories(target_intake)
        daily_nutrient_targets = self.calculate_nutrient_targets(target_intake)
        meal_nutrient_targets = self.calculate_meal_nutrient_targets(meal_calories)

        return {
            'bmr': bmr,
            'daily_expenditure': daily_expenditure,
            'target_intake': target_intake,
            'meal_calories': meal_calories,
            'daily_nutrient_targets': daily_nutrient_targets,
            'meal_nutrient_targets': meal_nutrient_targets,
        }
