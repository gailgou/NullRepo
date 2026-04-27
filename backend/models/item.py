from datetime import datetime
from models import db

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Float, nullable=True)
    item_type = db.Column(db.String(20), default='sell')  # 'sell', 'exchange', 'both'
    images = db.Column(db.Text, nullable=True)  # JSON string of image paths
    status = db.Column(db.String(20), default='available')  # 'available', 'sold', 'exchanged'
    category = db.Column(db.String(50), nullable=True)
    condition = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        import json
        images_list = json.loads(self.images) if self.images else []
        return {
            'id': self.id,
            'user_id': self.user_id,
            'owner_name': self.owner.name if self.owner else None,
            'owner_phone': self.owner.phone if self.owner else None,
            'title': self.title,
            'description': self.description,
            'price': self.price,
            'item_type': self.item_type,
            'images': images_list,
            'status': self.status,
            'category': self.category,
            'condition': self.condition,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
