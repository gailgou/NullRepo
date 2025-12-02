from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
from datetime import datetime
import os

app = Flask(__name__)

# 数据文件路径
DATA_FILE = 'accounting_data.json'

# 收支类型和分类
INCOME_CATEGORIES = ['工资', '奖金', '投资', '意外', '红包']
EXPENSE_CATEGORIES = ['房租', '吃饭', '出行', '娱乐', '穿着', '工作', '人际交往', '物业水电', '服务费', '教育', '子女']

# 初始化数据文件
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump([], f, ensure_ascii=False, indent=4)

# 加载数据
def load_data():
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

# 保存数据
def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/records', methods=['GET', 'POST'])
def handle_records():
    data = load_data()
    
    if request.method == 'POST':
        # 添加新记录
        record = request.get_json()
        record['id'] = len(data) + 1
        record['time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        data.append(record)
        save_data(data)
        return jsonify({'success': True, 'record': record})
    
    else:
        # 查询记录
        params = request.args
        start_date = params.get('start_date')
        end_date = params.get('end_date')
        type_ = params.get('type')
        category = params.get('category')
        
        filtered = data
        
        if start_date:
            filtered = [r for r in filtered if r['time'] >= start_date]
        
        if end_date:
            # 将截止日期转换为当天的最后一刻，如"2023-12-02"变为"2023-12-02 23:59:59"
            end_date = end_date + ' 23:59:59'
            filtered = [r for r in filtered if r['time'] <= end_date]
        
        if type_:
            filtered = [r for r in filtered if r['type'] == type_]
        
        if category:
            filtered = [r for r in filtered if r['category'] == category]
        
        # 按时间倒序排列
        filtered.sort(key=lambda x: x['time'], reverse=True)
        
        return jsonify(filtered)

@app.route('/api/records/<int:record_id>', methods=['PUT', 'DELETE'])
def handle_record(record_id):
    data = load_data()
    
    # 找到记录索引
    index = -1
    for i, r in enumerate(data):
        if r['id'] == record_id:
            index = i
            break
    
    if index == -1:
        return jsonify({'success': False, 'message': '记录不存在'}), 404
    
    if request.method == 'PUT':
        # 更新记录
        updated_record = request.get_json()
        data[index].update(updated_record)
        data[index]['time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # 更新时间
        save_data(data)
        return jsonify({'success': True, 'record': data[index]})
    
    elif request.method == 'DELETE':
        # 删除记录
        del data[index]
        # 重新编号
        for i, r in enumerate(data):
            r['id'] = i + 1
        save_data(data)
        return jsonify({'success': True})

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    data = load_data()
    params = request.args
    
    # 统计类型：month（按月）或 category（按分类）
    stat_type = params.get('type', 'month')
    
    if stat_type == 'month':
        # 按月统计
        monthly_stats = {}
        for record in data:
            month = record['time'][:7]  # 提取年月，如2023-12
            if month not in monthly_stats:
                monthly_stats[month] = {'income': 0, 'expense': 0}
            
            if record['type'] == 'income':
                monthly_stats[month]['income'] += record['amount']
            else:
                monthly_stats[month]['expense'] += record['amount']
        
        # 转换为列表并按时间排序
        stats_list = [{'month': k, **v} for k, v in monthly_stats.items()]
        stats_list.sort(key=lambda x: x['month'])
        
        return jsonify(stats_list)
    
    elif stat_type == 'category':
        # 按分类统计
        category_stats = {}
        
        # 初始化所有分类
        for cat in INCOME_CATEGORIES:
            category_stats[cat] = {'type': 'income', 'amount': 0}
        for cat in EXPENSE_CATEGORIES:
            category_stats[cat] = {'type': 'expense', 'amount': 0}
        
        # 统计金额
        for record in data:
            if record['category'] in category_stats:
                category_stats[record['category']]['amount'] += record['amount']
        
        # 转换为列表
        stats_list = [{'category': k, **v} for k, v in category_stats.items()]
        
        return jsonify(stats_list)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)