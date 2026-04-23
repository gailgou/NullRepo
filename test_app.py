#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本 - 验证二手物品交易管理工具的核心功能
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models import Item, Transaction
from models.item import ItemStatus
from storage import StorageManager
from services import ItemService, TransactionService
from utils import Statistics


def test_models():
    print("=" * 50)
    print("测试数据模型...")
    
    item = Item(
        name="iPhone 12",
        category="电子产品",
        condition="9成新",
        purchase_price=5000,
        selling_price=3000,
        stock=1,
        notes="使用痕迹轻微"
    )
    
    print(f"创建物品: {item}")
    print(f"物品名称: {item.name}")
    print(f"物品状态: {item.status.value}")
    
    item_dict = item.to_dict()
    print(f"转换为字典: {item_dict}")
    
    restored_item = Item.from_dict(item_dict)
    print(f"从字典恢复: {restored_item}")
    
    print("数据模型测试成功！")
    print("=" * 50)


def test_storage():
    print("=" * 50)
    print("测试数据持久化...")
    
    storage = StorageManager()
    print(f"数据目录: {storage.data_dir}")
    
    item_service = ItemService(storage)
    
    new_item = item_service.add_item(
        name="测试物品",
        category="测试类别",
        condition="全新",
        purchase_price=100,
        selling_price=200,
        stock=5,
        notes="这是一个测试物品"
    )
    
    print(f"添加物品成功: {new_item}")
    
    all_items = item_service.get_all_items()
    print(f"所有物品数量: {len(all_items)}")
    
    on_sale = item_service.get_on_sale_items()
    print(f"在售物品数量: {len(on_sale)}")
    
    item_service.put_off_sale(new_item.item_id)
    off_sale = item_service.get_off_sale_items()
    print(f"下架物品数量: {len(off_sale)}")
    
    item_service.delete_item(new_item.item_id)
    print("测试物品已删除")
    
    print("数据持久化测试成功！")
    print("=" * 50)


def test_transactions():
    print("=" * 50)
    print("测试交易记录...")
    
    storage = StorageManager()
    item_service = ItemService(storage)
    transaction_service = TransactionService(storage, item_service)
    stats = Statistics(item_service, transaction_service)
    
    item = item_service.add_item(
        name="MacBook Pro",
        category="电子产品",
        condition="95成新",
        purchase_price=12000,
        selling_price=8000,
        stock=1
    )
    
    print(f"添加物品: {item}")
    
    transaction = transaction_service.add_transaction(
        item_id=item.item_id,
        buyer_name="张三",
        transaction_price=7800,
        notes="当面交易，现金支付"
    )
    
    print(f"添加交易: {transaction}")
    
    sold_item = item_service.get_item(item.item_id)
    print(f"物品状态: {sold_item.status.value}")
    
    total_income = stats.get_total_income()
    print(f"总收入: ¥{total_income:.2f}")
    
    sold_count = stats.get_sold_items_count()
    print(f"已售物品数量: {sold_count}")
    
    transaction_service.delete_transaction(transaction.transaction_id)
    item_service.delete_item(item.item_id)
    print("测试数据已清理")
    
    print("交易记录测试成功！")
    print("=" * 50)


def test_statistics():
    print("=" * 50)
    print("测试统计功能...")
    
    storage = StorageManager()
    item_service = ItemService(storage)
    transaction_service = TransactionService(storage, item_service)
    stats = Statistics(item_service, transaction_service)
    
    test_items = [
        ("手机A", "电子产品", 1000, 1500),
        ("手机B", "电子产品", 2000, 2500),
        ("衣服A", "服装", 100, 200),
        ("衣服B", "服装", 200, 300),
    ]
    
    item_ids = []
    for name, category, purchase, selling in test_items:
        item = item_service.add_item(
            name=name,
            category=category,
            condition="全新",
            purchase_price=purchase,
            selling_price=selling
        )
        item_ids.append(item.item_id)
        print(f"添加: {name}")
    
    transaction_service.add_transaction(item_ids[0], "买家1", 1400)
    transaction_service.add_transaction(item_ids[2], "买家2", 180)
    
    all_stats = stats.get_all_statistics()
    print("\n统计结果:")
    print(f"  总物品数: {all_stats['total_count']}")
    print(f"  在售物品: {all_stats['on_sale_count']}")
    print(f"  已售物品: {all_stats['sold_count']}")
    print(f"  总收入: ¥{all_stats['total_income']:.2f}")
    print(f"  在售均价: ¥{all_stats['on_sale_avg_price']:.2f}")
    print(f"  类别分布: {all_stats['category_distribution']}")
    
    for tid in transaction_service.get_all_transactions():
        transaction_service.delete_transaction(tid.transaction_id)
    for iid in item_ids:
        item_service.delete_item(iid)
    print("\n测试数据已清理")
    
    print("统计功能测试成功！")
    print("=" * 50)


def main():
    print("\n" + "=" * 50)
    print("  二手物品交易管理工具 - 功能测试")
    print("=" * 50 + "\n")
    
    try:
        test_models()
        test_storage()
        test_transactions()
        test_statistics()
        
        print("\n" + "=" * 50)
        print("  所有测试通过！")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
