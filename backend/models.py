from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    anonymous_id = db.Column(db.String(64), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_active = db.Column(db.DateTime, default=datetime.utcnow)
    
    posts = db.relationship('Post', backref='author', lazy='dynamic', 
                            foreign_keys='Post.user_id')
    comments = db.relationship('Comment', backref='commenter', lazy='dynamic',
                              foreign_keys='Comment.user_id')
    favorites = db.relationship('Favorite', backref='user', lazy='dynamic')
    reports_made = db.relationship('Report', backref='reporter', lazy='dynamic',
                                   foreign_keys='Report.user_id')
    is_admin = db.Column(db.Boolean, default=False)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    emotion_category = db.Column(db.String(32), nullable=False)
    is_anonymous = db.Column(db.Boolean, default=True)
    
    status = db.Column(db.String(20), default='pending')
    is_removed = db.Column(db.Boolean, default=False)
    removed_reason = db.Column(db.Text, nullable=True)
    removed_at = db.Column(db.DateTime, nullable=True)
    removed_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    comments = db.relationship('Comment', backref='post', lazy='dynamic',
                              foreign_keys='Comment.post_id',
                              order_by='Comment.created_at.asc()')
    favorites = db.relationship('Favorite', backref='post', lazy='dynamic')
    reports = db.relationship('Report', backref='post', lazy='dynamic',
                              foreign_keys='Report.post_id')
    
    def to_dict(self, include_comments=False, current_user_id=None):
        data = {
            'id': self.id,
            'content': self.content,
            'emotion_category': self.emotion_category,
            'is_anonymous': self.is_anonymous,
            'status': self.status,
            'is_removed': self.is_removed,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'comments_count': self.comments.count(),
            'favorites_count': self.favorites.count()
        }
        
        if include_comments and current_user_id:
            visible_comments = [
                c for c in self.comments.all()
                if c.user_id == current_user_id or c.post.user_id == current_user_id
            ]
            data['comments'] = [c.to_dict() for c in visible_comments]
        
        return data

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    comment_type = db.Column(db.String(20), default='comment')
    
    is_anonymous = db.Column(db.Boolean, default=True)
    is_removed = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'post_id': self.post_id,
            'content': self.content,
            'comment_type': self.comment_type,
            'is_anonymous': self.is_anonymous,
            'is_removed': self.is_removed,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Favorite(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'post_id'),)

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    reason = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    status = db.Column(db.String(20), default='pending')
    handled_at = db.Column(db.DateTime, nullable=True)
    handled_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    handling_notes = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'post_id': self.post_id,
            'reason': self.reason,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'handled_at': self.handled_at.isoformat() if self.handled_at else None
        }
