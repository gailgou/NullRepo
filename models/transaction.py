#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交易记录数据模型
"""

from datetime import datetime
from typing import Optional


class Transaction:
    def __init__(
        self,
        item_id: int,
        item_name: str,
        buyer_name: str,
        transaction_price: float,
        transaction_time: Optional[str] = None,
        notes: str = "",
        transaction_id: Optional[int] = None
    ):
        self.transaction_id = transaction_id
        self.item_id = item_id
        self.item_name = item_name
        self.buyer_name = buyer_name
        self.transaction_price = transaction_price
        self.transaction_time = transaction_time or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.notes = notes

    def to_dict(self) -> dict:
        return {
            "transaction_id": self.transaction_id,
            "item_id": self.item_id,
            "item_name": self.item_name,
            "buyer_name": self.buyer_name,
            "transaction_price": self.transaction_price,
            "transaction_time": self.transaction_time,
            "notes": self.notes
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Transaction":
        return cls(
            transaction_id=data.get("transaction_id"),
            item_id=data["item_id"],
            item_name=data["item_name"],
            buyer_name=data["buyer_name"],
            transaction_price=data["transaction_price"],
            transaction_time=data.get("transaction_time"),
            notes=data.get("notes", "")
        )

    def __repr__(self):
        return f"<Transaction {self.transaction_id}: {self.item_name} -> {self.buyer_name} @ {self.transaction_price}>"
