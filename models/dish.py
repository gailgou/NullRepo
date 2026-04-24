from typing import Optional, Dict, Any, List
from utils.json_handler import JSONHandler
from config import DISHES_FILE, CATEGORIES_FILE
from decimal import Decimal

class DishType:
    SINGLE = "single"
    COMBO = "combo"

class DishStatus:
    ON_SALE = "on_sale"
    OFF_SALE = "off_sale"

class Category:
    def __init__(self):
        self.handler = JSONHandler(CATEGORIES_FILE)
    
    def create_category(self, name: str, sort_order: int = 0) -> Dict[str, Any]:
        category_data = {
            'name': name,
            'sort_order': sort_order
        }
        return self.handler.add(category_data)
    
    def get_all_categories(self) -> List[Dict[str, Any]]:
        categories = self.handler.read()
        return sorted(categories, key=lambda x: x.get('sort_order', 0))
    
    def update_category(self, category_id: int, **updates) -> Optional[Dict[str, Any]]:
        return self.handler.update(category_id, updates)
    
    def delete_category(self, category_id: int) -> bool:
        return self.handler.delete(category_id)

class Dish:
    def __init__(self):
        self.handler = JSONHandler(DISHES_FILE)
        self.category_model = Category()
    
    def create_dish(self, name: str, price: float, category_id: int,
                    dish_type: str = DishType.SINGLE,
                    description: str = "",
                    image: str = "",
                    stock: int = -1,
                    specs: List[Dict[str, Any]] = None,
                    addons: List[Dict[str, Any]] = None,
                    combo_items: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        
        dish_data = {
            'name': name,
            'price': float(Decimal(str(price))),
            'category_id': category_id,
            'dish_type': dish_type,
            'description': description,
            'image': image,
            'stock': stock,
            'status': DishStatus.ON_SALE,
            'specs': specs or [],
            'addons': addons or [],
            'combo_items': combo_items or [],
            'sales_count': 0
        }
        return self.handler.add(dish_data)
    
    def get_dish_by_id(self, dish_id: int) -> Optional[Dict[str, Any]]:
        return self.handler.get_by_id(dish_id)
    
    def get_all_dishes(self, include_off_sale: bool = False) -> List[Dict[str, Any]]:
        dishes = self.handler.read()
        if not include_off_sale:
            dishes = [d for d in dishes if d.get('status') == DishStatus.ON_SALE]
        return dishes
    
    def get_dishes_by_category(self, category_id: int, 
                                include_off_sale: bool = False) -> List[Dict[str, Any]]:
        dishes = self.get_all_dishes(include_off_sale)
        return [d for d in dishes if d.get('category_id') == category_id]
    
    def update_dish(self, dish_id: int, **updates) -> Optional[Dict[str, Any]]:
        return self.handler.update(dish_id, updates)
    
    def update_stock(self, dish_id: int, quantity: int) -> Optional[Dict[str, Any]]:
        dish = self.get_dish_by_id(dish_id)
        if not dish:
            return None
        
        current_stock = dish.get('stock', -1)
        if current_stock == -1:
            return dish
        
        new_stock = current_stock + quantity
        if new_stock < 0:
            raise ValueError("库存不足")
        
        return self.update_dish(dish_id, stock=new_stock)
    
    def toggle_status(self, dish_id: int) -> Optional[Dict[str, Any]]:
        dish = self.get_dish_by_id(dish_id)
        if not dish:
            return None
        
        current_status = dish.get('status', DishStatus.ON_SALE)
        new_status = DishStatus.OFF_SALE if current_status == DishStatus.ON_SALE else DishStatus.ON_SALE
        return self.update_dish(dish_id, status=new_status)
    
    def is_available(self, dish_id: int) -> bool:
        dish = self.get_dish_by_id(dish_id)
        if not dish:
            return False
        if dish.get('status') != DishStatus.ON_SALE:
            return False
        stock = dish.get('stock', -1)
        if stock != -1 and stock <= 0:
            return False
        return True
    
    def calculate_item_price(self, dish_id: int, spec_id: int = None,
                             addon_ids: List[int] = None) -> float:
        dish = self.get_dish_by_id(dish_id)
        if not dish:
            return 0.0
        
        base_price = dish.get('price', 0.0)
        
        if spec_id is not None:
            specs = dish.get('specs', [])
            for spec in specs:
                if spec.get('id') == spec_id:
                    base_price = spec.get('price', base_price)
                    break
        
        if addon_ids:
            addons = dish.get('addons', [])
            for addon_id in addon_ids:
                for addon in addons:
                    if addon.get('id') == addon_id:
                        base_price += addon.get('price', 0.0)
                        break
        
        return float(Decimal(str(base_price)))
    
    def create_default_data(self):
        categories = self.category_model.get_all_categories()
        if not categories:
            cat1 = self.category_model.create_category("热销推荐", 1)
            cat2 = self.category_model.create_category("主食", 2)
            cat3 = self.category_model.create_category("饮品", 3)
            cat4 = self.category_model.create_category("小吃", 4)
            print("已创建默认菜品分类")
            
            self.create_dish(
                name="招牌牛肉饭",
                price=28.0,
                category_id=cat1['id'],
                description="精选澳洲肥牛，搭配秘制酱汁",
                stock=50,
                specs=[
                    {"id": 1, "name": "小份", "price": 22.0},
                    {"id": 2, "name": "中份", "price": 28.0},
                    {"id": 3, "name": "大份", "price": 35.0}
                ],
                addons=[
                    {"id": 1, "name": "加蛋", "price": 3.0},
                    {"id": 2, "name": "加芝士", "price": 5.0},
                    {"id": 3, "name": "加蔬菜", "price": 4.0}
                ]
            )
            
            self.create_dish(
                name="经典汉堡套餐",
                price=38.0,
                category_id=cat1['id'],
                dish_type=DishType.COMBO,
                description="牛肉汉堡 + 薯条 + 可乐",
                stock=-1,
                combo_items=[
                    {"name": "牛肉汉堡", "quantity": 1},
                    {"name": "薯条", "quantity": 1},
                    {"name": "可乐", "quantity": 1}
                ]
            )
            
            self.create_dish(
                name="蛋炒饭",
                price=15.0,
                category_id=cat2['id'],
                stock=100,
                addons=[
                    {"id": 1, "name": "加火腿", "price": 4.0}
                ]
            )
            
            self.create_dish(
                name="珍珠奶茶",
                price=12.0,
                category_id=cat3['id'],
                stock=-1,
                specs=[
                    {"id": 1, "name": "中杯", "price": 12.0},
                    {"id": 2, "name": "大杯", "price": 16.0}
                ],
                addons=[
                    {"id": 1, "name": "加珍珠", "price": 3.0},
                    {"id": 2, "name": "加椰果", "price": 3.0}
                ]
            )
            
            self.create_dish(
                name="炸鸡块",
                price=18.0,
                category_id=cat4['id'],
                stock=80,
                specs=[
                    {"id": 1, "name": "5块", "price": 18.0},
                    {"id": 2, "name": "10块", "price": 32.0}
                ]
            )
            
            print("已创建默认菜品数据")
