from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from models import db
from models.item import Item
from models.user import User
from models.exchange_request import ExchangeRequest
import json

item_bp = Blueprint('item', __name__)

@item_bp.route('', methods=['GET'])
def get_items():
    status = request.args.get('status', 'available')
    item_type = request.args.get('item_type')
    category = request.args.get('category')
    user_id = request.args.get('user_id')
    search = request.args.get('search')
    
    query = Item.query.filter_by(status=status)
    
    if item_type:
        query = query.filter(Item.item_type == item_type)
    if category:
        query = query.filter(Item.category == category)
    if user_id:
        query = query.filter(Item.user_id == int(user_id))
    if search:
        query = query.filter(Item.title.contains(search) | Item.description.contains(search))
    
    items = query.order_by(Item.created_at.desc()).all()
    
    return jsonify({
        'items': [item.to_dict() for item in items]
    }), 200

@item_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_items():
    user_id = int(get_jwt_identity())
    status = request.args.get('status')
    
    query = Item.query.filter_by(user_id=user_id)
    if status:
        query = query.filter_by(status=status)
    
    items = query.order_by(Item.created_at.desc()).all()
    
    return jsonify({
        'items': [item.to_dict() for item in items]
    }), 200

@item_bp.route('/<int:item_id>', methods=['GET'])
def get_item(item_id):
    item = Item.query.get(item_id)
    if not item:
        return jsonify({'error': '物品不存在'}), 404
    
    return jsonify({
        'item': item.to_dict()
    }), 200

@item_bp.route('', methods=['POST'])
@jwt_required()
def create_item():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data.get('title'):
        return jsonify({'error': '请输入物品标题'}), 400
    
    item = Item(
        user_id=user_id,
        title=data['title'],
        description=data.get('description'),
        price=data.get('price'),
        item_type=data.get('item_type', 'sell'),
        category=data.get('category'),
        condition=data.get('condition'),
        images=json.dumps(data.get('images', [])) if data.get('images') else None
    )
    
    db.session.add(item)
    db.session.commit()
    
    return jsonify({
        'message': '发布物品成功',
        'item': item.to_dict()
    }), 201

@item_bp.route('/<int:item_id>', methods=['PUT'])
@jwt_required()
def update_item(item_id):
    user_id = int(get_jwt_identity())
    item = Item.query.get(item_id)
    
    if not item:
        return jsonify({'error': '物品不存在'}), 404
    
    if item.user_id != user_id:
        current_user = User.query.get(user_id)
        if not current_user or current_user.role != 'admin':
            return jsonify({'error': '无权修改此物品'}), 403
    
    data = request.get_json()
    
    if data.get('title'):
        item.title = data['title']
    if data.get('description') is not None:
        item.description = data['description']
    if data.get('price') is not None:
        item.price = data['price']
    if data.get('item_type'):
        item.item_type = data['item_type']
    if data.get('category') is not None:
        item.category = data['category']
    if data.get('condition') is not None:
        item.condition = data['condition']
    if data.get('images') is not None:
        item.images = json.dumps(data['images']) if data['images'] else None
    if data.get('status'):
        item.status = data['status']
    
    db.session.commit()
    
    return jsonify({
        'message': '更新物品成功',
        'item': item.to_dict()
    }), 200

@item_bp.route('/<int:item_id>', methods=['DELETE'])
@jwt_required()
def delete_item(item_id):
    user_id = int(get_jwt_identity())
    item = Item.query.get(item_id)
    
    if not item:
        return jsonify({'error': '物品不存在'}), 404
    
    if item.user_id != user_id:
        current_user = User.query.get(user_id)
        if not current_user or current_user.role != 'admin':
            return jsonify({'error': '无权删除此物品'}), 403
    
    db.session.delete(item)
    db.session.commit()
    
    return jsonify({
        'message': '删除物品成功'
    }), 200

@item_bp.route('/<int:item_id>/buy', methods=['POST'])
@jwt_required()
def buy_item(item_id):
    user_id = int(get_jwt_identity())
    item = Item.query.get(item_id)
    
    if not item:
        return jsonify({'error': '物品不存在'}), 404
    
    if item.user_id == user_id:
        return jsonify({'error': '不能购买自己的物品'}), 400
    
    if item.status != 'available':
        return jsonify({'error': '该物品已不可购买或已出售'}), 400
    
    if item.item_type == 'exchange':
        return jsonify({'error': '该物品仅支持互换'}), 400
    
    item.status = 'sold'
    db.session.commit()
    
    return jsonify({
        'message': '购买成功',
        'item': item.to_dict()
    }), 200

