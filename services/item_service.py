#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
物品管理服务模块
"""

from typing import List, Optional
from models import Item
from models.item import ItemStatus
from storage import StorageManager


class ItemService:
    def __init__(self, storage_manager: StorageManager):
        self.storage = storage_manager

    def add_item(
        self,
        name: str,
        category: str,
        condition: str,
        purchase_price: float,
        selling_price: float,
        stock: int = 1,
        notes: str = ""
    ) -> Item:
        item = Item(
            name=name,
            category=category,
            condition=condition,
            purchase_price=purchase_price,
            selling_price=selling_price,
            stock=stock,
            notes=notes,
            status=ItemStatus.ON_SALE
        )
        return self.storage.add_item(item)

    def update_item(
        self,
        item_id: int,
        **kwargs
    ) -> bool:
        item = self.storage.get_item_by_id(item_id)
        if item:
            item.update(**kwargs)
            return self.storage.update_item(item)
        return False

    def delete_item(self, item_id: int) -> bool:
        return self.storage.delete_item(item_id)

    def get_item(self, item_id: int) -> Optional[Item]:
        return self.storage.get_item_by_id(item_id)

    def get_all_items(self) -> List[Item]:
        return self.storage.get_all_items()

    def get_on_sale_items(self) -> List[Item]:
        return self.storage.get_items_by_status(ItemStatus.ON_SALE)

    def get_sold_items(self) -> List[Item]:
        return self.storage.get_items_by_status(ItemStatus.SOLD)

    def get_off_sale_items(self) -> List[Item]:
        return self.storage.get_items_by_status(ItemStatus.OFF_SALE)

    def put_on_sale(self, item_id: int) -> bool:
        return self.update_item(item_id, status=ItemStatus.ON_SALE)

    def put_off_sale(self, item_id: int) -> bool:
        return self.update_item(item_id, status=ItemStatus.OFF_SALE)

    def mark_as_sold(self, item_id: int) -> bool:
        return self.update_item(item_id, status=ItemStatus.SOLD)

    def get_all_categories(self) -> List[str]:
        items = self.get_all_items()
        categories = set()
        for item in items:
            categories.add(item.category)
        return sorted(list(categories))

    def filter_items(
        self,
        category: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        status: Optional[ItemStatus] = None
    ) -> List[Item]:
        items = self.get_all_items()
        
        if category:
            items = [item for item in items if item.category == category]
        
        if min_price is not None:
            items = [item for item in items if item.selling_price >= min_price]
        
        if max_price is not None:
            items = [item for item in items if item.selling_price <= max_price]
        
        if status:
            items = [item for item in items if item.status == status]
        
        return items
