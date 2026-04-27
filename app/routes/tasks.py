from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.routes import tasks
from app.models import LearningGoal, LearningTask, StudyRecord, TaskReminder
from datetime import datetime, timedelta

@tasks.route('/create/<int:goal_id>', methods=['GET', 'POST'])
@login_required
def create_task(goal_id):
    goal = LearningGoal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        flash('无权为此目标创建任务')
        return redirect(url_for('goals.list_goals'))
    
    parent_task_id = request.args.get('parent_task_id', type=int)
    parent_task = None
    if parent_task_id:
        parent_task = LearningTask.query.get(parent_task_id)
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        priority = request.form.get('priority', 'medium')
        estimated_hours = request.form.get('estimated_hours', 0, type=float)
        deadline_str = request.form.get('deadline')
        parent_id = request.form.get('parent_task_id', type=int)
        
        if not title:
            flash('请输入任务标题')
            return redirect(url_for('tasks.create_task', goal_id=goal_id, parent_task_id=parent_task_id))
        
        deadline = None
        if deadline_str:
            try:
                deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
            except ValueError:
                flash('日期格式错误，请使用YYYY-MM-DD格式')
                return redirect(url_for('tasks.create_task', goal_id=goal_id, parent_task_id=parent_task_id))
        
        task = LearningTask(
            title=title,
            description=description,
            goal_id=goal_id,
            parent_task_id=parent_id,
            priority=priority,
            estimated_hours=estimated_hours,
            deadline=deadline
        )
        db.session.add(task)
        db.session.commit()
        
        flash('学习任务创建成功！')
        return redirect(url_for('goals.view_goal', goal_id=goal_id))
    
    return render_template('tasks/create.html', goal=goal, parent_task=parent_task)

@tasks.route('/<int:task_id>')
@login_required
def view_task(task_id):
    task = LearningTask.query.get_or_404(task_id)
    if task.goal.user_id != current_user.id:
        flash('无权访问此任务')
        return redirect(url_for('goals.list_goals'))
    
    subtasks = LearningTask.query.filter_by(parent_task_id=task_id).order_by(LearningTask.created_at.desc()).all()
    study_records = StudyRecord.query.filter_by(task_id=task_id).order_by(StudyRecord.start_time.desc()).all()
    reminders = TaskReminder.query.filter_by(task_id=task_id).order_by(TaskReminder.reminder_time).all()
    
    total_duration = sum((r.duration_minutes or 0) for r in study_records)
    total_hours = round(total_duration / 60, 2)
    
    return render_template('tasks/view.html', 
                          task=task, 
                          subtasks=subtasks, 
                          study_records=study_records,
                          reminders=reminders,
                          total_hours=total_hours)

@tasks.route('/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    task = LearningTask.query.get_or_404(task_id)
    if task.goal.user_id != current_user.id:
        flash('无权编辑此任务')
        return redirect(url_for('goals.list_goals'))
    
    if request.method == 'POST':
        task.title = request.form.get('title')
        task.description = request.form.get('description')
        task.status = request.form.get('status', 'pending')
        task.progress = request.form.get('progress', 0, type=int)
        task.priority = request.form.get('priority', 'medium')
        task.estimated_hours = request.form.get('estimated_hours', 0, type=float)
        
        deadline_str = request.form.get('deadline')
        if deadline_str:
            try:
                task.deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
            except ValueError:
                flash('日期格式错误，请使用YYYY-MM-DD格式')
                return redirect(url_for('tasks.edit_task', task_id=task.id))
        
        if task.status == 'completed' and task.progress < 100:
            task.progress = 100
            task.completed_at = datetime.utcnow()
        
        db.session.commit()
        flash('学习任务更新成功！')
        return redirect(url_for('tasks.view_task', task_id=task.id))
    
    return render_template('tasks/edit.html', task=task)

@tasks.route('/<int:task_id>/delete', methods=['POST'])
@login_required
def delete_task(task_id):
    task = LearningTask.query.get_or_404(task_id)
    if task.goal.user_id != current_user.id:
        flash('无权删除此任务')
        return redirect(url_for('goals.list_goals'))
    
    goal_id = task.goal_id
    db.session.delete(task)
    db.session.commit()
    flash('学习任务已删除')
    return redirect(url_for('goals.view_goal', goal_id=goal_id))

@tasks.route('/<int:task_id>/progress', methods=['POST'])
@login_required
def update_progress(task_id):
    task = LearningTask.query.get_or_404(task_id)
    if task.goal.user_id != current_user.id:
        return jsonify({'success': False, 'message': '无权操作此任务'}), 403
    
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

@tasks.route('/<int:task_id>/start-study', methods=['POST'])
@login_required
def start_study(task_id):
    task = LearningTask.query.get_or_404(task_id)
    if task.goal.user_id != current_user.id:
        return jsonify({'success': False, 'message': '无权操作此任务'}), 403
    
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

@tasks.route('/<int:task_id>/stop-study', methods=['POST'])
@login_required
def stop_study(task_id):
    task = LearningTask.query.get_or_404(task_id)
    if task.goal.user_id != current_user.id:
        return jsonify({'success': False, 'message': '无权操作此任务'}), 403
    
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

@tasks.route('/<int:task_id>/add-reminder', methods=['POST'])
@login_required
def add_reminder(task_id):
    task = LearningTask.query.get_or_404(task_id)
    if task.goal.user_id != current_user.id:
        flash('无权为此任务添加提醒')
        return redirect(url_for('tasks.view_task', task_id=task_id))
    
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
        return redirect(url_for('tasks.view_task', task_id=task_id))
    
    reminder = TaskReminder(
        task_id=task_id,
        reminder_time=reminder_time,
        message=message
    )
    db.session.add(reminder)
    db.session.commit()
    
    flash('提醒添加成功！')
    return redirect(url_for('tasks.view_task', task_id=task_id))

@tasks.route('/reminder/<int:reminder_id>/delete', methods=['POST'])
@login_required
def delete_reminder(reminder_id):
    reminder = TaskReminder.query.get_or_404(reminder_id)
    if reminder.task.goal.user_id != current_user.id:
        flash('无权删除此提醒')
        return redirect(url_for('goals.list_goals'))
    
    task_id = reminder.task_id
    db.session.delete(reminder)
    db.session.commit()
    
    flash('提醒已删除')
    return redirect(url_for('tasks.view_task', task_id=task_id))
