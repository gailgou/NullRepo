from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import User
from extensions import db
from config import Config
from utils.log_service import LogService
import re

auth = Blueprint('auth', __name__)

def validate_username(username):
    if not username:
        return False, '用户名不能为空'
    
    if len(username) < Config.USERNAME_MIN_LENGTH:
        return False, f'用户名长度不能少于{Config.USERNAME_MIN_LENGTH}个字符'
    
    if len(username) > Config.USERNAME_MAX_LENGTH:
        return False, f'用户名长度不能超过{Config.USERNAME_MAX_LENGTH}个字符'
    
    if not re.match(r'^[a-zA-Z0-9_\u4e00-\u9fa5]+$', username):
        return False, '用户名只能包含字母、数字、下划线和中文字符'
    
    if User.query.filter_by(username=username).first():
        return False, '用户名已存在'
    
    return True, '用户名有效'

def validate_password(password):
    if not password:
        return False, '密码不能为空'
    
    if len(password) < Config.PASSWORD_MIN_LENGTH:
        return False, f'密码长度不能少于{Config.PASSWORD_MIN_LENGTH}个字符'
    
    if len(password) > Config.PASSWORD_MAX_LENGTH:
        return False, f'密码长度不能超过{Config.PASSWORD_MAX_LENGTH}个字符'
    
    if re.match(r'^\d+$', password):
        return False, '密码不能全是数字'
    
    return True, '密码有效'

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        user_id = None
        
        username_valid, username_msg = validate_username(username)
        if not username_valid:
            flash(username_msg, 'danger')
            LogService.log_action(
                user_id=0,
                module='认证模块',
                action='用户注册',
                content=f'注册失败: 用户名{username}校验失败 - {username_msg}',
                status='failed',
                error_message=username_msg
            )
            return redirect(url_for('auth.register'))
        
        password_valid, password_msg = validate_password(password)
        if not password_valid:
            flash(password_msg, 'danger')
            LogService.log_action(
                user_id=0,
                module='认证模块',
                action='用户注册',
                content=f'注册失败: 用户名{username}密码校验失败 - {password_msg}',
                status='failed',
                error_message=password_msg
            )
            return redirect(url_for('auth.register'))
        
        if password != confirm_password:
            flash('两次输入的密码不一致', 'danger')
            LogService.log_action(
                user_id=0,
                module='认证模块',
                action='用户注册',
                content=f'注册失败: 用户名{username}两次密码不一致',
                status='failed',
                error_message='两次密码不一致'
            )
            return redirect(url_for('auth.register'))
        
        try:
            user = User(username=username)
            user.password = password
            db.session.add(user)
            db.session.commit()
            
            user_id = user.id
            
            LogService.log_action(
                user_id=user_id,
                module='认证模块',
                action='用户注册',
                content=f'用户{username}注册成功',
                status='success'
            )
            
            flash('注册成功，请登录', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            flash('注册失败，请稍后重试', 'danger')
            LogService.log_action(
                user_id=user_id if user_id else 0,
                module='认证模块',
                action='用户注册',
                content=f'用户{username}注册失败: 数据库错误',
                status='failed',
                error_message=str(e)
            )
            return redirect(url_for('auth.register'))
    
    return render_template('auth/register.html')

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        if not username or not password:
            flash('请输入用户名和密码', 'danger')
            LogService.log_action(
                user_id=0,
                module='认证模块',
                action='用户登录',
                content='登录失败: 用户名或密码为空',
                status='failed',
                error_message='用户名或密码为空'
            )
            return redirect(url_for('auth.login'))
        
        user = User.query.filter_by(username=username).first()
        
        if not user:
            flash('用户名或密码错误', 'danger')
            LogService.log_action(
                user_id=0,
                module='认证模块',
                action='用户登录',
                content=f'登录失败: 用户名{username}不存在',
                status='failed',
                error_message='用户名不存在'
            )
            return redirect(url_for('auth.login'))
        
        if not user.verify_password(password):
            flash('用户名或密码错误', 'danger')
            LogService.log_action(
                user_id=user.id,
                module='认证模块',
                action='用户登录',
                content=f'登录失败: 用户{username}密码错误',
                status='failed',
                error_message='密码错误'
            )
            return redirect(url_for('auth.login'))
        
        login_user(user, remember=remember)
        
        LogService.log_action(
            user_id=user.id,
            module='认证模块',
            action='用户登录',
            content=f'用户{username}登录成功',
            status='success'
        )
        
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        
        return redirect(url_for('main.index'))
    
    return render_template('auth/login.html')

@auth.route('/logout')
@login_required
def logout():
    username = current_user.username
    user_id = current_user.id
    
    LogService.log_action(
        user_id=user_id,
        module='认证模块',
        action='用户登出',
        content=f'用户{username}登出成功',
        status='success'
    )
    
    logout_user()
    
    flash('您已成功登出', 'success')
    return redirect(url_for('auth.login'))
