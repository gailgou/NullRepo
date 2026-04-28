from flask import Blueprint, request, jsonify, g
from models import Post, Comment, db
from utils import require_auth, success_response, error_response
from datetime import datetime

comments_bp = Blueprint('comments', __name__)

@comments_bp.route('', methods=['POST'])
@require_auth
def create_comment():
    data = request.get_json()
    
    post_id = data.get('post_id')
    content = data.get('content', '').strip()
    comment_type = data.get('comment_type', 'comment')
    
    if not post_id:
        return error_response('缺少帖子ID')
    
    if not content:
        return error_response('内容不能为空')
    
    if len(content) > 2000:
        return error_response('评论不能超过2000字')
    
    valid_types = ['comment', 'comfort', 'suggestion']
    if comment_type not in valid_types:
        comment_type = 'comment'
    
    post = Post.query.get(post_id)
    if not post or post.is_removed:
        return error_response('帖子不存在或已被删除', 404)
    
    if post.status != 'approved' and post.user_id != g.user.id:
        return error_response('该帖子正在审核中', 403)
    
    comment = Comment(
        post_id=post_id,
        user_id=g.user.id,
        content=content,
        comment_type=comment_type,
        is_anonymous=True
    )
    
    db.session.add(comment)
    db.session.commit()
    
    return success_response(comment.to_dict(), '评论成功')

@comments_bp.route('/<int:comment_id>', methods=['DELETE'])
@require_auth
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    
    if comment.user_id != g.user.id:
        return error_response('无权限删除此评论', 403)
    
    comment.is_removed = True
    db.session.commit()
    
    return success_response(None, '删除成功')

@comments_bp.route('/post/<int:post_id>', methods=['GET'])
@require_auth
def get_post_comments(post_id):
    post = Post.query.get_or_404(post_id)
    
    if post.is_removed:
        return error_response('帖子不存在或已被删除', 404)
    
    if post.status != 'approved' and post.user_id != g.user.id:
        return error_response('该帖子正在审核中', 403)
    
    visible_comments = [
        c for c in post.comments.filter_by(is_removed=False).all()
        if c.user_id == g.user.id or post.user_id == g.user.id
    ]
    
    return success_response({
        'comments': [c.to_dict() for c in visible_comments],
        'total': len(visible_comments)
    })
