from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    articles = db.relationship('Article', backref='author', lazy=True)
    comments = db.relationship('Comment', backref='author', lazy=True)
    likes = db.relationship('Like', backref='user', lazy=True)

class Article(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    comments = db.relationship('Comment', backref='article', lazy=True, cascade='all, delete-orphan')
    likes = db.relationship('Like', backref='article', lazy=True, cascade='all, delete-orphan')

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    article_id = db.Column(db.Integer, db.ForeignKey('article.id'), nullable=False)

class Like(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    article_id = db.Column(db.Integer, db.ForeignKey('article.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('user_id', 'article_id'),)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录！', 'warning')
            return redirect(url_for('login', next=request.full_path))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

@app.context_processor
def inject_user():
    return dict(current_user=get_current_user())

@app.route('/')
def index():
    articles = Article.query.order_by(Article.created_at.desc()).all()
    return render_template('index.html', articles=articles)

@app.route('/article/<int:article_id>')
def article_detail(article_id):
    article = Article.query.get_or_404(article_id)
    user = get_current_user()
    is_liked = False
    if user:
        is_liked = Like.query.filter_by(user_id=user.id, article_id=article_id).first() is not None
    return render_template('article.html', article=article, is_liked=is_liked)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('请填写用户名和密码！', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(username=username).first():
            flash('用户名已存在！', 'danger')
            return redirect(url_for('register'))
        
        hashed_password = generate_password_hash(password)
        is_admin = User.query.count() == 0
        
        new_user = User(username=username, password=hashed_password, is_admin=is_admin)
        db.session.add(new_user)
        db.session.commit()
        
        flash('注册成功！请登录', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    next_url = request.args.get('next', '')
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        next_url = request.form.get('next', '')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash('登录成功！', 'success')
            
            if next_url and next_url.startswith('/'):
                return redirect(next_url)
            return redirect(url_for('index'))
        else:
            flash('用户名或密码错误！', 'danger')
    
    return render_template('login.html', next_url=next_url)

@app.route('/logout')
@login_required
def logout():
    session.clear()
    flash('已退出登录！', 'info')
    return redirect(url_for('index'))

@app.route('/article/create', methods=['GET', 'POST'])
@login_required
def create_article():
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        
        if not title or not content:
            flash('请填写标题和内容！', 'danger')
            return redirect(url_for('create_article'))
        
        user = get_current_user()
        new_article = Article(title=title, content=content, user_id=user.id)
        db.session.add(new_article)
        db.session.commit()
        
        flash('文章发布成功！', 'success')
        return redirect(url_for('article_detail', article_id=new_article.id))
    
    return render_template('edit_article.html')

@app.route('/article/<int:article_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_article(article_id):
    article = Article.query.get_or_404(article_id)
    user = get_current_user()
    
    if user.id != article.user_id and not user.is_admin:
        flash('你没有权限编辑这篇文章！', 'danger')
        return redirect(url_for('article_detail', article_id=article_id))
    
    if request.method == 'POST':
        article.title = request.form.get('title')
        article.content = request.form.get('content')
        db.session.commit()
        
        flash('文章更新成功！', 'success')
        return redirect(url_for('article_detail', article_id=article_id))
    
    return render_template('edit_article.html', article=article)

@app.route('/article/<int:article_id>/delete', methods=['POST'])
@login_required
def delete_article(article_id):
    article = Article.query.get_or_404(article_id)
    user = get_current_user()
    
    if user.id != article.user_id and not user.is_admin:
        flash('你没有权限删除这篇文章！', 'danger')
        return redirect(url_for('article_detail', article_id=article_id))
    
    db.session.delete(article)
    db.session.commit()
    
    flash('文章已删除！', 'success')
    return redirect(url_for('index'))

@app.route('/article/<int:article_id>/like', methods=['POST'])
@login_required
def like_article(article_id):
    article = Article.query.get_or_404(article_id)
    user = get_current_user()
    
    existing_like = Like.query.filter_by(user_id=user.id, article_id=article_id).first()
    
    if existing_like:
        db.session.delete(existing_like)
        flash('已取消点赞！', 'info')
    else:
        new_like = Like(user_id=user.id, article_id=article_id)
        db.session.add(new_like)
        flash('点赞成功！', 'success')
    
    db.session.commit()
    return redirect(url_for('article_detail', article_id=article_id) + '#like-section')

@app.route('/article/<int:article_id>/comment', methods=['POST'])
@login_required
def add_comment(article_id):
    article = Article.query.get_or_404(article_id)
    user = get_current_user()
    
    content = request.form.get('content')
    
    if not content:
        flash('评论内容不能为空！', 'danger')
        return redirect(url_for('article_detail', article_id=article_id) + '#comment-section')
    
    new_comment = Comment(content=content, user_id=user.id, article_id=article_id)
    db.session.add(new_comment)
    db.session.commit()
    
    flash('评论发表成功！', 'success')
    return redirect(url_for('article_detail', article_id=article_id) + '#comment-section')

@app.route('/comment/<int:comment_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    user = get_current_user()
    
    if user.id != comment.user_id and not user.is_admin:
        flash('你没有权限编辑这条评论！', 'danger')
        return redirect(url_for('article_detail', article_id=comment.article_id))
    
    if request.method == 'POST':
        comment.content = request.form.get('content')
        db.session.commit()
        
        flash('评论更新成功！', 'success')
        return redirect(url_for('article_detail', article_id=comment.article_id))
    
    return render_template('edit_comment.html', comment=comment)

@app.route('/comment/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    user = get_current_user()
    article_id = comment.article_id
    
    if user.id != comment.user_id and not user.is_admin:
        flash('你没有权限删除这条评论！', 'danger')
        return redirect(url_for('article_detail', article_id=article_id))
    
    db.session.delete(comment)
    db.session.commit()
    
    flash('评论已删除！', 'success')
    return redirect(url_for('article_detail', article_id=article_id))

def init_db():
    with app.app_context():
        db.create_all()
        print("数据库初始化完成！")
        if User.query.count() == 0:
            print("提示：第一个注册的用户将自动成为管理员！")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
