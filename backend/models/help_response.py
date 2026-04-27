from datetime import datetime
from models import db

class HelpResponse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    help_request_id = db.Column(db.Integer, db.ForeignKey('help_request.id'), nullable=False)
    helper_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.Text, nullable=True)
    contact_phone = db.Column(db.String(20), nullable=True)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'accepted', 'rejected', 'completed'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'help_request_id': self.help_request_id,
            'helper_id': self.helper_id,
            'helper_name': self.helper.name if self.helper else None,
            'helper_phone': self.helper.phone if self.helper else None,
            'message': self.message,
            'contact_phone': self.contact_phone,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
