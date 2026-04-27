from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from models import db
from models.activity import Activity
from models.activity_registration import ActivityRegistration
from models.user import User
from datetime import datetime
import json

activity_bp = Blueprint('activity', __name__)

@activity_bp.route('', methods=['GET'])
def get_activities():
    status = request.args.get('status')
    category = request.args.get('category')
    search = request.args.get('search')
    
    query = Activity.query
    
    if status:
        query = query.filter_by(status=status)
    else:
        query = query.filter(Activity.status.in_(['published', 'in_progress']))
    if category:
        query = query.filter_by(category=category)
    if search:
        query = query.filter(Activity.title.contains(search) | Activity.description.contains(search))
    
    activities = query.order_by(Activity.start_time.asc()).all()
    
    return jsonify({
        'activities': [act.to_dict() for act in activities]
    }), 200

@activity_bp.route('/all', methods=['GET'])
@jwt_required()
def get_all_activities():
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403
    
    activities = Activity.query.order_by(Activity.created_at.desc()).all()
    
    return jsonify({
        'activities': [act.to_dict() for act in activities]
    }), 200

@activity_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_activities():
    user_id = int(get_jwt_identity())
    
    registrations = ActivityRegistration.query.filter_by(user_id=user_id).all()
    activity_ids = [reg.activity_id for reg in registrations]
    
    activities = Activity.query.filter(Activity.id.in_(activity_ids)).all()
    
    return jsonify({
        'activities': [act.to_dict() for act in activities],
        'registrations': [reg.to_dict() for reg in registrations]
    }), 200

@activity_bp.route('/<int:activity_id>', methods=['GET'])
def get_activity(activity_id):
    activity = Activity.query.get(activity_id)
    if not activity:
        return jsonify({'error': '活动不存在'}), 404
    
    registrations = ActivityRegistration.query.filter_by(activity_id=activity_id).all()
    
    return jsonify({
        'activity': activity.to_dict(),
        'registrations': [reg.to_dict() for reg in registrations]
    }), 200

@activity_bp.route('', methods=['POST'])
@jwt_required()
def create_activity():
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足，只有管理员可以发布活动'}), 403
    
    data = request.get_json()
    
    required_fields = ['title', 'description', 'location', 'start_time', 'end_time']
    if not all([data.get(field) for field in required_fields]):
        return jsonify({'error': '请填写所有必填信息'}), 400
    
    try:
        start_time = datetime.fromisoformat(data['start_time'].replace('Z', '+00:00'))
        end_time = datetime.fromisoformat(data['end_time'].replace('Z', '+00:00'))
    except ValueError:
        return jsonify({'error': '时间格式不正确'}), 400
    
    activity = Activity(
        admin_id=user_id,
        title=data['title'],
        description=data['description'],
        location=data['location'],
        start_time=start_time,
        end_time=end_time,
        max_participants=data.get('max_participants', 0),
        category=data.get('category'),
        images=json.dumps(data.get('images', [])) if data.get('images') else None,
        status=data.get('status', 'published')
    )
    
    db.session.add(activity)
    db.session.commit()
    
    return jsonify({
        'message': '发布活动成功',
        'activity': activity.to_dict()
    }), 201

@activity_bp.route('/<int:activity_id>', methods=['PUT'])
@jwt_required()
def update_activity(activity_id):
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403
    
    activity = Activity.query.get(activity_id)
    if not activity:
        return jsonify({'error': '活动不存在'}), 404
    
    data = request.get_json()
    
    if data.get('title'):
        activity.title = data['title']
    if data.get('description'):
        activity.description = data['description']
    if data.get('location'):
        activity.location = data['location']
    if data.get('start_time'):
        try:
            activity.start_time = datetime.fromisoformat(data['start_time'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'error': '时间格式不正确'}), 400
    if data.get('end_time'):
        try:
            activity.end_time = datetime.fromisoformat(data['end_time'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'error': '时间格式不正确'}), 400
    if data.get('max_participants') is not None:
        activity.max_participants = data['max_participants']
    if data.get('category') is not None:
        activity.category = data['category']
    if data.get('images') is not None:
        activity.images = json.dumps(data['images']) if data['images'] else None
    if data.get('status'):
        activity.status = data['status']
    
    db.session.commit()
    
    return jsonify({
        'message': '更新活动成功',
        'activity': activity.to_dict()
    }), 200

@activity_bp.route('/<int:activity_id>', methods=['DELETE'])
@jwt_required()
def delete_activity(activity_id):
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403
    
    activity = Activity.query.get(activity_id)
    if not activity:
        return jsonify({'error': '活动不存在'}), 404
    
    db.session.delete(activity)
    db.session.commit()
    
    return jsonify({
        'message': '删除活动成功'
    }), 200

@activity_bp.route('/<int:activity_id>/register', methods=['POST'])
@jwt_required()
def register_for_activity(activity_id):
    user_id = int(get_jwt_identity())
    activity = Activity.query.get(activity_id)
    
    if not activity:
        return jsonify({'error': '活动不存在'}), 404
    
    if activity.status not in ['published', 'in_progress']:
        return jsonify({'error': '该活动不可报名'}), 400
    
    existing_registration = ActivityRegistration.query.filter_by(
        activity_id=activity_id,
        user_id=user_id
    ).first()
    
    if existing_registration:
        return jsonify({'error': '您已报名此活动'}), 400
    
    registered_count = ActivityRegistration.query.filter_by(
        activity_id=activity_id,
        status='registered'
    ).count()
    
    if activity.max_participants > 0 and registered_count >= activity.max_participants:
        return jsonify({'error': '活动名额已满'}), 400
    
    data = request.get_json()
    
    registration = ActivityRegistration(
        activity_id=activity_id,
        user_id=user_id,
        note=data.get('note'),
        status='registered'
    )
    
    db.session.add(registration)
    db.session.commit()
    
    return jsonify({
        'message': '报名成功',
        'registration': registration.to_dict()
    }), 201

@activity_bp.route('/<int:activity_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_registration(activity_id):
    user_id = int(get_jwt_identity())
    registration = ActivityRegistration.query.filter_by(
        activity_id=activity_id,
        user_id=user_id
    ).first()
    
    if not registration:
        return jsonify({'error': '您未报名此活动'}), 404
    
    if registration.status != 'registered':
        return jsonify({'error': '无法取消报名'}), 400
    
    registration.status = 'cancelled'
    db.session.commit()
    
    return jsonify({
        'message': '取消报名成功',
        'registration': registration.to_dict()
    }), 200

@activity_bp.route('/registrations/<int:registration_id>/checkin', methods=['POST'])
@jwt_required()
def checkin_registration(registration_id):
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403
    
    registration = ActivityRegistration.query.get(registration_id)
    if not registration:
        return jsonify({'error': '报名记录不存在'}), 404
    
    if registration.status != 'registered':
        return jsonify({'error': '该报名状态无法核销'}), 400
    
    registration.status = 'checked_in'
    registration.check_in_time = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'message': '核销成功',
        'registration': registration.to_dict()
    }), 200

@activity_bp.route('/<int:activity_id>/registrations', methods=['GET'])
@jwt_required()
def get_activity_registrations(activity_id):
    user_id = int(get_jwt_identity())
    current_user = User.query.get(user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403
    
    activity = Activity.query.get(activity_id)
    if not activity:
        return jsonify({'error': '活动不存在'}), 404
    
    registrations = ActivityRegistration.query.filter_by(activity_id=activity_id).all()
    
    return jsonify({
        'activity': activity.to_dict(),
        'registrations': [reg.to_dict() for reg in registrations]
    }), 200
