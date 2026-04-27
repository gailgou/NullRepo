from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from models import db
from models.help_request import HelpRequest
from models.help_response import HelpResponse
from models.user import User

help_bp = Blueprint('help', __name__)

@help_bp.route('', methods=['GET'])
def get_help_requests():
    status = request.args.get('status')
    category = request.args.get('category')
    user_id = request.args.get('user_id')
    search = request.args.get('search')
    
    query = HelpRequest.query
    
    if status:
        query = query.filter_by(status=status)
    if category:
        query = query.filter_by(category=category)
    if user_id:
        query = query.filter_by(user_id=int(user_id))
    if search:
        query = query.filter(HelpRequest.title.contains(search) | HelpRequest.description.contains(search))
    
    help_requests = query.order_by(HelpRequest.created_at.desc()).all()
    
    return jsonify({
        'help_requests': [req.to_dict() for req in help_requests]
    }), 200

@help_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_help_requests():
    user_id = int(get_jwt_identity())
    status = request.args.get('status')
    
    query = HelpRequest.query.filter_by(user_id=user_id)
    if status:
        query = query.filter_by(status=status)
    
    help_requests = query.order_by(HelpRequest.created_at.desc()).all()
    
    return jsonify({
        'help_requests': [req.to_dict() for req in help_requests]
    }), 200

@help_bp.route('/my-responses', methods=['GET'])
@jwt_required()
def get_my_help_responses():
    user_id = int(get_jwt_identity())
    status = request.args.get('status')
    
    query = HelpResponse.query.filter_by(helper_id=user_id)
    if status:
        query = query.filter_by(status=status)
    
    responses = query.order_by(HelpResponse.created_at.desc()).all()
    
    return jsonify({
        'responses': [resp.to_dict() for resp in responses]
    }), 200

@help_bp.route('/<int:help_id>', methods=['GET'])
def get_help_request(help_id):
    help_request = HelpRequest.query.get(help_id)
    if not help_request:
        return jsonify({'error': '求助信息不存在'}), 404
    
    responses = HelpResponse.query.filter_by(help_request_id=help_id).all()
    
    return jsonify({
        'help_request': help_request.to_dict(),
        'responses': [resp.to_dict() for resp in responses]
    }), 200

@help_bp.route('', methods=['POST'])
@jwt_required()
def create_help_request():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not all([data.get('title'), data.get('description')]):
        return jsonify({'error': '请填写标题和描述'}), 400
    
    help_request = HelpRequest(
        user_id=user_id,
        title=data['title'],
        description=data['description'],
        category=data.get('category'),
        location=data.get('location'),
        contact_phone=data.get('contact_phone'),
        status='open'
    )
    
    db.session.add(help_request)
    db.session.commit()
    
    return jsonify({
        'message': '发布求助成功',
        'help_request': help_request.to_dict()
    }), 201

@help_bp.route('/<int:help_id>', methods=['PUT'])
@jwt_required()
def update_help_request(help_id):
    user_id = int(get_jwt_identity())
    help_request = HelpRequest.query.get(help_id)
    
    if not help_request:
        return jsonify({'error': '求助信息不存在'}), 404
    
    if help_request.user_id != user_id:
        current_user = User.query.get(user_id)
        if not current_user or current_user.role != 'admin':
            return jsonify({'error': '无权修改此求助信息'}), 403
    
    data = request.get_json()
    
    if data.get('title'):
        help_request.title = data['title']
    if data.get('description'):
        help_request.description = data['description']
    if data.get('category') is not None:
        help_request.category = data['category']
    if data.get('location') is not None:
        help_request.location = data['location']
    if data.get('contact_phone') is not None:
        help_request.contact_phone = data['contact_phone']
    if data.get('status'):
        help_request.status = data['status']
    
    db.session.commit()
    
    return jsonify({
        'message': '更新求助成功',
        'help_request': help_request.to_dict()
    }), 200

