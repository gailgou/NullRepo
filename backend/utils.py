import uuid
from functools import wraps
from flask import request, jsonify, g
from models import User, db
from datetime import datetime

def generate_anonymous_id():
    return uuid.uuid4().hex[:16]

def get_or_create_user():
    anonymous_id = request.headers.get('X-Anonymous-Id')
    
    if anonymous_id:
        user = User.query.filter_by(anonymous_id=anonymous_id).first()
        if user:
            user.last_active = datetime.utcnow()
            db.session.commit()
            return user
    
    new_id = generate_anonymous_id()
    user = User(anonymous_id=new_id)
    db.session.add(user)
    db.session.commit()
    return user

def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        g.user = get_or_create_user()
        return f(*args, **kwargs)
    return decorated_function

def require_admin(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        anonymous_id = request.headers.get('X-Anonymous-Id')
        if not anonymous_id:
            return jsonify({'error': '未授权'}), 401
        
        user = User.query.filter_by(anonymous_id=anonymous_id).first()
        if not user or not user.is_admin:
            return jsonify({'error': '需要管理员权限'}), 403
        
        g.admin_user = user
        return f(*args, **kwargs)
    return decorated_function

def error_response(message, status_code=400):
    return jsonify({'error': message}), status_code

def success_response(data=None, message=None):
    response = {}
    if data is not None:
        response['data'] = data
    if message is not None:
        response['message'] = message
    return jsonify(response), 200
