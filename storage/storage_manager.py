#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据持久化管理模块
使用JSON格式存储数据
"""

import json
import os
from typing import List, Optional
from models import Item, Transaction
from models.item import ItemStatus


class StorageManager:
    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            current_dir = os.getcwd()
            data_dir = os.path.join(current_dir, "data")
        self.data_dir = data_dir
        self.items_file = os.path.join(data_dir, "items.json")
        self.transactions_file = os.path.join(data_dir, "transactions.json")
        self._ensure_data_dir()

    def _ensure_data_dir(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def _load_items(self) -> List[dict]:
        if os.path.exists(self.items_file):
            with open(self.items_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def _save_items(self, items: List[dict]):
        with open(self.items_file, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)

    def _load_transactions(self) -> List[dict]:
        if os.path.exists(self.transactions_file):
            with open(self.transactions_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def _save_transactions(self, transactions: List[dict]):
        with open(self.transactions_file, "w", encoding="utf-8") as f:
            json.dump(transactions, f, ensure_ascii=False, indent=2)

    # 物品相关操作
    def get_all_items(self) -> List[Item]:
        items_data = self._load_items()
        return [Item.from_dict(data) for data in items_data]

    def get_item_by_id(self, item_id: int) -> Optional[Item]:
        items = self.get_all_items()
        for item in items:
            if item.item_id == item_id:
                return item
        return None

    def add_item(self, item: Item) -> Item:
        items = self._load_items()
        if items:
            max_id = max(item["item_id"] for item in items if item.get("item_id"))
            item.item_id = max_id + 1
        else:
            item.item_id = 1
        items.append(item.to_dict())
        self._save_items(items)
        return item

    def update_item(self, item: Item) -> bool:
        items = self._load_items()
        for i, item_data in enumerate(items):
            if item_data["item_id"] == item.item_id:
                items[i] = item.to_dict()
                self._save_items(items)
                return True
        return False

    def delete_item(self, item_id: int) -> bool:
        items = self._load_items()
        items = [item for item in items if item["item_id"] != item_id]
        self._save_items(items)
        return True

    def get_items_by_status(self, status: ItemStatus) -> List[Item]:
        items = self.get_all_items()
        return [item for item in items if item.status == status]

    # 交易记录相关操作
    def get_all_transactions(self) -> List[Transaction]:
        transactions_data = self._load_transactions()
        return [Transaction.from_dict(data) for data in transactions_data]

    def get_transaction_by_id(self, transaction_id: int) -> Optional[Transaction]:
        transactions = self.get_all_transactions()
        for transaction in transactions:
            if transaction.transaction_id == transaction_id:
                return transaction
        return None

    def add_transaction(self, transaction: Transaction) -> Transaction:
        transactions = self._load_transactions()
        if transactions:
            max_id = max(t["transaction_id"] for t in transactions if t.get("transaction_id"))
            transaction.transaction_id = max_id + 1
        else:
            transaction.transaction_id = 1
        transactions.append(transaction.to_dict())
        self._save_transactions(transactions)
        return transaction

    def delete_transaction(self, transaction_id: int) -> bool:
        transactions = self._load_transactions()
        transactions = [t for t in transactions if t["transaction_id"] != transaction_id]
        self._save_transactions(transactions)
        return True

    def get_transactions_by_item_id(self, item_id: int) -> List[Transaction]:
        transactions = self.get_all_transactions()
        return [t for t in transactions if t.item_id == item_id]
