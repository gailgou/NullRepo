import os
import re
from datetime import datetime, timedelta, timezone
from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Poll, PollOption, VoteRecord

basedir = os.path.abspath(os.path.dirname(__file__))
frontend_dir = os.path.join(os.path.dirname(basedir), 'frontend')

app = Flask(__name__)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_secret_key_123')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vote_system.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SESSION_TYPE'] = 'filesystem'

CORS(app, supports_credentials=True)

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

def parse_datetime(datetime_str):
    if not datetime_str:
        return None
    
    if datetime_str.endswith('Z'):
        datetime_str = datetime_str[:-1] + '+00:00'
    
    try:
        dt = datetime.fromisoformat(datetime_str)
        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone.utc)
        else:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.replace(tzinfo=None)
    except ValueError:
        return None

@app.route('/')
def index():
    return send_from_directory(frontend_dir, 'index.html')

@app.route('/js/<path:filename>')
def serve_js(filename):
    return send_from_directory(os.path.join(frontend_dir, 'js'), filename)

@app.route('/css/<path:filename>')
def serve_css(filename):
    return send_from_directory(os.path.join(frontend_dir, 'css'), filename)

@app.route('/<path:filename>')
def serve_static(filename):
    if filename.startswith('api/'):
        return jsonify({'error': 'Not found'}), 404
    return send_from_directory(frontend_dir, filename)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@login_manager.unauthorized_handler
def unauthorized():
    return jsonify({'success': False, 'message': '请先登录'}), 401

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'success': False, 'message': '用户名已存在'}), 400
    
    user = User(username=data['username'])
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'success': True, 'message': '注册成功', 'user': user.to_dict()})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400
    
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'success': False, 'message': '用户名或密码错误'}), 401
    
    login_user(user)
    return jsonify({'success': True, 'message': '登录成功', 'user': user.to_dict()})

