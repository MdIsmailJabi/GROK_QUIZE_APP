"""
================================================================================
  routes/student_routes.py — Student Dashboard & Learning Features
================================================================================
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import db, Student, Quiz, Result, Recommendation, Badge, StudentBadge, Leaderboard, User
from ai.recommendation_engine import (
    detect_weak_topics, generate_learning_path,
    predict_next_score, generate_improvement_tips
)
from quiz_engine import get_adaptive_quiz
from datetime import datetime, timedelta
import json

student_bp = Blueprint('student', __name__)


def get_student():
    """Helper: Get current student profile."""
    return Student.query.filter_by(user_id=current_user.id).first()


# ─────────────────────────────────────────────
#  STUDENT DASHBOARD
# ─────────────────────────────────────────────
@student_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'student':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))

    student = get_student()
    if not student:
        flash('Student profile not found.', 'danger')
        return redirect(url_for('index'))

    results       = Result.query.filter_by(student_id=student.id).order_by(Result.completed_at.desc()).all()
    all_quizzes   = Quiz.query.filter_by(is_active=True).all()

    # AI Recommendations
    weak_subjects   = detect_weak_topics(student, results)
    recommended     = generate_learning_path(student, results, all_quizzes)
    recent_scores   = [r.score_percent for r in results[-5:]]
    predicted_score = predict_next_score(results)
    tips            = generate_improvement_tips(weak_subjects, student.avg_score)
    adaptive_quiz   = get_adaptive_quiz(student)

    # Badge info
    badges          = [sb.badge for sb in student.badges]

    # Score trend (last 7 results)
    trend_data = [
        {'date': r.completed_at.strftime('%d %b'), 'score': r.score_percent, 'subject': r.quiz.subject}
        for r in results[-7:]
    ]

    # Subject performance chart
    subject_perf = {}
    for r in results:
        subj = r.quiz.subject
        if subj not in subject_perf:
            subject_perf[subj] = []
        subject_perf[subj].append(r.score_percent)
    subject_avg = {s: round(sum(v)/len(v), 1) for s, v in subject_perf.items()}

    # Leaderboard rank
    lb = Leaderboard.query.filter_by(student_id=student.id).first()
    rank = lb.rank if lb else '—'

    # Recent results
    recent_results = results[:5]

    return render_template(
        'student/dashboard.html',
        student         = student,
        user            = current_user,
        results         = results,
        recent_results  = recent_results,
        weak_subjects   = weak_subjects,
        recommended     = recommended,
        predicted_score = predicted_score,
        tips            = tips,
        adaptive_quiz   = adaptive_quiz,
        badges          = badges,
        trend_data      = json.dumps(trend_data),
        subject_avg     = json.dumps(subject_avg),
        rank            = rank,
    )


# ─────────────────────────────────────────────
#  LEADERBOARD
# ─────────────────────────────────────────────
@student_bp.route('/leaderboard')
@login_required
def leaderboard():
    if current_user.role != 'student':
        return redirect(url_for('index'))

    student = get_student()

    # Global top 20 by XP
    top_students = (
        db.session.query(Student, User)
        .join(User, Student.user_id == User.id)
        .order_by(Student.xp.desc())
        .limit(20)
        .all()
    )

    # Village leaderboard
    village_data = []
    if student and student.school and student.school.village_id:
        from models import Village
        village = student.school.village
        village_students = (
            db.session.query(Student, User)
            .join(User, Student.user_id == User.id)
            .join(Student.school)
            .filter_by(village_id=village.id)
            .order_by(Student.xp.desc())
            .all()
        )
        village_data = village_students

    return render_template(
        'student/leaderboard.html',
        top_students  = top_students,
        village_data  = village_data,
        student       = student,
        current_user  = current_user,
    )


# ─────────────────────────────────────────────
#  PROGRESS PAGE
# ─────────────────────────────────────────────
@student_bp.route('/progress')
@login_required
def progress():
    if current_user.role != 'student':
        return redirect(url_for('index'))

    student = get_student()
    results = Result.query.filter_by(student_id=student.id).order_by(Result.completed_at.asc()).all()

    all_results_data = [
        {
            'date':    r.completed_at.strftime('%Y-%m-%d'),
            'score':   r.score_percent,
            'subject': r.quiz.subject,
            'title':   r.quiz.title,
        }
        for r in results
    ]

    weak_subjects = detect_weak_topics(student, results)
    improvement_tips = generate_improvement_tips(weak_subjects, student.avg_score)

    return render_template(
        'student/progress.html',
        student          = student,
        results          = results,
        all_results_data = json.dumps(all_results_data),
        weak_subjects    = weak_subjects,
        tips             = improvement_tips,
    )
