from flask import Blueprint, request, jsonify, g
from models import Post, Report, User, db
from utils import require_admin, success_response, error_response
from config import Config
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard', methods=['GET'])
@require_admin
def dashboard():
    pending_posts_count = Post.query.filter_by(status='pending', is_removed=False).count()
    pending_reports_count = Report.query.filter_by(status='pending').count()
    total_posts_count = Post.query.filter_by(is_removed=False).count()
    approved_posts_count = Post.query.filter_by(status='approved', is_removed=False).count()
    removed_posts_count = Post.query.filter_by(is_removed=True).count()
    
    return success_response({
        'pending_posts': pending_posts_count,
        'pending_reports': pending_reports_count,
        'total_posts': total_posts_count,
        'approved_posts': approved_posts_count,
        'removed_posts': removed_posts_count
    })

@admin_bp.route('/posts/pending', methods=['GET'])
@require_admin
def get_pending_posts():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = Post.query.filter_by(status='pending', is_removed=False).order_by(Post.created_at.asc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return success_response({
        'posts': [post.to_dict() for post in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@admin_bp.route('/posts/review', methods=['POST'])
@require_admin
def review_post():
    data = request.get_json()
    
    post_id = data.get('post_id')
    action = data.get('action')
    reason = data.get('reason', '')
    
    if not post_id:
        return error_response('缺少帖子ID')
    
    if action not in ['approve', 'reject']:
        return error_response('无效的操作')
    
    post = Post.query.get(post_id)
    if not post:
        return error_response('帖子不存在', 404)
    
    if post.status != 'pending':
        return error_response('该帖子已被审核')
    
    if action == 'approve':
        post.status = 'approved'
        message = '审核通过，帖子已发布'
    else:
        post.status = 'rejected'
        post.removed_reason = reason
        post.removed_at = datetime.utcnow()
        post.removed_by = g.admin_user.id
        post.is_removed = True
        message = '审核未通过，帖子已下架'
    
    db.session.commit()
    
    return success_response(post.to_dict(), message)

@admin_bp.route('/posts/<int:post_id>/remove', methods=['POST'])
@require_admin
def remove_post(post_id):
    data = request.get_json()
    reason = data.get('reason', '')
    
    post = Post.query.get_or_404(post_id)
    
    if post.is_removed:
        return error_response('该帖子已被下架')
    
    post.is_removed = True
    post.removed_reason = reason
    post.removed_at = datetime.utcnow()
    post.removed_by = g.admin_user.id
    
    db.session.commit()
    
    return success_response(None, '帖子已下架')

@admin_bp.route('/posts/<int:post_id>/restore', methods=['POST'])
@require_admin
def restore_post(post_id):
    post = Post.query.get_or_404(post_id)
    
    if not post.is_removed:
        return error_response('该帖子未被下架')
    
    post.is_removed = False
    post.removed_at = None
    post.removed_by = None
    post.removed_reason = None
    post.status = 'approved'
    
    db.session.commit()
    
    return success_response(None, '帖子已恢复')

@admin_bp.route('/reports', methods=['GET'])
@require_admin
def get_reports():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status', 'all')
    
    query = Report.query
    
    if status != 'all' and status in ['pending', 'handled', 'dismissed']:
        query = query.filter_by(status=status)
    
    query = query.order_by(Report.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    reports_data = []
    for report in pagination.items:
        report_dict = report.to_dict()
        if report.post:
            report_dict['post'] = {
                'id': report.post.id,
                'content': report.post.content,
                'emotion_category': report.post.emotion_category,
                'status': report.post.status,
                'is_removed': report.post.is_removed
            }
        reports_data.append(report_dict)
    
    return success_response({
        'reports': reports_data,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@admin_bp.route('/reports/<int:report_id>/handle', methods=['POST'])
@require_admin
def handle_report(report_id):
    data = request.get_json()
    
    action = data.get('action')
    notes = data.get('notes', '')
    remove_post = data.get('remove_post', False)
    remove_reason = data.get('remove_reason', '')
    
    if action not in ['handle', 'dismiss']:
        return error_response('无效的操作')
    
    report = Report.query.get_or_404(report_id)
    
    if report.status != 'pending':
        return error_response('该举报已被处理')
    
    report.status = 'handled' if action == 'handle' else 'dismissed'
    report.handled_at = datetime.utcnow()
    report.handled_by = g.admin_user.id
    report.handling_notes = notes
    
    if remove_post and report.post:
        report.post.is_removed = True
        report.post.removed_reason = remove_reason or '举报处理'
        report.post.removed_at = datetime.utcnow()
        report.post.removed_by = g.admin_user.id
    
    db.session.commit()
    
    return success_response(None, '举报已处理')

@admin_bp.route('/posts/all', methods=['GET'])
@require_admin
def get_all_posts():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status', 'all')
    is_removed = request.args.get('is_removed', None)
    
    query = Post.query
    
    if status != 'all':
        query = query.filter_by(status=status)
    
    if is_removed is not None:
        query = query.filter_by(is_removed=is_removed.lower() == 'true')
    
    query = query.order_by(Post.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return success_response({
        'posts': [post.to_dict() for post in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })
