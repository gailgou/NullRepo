#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统计分析模块
"""

from typing import Dict, Any, List
from models.item import ItemStatus
from services import ItemService, TransactionService


class Statistics:
    def __init__(self, item_service: ItemService, transaction_service: TransactionService):
        self.item_service = item_service
        self.transaction_service = transaction_service

    def get_total_income(self) -> float:
        transactions = self.transaction_service.get_all_transactions()
        return sum(t.transaction_price for t in transactions)

    def get_on_sale_items_count(self) -> int:
        return len(self.item_service.get_on_sale_items())

    def get_sold_items_count(self) -> int:
        return len(self.item_service.get_sold_items())

    def get_off_sale_items_count(self) -> int:
        return len(self.item_service.get_off_sale_items())

    def get_on_sale_average_price(self) -> float:
        on_sale_items = self.item_service.get_on_sale_items()
        if not on_sale_items:
            return 0.0
        total_price = sum(item.selling_price for item in on_sale_items)
        return total_price / len(on_sale_items)

    def get_total_items_count(self) -> int:
        return len(self.item_service.get_all_items())

    def get_category_distribution(self) -> Dict[str, int]:
        items = self.item_service.get_all_items()
        distribution = {}
        for item in items:
            if item.category in distribution:
                distribution[item.category] += 1
            else:
                distribution[item.category] = 1
        return distribution

    def get_status_distribution(self) -> Dict[str, int]:
        return {
            "在售": self.get_on_sale_items_count(),
            "已售": self.get_sold_items_count(),
            "下架": self.get_off_sale_items_count()
        }

    def get_all_statistics(self) -> Dict[str, Any]:
        return {
            "total_income": self.get_total_income(),
            "on_sale_count": self.get_on_sale_items_count(),
            "sold_count": self.get_sold_items_count(),
            "off_sale_count": self.get_off_sale_items_count(),
            "total_count": self.get_total_items_count(),
            "on_sale_avg_price": self.get_on_sale_average_price(),
            "category_distribution": self.get_category_distribution(),
            "status_distribution": self.get_status_distribution()
        }
