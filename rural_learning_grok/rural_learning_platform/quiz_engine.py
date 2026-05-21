"""
================================================================================
  quiz_engine.py — Quiz Processing, Scoring & Adaptive Logic
================================================================================
"""

import json
from models import db, Result, Student, Quiz, Question, StudentBadge, Badge, Leaderboard
from ai.recommendation_engine import (
    calculate_rewards, check_badge_eligibility, get_next_difficulty
)
from datetime import datetime, date


# ─────────────────────────────────────────────
#  SCORE A COMPLETED QUIZ
# ─────────────────────────────────────────────
def score_quiz(student_id, quiz_id, answers_dict, time_taken):
    """
    Score a submitted quiz and persist the result.

    Args:
        student_id: int
        quiz_id:    int
        answers_dict: dict { question_id (str): chosen_option (str) }
        time_taken: int (seconds)

    Returns: dict with scoring details
    """
    quiz     = Quiz.query.get(quiz_id)
    student  = Student.query.get(student_id)

    if not quiz or not student:
        return {'error': 'Invalid quiz or student'}

    questions    = quiz.questions
    total_points = sum(q.points for q in questions)
    earned_points = 0
    question_details = []

    # Grade each answer
    for q in questions:
        chosen  = answers_dict.get(str(q.id), '').upper()
        correct = q.correct_ans.upper()
        is_correct = (chosen == correct)

        if is_correct:
            earned_points += q.points

        question_details.append({
            'id':          q.id,
            'text':        q.text,
            'chosen':      chosen,
            'correct':     correct,
            'is_correct':  is_correct,
            'explanation': q.explanation or '',
            'topic':       q.topic or quiz.subject,
        })

    # Calculate percentage
    score_pct = round((earned_points / total_points * 100) if total_points > 0 else 0, 1)

    # Persist result
    result = Result(
        student_id    = student_id,
        quiz_id       = quiz_id,
        score         = earned_points,
        max_score     = total_points,
        score_percent = score_pct,
        time_taken    = time_taken,
        answers_json  = json.dumps(answers_dict),
        completed_at  = datetime.utcnow()
    )
    db.session.add(result)

    # ── Gamification Rewards ──────────────────
    rewards = calculate_rewards(score_pct, time_taken, quiz.difficulty)
    student.coins += rewards['coins']
    student.xp    += rewards['xp']

    # Level up every 500 XP
    student.level = max(1, student.xp // 500 + 1)

    # Streak tracking
    today = date.today()
    if student.last_quiz_date == today:
        pass  # Already counted today
    elif student.last_quiz_date and (today - student.last_quiz_date).days == 1:
        student.streak += 1   # Consecutive day
    else:
        student.streak = 1    # Reset streak

    student.last_quiz_date = today

    # ── Badge Awards ─────────────────────────
    all_results = Result.query.filter_by(student_id=student_id).all()
    earned_badge_names = check_badge_eligibility(student, all_results)

    existing_badge_names = {sb.badge.name for sb in student.badges}
    newly_awarded = []

    for badge_name in earned_badge_names:
        if badge_name not in existing_badge_names:
            badge = Badge.query.filter_by(name=badge_name).first()
            if badge:
                sb = StudentBadge(student_id=student_id, badge_id=badge.id)
                db.session.add(sb)
                student.coins += badge.coin_reward
                student.xp    += badge.xp_reward
                newly_awarded.append(badge_name)

    # ── Update Leaderboard ────────────────────
    _update_leaderboard(student)

    db.session.commit()

    # ── Determine Next Quiz Difficulty ────────
    recent_scores = [r.score_percent for r in all_results[-5:]]
    next_diff = get_next_difficulty(recent_scores)

    return {
        'score':            earned_points,
        'max_score':        total_points,
        'score_percent':    score_pct,
        'time_taken':       time_taken,
        'question_details': question_details,
        'coins_earned':     rewards['coins'],
        'xp_earned':        rewards['xp'],
        'badges_awarded':   newly_awarded,
        'next_difficulty':  next_diff,
        'quiz_subject':     quiz.subject,
        'quiz_title':       quiz.title,
    }


def _update_leaderboard(student):
    """Update or insert leaderboard entry for the student."""
    entry = Leaderboard.query.filter_by(student_id=student.id).first()
    if not entry:
        # Determine village from school
        village_id = None
        if student.school and student.school.village_id:
            village_id = student.school.village_id

        entry = Leaderboard(
            student_id  = student.id,
            village_id  = village_id,
            total_xp    = student.xp,
            total_coins = student.coins,
        )
        db.session.add(entry)
    else:
        entry.total_xp    = student.xp
        entry.total_coins = student.coins
        entry.updated_at  = datetime.utcnow()


# ─────────────────────────────────────────────
#  GET ADAPTIVE QUIZ FOR STUDENT
# ─────────────────────────────────────────────
def get_adaptive_quiz(student, subject=None):
    """
    Select the most appropriate quiz for a student based on their
    performance history and adaptive difficulty logic.

    Returns: Quiz object or None
    """
    results = student.results

    # Get recent scores for difficulty calculation
    recent_scores = [r.score_percent for r in results[-5:]] if results else []
    difficulty = get_next_difficulty(recent_scores)

    # Recently attempted quiz IDs
    recent_quiz_ids = {r.quiz_id for r in results[-10:]}

    # Build query
    query = Quiz.query.filter_by(
        difficulty = difficulty,
        is_active  = True,
        grade      = student.grade
    )

    if subject:
        query = query.filter_by(subject=subject)

    # Prefer unattempted quizzes
    quizzes = query.all()
    unattempted = [q for q in quizzes if q.id not in recent_quiz_ids]

    if unattempted:
        return unattempted[0]
    elif quizzes:
        return quizzes[0]
    else:
        # Fallback: any quiz
        return Quiz.query.filter_by(is_active=True).first()


# ─────────────────────────────────────────────
#  FORMAT TIME
# ─────────────────────────────────────────────
def format_time(seconds):
    """Convert seconds to MM:SS format."""
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"
