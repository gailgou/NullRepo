import pandas as pd

data = {
    '姓名': ['张三', '李四', '王五', '赵六', '张三', '钱七', '孙八😊', None, '周九', '吴十'],
    '年龄': [25, 30, 45, 55, 25, 60, 28, None, 50, 35],
    '工资': [5000, 6000, 8000, 12000, 5000, 15000, 7000, None, 10000, 9000],
    '部门': ['技术部', '市场部', '技术部', '财务部', '技术部', '市场部', '人事部', None, '财务部', '技术部']
}

df = pd.DataFrame(data)

with pd.ExcelWriter('test_data.xlsx', engine='openpyxl') as writer:
    df.to_excel(writer, sheet_name='员工数据', index=False)
    
    df2 = pd.DataFrame({
        '产品': ['A', 'B', 'C', 'D'],
        '销量': [100, 200, 150, 300],
        '价格': [10, 20, 15, 25]
    })
    df2.to_excel(writer, sheet_name='销售数据', index=False)

print("测试文件 test_data.xlsx 已创建成功！")
print("\n员工数据表内容:")
print(df)
