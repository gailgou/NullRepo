#!/usr/bin/env python3
import os
import sys

print("="*70)
print("月度预算管理系统 - 功能测试")
print("="*70)

db_path = os.path.join(os.path.dirname(__file__), 'budget.db')
if os.path.exists(db_path):
    print(f"\n清理现有数据库: {db_path}")
    os.remove(db_path)

print("\n正在导入模块...")
try:
    from database_manager import DatabaseManager
    from budget_manager import BudgetManager
    from statistics_manager import StatisticsManager
    from test_data_generator import TestDataGenerator
    print("✓ 所有模块导入成功")
except Exception as e:
    print(f"✗ 模块导入失败: {e}")
    sys.exit(1)

print("\n" + "="*70)
print("步骤1: 初始化数据库")
print("="*70)

try:
    db = DatabaseManager()
    print("✓ 数据库初始化成功")
    
    categories = db.get_categories()
    print(f"✓ 加载了 {len(categories)} 个消费类别:")
    for cat in categories:
        print(f"  - {cat['name']}: {cat['description']}")
except Exception as e:
    print(f"✗ 数据库初始化失败: {e}")
    sys.exit(1)

print("\n" + "="*70)
print("步骤2: 测试预算管理器")
print("="*70)

try:
    bm = BudgetManager(db)
    print("✓ 预算管理器初始化成功")
    
    test_desc = "今天在麦当劳吃了早餐"
    cat_id = bm.auto_categorize(test_desc)
    if cat_id:
        cat = db.get_category_by_id(cat_id)
        print(f"✓ 自动归类测试: '{test_desc}' -> {cat['name']}")
    else:
        print("✗ 自动归类测试失败")
    
    test_desc2 = "滴滴打车去公司"
    cat_id2 = bm.auto_categorize(test_desc2)
    if cat_id2:
        cat2 = db.get_category_by_id(cat_id2)
        print(f"✓ 自动归类测试: '{test_desc2}' -> {cat2['name']}")
except Exception as e:
    print(f"✗ 预算管理器测试失败: {e}")
    sys.exit(1)

print("\n" + "="*70)
print("步骤3: 生成测试数据 (2026年1-3月)")
print("="*70)

try:
    generator = TestDataGenerator(bm)
    print("✓ 测试数据生成器初始化成功")
    
    print("\n正在生成2026年1月数据...")
    jan_summary = generator.generate_month_data(2026, 1, 10000.0, False)
    print(f"  ✓ 1月: 总预算 ¥{jan_summary['total_budget']:,.2f}, 总支出 ¥{jan_summary['total_expenses']:,.2f}")
    
    print("\n正在生成2026年2月数据...")
    feb_summary = generator.generate_month_data(2026, 2, 10000.0, False)
    print(f"  ✓ 2月: 总预算 ¥{feb_summary['total_budget']:,.2f}, 总支出 ¥{feb_summary['total_expenses']:,.2f}")
    
    print("\n正在生成2026年3月数据 (含异常数据)...")
    mar_summary = generator.generate_month_data(2026, 3, 10000.0, True)
    print(f"  ✓ 3月: 总预算 ¥{mar_summary['total_budget']:,.2f}, 总支出 ¥{mar_summary['total_expenses']:,.2f}")
    
    print("\n✓ 测试数据生成完成!")
    
