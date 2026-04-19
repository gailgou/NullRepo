from excel_processor import ExcelProcessor
import pandas as pd

processor = ExcelProcessor()

print("=" * 60)
print("单独测试emoji删除功能")
print("=" * 60)

print("\n1. 重新读取原始数据...")
result = processor.read_excel('test_data.xlsx', '员工数据')
if result['success']:
    print(f"✓ 读取成功，共 {result['row_count']} 行")
    print("\n原始数据:")
    print(processor.df)

print("\n" + "=" * 60)
print("2. 检查每一行是否包含emoji...")
print("=" * 60)

for idx, row in processor.df.iterrows():
    has_emoji = False
    emoji_cells = []
    for col, value in row.items():
        if processor._contains_emoji(value):
            has_emoji = True
            emoji_cells.append(f"{col}={value}")
    
    if has_emoji:
        print(f"行 {idx}: 包含emoji → {', '.join(emoji_cells)}")
    else:
        print(f"行 {idx}: 不包含emoji")

print("\n" + "=" * 60)
print("3. 执行删除emoji行操作...")
print("=" * 60)

result = processor.remove_emoji_rows()
if result['success']:
    print(f"✓ 操作完成!")
    print(f"  原行数: {result['original_count']}")
    print(f"  删除行数: {result['removed_count']}")
    print(f"  剩余行数: {result['new_count']}")
    
    if result['new_count'] > 0:
        print("\n剩余数据:")
        print(processor.df)
    else:
        print("\n警告: 所有数据都被删除了!")
        print("\n让我检查一下具体原因...")
        
        processor2 = ExcelProcessor()
        processor2.read_excel('test_data.xlsx', '员工数据')
        print("\n原始数据中的数值类型:")
        for col in processor2.df.columns:
            print(f"  {col}: {processor2.df[col].dtype}")
        
        print("\n详细检查每个单元格:")
        for idx, row in processor2.df.iterrows():
            print(f"\n行 {idx}:")
            for col, value in row.items():
                if pd.isna(value):
                    print(f"  {col}: NaN (空值) → 不包含emoji")
                else:
                    str_value = str(value)
                    contains = processor2._contains_emoji(value)
                    print(f"  {col}: {repr(value)} (类型: {type(value).__name__}) → 包含emoji: {contains}")
