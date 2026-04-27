from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager, create_access_token, get_jwt_identity, jwt_required
from config import Config
from models import db, login_manager, jwt, cors
from models.user import User
from models.community import Community
from datetime import datetime, timedelta
import os

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, supports_credentials=True)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    with app.app_context():
        db.create_all()
        initialize_data()

    from routes.auth import auth_bp
    from routes.community import community_bp
    from routes.item import item_bp
    from routes.help_request import help_bp
    from routes.notification import notification_bp
    from routes.activity import activity_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(community_bp, url_prefix='/api/community')
    app.register_blueprint(item_bp, url_prefix='/api/item')
    app.register_blueprint(help_bp, url_prefix='/api/help')
    app.register_blueprint(notification_bp, url_prefix='/api/notification')
    app.register_blueprint(activity_bp, url_prefix='/api/activity')

    @app.route('/')
    def index():
        return jsonify({
            'message': '社区邻里互助平台 API',
            'version': '1.0.0',
            'endpoints': {
                'auth': '/api/auth',
                'community': '/api/community',
                'item': '/api/item',
                'help': '/api/help',
                'notification': '/api/notification',
                'activity': '/api/activity'
            }
        })

    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({'error': '未找到该资源'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({'error': '服务器内部错误'}), 500

    return app

def initialize_data():
    if Community.query.count() == 0:
        communities = [
            Community(name='阳光花园社区', address='阳光路100号', description='和谐温馨的小区'),
            Community(name='幸福里社区', address='幸福街200号', description='邻里互助的大家庭'),
            Community(name='温馨家园社区', address='温馨路300号', description='环境优美的生活社区')
        ]
        for comm in communities:
            db.session.add(comm)
        db.session.commit()

    if User.query.count() == 0:
        admin = User(
            username='admin',
            name='系统管理员',
            phone='13800138000',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()

if __name__ == '__main__':
    app = create_app()
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    app.run(debug=True, host='0.0.0.0', port=5000)
