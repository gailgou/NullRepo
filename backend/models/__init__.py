from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_jwt_extended import JWTManager
from flask_cors import CORS

db = SQLAlchemy()
login_manager = LoginManager()
jwt = JWTManager()
cors = CORS()

from models.user import User
from models.community import Community
from models.item import Item
from models.exchange_request import ExchangeRequest
from models.help_request import HelpRequest
from models.help_response import HelpResponse
from models.notification import Notification
from models.activity import Activity
from models.activity_registration import ActivityRegistration
