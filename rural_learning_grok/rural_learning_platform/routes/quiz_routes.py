"""
================================================================================
  routes/quiz_routes.py — Quiz Start, Submit, Results
================================================================================
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request, session, jsonify
from flask_login import login_required, current_user
from models import db, Quiz, Question, Student, Result
from quiz_engine import score_quiz, format_time
import json

quiz_bp = Blueprint('quiz', __name__)


def get_student():
    return Student.query.filter_by(user_id=current_user.id).first()


# ─────────────────────────────────────────────
#  QUIZ LIST
# ─────────────────────────────────────────────
@quiz_bp.route('/list')
@login_required
def quiz_list():
    subject    = request.args.get('subject', '')
    difficulty = request.args.get('difficulty', '')
    grade      = request.args.get('grade', '')

    query = Quiz.query.filter_by(is_active=True)
    if subject:    query = query.filter_by(subject=subject)
    if difficulty: query = query.filter_by(difficulty=difficulty)
    if grade:      query = query.filter_by(grade=grade)

    quizzes = query.order_by(Quiz.created_at.desc()).all()

    subjects     = db.session.query(Quiz.subject).distinct().all()
    difficulties = ['easy', 'medium', 'hard']
    grades       = [str(g) for g in range(6, 13)]

    # Mark attempted quizzes
    attempted_ids = set()
    if current_user.role == 'student':
        student = get_student()
        if student:
            attempted_ids = {r.quiz_id for r in student.results}

    return render_template(
        'student/quiz_list.html',
        quizzes      = quizzes,
        subjects     = [s[0] for s in subjects],
        difficulties = difficulties,
        grades       = grades,
        attempted    = attempted_ids,
        selected_sub = subject,
        selected_dif = difficulty,
        selected_grd = grade,
    )


# ─────────────────────────────────────────────
#  START QUIZ
# ─────────────────────────────────────────────
@quiz_bp.route('/start/<int:quiz_id>')
@login_required
def start_quiz(quiz_id):
    quiz      = Quiz.query.get_or_404(quiz_id)
    questions = quiz.questions

    if not questions:
        flash('⚠️ This quiz has no questions yet.', 'warning')
        return redirect(url_for('quiz.quiz_list'))

    # Store quiz start time in session
    session[f'quiz_start_{quiz_id}'] = __import__('time').time()

    return render_template(
        'student/quiz.html',
        quiz      = quiz,
        questions = questions,
        total     = len(questions),
    )


# ─────────────────────────────────────────────
#  SUBMIT QUIZ
# ─────────────────────────────────────────────
@quiz_bp.route('/submit/<int:quiz_id>', methods=['POST'])
@login_required
def submit_quiz(quiz_id):
    if current_user.role != 'student':
        return jsonify({'error': 'Only students can submit quizzes'}), 403

    student = get_student()
    if not student:
        return jsonify({'error': 'Student profile not found'}), 404

    # Calculate time taken
    import time
    start_time = session.pop(f'quiz_start_{quiz_id}', None)
    time_taken = int(time.time() - start_time) if start_time else 0

    # Parse submitted answers from form
    quiz      = Quiz.query.get_or_404(quiz_id)
    questions = quiz.questions
    answers   = {}

    for q in questions:
        chosen = request.form.get(f'q_{q.id}', '')
        answers[str(q.id)] = chosen.upper() if chosen else ''

    # Score the quiz
    result_data = score_quiz(
        student_id   = student.id,
        quiz_id      = quiz_id,
        answers_dict = answers,
        time_taken   = time_taken
    )

    # Store result data in session for results page
    session['last_result'] = result_data

    flash(f'✅ Quiz submitted! You scored {result_data["score_percent"]}%', 'success')
    return redirect(url_for('quiz.quiz_results', quiz_id=quiz_id))


# ─────────────────────────────────────────────
#  QUIZ RESULTS PAGE
# ─────────────────────────────────────────────
@quiz_bp.route('/results/<int:quiz_id>')
@login_required
def quiz_results(quiz_id):
    result_data = session.get('last_result')

    if not result_data:
        # Fetch last result from DB
        student = get_student()
        if student:
            last = Result.query.filter_by(
                student_id = student.id,
                quiz_id    = quiz_id
            ).order_by(Result.completed_at.desc()).first()

            if last:
                result_data = {
                    'score':          last.score,
                    'max_score':      last.max_score,
                    'score_percent':  last.score_percent,
                    'time_taken':     last.time_taken,
                    'question_details': [],
                    'coins_earned':   0,
                    'xp_earned':      0,
                    'badges_awarded': [],
                    'next_difficulty': 'medium',
                    'quiz_title':     last.quiz.title,
                    'quiz_subject':   last.quiz.subject,
                }

    if not result_data:
        flash('Result not found.', 'warning')
        return redirect(url_for('quiz.quiz_list'))

    quiz       = Quiz.query.get(quiz_id)
    time_str   = format_time(result_data.get('time_taken', 0))

    return render_template(
        'student/results.html',
        result     = result_data,
        quiz       = quiz,
        time_str   = time_str,
    )
