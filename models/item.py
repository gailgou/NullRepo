#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
物品数据模型
"""

from datetime import datetime
from typing import Optional
from enum import Enum


class ItemStatus(Enum):
    ON_SALE = "在售"
    SOLD = "已售"
    OFF_SALE = "下架"


class Item:
    def __init__(
        self,
        name: str,
        category: str,
        condition: str,
        purchase_price: float,
        selling_price: float,
        stock: int = 1,
        notes: str = "",
        item_id: Optional[int] = None,
        status: ItemStatus = ItemStatus.ON_SALE,
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None
    ):
        self.item_id = item_id
        self.name = name
        self.category = category
        self.condition = condition
        self.purchase_price = purchase_price
        self.selling_price = selling_price
        self.stock = stock
        self.notes = notes
        self.status = status
        self.created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.updated_at = updated_at or self.created_at

    def to_dict(self) -> dict:
        return {
            "item_id": self.item_id,
            "name": self.name,
            "category": self.category,
            "condition": self.condition,
            "purchase_price": self.purchase_price,
            "selling_price": self.selling_price,
            "stock": self.stock,
            "notes": self.notes,
            "status": self.status.value,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Item":
        return cls(
            item_id=data.get("item_id"),
            name=data["name"],
            category=data["category"],
            condition=data["condition"],
            purchase_price=data["purchase_price"],
            selling_price=data["selling_price"],
            stock=data.get("stock", 1),
            notes=data.get("notes", ""),
            status=ItemStatus(data.get("status", "在售")),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )

    def update(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def __repr__(self):
        return f"<Item {self.item_id}: {self.name} ({self.status.value})>"
