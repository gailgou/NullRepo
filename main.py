"""
营养食谱生成器
桌面应用程序 - 支持Mac OS
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from nutrition_calculator import NutritionCalculator
from recipe_generator import RecipeGenerator


class NutritionRecipeApp:
    """营养食谱生成器应用类"""

    def __init__(self, root):
        self.root = root
        self.root.title("营养食谱生成器")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

        # 初始化计算器和生成器
        self.calculator = NutritionCalculator()
        self.generator = RecipeGenerator()

        # 创建界面
        self.create_widgets()

    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(5, weight=1)

        # 标题
        title_label = ttk.Label(main_frame, text="营养食谱生成器", font=("Arial", 18, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # 用户信息输入区域
        input_frame = ttk.LabelFrame(main_frame, text="用户信息", padding="10")
        input_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        input_frame.columnconfigure(1, weight=1)
        input_frame.columnconfigure(3, weight=1)

        # 身高
        ttk.Label(input_frame, text="身高 (cm):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.height_var = tk.StringVar(value="170")
        height_entry = ttk.Entry(input_frame, textvariable=self.height_var, width=15)
        height_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)

        # 体重
        ttk.Label(input_frame, text="体重 (kg):").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        self.weight_var = tk.StringVar(value="70")
        weight_entry = ttk.Entry(input_frame, textvariable=self.weight_var, width=15)
        weight_entry.grid(row=0, column=3, sticky=tk.W, padx=5, pady=5)

        # 年龄
        ttk.Label(input_frame, text="年龄 (岁):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.age_var = tk.StringVar(value="30")
        age_entry = ttk.Entry(input_frame, textvariable=self.age_var, width=15)
        age_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)

        # 性别
        ttk.Label(input_frame, text="性别:").grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        self.gender_var = tk.StringVar(value="男")
        gender_combo = ttk.Combobox(input_frame, textvariable=self.gender_var, values=["男", "女"], width=12, state="readonly")
        gender_combo.grid(row=1, column=3, sticky=tk.W, padx=5, pady=5)

        # 劳动程度
        ttk.Label(input_frame, text="劳动程度:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.activity_var = tk.StringVar(value="轻体力劳动")
        activity_combo = ttk.Combobox(
            input_frame,
            textvariable=self.activity_var,
            values=["轻体力劳动", "中体力劳动", "重体力劳动"],
            width=15,
            state="readonly"
        )
        activity_combo.grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)

        # 模式选择
        ttk.Label(input_frame, text="模式:").grid(row=2, column=2, sticky=tk.W, padx=5, pady=5)
        self.mode_var = tk.StringVar(value="正常")
        mode_combo = ttk.Combobox(
            input_frame,
            textvariable=self.mode_var,
            values=["正常", "减重"],
            width=12,
            state="readonly"
        )
        mode_combo.grid(row=2, column=3, sticky=tk.W, padx=5, pady=5)

        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)

        generate_btn = ttk.Button(button_frame, text="生成食谱", command=self.generate_recipe)
        generate_btn.grid(row=0, column=0, padx=10)

        regenerate_btn = ttk.Button(button_frame, text="重新生成", command=self.regenerate_recipe)
        regenerate_btn.grid(row=0, column=1, padx=10)

        clear_btn = ttk.Button(button_frame, text="清空结果", command=self.clear_results)
        clear_btn.grid(row=0, column=2, padx=10)

        # 营养计算结果区域
        nutrition_frame = ttk.LabelFrame(main_frame, text="营养计算结果", padding="10")
        nutrition_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        nutrition_frame.columnconfigure(0, weight=1)
        nutrition_frame.columnconfigure(1, weight=1)

        self.nutrition_text = scrolledtext.ScrolledText(nutrition_frame, width=80, height=8, wrap=tk.WORD)
        self.nutrition_text.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E))

        # 食谱结果区域
        recipe_frame = ttk.LabelFrame(main_frame, text="生成的食谱", padding="10")
        recipe_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        recipe_frame.columnconfigure(0, weight=1)
        recipe_frame.rowconfigure(0, weight=1)

        self.recipe_text = scrolledtext.ScrolledText(recipe_frame, width=80, height=20, wrap=tk.WORD)
        self.recipe_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 存储当前的营养数据，用于重新生成
        self.current_nutrition_data = None

    def validate_inputs(self):
        """验证用户输入"""
        try:
            height = float(self.height_var.get())
            weight = float(self.weight_var.get())
            age = int(self.age_var.get())

            if height <= 0 or height > 250:
                raise ValueError("身高应在0-250cm之间")
            if weight <= 0 or weight > 300:
                raise ValueError("体重应在0-300kg之间")
            if age <= 0 or age > 120:
                raise ValueError("年龄应在0-120岁之间")

            return True, height, weight, age
        except ValueError as e:
            return False, None, None, None

    def generate_recipe(self):
        """生成食谱"""
        # 验证输入
        valid, height, weight, age = self.validate_inputs()
        if not valid:
            messagebox.showerror("输入错误", "请输入有效的数值！\n身高: 0-250cm\n体重: 0-300kg\n年龄: 0-120岁")
            return

        gender = self.gender_var.get()
        activity_level = self.activity_var.get()
        mode = self.mode_var.get()

        # 计算营养数据
        self.current_nutrition_data = self.calculator.calculate_full_nutrition(
            weight, height, age, gender, activity_level, mode
        )

        # 显示营养计算结果
        self.display_nutrition_results()

        # 生成并显示食谱
        self.display_recipe()

    def regenerate_recipe(self):
        """重新生成食谱（使用相同的营养数据）"""
        if self.current_nutrition_data is None:
            messagebox.showwarning("提示", "请先生成一次食谱！")
            return

        # 重新生成食谱
        self.display_recipe()

    def clear_results(self):
        """清空结果"""
        self.nutrition_text.delete(1.0, tk.END)
        self.recipe_text.delete(1.0, tk.END)
        self.current_nutrition_data = None

    def display_nutrition_results(self):
        """显示营养计算结果"""
        self.nutrition_text.delete(1.0, tk.END)

        data = self.current_nutrition_data

        result = "=" * 60 + "\n"
        result += "营养计算结果\n"
        result += "=" * 60 + "\n\n"

        result += f"基础代谢率 (BMR): {data['bmr']:.1f} 千卡/天\n"
        result += f"每日总能量消耗 (TDEE): {data['daily_expenditure']:.1f} 千卡/天\n"
        result += f"目标摄入热量: {data['target_intake']:.1f} 千卡/天\n\n"

        result += "三餐热量分配:\n"
        for meal, calories in data['meal_calories'].items():
            result += f"  {meal}: {calories:.1f} 千卡\n"
        result += "\n"

        result += "每日营养素目标:\n"
        for nutrient, info in data['daily_nutrient_targets'].items():
            result += f"  {nutrient}:\n"
            result += f"    占比: {info['percentage']:.1f}%\n"
            result += f"    热量: {info['calories']:.1f} 千卡\n"
            result += f"    重量: {info['grams']:.1f} 克\n"

        self.nutrition_text.insert(tk.END, result)

    def display_recipe(self):
        """显示食谱"""
        self.recipe_text.delete(1.0, tk.END)

        # 生成食谱
        daily_recipe = self.generator.generate_daily_recipe(self.current_nutrition_data)

        result = "=" * 60 + "\n"
        result += "一日三餐食谱\n"
        result += "=" * 60 + "\n\n"

        # 显示每餐
        for meal in daily_recipe['meals']:
            result += "-" * 50 + "\n"
            result += f"【{meal['meal_name']}】\n"
            result += f"目标热量: {meal['target_calories']:.1f} 千卡\n"
            result += f"实际热量: {meal['total_nutrition']['calories']:.1f} 千卡\n"
            result += "-" * 50 + "\n\n"

            result += "食材:\n"
            for food in meal['foods']:
                result += f"  • {food['name']}: {food['weight']:.1f} 克\n"
                result += f"    热量: {food['nutrition']['calories']:.1f} 千卡 | "
                result += f"碳水: {food['nutrition']['carbs']:.1f}g | "
                result += f"脂肪: {food['nutrition']['fat']:.1f}g | "
                result += f"蛋白质: {food['nutrition']['protein']:.1f}g\n"

            result += "\n"
            result += f"本餐营养汇总:\n"
            result += f"  热量: {meal['total_nutrition']['calories']:.1f} 千卡\n"
            result += f"  碳水化合物: {meal['total_nutrition']['carbs']:.1f} 克\n"
            result += f"  脂肪: {meal['total_nutrition']['fat']:.1f} 克\n"
            result += f"  蛋白质: {meal['total_nutrition']['protein']:.1f} 克\n\n"

        # 显示全天汇总
        result += "=" * 60 + "\n"
        result += "【全天营养汇总】\n"
        result += "=" * 60 + "\n"
        result += f"总热量: {daily_recipe['total_nutrition']['calories']:.1f} 千卡\n"
        result += f"碳水化合物: {daily_recipe['total_nutrition']['carbs']:.1f} 克\n"
        result += f"脂肪: {daily_recipe['total_nutrition']['fat']:.1f} 克\n"
        result += f"蛋白质: {daily_recipe['total_nutrition']['protein']:.1f} 克\n"

        self.recipe_text.insert(tk.END, result)


def main():
    """主函数"""
    root = tk.Tk()

    # 设置Mac OS风格
    try:
        # 尝试使用Mac OS的主题
        style = ttk.Style()
        style.theme_use('aqua')  # Mac OS的主题
    except:
        pass

    app = NutritionRecipeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
