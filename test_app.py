"""
测试脚本
用于验证营养食谱生成器的核心功能
"""

from nutrition_calculator import NutritionCalculator
from recipe_generator import RecipeGenerator


def test_nutrition_calculator():
    """测试营养计算器"""
    print("=" * 60)
    print("测试营养计算器")
    print("=" * 60)

    calculator = NutritionCalculator()

    # 测试数据：30岁男性，身高170cm，体重70kg，轻体力劳动，正常模式
    weight = 70
    height = 170
    age = 30
    gender = '男'
    activity_level = '轻体力劳动'
    mode = '正常'

    print(f"\n测试参数:")
    print(f"  身高: {height} cm")
    print(f"  体重: {weight} kg")
    print(f"  年龄: {age} 岁")
    print(f"  性别: {gender}")
    print(f"  劳动程度: {activity_level}")
    print(f"  模式: {mode}")

    # 计算完整营养方案
    result = calculator.calculate_full_nutrition(
        weight, height, age, gender, activity_level, mode
    )

    print(f"\n计算结果:")
    print(f"  基础代谢率 (BMR): {result['bmr']:.1f} 千卡/天")
    print(f"  每日总能量消耗 (TDEE): {result['daily_expenditure']:.1f} 千卡/天")
    print(f"  目标摄入热量: {result['target_intake']:.1f} 千卡/天")

    print(f"\n三餐热量分配:")
    for meal, calories in result['meal_calories'].items():
        print(f"  {meal}: {calories:.1f} 千卡")

    print(f"\n每日营养素目标:")
    for nutrient, info in result['daily_nutrient_targets'].items():
        print(f"  {nutrient}:")
        print(f"    占比: {info['percentage']:.1f}%")
        print(f"    热量: {info['calories']:.1f} 千卡")
        print(f"    重量: {info['grams']:.1f} 克")

    # 测试减重模式
    print("\n" + "=" * 60)
    print("测试减重模式")
    print("=" * 60)

    mode = '减重'
    result_weight_loss = calculator.calculate_full_nutrition(
        weight, height, age, gender, activity_level, mode
    )

    print(f"\n减重模式目标摄入热量: {result_weight_loss['target_intake']:.1f} 千卡/天")
    print(f"正常模式目标摄入热量: {result['target_intake']:.1f} 千卡/天")
    print(f"差值: {result['target_intake'] - result_weight_loss['target_intake']:.1f} 千卡/天 (约20%)")

    return result


def test_recipe_generator(nutrition_data):
    """测试食谱生成器"""
    print("\n" + "=" * 60)
    print("测试食谱生成器")
    print("=" * 60)

    generator = RecipeGenerator()

    # 生成一日食谱
    daily_recipe = generator.generate_daily_recipe(nutrition_data)

    print(f"\n生成的一日三餐食谱:")

    for meal in daily_recipe['meals']:
        print(f"\n{'=' * 40}")
        print(f"【{meal['meal_name']}】")
        print(f"{'=' * 40}")
        print(f"目标热量: {meal['target_calories']:.1f} 千卡")
        print(f"实际热量: {meal['total_nutrition']['calories']:.1f} 千卡")

        print(f"\n食材:")
        for food in meal['foods']:
            print(f"  • {food['name']}: {food['weight']:.1f} 克")
            print(f"    热量: {food['nutrition']['calories']:.1f} 千卡")
            print(f"    碳水: {food['nutrition']['carbs']:.1f}g")
            print(f"    脂肪: {food['nutrition']['fat']:.1f}g")
            print(f"    蛋白质: {food['nutrition']['protein']:.1f}g")

        print(f"\n本餐营养汇总:")
        print(f"  热量: {meal['total_nutrition']['calories']:.1f} 千卡")
        print(f"  碳水化合物: {meal['total_nutrition']['carbs']:.1f} 克")
        print(f"  脂肪: {meal['total_nutrition']['fat']:.1f} 克")
        print(f"  蛋白质: {meal['total_nutrition']['protein']:.1f} 克")

    print(f"\n{'=' * 40}")
    print("【全天营养汇总】")
    print(f"{'=' * 40}")
    print(f"总热量: {daily_recipe['total_nutrition']['calories']:.1f} 千卡")
    print(f"碳水化合物: {daily_recipe['total_nutrition']['carbs']:.1f} 克")
    print(f"脂肪: {daily_recipe['total_nutrition']['fat']:.1f} 克")
    print(f"蛋白质: {daily_recipe['total_nutrition']['protein']:.1f} 克")

    # 验证热量是否接近目标
    target_calories = nutrition_data['target_intake']
    actual_calories = daily_recipe['total_nutrition']['calories']
    difference = abs(target_calories - actual_calories)
    percentage = (difference / target_calories) * 100

    print(f"\n热量验证:")
    print(f"  目标热量: {target_calories:.1f} 千卡")
    print(f"  实际热量: {actual_calories:.1f} 千卡")
    print(f"  差值: {difference:.1f} 千卡 ({percentage:.1f}%)")

    if percentage < 10:
        print("  ✓ 热量控制在合理范围内")
    else:
        print("  ⚠ 热量偏差较大")


def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("营养食谱生成器 - 功能测试")
    print("=" * 60)

    # 测试营养计算器
    nutrition_data = test_nutrition_calculator()

    # 测试食谱生成器
    test_recipe_generator(nutrition_data)

    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)
    print("\n运行 'python main.py' 启动GUI应用程序。")


if __name__ == "__main__":
    main()
