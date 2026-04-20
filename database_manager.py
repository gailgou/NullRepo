import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple


class DatabaseManager:
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), 'budget.db')
        self.db_path = db_path
        self.init_database()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            keywords TEXT
        )
        ''')

        cursor.execute('''
        CREATE TABLE IF NOT EXISTS monthly_budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER NOT NULL,
            month INTEGER NOT NULL,
            total_budget REAL NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(year, month)
        )
        ''')

        cursor.execute('''
        CREATE TABLE IF NOT EXISTS fixed_expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            monthly_budget_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            amount REAL NOT NULL DEFAULT 0,
            category_id INTEGER,
            is_recurring INTEGER DEFAULT 1,
            FOREIGN KEY (monthly_budget_id) REFERENCES monthly_budgets(id),
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
        ''')

        cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            monthly_budget_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            category_id INTEGER,
            transaction_date DATE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (monthly_budget_id) REFERENCES monthly_budgets(id),
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
        ''')

        self._init_default_categories(cursor)

        conn.commit()
        conn.close()

    def _init_default_categories(self, cursor):
        default_categories = [
            ('餐饮', '日常餐饮支出', '餐饮,吃饭,餐厅,外卖,早餐,午餐,晚餐,美食'),
            ('交通', '交通出行支出', '交通,打车,地铁,公交,出租车,网约车,滴滴'),
            ('购物', '日常购物支出', '购物,超市,商场,网购,淘宝,京东,拼多多'),
            ('娱乐', '娱乐休闲支出', '娱乐,电影,游戏,旅游,休闲'),
            ('住房', '住房相关支出', '房租,水电,物业,住房'),
            ('通讯', '通讯费用', '话费,网费,手机,通讯'),
            ('医疗', '医疗健康支出', '医疗,医院,药品,看病,体检'),
            ('教育', '教育培训支出', '教育,培训,学习,课程,书本'),
            ('投资', '投资理财支出', '投资,理财,基金,股票'),
            ('其他', '其他支出', '其他,杂项,未知')
        ]

        for name, description, keywords in default_categories:
            cursor.execute('''
            INSERT OR IGNORE INTO categories (name, description, keywords)
            VALUES (?, ?, ?)
            ''', (name, description, keywords))

    def add_monthly_budget(self, year: int, month: int, total_budget: float) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
        INSERT OR REPLACE INTO monthly_budgets (year, month, total_budget, updated_at)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (year, month, total_budget))
        budget_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return budget_id

    def get_monthly_budget(self, year: int, month: int) -> Optional[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
        SELECT * FROM monthly_budgets WHERE year = ? AND month = ?
        ''', (year, month))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def add_fixed_expense(self, budget_id: int, name: str, amount: float, 
                          category_id: Optional[int] = None, is_recurring: bool = True) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
        INSERT INTO fixed_expenses (monthly_budget_id, name, amount, category_id, is_recurring)
        VALUES (?, ?, ?, ?, ?)
        ''', (budget_id, name, amount, category_id, 1 if is_recurring else 0))
        expense_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return expense_id

    def get_fixed_expenses(self, budget_id: int) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
        SELECT fe.*, c.name as category_name
        FROM fixed_expenses fe
        LEFT JOIN categories c ON fe.category_id = c.id
        WHERE fe.monthly_budget_id = ?
        ''', (budget_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def add_transaction(self, budget_id: int, amount: float, description: str, 
                        category_id: Optional[int], transaction_date: str) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
        INSERT INTO transactions (monthly_budget_id, amount, description, category_id, transaction_date)
        VALUES (?, ?, ?, ?, ?)
        ''', (budget_id, amount, description, category_id, transaction_date))
        transaction_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return transaction_id

    def get_transactions(self, budget_id: int) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
        SELECT t.*, c.name as category_name
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        WHERE t.monthly_budget_id = ?
        ORDER BY t.transaction_date DESC
        ''', (budget_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_all_transactions_by_month(self, year: int, month: int) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
        SELECT t.*, c.name as category_name, mb.year, mb.month
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        LEFT JOIN monthly_budgets mb ON t.monthly_budget_id = mb.id
        WHERE mb.year = ? AND mb.month = ?
        ORDER BY t.transaction_date DESC
        ''', (year, month))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_categories(self) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM categories')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_category_by_id(self, category_id: int) -> Optional[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM categories WHERE id = ?', (category_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_monthly_expenses_summary(self, year: int, month: int) -> Dict:
        budget = self.get_monthly_budget(year, month)
        if not budget:
            return {}

        budget_id = budget['id']
        fixed_expenses = self.get_fixed_expenses(budget_id)
        transactions = self.get_transactions(budget_id)

        total_fixed = sum(fe['amount'] for fe in fixed_expenses)
        total_transactions = sum(t['amount'] for t in transactions)
        total_expenses = total_fixed + total_transactions
        remaining = budget['total_budget'] - total_expenses

        return {
            'total_budget': budget['total_budget'],
            'total_fixed_expenses': total_fixed,
            'total_daily_expenses': total_transactions,
            'total_expenses': total_expenses,
            'remaining_budget': remaining,
            'budget_utilization': (total_expenses / budget['total_budget'] * 100) if budget['total_budget'] > 0 else 0
        }

    def get_category_expenses(self, year: int, month: int) -> List[Dict]:
        budget = self.get_monthly_budget(year, month)
        if not budget:
            return []

        budget_id = budget['id']
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
        SELECT c.id, c.name, 
               COALESCE(SUM(t.amount), 0) as total_amount,
               COUNT(t.id) as transaction_count
        FROM categories c
        LEFT JOIN transactions t ON c.id = t.category_id AND t.monthly_budget_id = ?
        GROUP BY c.id, c.name
        HAVING total_amount > 0
        ORDER BY total_amount DESC
        ''', (budget_id,))

        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_available_months(self) -> List[Tuple[int, int]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
        SELECT DISTINCT year, month FROM monthly_budgets
        ORDER BY year DESC, month DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        return [(row['year'], row['month']) for row in rows]

    def delete_transaction(self, transaction_id: int) -> bool:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM transactions WHERE id = ?', (transaction_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted

    def update_monthly_budget(self, year: int, month: int, total_budget: float) -> bool:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
        UPDATE monthly_budgets 
        SET total_budget = ?, updated_at = CURRENT_TIMESTAMP
        WHERE year = ? AND month = ?
        ''', (total_budget, year, month))
        updated = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return updated

    def delete_fixed_expense(self, expense_id: int) -> bool:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM fixed_expenses WHERE id = ?', (expense_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted

    def delete_month_data(self, year: int, month: int) -> bool:
        budget = self.get_monthly_budget(year, month)
        if not budget:
            return False
        
        budget_id = budget['id']
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('DELETE FROM transactions WHERE monthly_budget_id = ?', (budget_id,))
            cursor.execute('DELETE FROM fixed_expenses WHERE monthly_budget_id = ?', (budget_id,))
            cursor.execute('DELETE FROM monthly_budgets WHERE id = ?', (budget_id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            conn.rollback()
            conn.close()
            print(f"删除月度数据失败: {e}")
            return False