@app.route('/api/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'success': True, 'message': '已退出登录'})

@app.route('/api/user', methods=['GET'])
@login_required
def get_current_user():
    return jsonify({'success': True, 'user': current_user.to_dict()})

@app.route('/api/polls', methods=['GET'])
def get_polls():
    polls = Poll.query.order_by(Poll.created_at.desc()).all()
    
    result = []
    for poll in polls:
        poll_dict = poll.to_dict()
        
        if current_user.is_authenticated:
            user_voted = VoteRecord.query.filter_by(
                poll_id=poll.id, 
                user_id=current_user.id
            ).first() is not None
            poll_dict['has_voted'] = user_voted
        else:
            poll_dict['has_voted'] = False
        
        poll_dict['is_expired'] = poll.is_expired()
        poll_dict['is_started'] = poll.is_started()
        
        result.append(poll_dict)
    
    return jsonify({'success': True, 'polls': result})

@app.route('/api/polls/<int:poll_id>', methods=['GET'])
def get_poll(poll_id):
    poll = Poll.query.get_or_404(poll_id)
    
    poll_dict = poll.to_dict(include_votes=True)
    
    if current_user.is_authenticated:
        user_votes = VoteRecord.query.filter_by(
            poll_id=poll.id, 
            user_id=current_user.id
        ).all()
        poll_dict['has_voted'] = len(user_votes) > 0
        poll_dict['user_voted_options'] = [vote.option_id for vote in user_votes]
    else:
        poll_dict['has_voted'] = False
        poll_dict['user_voted_options'] = []
    
    poll_dict['is_expired'] = poll.is_expired()
    poll_dict['is_started'] = poll.is_started()
    
    total_votes = sum(opt.vote_count for opt in poll.options)
    poll_dict['total_votes'] = total_votes
    
    if total_votes > 0:
        for opt in poll_dict['options']:
            opt['percentage'] = round((opt['vote_count'] / total_votes) * 100, 1)
    else:
        for opt in poll_dict['options']:
            opt['percentage'] = 0
    
    poll_dict['options'].sort(key=lambda x: x['vote_count'], reverse=True)
    
    return jsonify({'success': True, 'poll': poll_dict})

@app.route('/api/polls', methods=['POST'])
@login_required
def create_poll():
    if not current_user.is_admin:
        return jsonify({'success': False, 'message': '只有管理员可以创建投票'}), 403
    
    data = request.get_json()
    
    if not data or not data.get('title'):
        return jsonify({'success': False, 'message': '投票标题不能为空'}), 400
    
    if not data.get('options') or len(data.get('options')) < 2:
        return jsonify({'success': False, 'message': '至少需要2个选项'}), 400
    
    if data.get('start_time'):
        start_time = parse_datetime(data.get('start_time'))
        if start_time is None:
            return jsonify({'success': False, 'message': '开始时间格式无效'}), 400
    else:
        start_time = datetime.utcnow()
    
    if data.get('end_time'):
        end_time = parse_datetime(data.get('end_time'))
        if end_time is None:
            return jsonify({'success': False, 'message': '结束时间格式无效'}), 400
    else:
        end_time = datetime.utcnow() + timedelta(days=7)
    
    if end_time <= start_time:
        return jsonify({'success': False, 'message': '结束时间必须晚于开始时间'}), 400
    
    poll_type = data.get('poll_type', 'single')
    if poll_type not in ['single', 'multiple']:
        poll_type = 'single'
    
    max_selections = int(data.get('max_selections', 1))
    if poll_type == 'single':
        max_selections = 1
    elif max_selections < 1:
        max_selections = 1
    
    poll = Poll(
        title=data['title'],
        description=data.get('description', ''),
        poll_type=poll_type,
        max_selections=max_selections,
        start_time=start_time,
        end_time=end_time,
        is_active=data.get('is_active', True),
        created_by=current_user.id
    )
    
    db.session.add(poll)
    db.session.flush()
    
    for option_text in data['options']:
        if option_text.strip():
            option = PollOption(poll_id=poll.id, text=option_text.strip())
            db.session.add(option)
    
    db.session.commit()
    
    return jsonify({'success': True, 'message': '投票创建成功', 'poll': poll.to_dict()})

@app.route('/api/polls/<int:poll_id>', methods=['PUT'])
@login_required
def update_poll(poll_id):
    if not current_user.is_admin:
        return jsonify({'success': False, 'message': '只有管理员可以编辑投票'}), 403
    
    poll = Poll.query.get_or_404(poll_id)
    
    if poll.created_by != current_user.id:
        return jsonify({'success': False, 'message': '您只能编辑自己创建的投票'}), 403
    
    data = request.get_json()
    
    if data.get('title'):
        poll.title = data['title']
    
    if 'description' in data:
        poll.description = data['description']
    
    if data.get('poll_type') in ['single', 'multiple']:
        poll.poll_type = data['poll_type']
        if poll.poll_type == 'single':
            poll.max_selections = 1
    
    if data.get('max_selections'):
        if poll.poll_type == 'multiple':
            poll.max_selections = int(data['max_selections'])
    
    if data.get('start_time'):
        start_time = parse_datetime(data.get('start_time'))
        if start_time is None:
            return jsonify({'success': False, 'message': '开始时间格式无效'}), 400
        poll.start_time = start_time
    
    if data.get('end_time'):
        end_time = parse_datetime(data.get('end_time'))
        if end_time is None:
            return jsonify({'success': False, 'message': '结束时间格式无效'}), 400
        poll.end_time = end_time
    
    if poll.end_time <= poll.start_time:
        return jsonify({'success': False, 'message': '结束时间必须晚于开始时间'}), 400
    
    if 'is_active' in data:
        poll.is_active = data['is_active']
    
    if 'options' in data:
        total_votes = VoteRecord.query.filter_by(poll_id=poll.id).count()
        options_data = data['options']
        
        if total_votes == 0:
            PollOption.query.filter_by(poll_id=poll.id).delete()
            
            for option_item in options_data:
                if isinstance(option_item, dict):
                    opt_text = option_item.get('text', '').strip()
                else:
                    opt_text = str(option_item).strip()
                
                if opt_text:
                    option = PollOption(poll_id=poll.id, text=opt_text)
                    db.session.add(option)
        else:
            existing_options = {opt.id: opt for opt in poll.options}
            
            for option_item in options_data:
                if isinstance(option_item, dict):
                    opt_id = option_item.get('id')
                    opt_text = option_item.get('text', '').strip()
                else:
                    opt_id = None
                    opt_text = str(option_item).strip()
                
                if not opt_text:
                    continue
                
                if opt_id and opt_id in existing_options:
                    existing_options[opt_id].text = opt_text
                    del existing_options[opt_id]
                else:
                    new_option = PollOption(poll_id=poll.id, text=opt_text)
                    db.session.add(new_option)
    
    db.session.commit()
    
    return jsonify({'success': True, 'message': '投票更新成功', 'poll': poll.to_dict()})

@app.route('/api/polls/<int:poll_id>/deactivate', methods=['POST'])
@login_required
def deactivate_poll(poll_id):
    if not current_user.is_admin:
        return jsonify({'success': False, 'message': '只有管理员可以下架投票'}), 403
    
    poll = Poll.query.get_or_404(poll_id)
    
    if poll.created_by != current_user.id:
        return jsonify({'success': False, 'message': '您只能下架自己创建的投票'}), 403
    
    if not poll.is_active:
        return jsonify({'success': False, 'message': '该投票已经下架了'}), 400
    
    poll.is_active = False
    db.session.commit()
    
    return jsonify({'success': True, 'message': '投票已下架', 'poll': poll.to_dict()})

@app.route('/api/polls/<int:poll_id>/vote', methods=['POST'])
@login_required
def vote(poll_id):
    poll = Poll.query.get_or_404(poll_id)
    
    if not poll.is_active:
        return jsonify({'success': False, 'message': '该投票已下架'}), 400
    
    if not poll.is_started():
        return jsonify({'success': False, 'message': '投票尚未开始'}), 400
    
    if poll.is_expired():
        return jsonify({'success': False, 'message': '投票已过期'}), 400
    
    existing_votes = VoteRecord.query.filter_by(
        poll_id=poll.id, 
        user_id=current_user.id
    ).all()
    
    if existing_votes:
        return jsonify({'success': False, 'message': '您已经投过票了'}), 400
    
    data = request.get_json()
    if not data or not data.get('option_ids'):
        return jsonify({'success': False, 'message': '请选择投票选项'}), 400
    
    option_ids = data['option_ids']
    if not isinstance(option_ids, list):
        option_ids = [option_ids]
    
    if poll.poll_type == 'single' and len(option_ids) != 1:
        return jsonify({'success': False, 'message': '单选投票只能选择一个选项'}), 400
    
    if poll.poll_type == 'multiple' and len(option_ids) > poll.max_selections:
        return jsonify({'success': False, 'message': f'最多只能选择{poll.max_selections}个选项'}), 400
    
    valid_options = PollOption.query.filter(
        PollOption.id.in_(option_ids),
        PollOption.poll_id == poll.id
    ).all()
    
    if len(valid_options) != len(option_ids):
        return jsonify({'success': False, 'message': '包含无效的投票选项'}), 400
    
    try:
        for option in valid_options:
            vote_record = VoteRecord(
                poll_id=poll.id,
                user_id=current_user.id,
                option_id=option.id
            )
            option.vote_count += 1
            db.session.add(vote_record)
        
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': '投票失败，请重试'}), 500
    
    return jsonify({'success': True, 'message': '投票成功'})

@app.route('/api/polls/<int:poll_id>/results', methods=['GET'])
def get_poll_results(poll_id):
    poll = Poll.query.get_or_404(poll_id)
    
    options = PollOption.query.filter_by(poll_id=poll.id).order_by(
        PollOption.vote_count.desc()
    ).all()
    
    total_votes = sum(opt.vote_count for opt in options)
    
    results = []
    for i, opt in enumerate(options):
        results.append({
            'rank': i + 1,
            'option_id': opt.id,
            'option_text': opt.text,
            'vote_count': opt.vote_count,
            'percentage': round((opt.vote_count / total_votes) * 100, 1) if total_votes > 0 else 0
        })
    
    return jsonify({
        'success': True,
        'poll': {
            'id': poll.id,
            'title': poll.title,
            'description': poll.description,
            'poll_type': poll.poll_type,
            'is_active': poll.is_active,
            'is_expired': poll.is_expired()
        },
        'total_votes': total_votes,
        'results': results
    })

with app.app_context():
    db.create_all()
    
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(username='admin', is_admin=True)
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Admin user created: admin / admin123")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8888)
