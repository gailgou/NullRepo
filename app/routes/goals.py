from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.routes import goals
from app.models import LearningGoal, LearningTask, StudyRecord, TaskReminder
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

def get_task_with_details(task, depth=0):
    task_details = {
        'task': task,
        'depth': depth,
        'subtasks': [],
        'study_records': [],
        'reminders': [],
        'total_minutes': 0,
        'total_hours': 0
    }
    
    study_records = StudyRecord.query.filter_by(task_id=task.id).order_by(StudyRecord.start_time.desc()).all()
    task_details['study_records'] = study_records
    task_details['total_minutes'] = sum((r.duration_minutes or 0) for r in study_records)
    task_details['total_hours'] = round(task_details['total_minutes'] / 60, 2)
    
    reminders = TaskReminder.query.filter_by(task_id=task.id).order_by(TaskReminder.reminder_time).all()
    task_details['reminders'] = reminders
    
    subtasks = LearningTask.query.filter_by(parent_task_id=task.id).order_by(LearningTask.created_at.desc()).all()
    for subtask in subtasks:
        task_details['subtasks'].append(get_task_with_details(subtask, depth + 1))
    
    return task_details

@goals.route('/<int:goal_id>')
@login_required
def view_goal(goal_id):
    goal = LearningGoal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        flash('无权访问此目标')
        return redirect(url_for('goals.list_goals'))
    
    tasks = LearningTask.query.filter_by(goal_id=goal_id, parent_task_id=None).order_by(LearningTask.created_at.desc()).all()
    
    task_details_list = []
    for task in tasks:
        task_details_list.append(get_task_with_details(task))
    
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
    
    return render_template('goals/view.html', goal=goal, task_details_list=task_details_list, stats=stats)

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

@goals.route('/<int:goal_id>/task/<int:task_id>/update-progress', methods=['POST'])
@login_required
def update_task_progress(goal_id, task_id):
    goal = LearningGoal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        return jsonify({'success': False, 'message': '无权操作'}), 403
    
    task = LearningTask.query.get_or_404(task_id)
    if task.goal_id != goal_id:
        return jsonify({'success': False, 'message': '任务不属于此目标'}), 400
    
    progress = request.form.get('progress', type=int)
    if progress is not None:
        task.progress = min(100, max(0, progress))
        if task.progress >= 100:
            task.status = 'completed'
            task.completed_at = datetime.utcnow()
        elif task.progress > 0:
            task.status = 'in_progress'
        
        db.session.commit()
        return jsonify({'success': True, 'progress': task.progress, 'status': task.status})
    
    return jsonify({'success': False, 'message': '参数错误'}), 400

@goals.route('/<int:goal_id>/task/<int:task_id>/start-study', methods=['POST'])
@login_required
def start_task_study(goal_id, task_id):
    goal = LearningGoal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        return jsonify({'success': False, 'message': '无权操作'}), 403
    
    task = LearningTask.query.get_or_404(task_id)
    if task.goal_id != goal_id:
        return jsonify({'success': False, 'message': '任务不属于此目标'}), 400
    
    active_record = StudyRecord.query.filter_by(
        task_id=task_id,
        end_time=None
    ).first()
    
    if active_record:
        return jsonify({'success': False, 'message': '已有进行中的学习记录'}), 400
    
    study_record = StudyRecord(
        task_id=task_id,
        start_time=datetime.utcnow()
    )
    db.session.add(study_record)
    
    if task.status == 'pending':
        task.status = 'in_progress'
    
    db.session.commit()
    
    return jsonify({
        'success': True, 
        'record_id': study_record.id,
        'start_time': study_record.start_time.isoformat()
    })

