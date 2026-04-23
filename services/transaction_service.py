#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交易管理服务模块
"""

from typing import List, Optional
from models import Transaction
from storage import StorageManager
from services.item_service import ItemService


class TransactionService:
    def __init__(self, storage_manager: StorageManager, item_service: ItemService):
        self.storage = storage_manager
        self.item_service = item_service

    def add_transaction(
        self,
        item_id: int,
        buyer_name: str,
        transaction_price: float,
        notes: str = ""
    ) -> Optional[Transaction]:
        item = self.item_service.get_item(item_id)
        if item:
            transaction = Transaction(
                item_id=item_id,
                item_name=item.name,
                buyer_name=buyer_name,
                transaction_price=transaction_price,
                notes=notes
            )
            self.item_service.mark_as_sold(item_id)
            return self.storage.add_transaction(transaction)
        return None

    def get_transaction(self, transaction_id: int) -> Optional[Transaction]:
        return self.storage.get_transaction_by_id(transaction_id)

    def get_all_transactions(self) -> List[Transaction]:
        return self.storage.get_all_transactions()

    def delete_transaction(self, transaction_id: int) -> bool:
        return self.storage.delete_transaction(transaction_id)

    def get_transactions_by_item_id(self, item_id: int) -> List[Transaction]:
        return self.storage.get_transactions_by_item_id(item_id)
