from flask import Flask, render_template, request, jsonify, make_response, session
import json
import os
import csv
import io
from datetime import timedelta
from functools import wraps

app = Flask(__name__)
app.secret_key = 'student_management_secret_key_2024'
app.permanent_session_lifetime = timedelta(hours=1)

DATA_FILE = 'data/students.json'
PASSWORD_FILE = 'data/password.json'

DEFAULT_PASSWORD = 'admin123'

def init_data():
    if not os.path.exists('data'):
        os.makedirs('data')
    
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)
    
    if not os.path.exists(PASSWORD_FILE):
        with open(PASSWORD_FILE, 'w', encoding='utf-8') as f:
            json.dump({'password': DEFAULT_PASSWORD}, f)

def load_students():
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_students(students):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(students, f, ensure_ascii=False, indent=2)

def calculate_stats(students):
    for student in students:
        student['total'] = student['chinese'] + student['math'] + student['english']
        student['average'] = round(student['total'] / 3, 2)
        student['is_pass'] = (student['chinese'] >= 60 and 
                              student['math'] >= 60 and 
                              student['english'] >= 60)
    
    students_sorted = sorted(students, key=lambda x: x['total'], reverse=True)
    for i, student in enumerate(students_sorted):
        student['rank'] = i + 1
    
    return students_sorted

def is_authenticated():
    return session.get('authenticated', False)

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not is_authenticated():
            return jsonify({'success': False, 'message': '需要管理员权限'}), 403
        return f(*args, **kwargs)
    return decorated

@app.route('/')
def index():
    return render_template('index.html', is_authenticated=is_authenticated())

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    password = data.get('password', '')
    
    with open(PASSWORD_FILE, 'r', encoding='utf-8') as f:
        saved_password = json.load(f)['password']
    
    if password == saved_password:
        session.permanent = True
        session['authenticated'] = True
        return jsonify({'success': True, 'message': '登录成功'})
    else:
        return jsonify({'success': False, 'message': '密码错误'})

@app.route('/api/logout', methods=['POST'])
def logout():
    session.pop('authenticated', None)
    return jsonify({'success': True, 'message': '已退出登录'})

@app.route('/api/students', methods=['GET'])
def get_students():
    students = load_students()
    students = calculate_stats(students)
    return jsonify({'success': True, 'students': students})

@app.route('/api/student', methods=['POST'])
@require_auth
def add_student():
    data = request.json
    students = load_students()
    
    student_id = data.get('student_id', '').strip()
    name = data.get('name', '').strip()
    
    try:
        chinese = float(data.get('chinese', 0))
        math = float(data.get('math', 0))
        english = float(data.get('english', 0))
    except (TypeError, ValueError):
        return jsonify({'success': False, 'message': '成绩必须是数字'})
    
    if not student_id or not name:
        return jsonify({'success': False, 'message': '学号和姓名不能为空'})
    
    for student in students:
        if student['student_id'] == student_id:
            return jsonify({'success': False, 'message': '学号已存在'})
    
    new_student = {
        'student_id': student_id,
        'name': name,
        'chinese': chinese,
        'math': math,
        'english': english
    }
    
    students.append(new_student)
    save_students(students)
    
    return jsonify({'success': True, 'message': '添加成功'})

@app.route('/api/student/<student_id>', methods=['PUT'])
@require_auth
def update_student(student_id):
    data = request.json
    students = load_students()
    
    name = data.get('name', '').strip()
    
    try:
        chinese = float(data.get('chinese', 0))
        math = float(data.get('math', 0))
        english = float(data.get('english', 0))
    except (TypeError, ValueError):
        return jsonify({'success': False, 'message': '成绩必须是数字'})
    
    if not name:
        return jsonify({'success': False, 'message': '姓名不能为空'})
    
    found = False
    for student in students:
        if student['student_id'] == student_id:
            student['name'] = name
            student['chinese'] = chinese
            student['math'] = math
            student['english'] = english
            found = True
            break
    
    if not found:
        return jsonify({'success': False, 'message': '学生不存在'})
    
    save_students(students)
    return jsonify({'success': True, 'message': '修改成功'})

