from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from datetime import datetime
from utils.log_service import LogService

logs = Blueprint('logs', __name__)

@logs.route('/logs')
@login_required
def view_logs():
    user_id = current_user.id
    username = current_user.username
    
    module = request.args.get('module', None)
    action = request.args.get('action', None)
    status = request.args.get('status', None)
    start_date_str = request.args.get('start_date', None)
    end_date_str = request.args.get('end_date', None)
    page = request.args.get('page', 1, type=int)
    
    start_date = None
    end_date = None
    
    if start_date_str:
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        except:
            start_date = None
    
    if end_date_str:
        try:
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
            end_date = end_date.replace(hour=23, minute=59, second=59)
        except:
            end_date = None
    
    LogService.log_action(
        user_id=user_id,
        module='日志模块',
        action='查询操作日志',
        content=f'用户{username}查询操作日志，筛选条件: 模块={module}, 操作={action}, 状态={status}, 日期区间={start_date_str}~{end_date_str}',
        status='success'
    )
    
    try:
        pagination = LogService.get_user_logs(
            user_id=user_id,
            module=module,
            action=action,
            status=status,
            start_date=start_date,
            end_date=end_date,
            page=page,
            per_page=20
        )
        
        return render_template(
            'logs/index.html',
            pagination=pagination,
            module=module,
            action=action,
            status=status,
            start_date=start_date_str,
            end_date=end_date_str
        )
        
    except Exception as e:
        LogService.log_action(
            user_id=user_id,
            module='日志模块',
            action='查询操作日志',
            content=f'用户{username}查询操作日志失败: {str(e)}',
            status='failed',
            error_message=str(e)
        )
        flash('加载日志列表失败，请稍后重试', 'danger')
        return render_template('logs/index.html', pagination=None)
