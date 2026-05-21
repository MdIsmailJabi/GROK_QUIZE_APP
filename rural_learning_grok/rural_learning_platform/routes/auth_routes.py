"""
================================================================================
  routes/auth_routes.py — Login, Signup, Logout
================================================================================
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Student, Teacher, School
from datetime import datetime

auth_bp = Blueprint('auth', __name__)


# ─────────────────────────────────────────────
#  LOGIN
# ─────────────────────────────────────────────
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return _redirect_by_role(current_user.role)

    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        role     = request.form.get('role', 'student')

        user = User.query.filter_by(email=email, role=role).first()

        if user and check_password_hash(user.password, password):
            login_user(user, remember=True)
            user.last_login = datetime.utcnow()
            db.session.commit()
            flash(f'Welcome back, {user.name}! 🎉', 'success')
            return _redirect_by_role(user.role)
        else:
            flash('❌ Invalid email or password. Please try again.', 'danger')

    return render_template('login.html')


# ─────────────────────────────────────────────
#  REGISTER (Student / Teacher)
# ─────────────────────────────────────────────
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return _redirect_by_role(current_user.role)

    schools = School.query.all()

    if request.method == 'POST':
        name      = request.form.get('name', '').strip()
        email     = request.form.get('email', '').strip().lower()
        password  = request.form.get('password', '')
        role      = request.form.get('role', 'student')
        school_id = request.form.get('school_id')
        grade     = request.form.get('grade', '6')
        subject   = request.form.get('subject', 'General')

        # Validation
        if not name or not email or not password:
            flash('⚠️ All fields are required.', 'warning')
            return render_template('register.html', schools=schools)

        if User.query.filter_by(email=email).first():
            flash('📧 An account with this email already exists.', 'warning')
            return render_template('register.html', schools=schools)

        if len(password) < 6:
            flash('🔐 Password must be at least 6 characters.', 'warning')
            return render_template('register.html', schools=schools)

        # Create user
        hashed_pw = generate_password_hash(password)
        user = User(
            name     = name,
            email    = email,
            password = hashed_pw,
            role     = role
        )
        db.session.add(user)
        db.session.flush()  # Get user.id before commit

        # Create role-specific profile
        if role == 'student':
            student = Student(
                user_id   = user.id,
                school_id = int(school_id) if school_id else None,
                grade     = grade
            )
            db.session.add(student)
        elif role == 'teacher':
            teacher = Teacher(
                user_id   = user.id,
                school_id = int(school_id) if school_id else None,
                subject   = subject
            )
            db.session.add(teacher)

        db.session.commit()
        flash(f'🎉 Account created successfully! Welcome, {name}!', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html', schools=schools)


# ─────────────────────────────────────────────
#  LOGOUT
# ─────────────────────────────────────────────
@auth_bp.route('/logout')
@login_required
def logout():
    name = current_user.name
    logout_user()
    flash(f'👋 Goodbye, {name}! Come back soon.', 'info')
    return redirect(url_for('index'))


# ─────────────────────────────────────────────
#  HELPER
# ─────────────────────────────────────────────
def _redirect_by_role(role):
    routes = {
        'student': 'student.dashboard',
        'teacher': 'teacher.dashboard',
        'admin':   'admin.dashboard',
    }
    return redirect(url_for(routes.get(role, 'index')))
