from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from models import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    role = db.Column(db.String(20), default='resident')  # 'resident' or 'admin'
    community_id = db.Column(db.Integer, db.ForeignKey('community.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    community = db.relationship('Community', backref='users', lazy=True)
    items = db.relationship('Item', backref='owner', lazy=True, foreign_keys='Item.user_id')
    help_requests = db.relationship('HelpRequest', backref='requester', lazy=True)
    help_responses = db.relationship('HelpResponse', backref='helper', lazy=True)
    notifications = db.relationship('Notification', backref='admin', lazy=True)
    activities = db.relationship('Activity', backref='creator', lazy=True)
    activity_registrations = db.relationship('ActivityRegistration', backref='user', lazy=True)
    sent_exchange_requests = db.relationship('ExchangeRequest', backref='from_user', lazy=True, foreign_keys='ExchangeRequest.from_user_id')
    received_exchange_requests = db.relationship('ExchangeRequest', backref='to_user', lazy=True, foreign_keys='ExchangeRequest.to_user_id')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_id(self):
        return str(self.id)
    
    def is_active(self):
        return True
    
    def is_authenticated(self):
        return True
    
    def is_anonymous(self):
        return False
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'name': self.name,
            'phone': self.phone,
            'role': self.role,
            'community_id': self.community_id,
            'community_name': self.community.name if self.community else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