@item_bp.route('/exchange/requests', methods=['GET'])
@jwt_required()
def get_exchange_requests():
    user_id = int(get_jwt_identity())
    status = request.args.get('status')
    
    query = ExchangeRequest.query.filter(
        (ExchangeRequest.from_user_id == user_id) | (ExchangeRequest.to_user_id == user_id)
    )
    
    if status:
        query = query.filter_by(status=status)
    
    requests = query.order_by(ExchangeRequest.created_at.desc()).all()
    
    return jsonify({
        'requests': [req.to_dict() for req in requests]
    }), 200

@item_bp.route('/exchange/<int:to_item_id>/request', methods=['POST'])
@jwt_required()
def create_exchange_request(to_item_id):
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    from_item_id = data.get('from_item_id')
    if not from_item_id:
        return jsonify({'error': '请选择用于互换的物品'}), 400
    
    from_item = Item.query.get(from_item_id)
    to_item = Item.query.get(to_item_id)
    
    if not from_item or not to_item:
        return jsonify({'error': '物品不存在'}), 404
    
    if from_item.user_id != user_id:
        return jsonify({'error': '只能使用自己的物品发起互换'}), 403
    
    if from_item.status != 'available' or to_item.status != 'available':
        return jsonify({'error': '物品不可用'}), 400
    
    if to_item.item_type == 'sell':
        return jsonify({'error': '该物品仅支持售卖'}), 400
    
    existing_request = ExchangeRequest.query.filter(
        ExchangeRequest.from_item_id == from_item_id,
        ExchangeRequest.to_item_id == to_item_id,
        ExchangeRequest.status == 'pending'
    ).first()
    
    if existing_request:
        return jsonify({'error': '已存在待处理的互换请求'}), 400
    
    exchange_request = ExchangeRequest(
        from_user_id=user_id,
        to_user_id=to_item.user_id,
        from_item_id=from_item_id,
        to_item_id=to_item_id,
        message=data.get('message'),
        status='pending'
    )
    
    db.session.add(exchange_request)
    db.session.commit()
    
    return jsonify({
        'message': '互换请求已发送',
        'request': exchange_request.to_dict()
    }), 201

@item_bp.route('/exchange/requests/<int:request_id>/approve', methods=['POST'])
@jwt_required()
def approve_exchange_request(request_id):
    user_id = int(get_jwt_identity())
    exchange_request = ExchangeRequest.query.get(request_id)
    
    if not exchange_request:
        return jsonify({'error': '互换请求不存在'}), 404
    
    if exchange_request.to_user_id != user_id:
        return jsonify({'error': '只能处理发送给自己的互换请求'}), 403
    
    if exchange_request.status != 'pending':
        return jsonify({'error': '该请求已处理'}), 400
    
    from_item = Item.query.get(exchange_request.from_item_id)
    to_item = Item.query.get(exchange_request.to_item_id)
    
    if from_item.status != 'available' or to_item.status != 'available':
        return jsonify({'error': '物品已不可用'}), 400
    
    exchange_request.status = 'approved'
    from_item.status = 'exchanged'
    to_item.status = 'exchanged'
    
    temp_user_id = from_item.user_id
    from_item.user_id = to_item.user_id
    to_item.user_id = temp_user_id
    
    db.session.commit()
    
    return jsonify({
        'message': '互换成功',
        'request': exchange_request.to_dict()
    }), 200

@item_bp.route('/exchange/requests/<int:request_id>/reject', methods=['POST'])
@jwt_required()
def reject_exchange_request(request_id):
    user_id = int(get_jwt_identity())
    exchange_request = ExchangeRequest.query.get(request_id)
    
    if not exchange_request:
        return jsonify({'error': '互换请求不存在'}), 404
    
    if exchange_request.to_user_id != user_id:
        return jsonify({'error': '只能处理发送给自己的互换请求'}), 403
    
    if exchange_request.status != 'pending':
        return jsonify({'error': '该请求已处理'}), 400
    
    exchange_request.status = 'rejected'
    db.session.commit()
    
    return jsonify({
        'message': '已拒绝互换请求',
        'request': exchange_request.to_dict()
    }), 200
