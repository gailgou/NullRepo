from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from models import db
from models.notification import Notification
from models.user import User

notification_bp = Blueprint('notification', __name__)

@notification_bp.route('', methods=['GET'])
def get_notifications():
    category = request.args.get('category')
    is_pinned = request.args.get('is_pinned')
    
    query = Notification.query
    
    if category:
        query = query.filter_by(category=category)
    if is_pinned is not None:
        query = query.filter_by(is_pinned=(is_pinned.lower() == 'true'))
    
    notifications = query.order_by(Notification.is_pinned.desc(), Notification.created_at.desc()).all()
    
    return jsonify({
        'notifications': [notif.to_dict() for notif in notifications]
    }), 200

@notification_bp.route('/<int:notif_id>', methods=['GET'])
def get_notification(notif_id):
    notification = Notification.query.get(notif_id)
    if not notification:
        return jsonify({'error': '通知不存在'}), 404
    
    return jsonify({
        'notification': notification.to_dict()
    }), 200

@notification_bp.route('', methods=['POST'])
@jwt_required()
def create_notification():
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足，只有管理员可以发布通知'}), 403
    
    data = request.get_json()
    
    if not all([data.get('title'), data.get('content')]):
        return jsonify({'error': '请填写标题和内容'}), 400
    
    notification = Notification(
        admin_id=user_id,
        title=data['title'],
        content=data['content'],
        category=data.get('category', 'general'),
        is_pinned=data.get('is_pinned', False)
    )
    
    db.session.add(notification)
    db.session.commit()
    
    return jsonify({
        'message': '发布通知成功',
        'notification': notification.to_dict()
    }), 201

@notification_bp.route('/<int:notif_id>', methods=['PUT'])
@jwt_required()
def update_notification(notif_id):
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403
    
    notification = Notification.query.get(notif_id)
    if not notification:
        return jsonify({'error': '通知不存在'}), 404
    
    data = request.get_json()
    
    if data.get('title'):
        notification.title = data['title']
    if data.get('content'):
        notification.content = data['content']
    if data.get('category'):
        notification.category = data['category']
    if data.get('is_pinned') is not None:
        notification.is_pinned = data['is_pinned']
    
    db.session.commit()
    
    return jsonify({
        'message': '更新通知成功',
        'notification': notification.to_dict()
    }), 200

@notification_bp.route('/<int:notif_id>', methods=['DELETE'])
@jwt_required()
def delete_notification(notif_id):
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403
    
    notification = Notification.query.get(notif_id)
    if not notification:
        return jsonify({'error': '通知不存在'}), 404
    
    db.session.delete(notification)
    db.session.commit()
    
    return jsonify({
        'message': '删除通知成功'
    }), 200

@notification_bp.route('/<int:notif_id>/pin', methods=['POST'])
@jwt_required()
def pin_notification(notif_id):
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403
    
    notification = Notification.query.get(notif_id)
    if not notification:
        return jsonify({'error': '通知不存在'}), 404
    
    notification.is_pinned = not notification.is_pinned
    db.session.commit()
    
    return jsonify({
        'message': '置顶状态已更新',
        'notification': notification.to_dict()
    }), 200
