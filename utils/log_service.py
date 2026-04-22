from datetime import datetime
from models import Log, DownloadLog
from extensions import db
from flask import request

class LogService:
    @staticmethod
    def log_action(user_id, module, action, content=None, status='success', 
                   error_message=None):
        try:
            log = Log(
                user_id=user_id,
                module=module,
                action=action,
                content=content,
                status=status,
                error_message=error_message,
                ip_address=request.remote_addr if request else None,
                user_agent=request.user_agent.string if request and request.user_agent else None
            )
            db.session.add(log)
            db.session.commit()
            return log
        except Exception as e:
            db.session.rollback()
            print(f"日志记录失败: {str(e)}")
            return None
    
    @staticmethod
    def log_download(user_id, file_id):
        try:
            download_log = DownloadLog(
                user_id=user_id,
                file_id=file_id,
                ip_address=request.remote_addr if request else None,
                user_agent=request.user_agent.string if request and request.user_agent else None
            )
            db.session.add(download_log)
            db.session.commit()
            return download_log
        except Exception as e:
            db.session.rollback()
            print(f"下载日志记录失败: {str(e)}")
            return None
    
    @staticmethod
    def get_user_logs(user_id, module=None, action=None, status=None, 
                      start_date=None, end_date=None, page=1, per_page=20):
        query = Log.query.filter_by(user_id=user_id)
        
        if module:
            query = query.filter(Log.module == module)
        if action:
            query = query.filter(Log.action.like(f"%{action}%"))
        if status:
            query = query.filter(Log.status == status)
        if start_date:
            query = query.filter(Log.created_at >= start_date)
        if end_date:
            query = query.filter(Log.created_at <= end_date)
        
        query = query.order_by(Log.created_at.desc())
        
        return query.paginate(page=page, per_page=per_page, error_out=False)
    
    @staticmethod
    def get_download_count(file_id):
        return DownloadLog.query.filter_by(file_id=file_id).count()
    
    @staticmethod
    def get_user_download_count(user_id, file_id=None):
        query = DownloadLog.query.filter_by(user_id=user_id)
        if file_id:
            query = query.filter_by(file_id=file_id)
        return query.count()