@help_bp.route('/<int:help_id>', methods=['DELETE'])
@jwt_required()
def delete_help_request(help_id):
    user_id = int(get_jwt_identity())
    help_request = HelpRequest.query.get(help_id)
    
    if not help_request:
        return jsonify({'error': '求助信息不存在'}), 404
    
    if help_request.user_id != user_id:
        current_user = User.query.get(user_id)
        if not current_user or current_user.role != 'admin':
            return jsonify({'error': '无权删除此求助信息'}), 403
    
    db.session.delete(help_request)
    db.session.commit()
    
    return jsonify({
        'message': '删除求助成功'
    }), 200

@help_bp.route('/<int:help_id>/respond', methods=['POST'])
@jwt_required()
def respond_to_help(help_id):
    user_id = int(get_jwt_identity())
    help_request = HelpRequest.query.get(help_id)
    
    if not help_request:
        return jsonify({'error': '求助信息不存在'}), 404
    
    if help_request.user_id == user_id:
        return jsonify({'error': '不能响应自己的求助'}), 400
    
    if help_request.status not in ['open', 'in_progress']:
        return jsonify({'error': '该求助已结束'}), 400
    
    existing_response = HelpResponse.query.filter_by(
        help_request_id=help_id,
        helper_id=user_id
    ).first()
    
    if existing_response:
        return jsonify({'error': '您已响应过此求助'}), 400
    
    data = request.get_json()
    
    response = HelpResponse(
        help_request_id=help_id,
        helper_id=user_id,
        message=data.get('message'),
        contact_phone=data.get('contact_phone'),
        status='pending'
    )
    
    db.session.add(response)
    db.session.commit()
    
    return jsonify({
        'message': '帮扶响应已发送',
        'response': response.to_dict()
    }), 201

@help_bp.route('/responses/<int:response_id>/accept', methods=['POST'])
@jwt_required()
def accept_help_response(response_id):
    user_id = int(get_jwt_identity())
    response = HelpResponse.query.get(response_id)
    
    if not response:
        return jsonify({'error': '响应不存在'}), 404
    
    help_request = HelpRequest.query.get(response.help_request_id)
    
    if not help_request or help_request.user_id != user_id:
        return jsonify({'error': '只能接受对自己求助的响应'}), 403
    
    if response.status != 'pending':
        return jsonify({'error': '该响应已处理'}), 400
    
    response.status = 'accepted'
    help_request.status = 'in_progress'
    
    HelpResponse.query.filter(
        HelpResponse.help_request_id == response.help_request_id,
        HelpResponse.id != response.id,
        HelpResponse.status == 'pending'
    ).update({'status': 'rejected'})
    
    db.session.commit()
    
    return jsonify({
        'message': '已接受帮扶响应',
        'response': response.to_dict()
    }), 200

@help_bp.route('/responses/<int:response_id>/reject', methods=['POST'])
@jwt_required()
def reject_help_response(response_id):
    user_id = int(get_jwt_identity())
    response = HelpResponse.query.get(response_id)
    
    if not response:
        return jsonify({'error': '响应不存在'}), 404
    
    help_request = HelpRequest.query.get(response.help_request_id)
    
    if not help_request or help_request.user_id != user_id:
        return jsonify({'error': '只能拒绝对自己求助的响应'}), 403
    
    if response.status != 'pending':
        return jsonify({'error': '该响应已处理'}), 400
    
    response.status = 'rejected'
    db.session.commit()
    
    return jsonify({
        'message': '已拒绝帮扶响应',
        'response': response.to_dict()
    }), 200

@help_bp.route('/responses/<int:response_id>/complete', methods=['POST'])
@jwt_required()
def complete_help_response(response_id):
    user_id = int(get_jwt_identity())
    response = HelpResponse.query.get(response_id)
    
    if not response:
        return jsonify({'error': '响应不存在'}), 404
    
    help_request = HelpRequest.query.get(response.help_request_id)
    
    if not help_request or help_request.user_id != user_id:
        return jsonify({'error': '只能完成自己的求助'}), 403
    
    if response.status != 'accepted':
        return jsonify({'error': '该响应未被接受'}), 400
    
    response.status = 'completed'
    help_request.status = 'completed'
    db.session.commit()
    
    return jsonify({
        'message': '求助已完成',
        'response': response.to_dict()
    }), 200
