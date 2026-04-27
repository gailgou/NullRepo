from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.routes import main
from app.models import LearningGoal, LearningTask, StudyRecord
from datetime import datetime, timedelta

@main.route('/')
@main.route('/index')
@login_required
def index():
    today = datetime.utcnow().date()
    start_of_day = datetime.combine(today, datetime.min.time())
    
    today_records = StudyRecord.query.join(LearningTask).join(LearningGoal).filter(
        LearningGoal.user_id == current_user.id,
        StudyRecord.start_time >= start_of_day
    ).all()
    
    today_hours = sum((r.duration_minutes or 0) for r in today_records) / 60
    
    active_goals = LearningGoal.query.filter_by(
        user_id=current_user.id, 
        status='active'
    ).all()
    
    pending_tasks = LearningTask.query.join(LearningGoal).filter(
        LearningGoal.user_id == current_user.id,
        LearningTask.status == 'pending'
    ).order_by(LearningTask.deadline).limit(5).all()
    
    in_progress_tasks = LearningTask.query.join(LearningGoal).filter(
        LearningGoal.user_id == current_user.id,
        LearningTask.status == 'in_progress'
    ).order_by(LearningTask.deadline).limit(5).all()
    
    return render_template('index.html',
                          today_hours=round(today_hours, 2),
                          active_goals_count=len(active_goals),
                          pending_tasks=pending_tasks,
                          in_progress_tasks=in_progress_tasks)
