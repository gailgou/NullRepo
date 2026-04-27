from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from models import db
from models.community import Community
from models.user import User

community_bp = Blueprint('community', __name__)

@community_bp.route('', methods=['GET'])
def get_communities():
    communities = Community.query.all()
    return jsonify({
        'communities': [comm.to_dict() for comm in communities]
    }), 200

@community_bp.route('/<int:community_id>', methods=['GET'])
def get_community(community_id):
    community = Community.query.get(community_id)
    if not community:
        return jsonify({'error': '社区不存在'}), 404
    
    return jsonify({
        'community': community.to_dict()
    }), 200

@community_bp.route('', methods=['POST'])
@jwt_required()
def create_community():
    current_user_id = int(get_jwt_identity())
    current_user = User.query.get(current_user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403
    
    data = request.get_json()
    
    if not data.get('name'):
        return jsonify({'error': '请输入社区名称'}), 400
    
    if Community.query.filter_by(name=data['name']).first():
        return jsonify({'error': '社区名称已存在'}), 400
    
    community = Community(
        name=data['name'],
        address=data.get('address'),
        description=data.get('description')
    )
    
    db.session.add(community)
    db.session.commit()
    
    return jsonify({
        'message': '创建社区成功',
        'community': community.to_dict()
    }), 201

@community_bp.route('/<int:community_id>', methods=['PUT'])
@jwt_required()
def update_community(community_id):
    current_user_id = int(get_jwt_identity())
    current_user = User.query.get(current_user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403
    
    community = Community.query.get(community_id)
    if not community:
        return jsonify({'error': '社区不存在'}), 404
    
    data = request.get_json()
    
    if data.get('name'):
        community.name = data['name']
    if data.get('address'):
        community.address = data['address']
    if data.get('description'):
        community.description = data['description']
    
    db.session.commit()
    
    return jsonify({
        'message': '更新社区成功',
        'community': community.to_dict()
    }), 200

@community_bp.route('/<int:community_id>', methods=['DELETE'])
@jwt_required()
def delete_community(community_id):
    current_user_id = int(get_jwt_identity())
    current_user = User.query.get(current_user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403
    
    community = Community.query.get(community_id)
    if not community:
        return jsonify({'error': '社区不存在'}), 404
    
    if community.users:
        return jsonify({'error': '该社区下还有用户，无法删除'}), 400
    
    db.session.delete(community)
    db.session.commit()
    
    return jsonify({
        'message': '删除社区成功'
    }), 200

@community_bp.route('/<int:community_id>/users', methods=['GET'])
@jwt_required()
def get_community_users(community_id):
    current_user_id = int(get_jwt_identity())
    current_user = User.query.get(current_user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': '权限不足'}), 403
    
    community = Community.query.get(community_id)
    if not community:
        return jsonify({'error': '社区不存在'}), 404
    
    users = User.query.filter_by(community_id=community_id).all()
    
    return jsonify({
        'community': community.to_dict(),
        'users': [user.to_dict() for user in users]
    }), 200
