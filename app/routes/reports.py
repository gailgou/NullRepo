from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.routes import reports
from app.models import LearningGoal, LearningTask, StudyRecord, StudyReport
from datetime import datetime, timedelta
from collections import defaultdict

@reports.route('/')
@login_required
def list_reports():
    reports_list = StudyReport.query.filter_by(
        user_id=current_user.id
    ).order_by(StudyReport.created_at.desc()).all()
    return render_template('reports/list.html', reports=reports_list)

@reports.route('/generate', methods=['GET', 'POST'])
@login_required
def generate_report():
    if request.method == 'POST':
        report_type = request.form.get('report_type', 'weekly')
        custom_start = request.form.get('start_date')
        custom_end = request.form.get('end_date')
        
        end_date = datetime.utcnow()
        
        if report_type == 'weekly':
            start_date = end_date - timedelta(weeks=1)
        elif report_type == 'monthly':
            start_date = end_date - timedelta(days=30)
        elif report_type == 'custom' and custom_start and custom_end:
            try:
                start_date = datetime.strptime(custom_start, '%Y-%m-%d')
                end_date = datetime.strptime(custom_end, '%Y-%m-%d')
            except ValueError:
                flash('日期格式错误，请使用YYYY-MM-DD格式')
                return redirect(url_for('reports.generate_report'))
        else:
            start_date = end_date - timedelta(weeks=1)
        
        report = create_study_report(current_user.id, start_date, end_date, report_type)
        
        flash('学习报告生成成功！')
        return redirect(url_for('reports.view_report', report_id=report.id))
    
    return render_template('reports/generate.html')

@reports.route('/<int:report_id>')
@login_required
def view_report(report_id):
    report = StudyReport.query.get_or_404(report_id)
    if report.user_id != current_user.id:
        flash('无权访问此报告')
        return redirect(url_for('reports.list_reports'))
    
    return render_template('reports/view.html', report=report)

@reports.route('/history')
@login_required
def view_history():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    goals = LearningGoal.query.filter_by(
        user_id=current_user.id
    ).order_by(LearningGoal.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    
    completed_goals = LearningGoal.query.filter_by(
        user_id=current_user.id,
        status='completed'
    ).count()
    
    all_goals = LearningGoal.query.filter_by(
        user_id=current_user.id
    ).count()
    
    total_study_hours = db.session.query(
        db.func.sum(StudyRecord.duration_minutes)
    ).join(LearningTask).join(LearningGoal).filter(
        LearningGoal.user_id == current_user.id
    ).scalar() or 0
    
    stats = {
        'total_goals': all_goals,
        'completed_goals': completed_goals,
        'completion_rate': round((completed_goals / all_goals * 100), 1) if all_goals > 0 else 0,
        'total_study_hours': round(total_study_hours / 60, 2)
    }
    
    return render_template('reports/history.html', goals=goals, stats=stats)

def create_study_report(user_id, start_date, end_date, report_type):
    study_records = StudyRecord.query.join(LearningTask).join(LearningGoal).filter(
        LearningGoal.user_id == user_id,
        StudyRecord.start_time >= start_date,
        StudyRecord.start_time <= end_date
    ).all()
    
    total_minutes = sum((r.duration_minutes or 0) for r in study_records)
    total_hours = round(total_minutes / 60, 2)
    
    tasks = LearningTask.query.join(LearningGoal).filter(
        LearningGoal.user_id == user_id
    ).all()
    
    total_tasks = len(tasks)
    completed_tasks = len([t for t in tasks if t.status == 'completed'])
    
    daily_stats = defaultdict(int)
    for record in study_records:
        if record.start_time:
            date_key = record.start_time.date().isoformat()
            daily_stats[date_key] += (record.duration_minutes or 0)
    
    goals_progress = []
    goals = LearningGoal.query.filter_by(user_id=user_id, status='active').all()
    for goal in goals:
        goal_tasks = LearningTask.query.filter_by(goal_id=goal.id).all()
        total_goal_tasks = len(goal_tasks)
        completed_goal_tasks = len([t for t in goal_tasks if t.status == 'completed'])
        progress = round((completed_goal_tasks / total_goal_tasks * 100), 1) if total_goal_tasks > 0 else 0
        
        goals_progress.append({
            'goal_title': goal.title,
            'total_tasks': total_goal_tasks,
            'completed_tasks': completed_goal_tasks,
            'progress': progress
        })
    
    recommendations = generate_recommendations(total_hours, completed_tasks, total_tasks, goals_progress)
    
    report = StudyReport(
        user_id=user_id,
        report_type=report_type,
        start_date=start_date,
        end_date=end_date,
        total_study_hours=total_hours,
        completed_tasks=completed_tasks,
        total_tasks=total_tasks,
        goals_progress=str(goals_progress),
        recommendations=recommendations
    )
    
    db.session.add(report)
    db.session.commit()
    
    return report

def generate_recommendations(total_hours, completed_tasks, total_tasks, goals_progress):
    recommendations = []
    
    if total_hours < 5:
        recommendations.append("本周学习时间较少，建议每天安排至少1-2小时的固定学习时间。")
    elif total_hours < 10:
        recommendations.append("学习时间尚可，继续保持，可以尝试增加学习深度。")
    else:
        recommendations.append("本周学习时间充足，继续保持良好的学习习惯！")
    
    if total_tasks > 0:
        completion_rate = completed_tasks / total_tasks
        if completion_rate < 0.3:
            recommendations.append("任务完成率较低，建议先专注于完成高优先级任务，或减少每周任务量。")
        elif completion_rate < 0.6:
            recommendations.append("任务完成率一般，可以尝试将大任务拆分成更小的子任务。")
        else:
            recommendations.append("任务完成率不错，继续保持高效的执行力！")
    
    for goal in goals_progress:
        if goal['progress'] < 30:
            recommendations.append(f"目标「{goal['goal_title']}」进度较慢，建议增加对此目标的关注。")
        elif goal['progress'] >= 80:
            recommendations.append(f"目标「{goal['goal_title']}」进展良好，继续保持！")
    
    if not recommendations:
        recommendations.append("继续保持当前的学习节奏，定期回顾和调整学习计划。")
    
    return "\n\n".join(recommendations)
