from budget_manager import BudgetManager
from statistics_manager import StatisticsManager
from database_manager import DatabaseManager
import random
from datetime import datetime, timedelta
from typing import List, Dict


class TestDataGenerator:
    def __init__(self, budget_manager: BudgetManager = None):
        self.bm = budget_manager or BudgetManager()
        
    def generate_month_data(self, year: int, month: int, 
                           total_budget: float = 10000.0,
                           is_anomaly: bool = False) -> Dict:
        self.bm.set_monthly_budget(year, month, total_budget)
        
        fixed_expenses = [
            ("房租", 3500.0, "住房"),
            ("话费", 120.0, "通讯"),
            ("网费", 80.0, "通讯"),
            ("通勤卡", 200.0, "交通"),
        ]
        
        for name, amount, category in fixed_expenses:
            self.bm.add_fixed_expense(year, month, name, amount, category)
        
        daily_expenses_template = [
            {"desc": "早餐", "min": 10, "max": 30, "category": "餐饮"},
            {"desc": "午餐", "min": 25, "max": 60, "category": "餐饮"},
            {"desc": "晚餐", "min": 30, "max": 80, "category": "餐饮"},
            {"desc": "地铁出行", "min": 5, "max": 15, "category": "交通"},
            {"desc": "打车", "min": 20, "max": 60, "category": "交通"},
            {"desc": "超市购物", "min": 50, "max": 300, "category": "购物"},
            {"desc": "网购", "min": 100, "max": 500, "category": "购物"},
            {"desc": "看电影", "min": 50, "max": 100, "category": "娱乐"},
            {"desc": "聚餐", "min": 150, "max": 400, "category": "餐饮"},
            {"desc": "外卖", "min": 20, "max": 50, "category": "餐饮"},
            {"desc": "水果零食", "min": 30, "max": 100, "category": "餐饮"},
            {"desc": "咖啡饮料", "min": 15, "max": 40, "category": "餐饮"},
        ]
        
        if is_anomaly:
            anomaly_transactions = [
                {"desc": "购买新手机", "amount": 4999.0, "category": "购物"},
                {"desc": "旅游支出", "amount": 2000.0, "category": "娱乐"},
            ]
            for at in anomaly_transactions:
                day = random.randint(1, 28)
                date_str = f"{year}-{month:02d}-{day:02d}"
                self.bm.add_transaction(
                    year, month, at["amount"], at["desc"], at["category"], date_str
                )
        
        num_days = 28
        for day in range(1, num_days + 1):
            num_transactions = random.randint(2, 6)
            date_str = f"{year}-{month:02d}-{day:02d}"
            
            for _ in range(num_transactions):
                expense = random.choice(daily_expenses_template)
                amount = random.uniform(expense["min"], expense["max"])
                amount = round(amount, 2)
                
                desc_variations = {
                    "早餐": ["早餐", "买早餐", "早餐店", "包子铺", "麦当劳早餐"],
                    "午餐": ["午餐", "吃午餐", "午餐外卖", "公司午餐", "快餐店"],
                    "晚餐": ["晚餐", "吃晚餐", "晚餐外卖", "餐厅晚餐", "火锅店"],
                    "地铁出行": ["地铁", "坐地铁", "地铁出行", "地铁站"],
                    "打车": ["打车", "滴滴打车", "出租车", "网约车"],
                    "超市购物": ["超市", "超市购物", "沃尔玛", "家乐福", "永辉超市"],
                    "网购": ["网购", "淘宝购物", "京东购物", "拼多多", "网上购物"],
                    "看电影": ["看电影", "电影票", "电影院", "万达影城"],
                    "聚餐": ["聚餐", "朋友聚餐", "公司聚餐", "家庭聚餐", "饭局"],
                    "外卖": ["外卖", "订外卖", "美团外卖", "饿了么"],
                    "水果零食": ["水果", "买水果", "零食", "水果店", "便利店"],
                    "咖啡饮料": ["咖啡", "星巴克", "瑞幸", "奶茶", "饮料"],
                }
                
                actual_desc = random.choice(desc_variations.get(expense["desc"], [expense["desc"]]))
                
                self.bm.add_transaction(
                    year, month, amount, actual_desc, expense["category"], date_str
                )
        
        summary = self.bm.get_monthly_summary(year, month)
        return summary

    def generate_test_data(self, current_year: int = 2026) -> List[Dict]:
        months_to_generate = [
            (current_year, 1, 10000.0, False),
            (current_year, 2, 10000.0, False),
            (current_year, 3, 10000.0, True),
        ]
        
        results = []
        for year, month, budget, is_anomaly in months_to_generate:
            print(f"正在生成 {year}年{month}月 的测试数据...")
            summary = self.generate_month_data(year, month, budget, is_anomaly)
            results.append({
                "year": year,
                "month": month,
                "summary": summary
            })
            print(f"  总预算: ¥{summary.get('total_budget', 0):,.2f}")
            print(f"  总支出: ¥{summary.get('total_expenses', 0):,.2f}")
            print(f"  剩余预算: ¥{summary.get('remaining_budget', 0):,.2f}")
            print()
        
        return results


def initialize_with_test_data():
    db = DatabaseManager()
    bm = BudgetManager(db)
    generator = TestDataGenerator(bm)
    
    print("="*60)
    print("正在初始化月度预算管理系统...")
    print("="*60)
    print()
    
    current_year = datetime.now().year
    
    print("正在生成测试数据（1-3月）...")
    print("-"*60)
    results = generator.generate_test_data(current_year)
    
    print("="*60)
    print("测试数据生成完成！")
    print("="*60)
    print()
    
    sm = StatisticsManager(bm)
    
    print("生成1月报告...")
    print(sm.generate_full_report_text(current_year, 1))
    print()
    
    print("生成2月报告...")
    print(sm.generate_full_report_text(current_year, 2))
    print()
    
    print("生成3月报告（含异常数据）...")
    print(sm.generate_full_report_text(current_year, 3))
    print()
    
    print("月度对比分析...")
    print(sm.compare_months([(current_year, 1), (current_year, 2), (current_year, 3)]))
    print()
    
    return bm, sm


if __name__ == "__main__":
    initialize_with_test_data()
