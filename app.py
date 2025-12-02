from flask import Flask, render_template, request, redirect, url_for, jsonify
import json
import os
from datetime import datetime
from collections import defaultdict

app = Flask(__name__)

# 数据文件路径
DATA_FILE = 'data.json'

# 收支类型配置
INCOME_CATEGORIES = ['工资', '奖金', '投资', '意外', '红包']
EXPENSE_CATEGORIES = ['房租', '吃饭', '出行', '娱乐', '穿着', '工作', '人际交往', '物业水电', '服务费', '教育', '子女']

def load_data():
    """加载数据文件"""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return []

def save_data(data):
    """保存数据到文件"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_next_id(data):
    """获取下一个ID"""
    if not data:
        return 1
    return max(item['id'] for item in data) + 1

@app.route('/')
def index():
    """首页，显示记账表单和记录列表"""
    data = load_data()
    return render_template('index.html', 
                           records=data,
                           income_categories=INCOME_CATEGORIES,
                           expense_categories=EXPENSE_CATEGORIES)

@app.route('/add', methods=['POST'])
def add_record():
    """添加新记录"""
    amount = float(request.form['amount'])
    type_ = request.form['type']
    category = request.form['category']
    remark = request.form.get('remark', '')
    
    record = {
        'id': get_next_id(load_data()),
        'amount': amount,
        'type': type_,
        'category': category,
        'remark': remark,
        'create_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    data = load_data()
    data.append(record)
    save_data(data)
    
    return redirect(url_for('index'))

@app.route('/edit/<int:record_id>', methods=['GET', 'POST'])
def edit_record(record_id):
    """编辑记录"""
    data = load_data()
    record = next((item for item in data if item['id'] == record_id), None)
    
    if not record:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        record['amount'] = float(request.form['amount'])
        record['type'] = request.form['type']
        record['category'] = request.form['category']
        record['remark'] = request.form.get('remark', '')
        save_data(data)
        return redirect(url_for('index'))
    
    return render_template('edit.html', 
                           record=record,
                           income_categories=INCOME_CATEGORIES,
                           expense_categories=EXPENSE_CATEGORIES)

@app.route('/delete/<int:record_id>')
def delete_record(record_id):
    """删除记录"""
    data = load_data()
    data = [item for item in data if item['id'] != record_id]
    save_data(data)
    return redirect(url_for('index'))

@app.route('/filter', methods=['POST'])
def filter_records():
    """筛选记录"""
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    type_ = request.form.get('type')
    category = request.form.get('category')
    
    data = load_data()
    filtered = data
    
    if start_date:
        filtered = [item for item in filtered if item['create_time'] >= start_date]
    if end_date:
        filtered = [item for item in filtered if item['create_time'] <= end_date + ' 23:59:59']
    if type_ and type_ != 'all':
        filtered = [item for item in filtered if item['type'] == type_]
    if category and category != 'all':
        filtered = [item for item in filtered if item['category'] == category]
    
    return render_template('index.html', 
                           records=filtered,
                           income_categories=INCOME_CATEGORIES,
                           expense_categories=EXPENSE_CATEGORIES,
                           filter_params={'start_date': start_date, 'end_date': end_date, 'type': type_, 'category': category})

@app.route('/statistics')
def statistics():
    """统计页面"""
    data = load_data()
    
    # 按月统计
    monthly_stats = defaultdict(lambda: {'income': 0, 'expense': 0, 'count': 0})
    for item in data:
        month = item['create_time'][:7]
        if item['type'] == 'income':
            monthly_stats[month]['income'] += item['amount']
        else:
            monthly_stats[month]['expense'] += item['amount']
        monthly_stats[month]['count'] += 1
    
    # 按分类统计
    category_stats = defaultdict(lambda: {'income': 0, 'expense': 0, 'count': 0})
    for item in data:
        if item['type'] == 'income':
            category_stats[item['category']]['income'] += item['amount']
        else:
            category_stats[item['category']]['expense'] += item['amount']
        category_stats[item['category']]['count'] += 1
    
    # 计算总收入和总支出
    total_income = sum(item['amount'] for item in data if item['type'] == 'income')
    total_expense = sum(item['amount'] for item in data if item['type'] == 'expense')
    
    return render_template('statistics.html',
                           monthly_stats=dict(sorted(monthly_stats.items(), reverse=True)),
                           category_stats=dict(sorted(category_stats.items())),
                           total_income=total_income,
                           total_expense=total_expense)

if __name__ == '__main__':
    app.run(debug=True)
