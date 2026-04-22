import os
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import FileItem
from extensions import db
from config import Config
from utils.file_service import FileService
from utils.log_service import LogService

files = Blueprint('files', __name__)

def safe_int_id(value):
    if value is None or value == '' or value == 'None':
        return None
    try:
        return int(value)
    except (ValueError, TypeError):
        return None

@files.route('/upload', methods=['POST'])
@login_required
def upload_file():
    user_id = current_user.id
    username = current_user.username
    
    if 'file' not in request.files:
        flash('没有选择文件', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='文件上传',
            content=f'用户{username}上传文件失败: 没有选择文件',
            status='failed',
            error_message='没有选择文件'
        )
        return redirect(url_for('main.index'))
    
    file = request.files['file']
    parent_folder_id = safe_int_id(request.form.get('parent_folder_id'))
    
    if file.filename == '':
        flash('没有选择文件', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='文件上传',
            content=f'用户{username}上传文件失败: 文件名为空',
            status='failed',
            error_message='文件名为空'
        )
        return redirect(url_for('main.index', folder_id=parent_folder_id))
    
    original_filename = file.filename
    filename = secure_filename(file.filename)
    
    if not filename or '.' not in filename:
        name_part = os.path.splitext(file.filename)[0]
        ext_part = os.path.splitext(file.filename)[1]
        if name_part and ext_part:
            filename = secure_filename(name_part) + ext_part.lower()
        else:
            filename = file.filename
    
    LogService.log_action(
        user_id=user_id,
        module='文件管理模块',
        action='文件上传',
        content=f'用户{username}开始上传文件: {original_filename}',
        status='success'
    )
    
    is_valid, validation_msg = FileService.validate_file(file, original_filename)
    if not is_valid:
        flash(validation_msg, 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='文件上传',
            content=f'用户{username}上传文件{filename}失败: {validation_msg}',
            status='failed',
            error_message=validation_msg
        )
        return redirect(url_for('main.index', folder_id=parent_folder_id))
    
    try:
        parent_folder = FileService.get_folder_by_id(parent_folder_id, user_id)
        if not parent_folder:
            flash('目标文件夹不存在', 'danger')
            LogService.log_action(
                user_id=user_id,
                module='文件管理模块',
                action='文件上传',
                content=f'用户{username}上传文件{filename}失败: 目标文件夹不存在',
                status='failed',
                error_message='目标文件夹不存在'
            )
            return redirect(url_for('main.index', folder_id=parent_folder_id))
        
        existing_file = FileItem.query.filter_by(
            name=filename,
            parent_id=parent_folder.id,
            user_id=user_id,
            is_folder=False
        ).first()
        
        if existing_file:
            flash(f'文件名 {filename} 已存在，请重命名后再上传', 'danger')
            LogService.log_action(
                user_id=user_id,
                module='文件管理模块',
                action='文件上传',
                content=f'用户{username}上传文件{filename}失败: 文件名已存在',
                status='failed',
                error_message='文件名已存在'
            )
            return redirect(url_for('main.index', folder_id=parent_folder_id))
        
        user_upload_folder = FileService.get_user_upload_folder(user_id)
        unique_filename = FileService.generate_unique_filename(filename)
        file_path = os.path.join(user_upload_folder, unique_filename)
        
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='文件上传',
            content=f'用户{username}上传文件{filename}，保存到 {file_path}',
            status='success'
        )
        
        file.save(file_path)
        
        file_size = os.path.getsize(file_path)
        file_type = FileService.get_file_type(filename)
        
        new_file = FileItem(
            name=filename,
            file_type=file_type,
            file_path=file_path,
            file_size=file_size,
            is_folder=False,
            parent_id=parent_folder.id,
            user_id=user_id
        )
        
        db.session.add(new_file)
        db.session.commit()
        
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='文件上传',
            content=f'用户{username}上传文件{filename}成功，文件ID: {new_file.id}，大小: {file_size}字节',
            status='success'
        )
        
        flash(f'文件 {filename} 上传成功', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('上传失败，请稍后重试', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='文件上传',
            content=f'用户{username}上传文件{filename}失败: {str(e)}',
            status='failed',
            error_message=str(e)
        )
    
    return redirect(url_for('main.index', folder_id=parent_folder_id))

@files.route('/create_folder', methods=['POST'])
@login_required
def create_folder():
    user_id = current_user.id
    username = current_user.username
    
    folder_name = request.form.get('folder_name', '').strip()
    parent_folder_id = safe_int_id(request.form.get('parent_folder_id'))
    
    if not folder_name:
        flash('文件夹名称不能为空', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='创建文件夹',
            content=f'用户{username}创建文件夹失败: 文件夹名称为空',
            status='failed',
            error_message='文件夹名称为空'
        )
        return redirect(url_for('main.index', folder_id=parent_folder_id))
    
    LogService.log_action(
        user_id=user_id,
        module='文件管理模块',
        action='创建文件夹',
        content=f'用户{username}开始创建文件夹: {folder_name}',
        status='success'
    )
    
    try:
        parent_folder = FileService.get_folder_by_id(parent_folder_id, user_id)
        if not parent_folder:
            flash('目标文件夹不存在', 'danger')
            LogService.log_action(
                user_id=user_id,
                module='文件管理模块',
                action='创建文件夹',
                content=f'用户{username}创建文件夹{folder_name}失败: 目标文件夹不存在',
                status='failed',
                error_message='目标文件夹不存在'
            )
            return redirect(url_for('main.index', folder_id=parent_folder_id))
        
        existing_folder = FileItem.query.filter_by(
            name=folder_name,
            parent_id=parent_folder.id,
            user_id=user_id,
            is_folder=True
        ).first()
        
        if existing_folder:
            flash(f'文件夹名 {folder_name} 已存在', 'danger')
            LogService.log_action(
                user_id=user_id,
                module='文件管理模块',
                action='创建文件夹',
                content=f'用户{username}创建文件夹{folder_name}失败: 文件夹名已存在',
                status='failed',
                error_message='文件夹名已存在'
            )
            return redirect(url_for('main.index', folder_id=parent_folder_id))
        
        new_folder = FileItem(
            name=folder_name,
            file_type='folder',
            is_folder=True,
            parent_id=parent_folder.id,
            user_id=user_id
        )
        
        db.session.add(new_folder)
        db.session.commit()
        
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='创建文件夹',
            content=f'用户{username}创建文件夹{folder_name}成功，文件夹ID: {new_folder.id}',
            status='success'
        )
        
        flash(f'文件夹 {folder_name} 创建成功', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('创建文件夹失败，请稍后重试', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='创建文件夹',
            content=f'用户{username}创建文件夹{folder_name}失败: {str(e)}',
            status='failed',
            error_message=str(e)
        )
    
    return redirect(url_for('main.index', folder_id=parent_folder_id))

@files.route('/rename/<int:item_id>', methods=['POST'])
@login_required
def rename_item(item_id):
    user_id = current_user.id
    username = current_user.username
    
    new_name = request.form.get('new_name', '').strip()
    parent_folder_id = safe_int_id(request.form.get('parent_folder_id'))
    
    if not new_name:
        flash('新名称不能为空', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='重命名',
            content=f'用户{username}重命名失败: 新名称为空',
            status='failed',
            error_message='新名称为空'
        )
        return redirect(url_for('main.index', folder_id=parent_folder_id))
    
    item = FileItem.query.filter_by(id=item_id, user_id=user_id).first()
    
    if not item:
        flash('文件或文件夹不存在', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='重命名',
            content=f'用户{username}重命名失败: 项目{new_name}不存在',
            status='failed',
            error_message='项目不存在'
        )
        return redirect(url_for('main.index', folder_id=parent_folder_id))
    
    old_name = item.name
    item_type = '文件夹' if item.is_folder else '文件'
    
    LogService.log_action(
        user_id=user_id,
        module='文件管理模块',
        action='重命名',
        content=f'用户{username}开始重命名{item_type}: {old_name} -> {new_name}',
        status='success'
    )
    
    try:
        existing_item = FileItem.query.filter_by(
            name=new_name,
            parent_id=item.parent_id,
            user_id=user_id,
            is_folder=item.is_folder
        ).filter(FileItem.id != item_id).first()
        
        if existing_item:
            flash(f'{item_type}名 {new_name} 已存在', 'danger')
            LogService.log_action(
                user_id=user_id,
                module='文件管理模块',
                action='重命名',
                content=f'用户{username}重命名{item_type}{old_name}失败: 新名称{new_name}已存在',
                status='failed',
                error_message='新名称已存在'
            )
            return redirect(url_for('main.index', folder_id=parent_folder_id))
        
        item.name = new_name
        db.session.commit()
        
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='重命名',
            content=f'用户{username}重命名{item_type}成功: {old_name} -> {new_name}，项目ID: {item_id}',
            status='success'
        )
        
        flash(f'{item_type}重命名成功', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('重命名失败，请稍后重试', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='重命名',
            content=f'用户{username}重命名{item_type}{old_name}失败: {str(e)}',
            status='failed',
            error_message=str(e)
        )
    
    return redirect(url_for('main.index', folder_id=parent_folder_id))

@files.route('/move/<int:item_id>', methods=['POST'])
@login_required
def move_item(item_id):
    user_id = current_user.id
    username = current_user.username
    
    target_folder_id = safe_int_id(request.form.get('target_folder_id'))
    current_folder_id = safe_int_id(request.form.get('current_folder_id'))
    
    item = FileItem.query.filter_by(id=item_id, user_id=user_id).first()
    
    if not item:
        flash('文件或文件夹不存在', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='移动项目',
            content=f'用户{username}移动项目失败: 项目不存在',
            status='failed',
            error_message='项目不存在'
        )
        return redirect(url_for('main.index', folder_id=current_folder_id))
    
    if item.is_folder and item.name == '根目录':
        flash('不能移动根目录', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='移动项目',
            content=f'用户{username}移动项目失败: 不能移动根目录',
            status='failed',
            error_message='不能移动根目录'
        )
        return redirect(url_for('main.index', folder_id=current_folder_id))
    
    item_type = '文件夹' if item.is_folder else '文件'
    old_parent_id = item.parent_id
    
    LogService.log_action(
        user_id=user_id,
        module='文件管理模块',
        action='移动项目',
        content=f'用户{username}开始移动{item_type}: {item.name} 到目标文件夹ID: {target_folder_id}',
        status='success'
    )
    
    try:
        target_folder = FileService.get_folder_by_id(target_folder_id, user_id)
        if not target_folder:
            flash('目标文件夹不存在', 'danger')
            LogService.log_action(
                user_id=user_id,
                module='文件管理模块',
                action='移动项目',
                content=f'用户{username}移动{item_type}{item.name}失败: 目标文件夹不存在',
                status='failed',
                error_message='目标文件夹不存在'
            )
            return redirect(url_for('main.index', folder_id=current_folder_id))
        
        if item.is_folder:
            def is_descendant(folder, target_id):
                if folder.id == target_id:
                    return True
                for child in folder.children:
                    if child.is_folder and is_descendant(child, target_id):
                        return True
                return False
            
            if is_descendant(item, target_folder.id):
                flash('不能将文件夹移动到其子文件夹中', 'danger')
                LogService.log_action(
                    user_id=user_id,
                    module='文件管理模块',
                    action='移动项目',
                    content=f'用户{username}移动{item_type}{item.name}失败: 不能移动到子文件夹',
                    status='failed',
                    error_message='不能移动到子文件夹'
                )
                return redirect(url_for('main.index', folder_id=current_folder_id))
        
        existing_item = FileItem.query.filter_by(
            name=item.name,
            parent_id=target_folder.id,
            user_id=user_id,
            is_folder=item.is_folder
        ).first()
        
        if existing_item:
            flash(f'目标文件夹中已存在同名{item_type}', 'danger')
            LogService.log_action(
                user_id=user_id,
                module='文件管理模块',
                action='移动项目',
                content=f'用户{username}移动{item_type}{item.name}失败: 目标文件夹存在同名项目',
                status='failed',
                error_message='目标文件夹存在同名项目'
            )
            return redirect(url_for('main.index', folder_id=current_folder_id))
        
        item.parent_id = target_folder.id
        db.session.commit()
        
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='移动项目',
            content=f'用户{username}移动{item_type}成功: {item.name} 从父文件夹ID {old_parent_id} 移动到 {target_folder.id}',
            status='success'
        )
        
        flash(f'{item_type}移动成功', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('移动失败，请稍后重试', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='移动项目',
            content=f'用户{username}移动{item_type}{item.name}失败: {str(e)}',
            status='failed',
            error_message=str(e)
        )
    
    return redirect(url_for('main.index', folder_id=current_folder_id))

@files.route('/delete/<int:item_id>', methods=['POST'])
@login_required
def delete_item(item_id):
    user_id = current_user.id
    username = current_user.username
    
    parent_folder_id = safe_int_id(request.form.get('parent_folder_id'))
    
    item = FileItem.query.filter_by(id=item_id, user_id=user_id).first()
    
    if not item:
        flash('文件或文件夹不存在', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='删除项目',
            content=f'用户{username}删除项目失败: 项目不存在',
            status='failed',
            error_message='项目不存在'
        )
        return redirect(url_for('main.index', folder_id=parent_folder_id))
    
    if item.is_folder and item.name == '根目录':
        flash('不能删除根目录', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='删除项目',
            content=f'用户{username}删除项目失败: 不能删除根目录',
            status='failed',
            error_message='不能删除根目录'
        )
        return redirect(url_for('main.index', folder_id=parent_folder_id))
    
    item_type = '文件夹' if item.is_folder else '文件'
    item_name = item.name
    
    LogService.log_action(
        user_id=user_id,
        module='文件管理模块',
        action='删除项目',
        content=f'用户{username}开始删除{item_type}: {item_name}',
        status='success'
    )
    
    def delete_recursively(folder_item):
        for child in folder_item.children:
            if child.is_folder:
                delete_recursively(child)
            else:
                if child.file_path and os.path.exists(child.file_path):
                    try:
                        os.remove(child.file_path)
                    except:
                        pass
            db.session.delete(child)
    
    try:
        if item.is_folder:
            delete_recursively(item)
        else:
            if item.file_path and os.path.exists(item.file_path):
                try:
                    os.remove(item.file_path)
                except:
                    pass
        
        db.session.delete(item)
        db.session.commit()
        
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='删除项目',
            content=f'用户{username}删除{item_type}成功: {item_name}',
            status='success'
        )
        
        flash(f'{item_type}删除成功', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('删除失败，请稍后重试', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='删除项目',
            content=f'用户{username}删除{item_type}{item_name}失败: {str(e)}',
            status='failed',
            error_message=str(e)
        )
    
    return redirect(url_for('main.index', folder_id=parent_folder_id))

@files.route('/download/<int:file_id>')
@login_required
def download_file(file_id):
    user_id = current_user.id
    username = current_user.username
    
    file_item = FileItem.query.filter_by(id=file_id, user_id=user_id, is_folder=False).first()
    
    if not file_item:
        flash('文件不存在', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='文件下载',
            content=f'用户{username}下载文件失败: 文件不存在',
            status='failed',
            error_message='文件不存在'
        )
        return redirect(url_for('main.index'))
    
    if not file_item.file_path or not os.path.exists(file_item.file_path):
        flash('文件已被删除', 'danger')
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='文件下载',
            content=f'用户{username}下载文件{file_item.name}失败: 文件已被删除',
            status='failed',
            error_message='文件已被删除'
        )
        return redirect(url_for('main.index'))
    
    LogService.log_action(
        user_id=user_id,
        module='文件管理模块',
        action='文件下载',
        content=f'用户{username}开始下载文件: {file_item.name}',
        status='success'
    )
    
    try:
        LogService.log_download(user_id=user_id, file_id=file_id)
        
        download_count = LogService.get_download_count(file_id)
        
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='文件下载',
            content=f'用户{username}下载文件{file_item.name}成功，累计下载次数: {download_count}',
            status='success'
        )
        
        return send_file(
            file_item.file_path,
            as_attachment=True,
            download_name=file_item.name
        )
        
    except Exception as e:
        LogService.log_action(
            user_id=user_id,
            module='文件管理模块',
            action='文件下载',
            content=f'用户{username}下载文件{file_item.name}失败: {str(e)}',
            status='failed',
            error_message=str(e)
        )
        flash('下载失败，请稍后重试', 'danger')
        return redirect(url_for('main.index'))

@files.route('/api/folders')
@login_required
def get_folders_api():
    user_id = current_user.id
    
    try:
        exclude_id = request.args.get('exclude_id', None)
        if exclude_id:
            exclude_id = int(exclude_id)
        
        all_folders = FileItem.query.filter_by(
            user_id=user_id,
            is_folder=True
        ).all()
        
        root_folders = []
        for folder in all_folders:
            if folder.name == '根目录':
                continue
            if exclude_id and folder.id == exclude_id:
                continue
            if exclude_id:
                def is_descendant_check(f, exclude_id):
                    if f.id == exclude_id:
                        return True
                    for child in f.children:
                        if child.is_folder and is_descendant_check(child, exclude_id):
                            return True
                    return False
                if is_descendant_check(folder, exclude_id):
                    continue
            
            root_folders.append({
                'id': folder.id,
                'name': folder.name,
                'full_path': FileService.get_full_path(folder)
            })
        
        return jsonify({
            'success': True,
            'folders': root_folders
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
