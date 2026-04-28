from flask import Blueprint, request, jsonify, g
from models import Post, Report, db
from utils import require_auth, success_response, error_response
from config import Config
from datetime import datetime

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('', methods=['POST'])
@require_auth
def create_report():
    data = request.get_json()
    
    post_id = data.get('post_id')
    reason = data.get('reason')
    description = data.get('description', '')
    
    if not post_id:
        return error_response('缺少帖子ID')
    
    if not reason:
        return error_response('请选择举报原因')
    
    if reason not in Config.REPORT_REASONS:
        return error_response('无效的举报原因')
    
    post = Post.query.get(post_id)
    if not post or post.is_removed:
        return error_response('帖子不存在或已被删除', 404)
    
    existing_report = Report.query.filter_by(
        user_id=g.user.id,
        post_id=post_id,
        status='pending'
    ).first()
    
    if existing_report:
        return error_response('您已举报过此内容，请等待处理')
    
    report = Report(
        user_id=g.user.id,
        post_id=post_id,
        reason=reason,
        description=description
    )
    
    db.session.add(report)
    db.session.commit()
    
    return success_response(report.to_dict(), '举报已提交，感谢您的反馈')

@reports_bp.route('/my', methods=['GET'])
@require_auth
def get_my_reports():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    query = Report.query.filter_by(user_id=g.user.id).order_by(Report.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    reports_data = []
    for report in pagination.items:
        report_dict = report.to_dict()
        report_dict['post'] = {
            'id': report.post.id,
            'content': report.post.content[:100] + '...' if len(report.post.content) > 100 else report.post.content,
            'emotion_category': report.post.emotion_category,
            'is_removed': report.post.is_removed
        } if report.post else None
        reports_data.append(report_dict)
    
    return success_response({
        'reports': reports_data,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })
