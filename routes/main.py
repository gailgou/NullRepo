from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import FileItem
from extensions import db
from utils.file_service import FileService
from utils.log_service import LogService

main = Blueprint('main', __name__)

def safe_int_id(value):
    if value is None or value == '' or value == 'None':
        return None
    try:
        return int(value)
    except (ValueError, TypeError):
        return None

@main.route('/')
@main.route('/index')
@login_required
def index():
    user_id = current_user.id
    username = current_user.username
    
    folder_id = safe_int_id(request.args.get('folder_id'))
    
    sort_by = request.args.get('sort_by', 'name')
    sort_order = request.args.get('sort_order', 'asc')
    
    LogService.log_action(
        user_id=user_id,
        module='文件管理模块',
        action='查询文件列表',
        content=f'用户{username}查询文件列表，文件夹ID: {folder_id}，排序方式: {sort_by} {sort_order}',
        status='success'
    )
    
    try:
        current_folder = FileService.get_folder_by_id(folder_id, user_id)
        if not current_folder:
            flash('文件夹不存在', 'danger')
            LogService.log_action(
                user_id=user_id,
                module='文件管理模块',
                action='查询文件列表',
                content=f'用户{username}查询文件列表失败: 文件夹ID {folder_id} 不存在',
                status='failed',
                error_message='文件夹不存在'
            )
            return redirect(url_for('main.index'))
        
        query = FileItem.query.filter_by(
            parent_id=current_folder.id,
            user_id=user_id
        )
        
        if sort_by == 'name':
            if sort_order == 'asc':
                query = query.order_by(FileItem.name.asc())
            else:
                query = query.order_by(FileItem.name.desc())
        elif sort_by == 'time':
            if sort_order == 'asc':
                query = query.order_by(FileItem.created_at.asc())
            else:
                query = query.order_by(FileItem.created_at.desc())
        elif sort_by == 'size':
            if sort_order == 'asc':
                query = query.order_by(FileItem.file_size.asc().nulls_first())
            else:
                query = query.order_by(FileItem.file_size.desc().nulls_last())
        else:
            query = query.order_by(FileItem.is_folder.desc(), FileItem.name.asc())
        
        items = query.all()
        
        folders = []
        files = []
        for item in items:
            if item.is_folder:
                folders.append(item)
            else:
                files.append(item)
        
        ancestors = FileService.get_ancestors(folder_id, user_id)
        
        all_folders_for_move = FileItem.query.filter_by(
            user_id=user_id,
            is_folder=True
        ).all()
        
        folder_tree = []
        for folder in all_folders_for_move:
            if folder.name != '根目录':
                folder_tree.append({
                    'id': folder.id,
                    'name': folder.name,
                    'full_path': FileService.get_full_path(folder)
                })
        
        return render_template(
            'main/index.html',
            current_folder=current_folder,
            folders=folders,
            files=files,
            ancestors=ancestors,
            sort_by=sort_by,
            sort_order=sort_order,
            folder_tree=folder_tree
        )
        
    except Exception as e:
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='查询文件列表',
            content=f'用户{username}查询文件列表失败: {str(e)}',
            status='failed',
            error_message=str(e)
        )
        flash('加载文件列表失败，请稍后重试', 'danger')
        return render_template('main/index.html', folders=[], files=[])
