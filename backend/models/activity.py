from datetime import datetime
from models import db

class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    max_participants = db.Column(db.Integer, default=0)
    category = db.Column(db.String(50), nullable=True)
    images = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='draft')  # 'draft', 'published', 'in_progress', 'completed', 'cancelled'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    registrations = db.relationship('ActivityRegistration', backref='activity', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        import json
        images_list = json.loads(self.images) if self.images else []
        return {
            'id': self.id,
            'admin_id': self.admin_id,
            'creator_name': self.creator.name if self.creator else None,
            'title': self.title,
            'description': self.description,
            'location': self.location,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'max_participants': self.max_participants,
            'category': self.category,
            'images': images_list,
            'status': self.status,
            'registered_count': len(self.registrations),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
