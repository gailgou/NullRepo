from flask import Blueprint, request, jsonify, g
from models import User, db
from utils import require_auth, get_or_create_user, success_response, error_response
from config import Config
from datetime import datetime
import hashlib

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = get_or_create_user()
    return success_response({
        'anonymous_id': user.anonymous_id,
        'is_admin': user.is_admin
    }, '登录成功')

@auth_bp.route('/admin/login', methods=['POST'])
def admin_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if username == Config.ADMIN_USERNAME and password == Config.ADMIN_PASSWORD:
        admin_anonymous_id = hashlib.sha256(f"admin_{username}_{datetime.now()}".encode()).hexdigest()[:16]
        
        admin = User.query.filter_by(is_admin=True).first()
        if not admin:
            admin = User(anonymous_id=admin_anonymous_id, is_admin=True)
            db.session.add(admin)
        else:
            admin.anonymous_id = admin_anonymous_id
        
        db.session.commit()
        
        return success_response({
            'anonymous_id': admin.anonymous_id,
            'is_admin': True
        }, '管理员登录成功')
    
    return error_response('用户名或密码错误', 401)

@auth_bp.route('/me', methods=['GET'])
@require_auth
def get_current_user():
    return success_response({
        'anonymous_id': g.user.anonymous_id,
        'is_admin': g.user.is_admin
    })

@auth_bp.route('/categories', methods=['GET'])
def get_categories():
    return success_response({
        'categories': Config.EMOTION_CATEGORIES
    })
