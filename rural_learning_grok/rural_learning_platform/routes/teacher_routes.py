"""
================================================================================
  routes/teacher_routes.py — Teacher Dashboard, Question Management, Analytics
================================================================================
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import db, Teacher, Quiz, Question, Student, Result, School, User
from sqlalchemy import func
import json, csv, io
from flask import make_response

teacher_bp = Blueprint('teacher', __name__)


def get_teacher():
    return Teacher.query.filter_by(user_id=current_user.id).first()


# ─────────────────────────────────────────────
#  TEACHER DASHBOARD
# ─────────────────────────────────────────────
@teacher_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'teacher':
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))

    teacher = get_teacher()
    if not teacher:
        return redirect(url_for('index'))

    # Teacher's quizzes
    quizzes = Quiz.query.filter_by(teacher_id=teacher.id).order_by(Quiz.created_at.desc()).all()

    # Students at teacher's school
    school_students = []
    if teacher.school_id:
        school_students = Student.query.filter_by(school_id=teacher.school_id).all()

    # Analytics: quiz attempt counts
    quiz_stats = []
    for quiz in quizzes:
        attempts = len(quiz.results)
        avg_score = 0
        if quiz.results:
            avg_score = round(sum(r.score_percent for r in quiz.results) / len(quiz.results), 1)
        quiz_stats.append({
            'id':        quiz.id,
            'title':     quiz.title,
            'subject':   quiz.subject,
            'difficulty':quiz.difficulty,
            'attempts':  attempts,
            'avg_score': avg_score,
        })

    # Subject performance across school
    subject_data = {}
    for student in school_students:
        for result in student.results:
            subj = result.quiz.subject
            if subj not in subject_data:
                subject_data[subj] = []
            subject_data[subj].append(result.score_percent)

    subject_avg = {s: round(sum(v)/len(v), 1) for s, v in subject_data.items()}

    return render_template(
        'teacher/dashboard.html',
        teacher       = teacher,
        quizzes       = quizzes,
        quiz_stats    = quiz_stats,
        school_students = school_students,
        subject_avg   = json.dumps(subject_avg),
        total_quizzes = len(quizzes),
        total_students= len(school_students),
    )


# ─────────────────────────────────────────────
#  CREATE QUIZ
# ─────────────────────────────────────────────
@teacher_bp.route('/quiz/create', methods=['GET', 'POST'])
@login_required
def create_quiz():
    if current_user.role != 'teacher':
        return redirect(url_for('index'))

    teacher = get_teacher()

    if request.method == 'POST':
        title      = request.form.get('title', '').strip()
        subject    = request.form.get('subject', '')
        difficulty = request.form.get('difficulty', 'easy')
        grade      = request.form.get('grade', '6')
        language   = request.form.get('language', 'en')
        time_limit = int(request.form.get('time_limit', 600))

        if not title or not subject:
            flash('⚠️ Title and subject are required.', 'warning')
            return render_template('teacher/create_quiz.html')

        quiz = Quiz(
            title      = title,
            subject    = subject,
            difficulty = difficulty,
            grade      = grade,
            language   = language,
            teacher_id = teacher.id,
            time_limit = time_limit,
        )
        db.session.add(quiz)
        db.session.commit()
        flash(f'✅ Quiz "{title}" created! Now add questions.', 'success')
        return redirect(url_for('teacher.add_question', quiz_id=quiz.id))

    return render_template('teacher/create_quiz.html')


# ─────────────────────────────────────────────
#  ADD QUESTION
# ─────────────────────────────────────────────
@teacher_bp.route('/quiz/<int:quiz_id>/add-question', methods=['GET', 'POST'])
@login_required
def add_question(quiz_id):
    if current_user.role != 'teacher':
        return redirect(url_for('index'))

    quiz = Quiz.query.get_or_404(quiz_id)

    if request.method == 'POST':
        text        = request.form.get('text', '').strip()
        option_a    = request.form.get('option_a', '').strip()
        option_b    = request.form.get('option_b', '').strip()
        option_c    = request.form.get('option_c', '').strip()
        option_d    = request.form.get('option_d', '').strip()
        correct_ans = request.form.get('correct_ans', 'A').upper()
        explanation = request.form.get('explanation', '').strip()
        topic       = request.form.get('topic', '').strip()

        if not text or not option_a or not option_b or not correct_ans:
            flash('⚠️ Question text and options A, B are required.', 'warning')
        else:
            q = Question(
                quiz_id     = quiz_id,
                text        = text,
                option_a    = option_a,
                option_b    = option_b,
                option_c    = option_c or '—',
                option_d    = option_d or '—',
                correct_ans = correct_ans,
                explanation = explanation,
                topic       = topic,
            )
            db.session.add(q)
            db.session.commit()
            flash('✅ Question added successfully!', 'success')

    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    return render_template('teacher/add_question.html', quiz=quiz, questions=questions)


# ─────────────────────────────────────────────
#  DELETE QUESTION
# ─────────────────────────────────────────────
@teacher_bp.route('/question/<int:q_id>/delete', methods=['POST'])
@login_required
def delete_question(q_id):
    if current_user.role != 'teacher':
        return redirect(url_for('index'))

    q = Question.query.get_or_404(q_id)
    quiz_id = q.quiz_id
    db.session.delete(q)
    db.session.commit()
    flash('🗑️ Question deleted.', 'info')
    return redirect(url_for('teacher.add_question', quiz_id=quiz_id))


# ─────────────────────────────────────────────
#  STUDENT ANALYTICS (for teacher)
# ─────────────────────────────────────────────
@teacher_bp.route('/analytics')
@login_required
def analytics():
    if current_user.role != 'teacher':
        return redirect(url_for('index'))

    teacher = get_teacher()
    school_students = []
    student_reports = []

    if teacher.school_id:
        school_students = Student.query.filter_by(school_id=teacher.school_id).all()
        for s in school_students:
            results = s.results
            report  = {
                'name':        s.user.name,
                'grade':       s.grade,
                'avg_score':   s.avg_score,
                'total_quizzes': len(results),
                'coins':       s.coins,
                'level':       s.level,
                'streak':      s.streak,
            }
            student_reports.append(report)

    return render_template(
        'teacher/analytics.html',
        teacher         = teacher,
        student_reports = student_reports,
        reports_json    = json.dumps(student_reports),
    )
