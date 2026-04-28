import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'xinqing-emotion-secret-key-2024'
    
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'xinqing.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    CORS_HEADERS = 'Content-Type'
    
    POSTS_PER_PAGE = 20
    
    ADMIN_USERNAME = 'admin'
    ADMIN_PASSWORD = 'admin123'
    
    EMOTION_CATEGORIES = [
        {'id': 'happy', 'name': '开心', 'color': '#FFD700'},
        {'id': 'sad', 'name': '难过', 'color': '#4169E1'},
        {'id': 'angry', 'name': '生气', 'color': '#FF4500'},
        {'id': 'anxious', 'name': '焦虑', 'color': '#9370DB'},
        {'id': 'confused', 'name': '困惑', 'color': '#708090'},
        {'id': 'grateful', 'name': '感恩', 'color': '#32CD32'},
        {'id': 'lonely', 'name': '孤独', 'color': '#696969'},
        {'id': 'hopeful', 'name': '期待', 'color': '#FF69B4'},
        {'id': 'tired', 'name': '疲惫', 'color': '#8B7355'},
        {'id': 'other', 'name': '其他', 'color': '#808080'}
    ]
    
    REPORT_REASONS = [
        'spam',
        'violence',
        'hate_speech',
        'explicit_content',
        'other'
    ]
