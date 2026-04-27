from flask import Blueprint

main = Blueprint('main', __name__)
auth = Blueprint('auth', __name__)
goals = Blueprint('goals', __name__)
tasks = Blueprint('tasks', __name__)
reports = Blueprint('reports', __name__)
