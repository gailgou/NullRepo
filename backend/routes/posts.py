from flask import Blueprint, request, jsonify, g
from models import Post, Favorite, db
from utils import require_auth, success_response, error_response
from config import Config
from datetime import datetime
from sqlalchemy import or_

posts_bp = Blueprint('posts', __name__)

@posts_bp.route('', methods=['GET'])
@require_auth
def get_posts():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', Config.POSTS_PER_PAGE, type=int)
    category = request.args.get('category', None)
    keyword = request.args.get('keyword', None)
    user_only = request.args.get('user_only', 'false').lower() == 'true'
    favorites_only = request.args.get('favorites_only', 'false').lower() == 'true'
    
    query = Post.query.filter_by(is_removed=False)
    
    if not user_only and not favorites_only:
        query = query.filter_by(status='approved')
    
    if user_only:
        query = query.filter_by(user_id=g.user.id)
    
    if favorites_only:
        query = query.join(Favorite).filter(Favorite.user_id == g.user.id)
        query = query.filter(Post.status == 'approved')
    
    if category and category != 'all':
        valid_categories = [c['id'] for c in Config.EMOTION_CATEGORIES]
        if category in valid_categories:
            query = query.filter_by(emotion_category=category)
    
    if keyword:
        query = query.filter(Post.content.contains(keyword))
    
    query = query.order_by(Post.created_at.desc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    favorite_post_ids = set()
    if g.user:
        favorites = Favorite.query.filter_by(user_id=g.user.id).all()
        favorite_post_ids = {f.post_id for f in favorites}
    
    posts = []
    for post in pagination.items:
        post_data = post.to_dict()
        post_data['is_favorited'] = post.id in favorite_post_ids
        posts.append(post_data)
    
    return success_response({
        'posts': posts,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    })

@posts_bp.route('/<int:post_id>', methods=['GET'])
@require_auth
def get_post(post_id):
    post = Post.query.get_or_404(post_id)
    
    if post.is_removed:
        return error_response('该内容已被删除', 404)
    
    if post.status != 'approved' and post.user_id != g.user.id:
        return error_response('该内容正在审核中', 403)
    
    is_favorited = False
    if g.user:
        favorite = Favorite.query.filter_by(user_id=g.user.id, post_id=post_id).first()
        is_favorited = favorite is not None
    
    post_data = post.to_dict(include_comments=True, current_user_id=g.user.id)
    post_data['is_favorited'] = is_favorited
    
    return success_response(post_data)

@posts_bp.route('', methods=['POST'])
@require_auth
def create_post():
    data = request.get_json()
    
    content = data.get('content', '').strip()
    emotion_category = data.get('emotion_category', 'other')
    
    if not content:
        return error_response('内容不能为空')
    
    if len(content) > 5000:
        return error_response('内容不能超过5000字')
    
    valid_categories = [c['id'] for c in Config.EMOTION_CATEGORIES]
    if emotion_category not in valid_categories:
        emotion_category = 'other'
    
    post = Post(
        user_id=g.user.id,
        content=content,
        emotion_category=emotion_category,
        is_anonymous=True,
        status='pending'
    )
    
    db.session.add(post)
    db.session.commit()
    
    return success_response(post.to_dict(), '发布成功，正在等待审核')

@posts_bp.route('/<int:post_id>', methods=['PUT'])
@require_auth
def update_post(post_id):
    post = Post.query.get_or_404(post_id)
    
    if post.user_id != g.user.id:
        return error_response('无权限修改此内容', 403)
    
    if post.status != 'pending':
        return error_response('已审核的内容无法修改')
    
    data = request.get_json()
    content = data.get('content', '').strip()
    emotion_category = data.get('emotion_category')
    
    if content:
        if len(content) > 5000:
            return error_response('内容不能超过5000字')
        post.content = content
    
    if emotion_category:
        valid_categories = [c['id'] for c in Config.EMOTION_CATEGORIES]
        if emotion_category in valid_categories:
            post.emotion_category = emotion_category
    
    db.session.commit()
    
    return success_response(post.to_dict(), '修改成功')

@posts_bp.route('/<int:post_id>', methods=['DELETE'])
@require_auth
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    
    if post.user_id != g.user.id:
        return error_response('无权限删除此内容', 403)
    
    post.is_removed = True
    post.removed_at = datetime.utcnow()
    db.session.commit()
    
    return success_response(None, '删除成功')

@posts_bp.route('/<int:post_id>/favorite', methods=['POST'])
@require_auth
def toggle_favorite(post_id):
    post = Post.query.get_or_404(post_id)
    
    if post.is_removed or (post.status != 'approved' and post.user_id != g.user.id):
        return error_response('无法收藏此内容', 404)
    
    favorite = Favorite.query.filter_by(user_id=g.user.id, post_id=post_id).first()
    
    if favorite:
        db.session.delete(favorite)
        is_favorited = False
        message = '已取消收藏'
    else:
        favorite = Favorite(user_id=g.user.id, post_id=post_id)
        db.session.add(favorite)
        is_favorited = True
        message = '已收藏'
    
    db.session.commit()
    
    return success_response({
        'is_favorited': is_favorited,
        'favorites_count': post.favorites.count()
    }, message)
