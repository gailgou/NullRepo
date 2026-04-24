from typing import Optional, Dict, Any, List
from utils.json_handler import JSONHandler
from config import ORDERS_FILE, SERVICE_FEE_RATE, TAKEAWAY_PACKAGE_FEE
from decimal import Decimal
from datetime import datetime

class OrderType:
    DINE_IN = "dine_in"
    TAKEAWAY = "takeaway"

class OrderStatus:
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    PREPARING = "preparing"
    READY = "ready"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Order:
    def __init__(self):
        self.handler = JSONHandler(ORDERS_FILE)
    
    def create_order(self, order_type: str,
                     items: List[Dict[str, Any]],
                     customer_name: str = "",
                     customer_phone: str = "",
                     table_number: str = "",
                     notes: str = "",
                     taste_preferences: str = "") -> Dict[str, Any]:
        
        from models.dish import Dish
        dish_model = Dish()
        
        total_amount = 0.0
        order_items = []
        
        for item in items:
            dish_id = item.get('dish_id')
            quantity = item.get('quantity', 1)
            spec_id = item.get('spec_id')
            addon_ids = item.get('addon_ids', [])
            
            item_price = dish_model.calculate_item_price(dish_id, spec_id, addon_ids)
            item_total = item_price * quantity
            total_amount += item_total
            
            dish = dish_model.get_dish_by_id(dish_id)
            spec_name = ""
            if spec_id:
                specs = dish.get('specs', [])
                for spec in specs:
                    if spec.get('id') == spec_id:
                        spec_name = spec.get('name', '')
                        break
            
            addon_names = []
            if addon_ids:
                addons = dish.get('addons', [])
                for addon_id in addon_ids:
                    for addon in addons:
                        if addon.get('id') == addon_id:
                            addon_names.append(addon.get('name', ''))
                            break
            
            order_items.append({
                'dish_id': dish_id,
                'dish_name': dish.get('name', ''),
                'quantity': quantity,
                'spec_id': spec_id,
                'spec_name': spec_name,
                'addon_ids': addon_ids,
                'addon_names': addon_names,
                'unit_price': item_price,
                'subtotal': item_total
            })
        
        service_fee = 0.0
        package_fee = 0.0
        
        if order_type == OrderType.DINE_IN:
            service_fee = total_amount * SERVICE_FEE_RATE
        elif order_type == OrderType.TAKEAWAY:
            package_fee = TAKEAWAY_PACKAGE_FEE
        
        final_amount = total_amount + service_fee + package_fee
        
        order_data = {
            'order_no': self._generate_order_no(),
            'order_type': order_type,
            'customer_name': customer_name,
            'customer_phone': customer_phone,
            'table_number': table_number,
            'items': order_items,
            'notes': notes,
            'taste_preferences': taste_preferences,
            'total_amount': float(Decimal(str(total_amount))),
            'service_fee': float(Decimal(str(service_fee))),
            'package_fee': float(Decimal(str(package_fee))),
            'final_amount': float(Decimal(str(final_amount))),
            'status': OrderStatus.PENDING,
            'reject_reason': "",
            'handled_by': None,
            'handled_at': None
        }
        
        return self.handler.add(order_data)
    
    def get_order_by_id(self, order_id: int) -> Optional[Dict[str, Any]]:
        return self.handler.get_by_id(order_id)
    
    def get_order_by_no(self, order_no: str) -> Optional[Dict[str, Any]]:
        orders = self.handler.filter(order_no=order_no)
        return orders[0] if orders else None
    
    def get_all_orders(self) -> List[Dict[str, Any]]:
        orders = self.handler.read()
        return sorted(orders, key=lambda x: x.get('created_at', ''), reverse=True)
    
    def get_orders_by_status(self, status: str) -> List[Dict[str, Any]]:
        orders = self.handler.filter(status=status)
        return sorted(orders, key=lambda x: x.get('created_at', ''), reverse=True)
    
    def get_pending_orders(self) -> List[Dict[str, Any]]:
        return self.get_orders_by_status(OrderStatus.PENDING)
    
    def update_order_status(self, order_id: int, status: str,
                            handled_by: int = None,
                            reject_reason: str = "") -> Optional[Dict[str, Any]]:
        updates = {
            'status': status,
            'handled_at': datetime.now().isoformat()
        }
        if handled_by:
            updates['handled_by'] = handled_by
        if status == OrderStatus.REJECTED and reject_reason:
            updates['reject_reason'] = reject_reason
        
        return self.handler.update(order_id, updates)
    
    def accept_order(self, order_id: int, handled_by: int = None) -> Optional[Dict[str, Any]]:
        return self.update_order_status(order_id, OrderStatus.ACCEPTED, handled_by)
    
    def reject_order(self, order_id: int, reject_reason: str,
                     handled_by: int = None) -> Optional[Dict[str, Any]]:
        return self.update_order_status(order_id, OrderStatus.REJECTED, handled_by, reject_reason)
    
    def complete_order(self, order_id: int, handled_by: int = None) -> Optional[Dict[str, Any]]:
        return self.update_order_status(order_id, OrderStatus.COMPLETED, handled_by)
    
    def _generate_order_no(self) -> str:
        now = datetime.now()
        date_str = now.strftime("%Y%m%d%H%M%S")
        orders = self.handler.read()
        today_count = len([o for o in orders if o.get('created_at', '').startswith(now.strftime("%Y-%m-%d"))])
        seq = str(today_count + 1).zfill(4)
        return f"ORD{date_str}{seq}"
    
    def get_statistics(self, start_date: str = None, end_date: str = None) -> Dict[str, Any]:
        orders = self.get_all_orders()
        
        if start_date:
            orders = [o for o in orders if o.get('created_at', '') >= start_date]
        if end_date:
            orders = [o for o in orders if o.get('created_at', '') <= end_date + 'T23:59:59']
        
        total_orders = len(orders)
        completed_orders = len([o for o in orders if o.get('status') == OrderStatus.COMPLETED])
        cancelled_orders = len([o for o in orders if o.get('status') in [OrderStatus.CANCELLED, OrderStatus.REJECTED]])
        
        total_revenue = sum(o.get('final_amount', 0) for o in orders if o.get('status') == OrderStatus.COMPLETED)
        
        dine_in_orders = len([o for o in orders if o.get('order_type') == OrderType.DINE_IN])
        takeaway_orders = len([o for o in orders if o.get('order_type') == OrderType.TAKEAWAY])
        
        return {
            'total_orders': total_orders,
            'completed_orders': completed_orders,
            'cancelled_orders': cancelled_orders,
            'total_revenue': float(Decimal(str(total_revenue))),
            'dine_in_orders': dine_in_orders,
            'takeaway_orders': takeaway_orders
        }
