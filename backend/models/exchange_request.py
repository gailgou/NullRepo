from datetime import datetime
from models import db

class ExchangeRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    from_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    to_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    from_item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False)
    to_item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'approved', 'rejected'
    message = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    from_item = db.relationship('Item', foreign_keys=[from_item_id], backref='sent_exchanges')
    to_item = db.relationship('Item', foreign_keys=[to_item_id], backref='received_exchanges')

    def to_dict(self):
        return {
            'id': self.id,
            'from_user_id': self.from_user_id,
            'from_user_name': self.from_user.name if self.from_user else None,
            'to_user_id': self.to_user_id,
            'to_user_name': self.to_user.name if self.to_user else None,
            'from_item_id': self.from_item_id,
            'from_item_title': self.from_item.title if self.from_item else None,
            'to_item_id': self.to_item_id,
            'to_item_title': self.to_item.title if self.to_item else None,
            'status': self.status,
            'message': self.message,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
