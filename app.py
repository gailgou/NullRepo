from flask import Flask, render_template, request, jsonify
import csv
import datetime
import json
from collections import defaultdict

app = Flask(__name__)

# 数据文件路径
DATA_FILE = 'accounting_data.csv'

# 预定义分类
INCOME_CATEGORIES = ['工资', '奖金', '投资', '意外', '红包']
EXPENSE_CATEGORIES = ['房租', '吃饭', '出行', '娱乐', '穿着', '工作', '人际交往', '物业水电', '服务费', '教育', '子女']

# 初始化数据文件

def init_data_file():
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  # 跳过表头
    except FileNotFoundError:
        with open(DATA_FILE, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'date', 'type', 'category', 'amount', 'remark'])

# 获取所有记录

def get_all_records():
    records = []
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                row['id'] = int(row['id'])
                row['amount'] = float(row['amount'])
                records.append(row)
    except Exception as e:
        print(f"Error reading data: {e}")
    return records

# 保存记录

def save_record(record):
    records = get_all_records()
    
    if 'id' in record and record['id'] > 0:
        # 更新现有记录
        for i, r in enumerate(records):
            if r['id'] == record['id']:
                records[i] = record
                break
    else:
        # 新增记录
        new_id = max([r['id'] for r in records], default=0) + 1
        record['id'] = new_id
        records.append(record)
    
    # 写入文件
    with open(DATA_FILE, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['id', 'date', 'type', 'category', 'amount', 'remark'])
        writer.writeheader()
        writer.writerows(records)
    
    return record

# 删除记录

def delete_record(record_id):
    records = get_all_records()
    records = [r for r in records if r['id'] != record_id]
    
    # 写入文件
    with open(DATA_FILE, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['id', 'date', 'type', 'category', 'amount', 'remark'])
        writer.writeheader()
        writer.writerows(records)

# 统计分析

def get_statistics(records):
    stats = {
        'total_income': 0,
        'total_expense': 0,
        'monthly_stats': defaultdict(lambda: {'income': 0, 'expense': 0}),
        'category_stats': defaultdict(lambda: {'income': 0, 'expense': 0})
    }
    
    for record in records:
        amount = record['amount']
        record_type = record['type']
        category = record['category']
        date = record['date']
        month = date[:7]  # YYYY-MM
        
        if record_type == 'income':
            stats['total_income'] += amount
            stats['monthly_stats'][month]['income'] += amount
            stats['category_stats'][category]['income'] += amount
        else:
            stats['total_expense'] += amount
            stats['monthly_stats'][month]['expense'] += amount
            stats['category_stats'][category]['expense'] += amount
    
    # 转换为普通字典
    stats['monthly_stats'] = dict(stats['monthly_stats'])
    stats['category_stats'] = dict(stats['category_stats'])
    
    return stats

# 主页路由
@app.route('/')
def index():
    return render_template('index.html')

# API路由：获取所有记录
@app.route('/api/records', methods=['GET'])
def api_get_records():
    # 获取查询参数
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    record_type = request.args.get('type')
    category = request.args.get('category')
    
    records = get_all_records()
    
    # 筛选记录
    filtered = []
    for record in records:
        # 按日期筛选
        if start_date and record['date'] < start_date:
            continue
        if end_date and record['date'] > end_date:
            continue
        
        # 按类型筛选
        if record_type and record['type'] != record_type:
            continue
        
        # 按分类筛选
        if category and record['category'] != category:
            continue
        
        filtered.append(record)
    
    # 按日期降序排序
    filtered.sort(key=lambda x: x['date'], reverse=True)
    
    # 获取统计数据
    stats = get_statistics(filtered)
    
    return jsonify({
        'records': filtered,
        'statistics': stats
    })

# API路由：保存记录
@app.route('/api/records', methods=['POST'])
def api_save_record():
    try:
        data = request.get_json()
        
        # 验证数据
        if not all([data.get('type'), data.get('category'), data.get('amount')]):
            return jsonify({'error': '缺少必要字段'}), 400
        
        # 处理日期
        if not data.get('date'):
            data['date'] = datetime.datetime.now().strftime('%Y-%m-%d')
        
        # 保存记录
        record = save_record({
            'id': data.get('id', 0),
            'date': data['date'],
            'type': data['type'],
            'category': data['category'],
            'amount': float(data['amount']),
            'remark': data.get('remark', '')
        })
        
        return jsonify({'success': True, 'record': record})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# API路由：删除记录
@app.route('/api/records/<int:record_id>', methods=['DELETE'])
def api_delete_record(record_id):
    try:
        delete_record(record_id)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# API路由：获取分类
@app.route('/api/categories', methods=['GET'])
def api_get_categories():
    return jsonify({
        'income': INCOME_CATEGORIES,
        'expense': EXPENSE_CATEGORIES
    })

if __name__ == '__main__':
    init_data_file()
    app.run(debug=True, host='0.0.0.0', port=5000)
