import os
import uuid
from datetime import datetime
from flask import current_app
from werkzeug.utils import secure_filename
from models import FileItem
from extensions import db
from config import Config

class FileService:
    @staticmethod
    def allowed_file(filename):
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS
    
    @staticmethod
    def get_file_type(filename):
        if '.' in filename:
            ext = filename.rsplit('.', 1)[1].lower()
            image_exts = {'jpg', 'jpeg', 'png', 'gif', 'bmp'}
            document_exts = {'txt', 'pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx'}
            archive_exts = {'zip', 'rar', '7z'}
            media_exts = {'mp3', 'mp4', 'wav', 'avi', 'mov'}
            
            if ext in image_exts:
                return 'image'
            elif ext in document_exts:
                return 'document'
            elif ext in archive_exts:
                return 'archive'
            elif ext in media_exts:
                return 'media'
            else:
                return 'other'
        return 'other'
    
    @staticmethod
    def generate_unique_filename(filename):
        ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
        unique_name = f"{uuid.uuid4().hex}.{ext}" if ext else uuid.uuid4().hex
        return unique_name
    
    @staticmethod
    def get_user_upload_folder(user_id):
        user_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], str(user_id))
        if not os.path.exists(user_folder):
            os.makedirs(user_folder)
        return user_folder
    
    @staticmethod
    def validate_file(file, filename):
        if file is None or file.filename == '':
            return False, '未选择文件'
        
        if not FileService.allowed_file(filename):
            return False, f'不支持的文件格式，支持的格式: {", ".join(Config.ALLOWED_EXTENSIONS)}'
        
        return True, '文件验证通过'
    
    @staticmethod
    def get_root_folder(user_id):
        root_folder = FileItem.query.filter_by(
            user_id=user_id,
            is_folder=True,
            parent_id=None,
            name='根目录'
        ).first()
        
        if not root_folder:
            root_folder = FileItem(
                name='根目录',
                file_type='folder',
                is_folder=True,
                user_id=user_id,
                parent_id=None
            )
            db.session.add(root_folder)
            db.session.commit()
        
        return root_folder
    
    @staticmethod
    def get_folder_by_id(folder_id, user_id):
        if folder_id is None:
            return FileService.get_root_folder(user_id)
        
        folder = FileItem.query.filter_by(
            id=folder_id,
            user_id=user_id,
            is_folder=True
        ).first()
        
        return folder
    
    @staticmethod
    def get_full_path(file_item):
        if file_item.is_folder and file_item.name == '根目录':
            return '/'
        
        path_parts = []
        current = file_item
        while current:
            path_parts.insert(0, current.name)
            current = current.parent
        
        return '/' + '/'.join(path_parts[1:]) if len(path_parts) > 1 else '/'
    
    @staticmethod
    def get_ancestors(folder_id, user_id):
        ancestors = []
        if folder_id is None:
            return ancestors
        
        current = FileService.get_folder_by_id(folder_id, user_id)
        if not current:
            return ancestors
        
        while current:
            if current.name != '根目录':
                ancestors.insert(0, {
                    'id': current.id,
                    'name': current.name
                })
            current = current.parent
        
        return ancestors
