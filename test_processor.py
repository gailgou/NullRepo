from excel_processor import ExcelProcessor

processor = ExcelProcessor()

print("=" * 50)
print("测试1: 读取Excel文件")
print("=" * 50)

result = processor.read_excel('test_data.xlsx', '员工数据')
if result['success']:
    print(f"✓ 读取成功!")
    print(f"  Sheet: {result['sheet_name']}")
    print(f"  列数: {len(result['columns'])}")
    print(f"  行数: {result['row_count']}")
    print(f"  列名: {result['columns']}")
else:
    print(f"✗ 读取失败: {result['error']}")

print("\n" + "=" * 50)
print("测试2: 数据统计 - 工资列")
print("=" * 50)

result = processor.statistics('工资')
if result['success']:
    print(f"✓ 统计成功!")
    print(f"  统计列: {result['column']}")
    print(f"  总行数: {result['total_count']}")
    print(f"  有效数值行数: {result['valid_count']}")
    print(f"  求和: {result['sum']:.2f}")
    print(f"  平均值: {result['mean']:.2f}")
    print(f"  最大值: {result['max']:.2f}")
    print(f"  最小值: {result['min']:.2f}")
else:
    print(f"✗ 统计失败: {result['error']}")

print("\n" + "=" * 50)
print("测试3: 筛选数据 - 年龄大于50的")
print("=" * 50)

result = processor.filter_data([
    {'column': '年龄', 'operator': '>', 'value': '50'}
])
if result['success']:
    print(f"✓ 筛选成功!")
    print(f"  原行数: {result['original_count']}")
    print(f"  筛选后行数: {result['filtered_count']}")
    print("  筛选结果:")
    print(result['data'])
else:
    print(f"✗ 筛选失败: {result['error']}")

print("\n" + "=" * 50)
print("测试4: 筛选数据 - 姓名等于张三的")
print("=" * 50)

result = processor.filter_data([
    {'column': '姓名', 'operator': '==', 'value': '张三'}
])
if result['success']:
    print(f"✓ 筛选成功!")
    print(f"  原行数: {result['original_count']}")
    print(f"  筛选后行数: {result['filtered_count']}")
    print("  筛选结果:")
    print(result['data'])
else:
    print(f"✗ 筛选失败: {result['error']}")

print("\n" + "=" * 50)
print("测试5: 数据清洗 - 删除空行")
print("=" * 50)

result = processor.remove_empty_rows()
if result['success']:
    print(f"✓ 删除空行成功!")
    print(f"  原行数: {result['original_count']}")
    print(f"  删除行数: {result['removed_count']}")
    print(f"  剩余行数: {result['new_count']}")
else:
    print(f"✗ 删除空行失败: {result['error']}")

print("\n" + "=" * 50)
print("测试6: 数据清洗 - 删除重复行")
print("=" * 50)

result = processor.remove_duplicates()
if result['success']:
    print(f"✓ 删除重复行成功!")
    print(f"  原行数: {result['original_count']}")
    print(f"  删除行数: {result['removed_count']}")
    print(f"  剩余行数: {result['new_count']}")
else:
    print(f"✗ 删除重复行失败: {result['error']}")

print("\n" + "=" * 50)
print("测试7: 数据清洗 - 删除含emoji的行")
print("=" * 50)

result = processor.remove_emoji_rows()
if result['success']:
    print(f"✓ 删除含emoji行成功!")
    print(f"  原行数: {result['original_count']}")
    print(f"  删除行数: {result['removed_count']}")
    print(f"  剩余行数: {result['new_count']}")
else:
    print(f"✗ 删除含emoji行失败: {result['error']}")

print("\n" + "=" * 50)
print("测试8: 导出数据")
print("=" * 50)

result = processor.export_excel('test_output.xlsx')
if result['success']:
    print(f"✓ 导出成功!")
    print(f"  导出行数: {result['row_count']}")
else:
    print(f"✗ 导出失败: {result['error']}")

print("\n" + "=" * 50)
print("所有测试完成!")
print("=" * 50)
