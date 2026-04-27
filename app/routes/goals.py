from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.routes import goals
from app.models import LearningGoal, LearningTask
from datetime import datetime

@goals.route('/')
@login_required
def list_goals():
    status = request.args.get('status', 'active')
    if status == 'all':
        goals_list = LearningGoal.query.filter_by(user_id=current_user.id).order_by(LearningGoal.created_at.desc()).all()
    else:
        goals_list = LearningGoal.query.filter_by(user_id=current_user.id, status=status).order_by(LearningGoal.created_at.desc()).all()
    
    return render_template('goals/list.html', goals=goals_list, current_status=status)

@goals.route('/create', methods=['GET', 'POST'])
@login_required
def create_goal():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        end_date_str = request.form.get('end_date')
        
        if not title:
            flash('请输入目标标题')
            return redirect(url_for('goals.create_goal'))
        
        end_date = None
        if end_date_str:
            try:
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
            except ValueError:
                flash('日期格式错误，请使用YYYY-MM-DD格式')
                return redirect(url_for('goals.create_goal'))
        
        goal = LearningGoal(
            title=title,
            description=description,
            user_id=current_user.id,
            end_date=end_date
        )
        db.session.add(goal)
        db.session.commit()
        
        flash('学习目标创建成功！')
        return redirect(url_for('goals.view_goal', goal_id=goal.id))
    
    return render_template('goals/create.html')

@goals.route('/<int:goal_id>')
@login_required
def view_goal(goal_id):
    goal = LearningGoal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        flash('无权访问此目标')
        return redirect(url_for('goals.list_goals'))
    
    tasks = LearningTask.query.filter_by(goal_id=goal_id, parent_task_id=None).order_by(LearningTask.created_at.desc()).all()
    
    total_tasks = LearningTask.query.filter_by(goal_id=goal_id).count()
    completed_tasks = LearningTask.query.filter_by(goal_id=goal_id, status='completed').count()
    in_progress_tasks = LearningTask.query.filter_by(goal_id=goal_id, status='in_progress').count()
    
    stats = {
        'total': total_tasks,
        'completed': completed_tasks,
        'in_progress': in_progress_tasks,
        'pending': total_tasks - completed_tasks - in_progress_tasks,
        'completion_rate': round((completed_tasks / total_tasks * 100), 1) if total_tasks > 0 else 0
    }
    
    return render_template('goals/view.html', goal=goal, tasks=tasks, stats=stats)

@goals.route('/<int:goal_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_goal(goal_id):
    goal = LearningGoal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        flash('无权编辑此目标')
        return redirect(url_for('goals.list_goals'))
    
    if request.method == 'POST':
        goal.title = request.form.get('title')
        goal.description = request.form.get('description')
        goal.status = request.form.get('status', 'active')
        
        end_date_str = request.form.get('end_date')
        if end_date_str:
            try:
                goal.end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
            except ValueError:
                flash('日期格式错误，请使用YYYY-MM-DD格式')
                return redirect(url_for('goals.edit_goal', goal_id=goal.id))
        
        db.session.commit()
        flash('学习目标更新成功！')
        return redirect(url_for('goals.view_goal', goal_id=goal.id))
    
    return render_template('goals/edit.html', goal=goal)

@goals.route('/<int:goal_id>/delete', methods=['POST'])
@login_required
def delete_goal(goal_id):
    goal = LearningGoal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        flash('无权删除此目标')
        return redirect(url_for('goals.list_goals'))
    
    db.session.delete(goal)
    db.session.commit()
    flash('学习目标已删除')
    return redirect(url_for('goals.list_goals'))
