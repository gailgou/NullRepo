"""
测试脚本
用于验证营养食谱生成器的核心功能
重点验证营养比例是否符合要求：碳水50-60%、脂肪20-30%、蛋白质10-20%
"""

from nutrition_calculator import NutritionCalculator
from recipe_generator import RecipeGenerator
from food_data import NUTRIENT_CALORIES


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

    print(f"\n每日营养素目标（按能量比例）:")
    for nutrient, info in result['daily_nutrient_targets'].items():
        # 计算能量占比
        energy_pct = (info['calories'] / result['target_intake']) * 100
        print(f"  {nutrient}:")
        print(f"    能量占比: {info['percentage']:.1f}%")
        print(f"    热量: {info['calories']:.1f} 千卡")
        print(f"    重量: {info['grams']:.1f} 克")
        print(f"    验证能量占比: {energy_pct:.1f}%")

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
    """测试食谱生成器，并验证营养比例"""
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

    # 验证营养比例（按能量计算）
    print(f"\n{'=' * 40}")
    print("【营养比例验证】")
    print(f"{'=' * 40}")

    total_calories = daily_recipe['total_nutrition']['calories']

    # 计算各营养素的能量
    carbs_energy = daily_recipe['total_nutrition']['carbs'] * NUTRIENT_CALORIES['碳水化合物']
    fat_energy = daily_recipe['total_nutrition']['fat'] * NUTRIENT_CALORIES['脂肪']
    protein_energy = daily_recipe['total_nutrition']['protein'] * NUTRIENT_CALORIES['蛋白质']

    # 计算能量占比
    if total_calories > 0:
        carbs_pct = (carbs_energy / total_calories) * 100
        fat_pct = (fat_energy / total_calories) * 100
        protein_pct = (protein_energy / total_calories) * 100
    else:
        carbs_pct = fat_pct = protein_pct = 0

    print(f"\n目标比例范围:")
    print(f"  碳水化合物: 50%-60%")
    print(f"  脂肪: 20%-30%")
    print(f"  蛋白质: 10%-20%")

    print(f"\n实际能量占比:")
    print(f"  碳水化合物: {carbs_pct:.1f}% (目标: 50-60%) {'✓' if 50 <= carbs_pct <= 60 else '✗'}")
    print(f"  脂肪: {fat_pct:.1f}% (目标: 20-30%) {'✓' if 20 <= fat_pct <= 30 else '✗'}")
    print(f"  蛋白质: {protein_pct:.1f}% (目标: 10-20%) {'✓' if 10 <= protein_pct <= 20 else '✗'}")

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

    # 验证各营养素比例是否在范围内
    all_valid = True
    if not (50 <= carbs_pct <= 60):
        all_valid = False
    if not (20 <= fat_pct <= 30):
        all_valid = False
    if not (10 <= protein_pct <= 20):
        all_valid = False

    if all_valid:
        print(f"\n✓ 所有营养素比例均在目标范围内！")
    else:
        print(f"\n⚠ 部分营养素比例超出目标范围")

    return daily_recipe, nutrition_data


def run_multiple_tests(num_tests=5):
    """运行多次测试以验证稳定性"""
    print("\n" + "=" * 60)
    print(f"运行 {num_tests} 次测试以验证稳定性")
    print("=" * 60)

    calculator = NutritionCalculator()
    generator = RecipeGenerator()

    weight = 70
    height = 170
    age = 30
    gender = '男'
    activity_level = '轻体力劳动'
    mode = '正常'

    nutrition_data = calculator.calculate_full_nutrition(
        weight, height, age, gender, activity_level, mode
    )

    results = []

    for i in range(num_tests):
        print(f"\n--- 测试 {i+1} ---")
        daily_recipe = generator.generate_daily_recipe(nutrition_data)

        total_calories = daily_recipe['total_nutrition']['calories']
        carbs_energy = daily_recipe['total_nutrition']['carbs'] * NUTRIENT_CALORIES['碳水化合物']
        fat_energy = daily_recipe['total_nutrition']['fat'] * NUTRIENT_CALORIES['脂肪']
        protein_energy = daily_recipe['total_nutrition']['protein'] * NUTRIENT_CALORIES['蛋白质']

        if total_calories > 0:
            carbs_pct = (carbs_energy / total_calories) * 100
            fat_pct = (fat_energy / total_calories) * 100
            protein_pct = (protein_energy / total_calories) * 100
        else:
            carbs_pct = fat_pct = protein_pct = 0

        results.append({
            'test': i+1,
            'calories': total_calories,
            'carbs_pct': carbs_pct,
            'fat_pct': fat_pct,
            'protein_pct': protein_pct,
            'carbs_valid': 50 <= carbs_pct <= 60,
            'fat_valid': 20 <= fat_pct <= 30,
            'protein_valid': 10 <= protein_pct <= 20,
        })

        print(f"  热量: {total_calories:.1f} 千卡")
        print(f"  碳水: {carbs_pct:.1f}% {'✓' if 50 <= carbs_pct <= 60 else '✗'}")
        print(f"  脂肪: {fat_pct:.1f}% {'✓' if 20 <= fat_pct <= 30 else '✗'}")
        print(f"  蛋白质: {protein_pct:.1f}% {'✓' if 10 <= protein_pct <= 20 else '✗'}")

    # 统计结果
    print(f"\n{'=' * 40}")
    print("【测试统计】")
    print(f"{'=' * 40}")

    valid_count = sum(1 for r in results if r['carbs_valid'] and r['fat_valid'] and r['protein_valid'])
    print(f"全部符合比例的测试: {valid_count}/{num_tests}")

    avg_carbs = sum(r['carbs_pct'] for r in results) / num_tests
    avg_fat = sum(r['fat_pct'] for r in results) / num_tests
    avg_protein = sum(r['protein_pct'] for r in results) / num_tests

    print(f"\n平均比例:")
    print(f"  碳水化合物: {avg_carbs:.1f}%")
    print(f"  脂肪: {avg_fat:.1f}%")
    print(f"  蛋白质: {avg_protein:.1f}%")


def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("营养食谱生成器 - 功能测试")
    print("=" * 60)

    # 测试营养计算器
    nutrition_data = test_nutrition_calculator()

    # 测试食谱生成器
    test_recipe_generator(nutrition_data)

    # 运行多次测试
    run_multiple_tests(5)

    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)
    print("\n运行 'python3 main.py' 启动GUI应用程序。")


if __name__ == "__main__":
    main()
