from flask import Flask, json
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config
import ast

db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录后再访问此页面'
    
    @app.template_filter('from_json')
    def from_json_filter(s):
        if not s:
            return []
        try:
            return ast.literal_eval(s)
        except (ValueError, SyntaxError):
            return []
    
    @app.context_processor
    def inject_globals():
        return dict(
            json=json
        )
    
    from app.routes.main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from app.routes.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    
    from app.routes.goals import goals as goals_blueprint
    app.register_blueprint(goals_blueprint, url_prefix='/goals')
    
    from app.routes.tasks import tasks as tasks_blueprint
    app.register_blueprint(tasks_blueprint, url_prefix='/tasks')
    
    from app.routes.reports import reports as reports_blueprint
    app.register_blueprint(reports_blueprint, url_prefix='/reports')
    
    with app.app_context():
        db.create_all()
    
    return app