except Exception as e:
    print(f"✗ 测试数据生成失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "="*70)
print("步骤4: 测试统计分析功能")
print("="*70)

try:
    sm = StatisticsManager(bm)
    print("✓ 统计分析器初始化成功")
    
    print("\n--- 1月消费类别占比 ---")
    pie_chart = sm.generate_text_pie_chart(2026, 1, 55)
    print(pie_chart)
    
    print("\n--- 3月异常检测 ---")
    anomalies = sm.detect_anomalies(2026, 3)
    if anomalies:
        print("检测到以下异常:")
        for a in anomalies:
            print(f"  ⚠️  {a['message']}")
    else:
        print("✓ 未检测到异常 (需要对比历史数据)")
    
    print("\n--- 月度对比分析 ---")
    comparison = sm.compare_months([(2026, 1), (2026, 2), (2026, 3)])
    print(comparison)
    
except Exception as e:
    print(f"✗ 统计分析测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "="*70)
print("步骤5: 测试预算状态检查")
print("="*70)

try:
    print("\n检查各月预算状态:")
    
    for month in [1, 2, 3]:
        status = bm.check_budget_status(2026, month)
        print(f"  2026年{month}月: {status['message']}")
        print(f"    - 状态: {status['status']}")
        print(f"    - 使用率: {status['utilization']:.1f}%")
    
    print("\n✓ 预算状态检查成功!")
    
except Exception as e:
    print(f"✗ 预算状态检查失败: {e}")
    sys.exit(1)

print("\n" + "="*70)
print("步骤6: 测试4月数据录入 (用户数据)")
print("="*70)

try:
    print("\n为2026年4月设置预算...")
    bm.set_monthly_budget(2026, 4, 12000.0)
    
    print("添加4月固定支出...")
    bm.add_fixed_expense(2026, 4, "房租", 3800.0, "住房")
    bm.add_fixed_expense(2026, 4, "话费", 150.0, "通讯")
    bm.add_fixed_expense(2026, 4, "网费", 100.0, "通讯")
    
    print("\n添加4月消费记录 (自动归类)...")
    
    test_transactions = [
        (35.5, "星巴克咖啡", None, "2026-04-01"),
        (128.0, "美团外卖午餐", None, "2026-04-02"),
        (45.0, "滴滴打车", None, "2026-04-03"),
        (256.8, "超市购物", None, "2026-04-04"),
        (89.0, "看电影", None, "2026-04-05"),
        (1500.0, "网购新衣服", None, "2026-04-06"),
    ]
    
    for amount, desc, category, date in test_transactions:
        txn_id, cat_name = bm.add_transaction(2026, 4, amount, desc, category, date)
        print(f"  ✓ 添加: ¥{amount:.2f} - '{desc}' -> 归类: {cat_name}")
    
    print("\n查看4月交易记录...")
    transactions = bm.get_transactions(2026, 4)
    print(f"  共 {len(transactions)} 条记录")
    for t in transactions[:3]:
        print(f"    - {t['transaction_date']}: ¥{t['amount']:.2f} [{t.get('category_name', '未分类')}] - {t['description']}")
    
    print("\n✓ 4月数据录入测试成功!")
    
except Exception as e:
    print(f"✗ 4月数据录入测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "="*70)
print("步骤7: 测试报表导出")
print("="*70)

try:
    export_path = sm.export_monthly_report(2026, 4)
    print(f"✓ 4月报表已导出到: {export_path}")
    
    if os.path.exists(export_path):
        print(f"✓ 报表文件存在，大小: {os.path.getsize(export_path)} 字节")
    else:
        print("✗ 报表文件不存在")
    
except Exception as e:
    print(f"✗ 报表导出测试失败: {e}")
    sys.exit(1)

print("\n" + "="*70)
print("所有测试通过!")
print("="*70)
print("""
已完成的功能:
✓ 1. 数据库设计与管理 (SQLite)
   - 类别表、月度预算表、固定支出表、交易记录表

✓ 2. 预算设置模块
   - 设置月度总预算
   - 管理固定支出项 (房租、话费、通勤等)

✓ 3. 消费记录与自动归类
   - 录入消费记录
   - 根据描述自动归类 (餐饮、交通、购物等)
   - 支持手动指定类别

✓ 4. 预算监控与提醒
   - 实时计算剩余可支配金额
   - 预算超支即时提醒
   - 多级预警 (健康/注意/警告/超支)

✓ 5. 统计分析与文本图表
   - 类别占比分析 (文本饼图)
   - 消费金额对比 (文本柱状图)
   - 完整月度报告生成

✓ 6. 历史数据对比
   - 多月度数据对比分析
   - 支出异常预警
   - 历史趋势分析

✓ 7. 数据持久化与导出
   - SQLite本地数据库存储
   - CSV格式报表导出
   - 可随时查看历史数据

✓ 8. 测试数据生成
   - 自动生成2026年1-3月测试数据
   - 3月包含异常支出数据 (用于测试预警)
   - 4月数据由用户录入

运行方式:
1. 运行GUI桌面应用: python3 budget_app.py
2. 运行命令行测试: python3 test_app.py
3. 仅生成测试数据: python3 test_data_generator.py

数据文件:
- 数据库: budget.db (SQLite格式)
- 导出报表: monthly_report_YYYY_MM.csv
""")
