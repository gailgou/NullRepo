from database_manager import DatabaseManager
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import re


class BudgetManager:
    def __init__(self, db_manager: DatabaseManager = None):
        self.db = db_manager or DatabaseManager()
        self.categories = self.db.get_categories()
        self.category_keywords = self._build_category_keywords()

    def _build_category_keywords(self) -> Dict[int, List[str]]:
        keywords_dict = {}
        for category in self.categories:
            if category['keywords']:
                keywords = [k.strip().lower() for k in category['keywords'].split(',')]
                keywords_dict[category['id']] = keywords
        return keywords_dict

    def auto_categorize(self, description: str) -> Optional[int]:
        if not description:
            return None
        
        desc_lower = description.lower()
        
        for category_id, keywords in self.category_keywords.items():
            for keyword in keywords:
                if keyword in desc_lower:
                    return category_id
        
        for category in self.categories:
            if category['name'] == '其他':
                return category['id']
        
        return None

    def set_monthly_budget(self, year: int, month: int, total_budget: float) -> int:
        return self.db.add_monthly_budget(year, month, total_budget)

    def add_fixed_expense(self, year: int, month: int, name: str, amount: float, 
                          category_name: Optional[str] = None, is_recurring: bool = True) -> int:
        budget = self.db.get_monthly_budget(year, month)
        if not budget:
            budget_id = self.set_monthly_budget(year, month, 0)
        else:
            budget_id = budget['id']

        category_id = None
        if category_name:
            for cat in self.categories:
                if cat['name'] == category_name:
                    category_id = cat['id']
                    break

        return self.db.add_fixed_expense(budget_id, name, amount, category_id, is_recurring)

    def add_transaction(self, year: int, month: int, amount: float, description: str,
                       category_name: Optional[str] = None, 
                       transaction_date: Optional[str] = None) -> Tuple[int, str]:
        budget = self.db.get_monthly_budget(year, month)
        if not budget:
            budget_id = self.set_monthly_budget(year, month, 0)
        else:
            budget_id = budget['id']

        if transaction_date is None:
            transaction_date = datetime.now().strftime('%Y-%m-%d')

        category_id = None
        if category_name:
            for cat in self.categories:
                if cat['name'] == category_name:
                    category_id = cat['id']
                    break
        
        if category_id is None:
            category_id = self.auto_categorize(description)

        transaction_id = self.db.add_transaction(
            budget_id, amount, description, category_id, transaction_date
        )

        actual_category_name = '未分类'
        if category_id:
            cat = self.db.get_category_by_id(category_id)
            if cat:
                actual_category_name = cat['name']

        return transaction_id, actual_category_name

    def get_monthly_summary(self, year: int, month: int) -> Dict:
        return self.db.get_monthly_expenses_summary(year, month)

    def get_category_breakdown(self, year: int, month: int) -> List[Dict]:
        return self.db.get_category_expenses(year, month)

    def check_budget_status(self, year: int, month: int) -> Dict:
        summary = self.get_monthly_summary(year, month)
        if not summary:
            return {'status': 'no_budget', 'message': '未设置月度预算'}

        remaining = summary['remaining_budget']
        utilization = summary['budget_utilization']

        if remaining < 0:
            return {
                'status': 'over_budget',
                'message': f'警告：已超预算 ¥{abs(remaining):.2f}！',
                'remaining': remaining,
                'utilization': utilization
            }
        elif utilization >= 90:
            return {
                'status': 'warning',
                'message': f'注意：预算已使用 {utilization:.1f}%，剩余 ¥{remaining:.2f}',
                'remaining': remaining,
                'utilization': utilization
            }
        elif utilization >= 70:
            return {
                'status': 'caution',
                'message': f'预算已使用 {utilization:.1f}%，剩余 ¥{remaining:.2f}',
                'remaining': remaining,
                'utilization': utilization
            }
        else:
            return {
                'status': 'healthy',
                'message': f'预算状况良好，已使用 {utilization:.1f}%，剩余 ¥{remaining:.2f}',
                'remaining': remaining,
                'utilization': utilization
            }

    def get_transactions(self, year: int, month: int) -> List[Dict]:
        budget = self.db.get_monthly_budget(year, month)
        if not budget:
            return []
        return self.db.get_transactions(budget['id'])

    def get_fixed_expenses(self, year: int, month: int) -> List[Dict]:
        budget = self.db.get_monthly_budget(year, month)
        if not budget:
            return []
        return self.db.get_fixed_expenses(budget['id'])

    def get_available_months(self) -> List[Tuple[int, int]]:
        return self.db.get_available_months()

    def delete_transaction(self, transaction_id: int) -> bool:
        return self.db.delete_transaction(transaction_id)

    def update_monthly_budget(self, year: int, month: int, total_budget: float) -> bool:
        return self.db.update_monthly_budget(year, month, total_budget)

    def delete_fixed_expense(self, expense_id: int) -> bool:
        return self.db.delete_fixed_expense(expense_id)

    def delete_month_data(self, year: int, month: int) -> bool:
        return self.db.delete_month_data(year, month)

    def get_categories(self) -> List[Dict]:
        return self.categories

    def get_category_names(self) -> List[str]:
        return [cat['name'] for cat in self.categories]
