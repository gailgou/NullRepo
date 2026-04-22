from flask import Flask
from config import Config
from extensions import db, login_manager, bcrypt
import os

def load_user(user_id):
    from models import User
    return User.query.get(int(user_id))

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录后再访问此页面'
    login_manager.login_message_category = 'info'
    
    login_manager.user_loader(load_user)
    
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    
    from routes.auth import auth
    from routes.main import main
    from routes.files import files
    from routes.logs import logs
    
    app.register_blueprint(auth)
    app.register_blueprint(main)
    app.register_blueprint(files, url_prefix='/files')
    app.register_blueprint(logs)
    
    with app.app_context():
        db.create_all()
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