@app.route('/api/student/<student_id>', methods=['DELETE'])
@require_auth
def delete_student(student_id):
    students = load_students()
    
    new_students = [s for s in students if s['student_id'] != student_id]
    
    if len(new_students) == len(students):
        return jsonify({'success': False, 'message': '学生不存在'})
    
    save_students(new_students)
    return jsonify({'success': True, 'message': '删除成功'})

@app.route('/api/search', methods=['GET'])
def search_students():
    keyword = request.args.get('keyword', '').strip().lower()
    filter_pass = request.args.get('filter_pass', '')
    
    students = load_students()
    students = calculate_stats(students)
    
    if keyword:
        exact_match_students = [s for s in students if s['student_id'].lower() == keyword]
        
        if exact_match_students:
            students = exact_match_students
        else:
            students = [s for s in students if 
                        keyword in s['student_id'].lower() or 
                        keyword in s['name'].lower()]
    
    if filter_pass == 'pass':
        students = [s for s in students if s['is_pass']]
    elif filter_pass == 'fail':
        students = [s for s in students if not s['is_pass']]
    
    return jsonify({'success': True, 'students': students})

@app.route('/api/subject/<subject_name>', methods=['GET'])
def get_subject_stats(subject_name):
    students = load_students()
    
    if subject_name not in ['chinese', 'math', 'english']:
        return jsonify({'success': False, 'message': '无效的科目'})
    
    subject_name_cn = {
        'chinese': '语文',
        'math': '数学',
        'english': '英语'
    }[subject_name]
    
    scores = [s[subject_name] for s in students]
    
    if not scores:
        return jsonify({
            'success': True,
            'subject': subject_name_cn,
            'average': 0,
            'pass_count': 0,
            'fail_count': 0,
            'pass_rate': 0,
            'max_score': 0,
            'min_score': 0,
            'total_count': 0
        })
    
    total_count = len(scores)
    pass_count = len([s for s in scores if s >= 60])
    fail_count = total_count - pass_count
    
    stats = {
        'subject': subject_name_cn,
        'average': round(sum(scores) / total_count, 2),
        'pass_count': pass_count,
        'fail_count': fail_count,
        'pass_rate': round(pass_count / total_count * 100, 2) if total_count > 0 else 0,
        'max_score': max(scores),
        'min_score': min(scores),
        'total_count': total_count
    }
    
    students_with_score = [
        {
            'student_id': s['student_id'],
            'name': s['name'],
            'score': s[subject_name],
            'is_pass': s[subject_name] >= 60
        }
        for s in students
    ]
    students_with_score.sort(key=lambda x: x['score'], reverse=True)
    for i, s in enumerate(students_with_score):
        s['rank'] = i + 1
    
    stats['students'] = students_with_score
    
    return jsonify({'success': True, **stats})

@app.route('/api/export', methods=['GET'])
def export_csv():
    students = load_students()
    students = calculate_stats(students)
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow(['学号', '姓名', '语文', '数学', '英语', '总分', '平均分', '排名', '是否全部及格'])
    
    for student in students:
        writer.writerow([
            student['student_id'],
            student['name'],
            student['chinese'],
            student['math'],
            student['english'],
            student['total'],
            student['average'],
            student['rank'],
            '是' if student['is_pass'] else '否'
        ])
    
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=students.csv"
    response.headers["Content-type"] = "text/csv; charset=utf-8"
    
    return response

@app.route('/api/status', methods=['GET'])
def auth_status():
    return jsonify({'authenticated': is_authenticated()})

if __name__ == '__main__':
    init_data()
    app.run(debug=True, host='0.0.0.0', port=5001)
