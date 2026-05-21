"""
================================================================================
  routes/admin_routes.py — Admin Panel
================================================================================
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, User, Student, Teacher, School, Village, Quiz, Result, Feedback
from werkzeug.security import generate_password_hash

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'admin':
        flash('Admin access only.', 'danger')
        return redirect(url_for('index'))

    stats = {
        'total_students': Student.query.count(),
        'total_teachers': Teacher.query.count(),
        'total_quizzes':  Quiz.query.count(),
        'total_results':  Result.query.count(),
        'total_schools':  School.query.count(),
        'total_villages': Village.query.count(),
    }

    recent_users  = User.query.order_by(User.created_at.desc()).limit(10).all()
    recent_results = Result.query.order_by(Result.completed_at.desc()).limit(10).all()
    feedbacks     = Feedback.query.order_by(Feedback.submitted_at.desc()).limit(5).all()

    return render_template(
        'admin/dashboard.html',
        stats          = stats,
        recent_users   = recent_users,
        recent_results = recent_results,
        feedbacks      = feedbacks,
    )


@admin_bp.route('/users')
@login_required
def manage_users():
    if current_user.role != 'admin':
        return redirect(url_for('index'))

    role   = request.args.get('role', '')
    query  = User.query
    if role:
        query = query.filter_by(role=role)
    users  = query.order_by(User.created_at.desc()).all()

    return render_template('admin/manage_users.html', users=users, selected_role=role)


@admin_bp.route('/user/<int:uid>/toggle', methods=['POST'])
@login_required
def toggle_user(uid):
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    user = User.query.get_or_404(uid)
    user.is_active = not user.is_active
    db.session.commit()
    status = 'activated' if user.is_active else 'deactivated'
    flash(f'User {user.name} {status}.', 'info')
    return redirect(url_for('admin.manage_users'))


@admin_bp.route('/schools')
@login_required
def manage_schools():
    if current_user.role != 'admin':
        return redirect(url_for('index'))

    schools  = School.query.all()
    villages = Village.query.all()
    return render_template('admin/schools.html', schools=schools, villages=villages)


@admin_bp.route('/school/add', methods=['POST'])
@login_required
def add_school():
    if current_user.role != 'admin':
        return redirect(url_for('index'))

    name       = request.form.get('name', '').strip()
    village_id = request.form.get('village_id')
    medium     = request.form.get('medium', 'Kannada')

    if name:
        school = School(
            name       = name,
            village_id = int(village_id) if village_id else None,
            medium     = medium,
        )
        db.session.add(school)
        db.session.commit()
        flash(f'✅ School "{name}" added.', 'success')
    return redirect(url_for('admin.manage_schools'))