@goals.route('/<int:goal_id>/task/<int:task_id>/stop-study', methods=['POST'])
@login_required
def stop_task_study(goal_id, task_id):
    goal = LearningGoal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        return jsonify({'success': False, 'message': '无权操作'}), 403
    
    task = LearningTask.query.get_or_404(task_id)
    if task.goal_id != goal_id:
        return jsonify({'success': False, 'message': '任务不属于此目标'}), 400
    
    active_record = StudyRecord.query.filter_by(
        task_id=task_id,
        end_time=None
    ).first()
    
    if not active_record:
        return jsonify({'success': False, 'message': '没有进行中的学习记录'}), 400
    
    active_record.end_time = datetime.utcnow()
    duration = (active_record.end_time - active_record.start_time).total_seconds()
    active_record.duration_minutes = int(duration / 60)
    
    task.actual_hours += active_record.duration_minutes / 60
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'duration_minutes': active_record.duration_minutes,
        'total_hours': round(task.actual_hours, 2)
    })

@goals.route('/<int:goal_id>/task/<int:task_id>/add-reminder', methods=['POST'])
@login_required
def add_task_reminder(goal_id, task_id):
    goal = LearningGoal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        flash('无权操作')
        return redirect(url_for('goals.view_goal', goal_id=goal_id))
    
    task = LearningTask.query.get_or_404(task_id)
    if task.goal_id != goal_id:
        flash('任务不属于此目标')
        return redirect(url_for('goals.view_goal', goal_id=goal_id))
    
    reminder_time_str = request.form.get('reminder_time')
    message = request.form.get('message', '')
    
    reminder_time = None
    formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M']
    for fmt in formats:
        try:
            reminder_time = datetime.strptime(reminder_time_str, fmt)
            break
        except ValueError:
            continue
    
    if reminder_time is None:
        flash('提醒时间格式错误，请选择有效的时间')
        return redirect(url_for('goals.view_goal', goal_id=goal_id))
    
    reminder = TaskReminder(
        task_id=task_id,
        reminder_time=reminder_time,
        message=message
    )
    db.session.add(reminder)
    db.session.commit()
    
    flash('提醒添加成功！')
    return redirect(url_for('goals.view_goal', goal_id=goal_id))

@goals.route('/<int:goal_id>/reminder/<int:reminder_id>/delete', methods=['POST'])
@login_required
def delete_task_reminder(goal_id, reminder_id):
    goal = LearningGoal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        flash('无权操作')
        return redirect(url_for('goals.view_goal', goal_id=goal_id))
    
    reminder = TaskReminder.query.get_or_404(reminder_id)
    if reminder.task.goal_id != goal_id:
        flash('提醒不属于此目标')
        return redirect(url_for('goals.view_goal', goal_id=goal_id))
    
    db.session.delete(reminder)
    db.session.commit()
    
    flash('提醒已删除')
    return redirect(url_for('goals.view_goal', goal_id=goal_id))

@goals.route('/<int:goal_id>/task/<int:task_id>/delete', methods=['POST'])
@login_required
def delete_task_from_goal(goal_id, task_id):
    goal = LearningGoal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        flash('无权操作')
        return redirect(url_for('goals.view_goal', goal_id=goal_id))
    
    task = LearningTask.query.get_or_404(task_id)
    if task.goal_id != goal_id:
        flash('任务不属于此目标')
        return redirect(url_for('goals.view_goal', goal_id=goal_id))
    
    db.session.delete(task)
    db.session.commit()
    
    flash('任务已删除')
    return redirect(url_for('goals.view_goal', goal_id=goal_id))

@goals.route('/<int:goal_id>/task/<int:task_id>/quick-edit', methods=['POST'])
@login_required
def quick_edit_task(goal_id, task_id):
    goal = LearningGoal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        flash('无权操作')
        return redirect(url_for('goals.view_goal', goal_id=goal_id))
    
    task = LearningTask.query.get_or_404(task_id)
    if task.goal_id != goal_id:
        flash('任务不属于此目标')
        return redirect(url_for('goals.view_goal', goal_id=goal_id))
    
    title = request.form.get('title')
    if title:
        task.title = title
    
    priority = request.form.get('priority')
    if priority:
        task.priority = priority
    
    status = request.form.get('status')
    if status:
        task.status = status
        if status == 'completed':
            task.progress = 100
            task.completed_at = datetime.utcnow()
    
    deadline_str = request.form.get('deadline')
    if deadline_str:
        try:
            task.deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
        except ValueError:
            pass
    
    db.session.commit()
    flash('任务更新成功！')
    return redirect(url_for('goals.view_goal', goal_id=goal_id))
