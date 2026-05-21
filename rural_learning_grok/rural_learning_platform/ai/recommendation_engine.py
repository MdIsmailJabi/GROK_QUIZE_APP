"""
================================================================================
  ai/recommendation_engine.py — AI & ML Core
  Features:
    1. Weak Topic Detection
    2. Adaptive Difficulty Selection
    3. Score Prediction (Linear Regression)
    4. Personalized Learning Path
    5. Next Quiz Recommendation
================================================================================
"""

import json
import numpy as np
from collections import defaultdict

# ─────────────────────────────────────────────
#  1. WEAK TOPIC DETECTOR
# ─────────────────────────────────────────────
def detect_weak_topics(student, results):
    """
    Analyze student's quiz results and detect subjects/topics where
    performance is consistently below 60%.

    Returns: dict { subject: avg_score, ... } sorted worst-first
    """
    subject_scores = defaultdict(list)

    for result in results:
        quiz = result.quiz
        subject_scores[quiz.subject].append(result.score_percent)

    # Calculate average per subject
    subject_avg = {}
    for subject, scores in subject_scores.items():
        subject_avg[subject] = round(sum(scores) / len(scores), 1)

    # Sort ascending (weakest first)
    sorted_subjects = dict(
        sorted(subject_avg.items(), key=lambda x: x[1])
    )
    return sorted_subjects


# ─────────────────────────────────────────────
#  2. ADAPTIVE DIFFICULTY ENGINE
# ─────────────────────────────────────────────
def get_next_difficulty(recent_scores):
    """
    Determines the next quiz difficulty based on recent performance.

    Logic:
      - avg >= 80%  → Hard
      - avg 50-79%  → Medium
      - avg < 50%   → Easy

    Args:
        recent_scores: list of float (last 5 score percentages)

    Returns: str 'easy' | 'medium' | 'hard'
    """
    if not recent_scores:
        return 'easy'

    # Weight recent scores more heavily
    weights = list(range(1, len(recent_scores) + 1))
    weighted_avg = sum(s * w for s, w in zip(recent_scores, weights)) / sum(weights)

    if weighted_avg >= 80:
        return 'hard'
    elif weighted_avg >= 50:
        return 'medium'
    else:
        return 'easy'


# ─────────────────────────────────────────────
#  3. SCORE PREDICTOR
# ─────────────────────────────────────────────
def predict_next_score(results, subject=None):
    """
    Predict the student's next score using linear trend analysis.

    Args:
        results: list of Result objects
        subject: optional filter to specific subject

    Returns: float — predicted score percentage (0–100)
    """
    filtered = [r for r in results if r.quiz.subject == subject] if subject else results

    if len(filtered) < 2:
        return None  # Not enough data

    scores = [r.score_percent for r in filtered[-10:]]   # Last 10 results
    x = np.arange(len(scores))
    y = np.array(scores)

    # Linear regression via numpy
    try:
        coeffs = np.polyfit(x, y, 1)   # [slope, intercept]
        slope, intercept = coeffs
        next_x = len(scores)
        predicted = slope * next_x + intercept
        # Clamp to 0–100
        predicted = max(0.0, min(100.0, predicted))
        return round(float(predicted), 1)
    except Exception:
        return round(float(np.mean(y)), 1)


# ─────────────────────────────────────────────
#  4. PERSONALIZED LEARNING PATH
# ─────────────────────────────────────────────
def generate_learning_path(student, results, available_quizzes):
    """
    Generate a prioritized list of quiz recommendations for the student.

    Strategy:
      1. Identify weak subjects (score < 60%)
      2. Find quizzes matching weak subject + appropriate difficulty
      3. Avoid quizzes already completed recently (last 7 days)
      4. Return top 5 recommendations

    Returns: list of Quiz objects (recommended)
    """
    from datetime import datetime, timedelta

    # Get recent results (last 7 days)
    recent_cutoff = datetime.utcnow() - timedelta(days=7)
    recent_quiz_ids = {
        r.quiz_id for r in results
        if r.completed_at and r.completed_at > recent_cutoff
    }

    # Detect weak subjects
    weak_subjects = detect_weak_topics(student, results)
    recent_scores = [r.score_percent for r in results[-5:]] if results else []
    next_difficulty = get_next_difficulty(recent_scores)

    recommendations = []

    # Priority: weak subjects first
    for subject in weak_subjects:
        subject_quizzes = [
            q for q in available_quizzes
            if q.subject == subject
            and q.id not in recent_quiz_ids
            and q.difficulty == next_difficulty
            and q.grade == student.grade
        ]
        recommendations.extend(subject_quizzes[:2])
        if len(recommendations) >= 5:
            break

    # Fill remaining slots with any appropriate difficulty quiz
    if len(recommendations) < 5:
        filler = [
            q for q in available_quizzes
            if q.id not in recent_quiz_ids
            and q.id not in [r.id for r in recommendations]
            and q.grade == student.grade
            and q.difficulty == next_difficulty
        ]
        recommendations.extend(filler[:5 - len(recommendations)])

    return recommendations[:5]


# ─────────────────────────────────────────────
#  5. IMPROVEMENT TIPS GENERATOR
# ─────────────────────────────────────────────
def generate_improvement_tips(weak_subjects, avg_score):
    """
    Generate personalized, actionable improvement tips.

    Returns: list of str (tips)
    """
    tips = []

    if avg_score < 40:
        tips.append("📚 Start with basic concepts — revise your textbook chapters first.")
        tips.append("⏰ Study at least 30 minutes daily to build strong foundations.")
    elif avg_score < 60:
        tips.append("🎯 Focus on understanding concepts, not just memorizing answers.")
        tips.append("📝 Practice with previous quiz questions to identify patterns.")
    elif avg_score < 80:
        tips.append("🚀 You're progressing well! Challenge yourself with harder quizzes.")
        tips.append("🤝 Try explaining concepts to friends — teaching improves retention.")
    else:
        tips.append("⭐ Excellent performance! Aim for the leaderboard top spot.")
        tips.append("🏆 Help classmates — peer learning strengthens your own skills.")

    # Subject-specific tips
    subject_tips = {
        'Math':      "🔢 Practice mental math daily. Work 10 problems without a calculator.",
        'Science':   "🔬 Connect science concepts to real life around you in your village.",
        'English':   "📖 Read one English paragraph daily to improve vocabulary.",
        'Reasoning': "🧩 Solve one puzzle or riddle each morning to sharpen logic.",
        'Digital':   "💻 Explore the Diksha app and NCERT digital resources daily.",
        'History':   "📜 Create timelines of historical events — visual learning helps.",
        'Geography': "🗺️ Study maps and relate geography to your own surroundings.",
    }

    for subject in list(weak_subjects.keys())[:2]:
        if subject in subject_tips:
            tips.append(subject_tips[subject])

    return tips[:5]


# ─────────────────────────────────────────────
#  6. GAMIFICATION ENGINE
# ─────────────────────────────────────────────
def calculate_rewards(score_percent, time_taken, difficulty):
    """
    Calculate coins and XP earned from a quiz attempt.

    Args:
        score_percent: float (0–100)
        time_taken: int (seconds)
        difficulty: str (easy|medium|hard)

    Returns: dict { coins, xp, badges_earned }
    """
    difficulty_multiplier = {'easy': 1.0, 'medium': 1.5, 'hard': 2.0}
    mult = difficulty_multiplier.get(difficulty, 1.0)

    # Base rewards
    base_coins = int((score_percent / 100) * 20 * mult)
    base_xp    = int((score_percent / 100) * 50 * mult)

    # Speed bonus (completed in under 5 min)
    speed_bonus = 5 if time_taken < 300 else 0

    # Perfect score bonus
    perfect_bonus = 20 if score_percent == 100 else 0

    return {
        'coins': base_coins + speed_bonus + perfect_bonus,
        'xp':    base_xp + (speed_bonus * 2) + (perfect_bonus * 2),
    }


def check_badge_eligibility(student, results):
    """
    Check if the student has earned any new badges.

    Returns: list of badge_names earned
    """
    earned = []
    total = len(results)
    avg   = student.avg_score

    if total >= 1:
        earned.append('First Step')          # Completed first quiz
    if total >= 10:
        earned.append('Quiz Explorer')       # Completed 10 quizzes
    if total >= 25:
        earned.append('Quiz Champion')       # Completed 25 quizzes
    if avg >= 90:
        earned.append('Academic Star')       # Average > 90%
    if avg >= 75:
        earned.append('High Achiever')       # Average > 75%
    if student.streak >= 7:
        earned.append('Week Warrior')        # 7-day streak
    if student.streak >= 30:
        earned.append('Monthly Master')      # 30-day streak
    if any(r.score_percent == 100 for r in results):
        earned.append('Perfect Score')       # 100% on any quiz

    return earned


# ─────────────────────────────────────────────
#  7. VILLAGE-WISE PERFORMANCE ANALYTICS
# ─────────────────────────────────────────────
def village_performance_report(students_data):
    """
    Aggregate performance data by village.

    Args:
        students_data: list of (village_name, avg_score) tuples

    Returns: dict { village: avg_score }
    """
    village_scores = defaultdict(list)
    for village_name, avg_score in students_data:
        if village_name:
            village_scores[village_name].append(avg_score)

    report = {}
    for village, scores in village_scores.items():
        report[village] = round(sum(scores) / len(scores), 1)

    return dict(sorted(report.items(), key=lambda x: x[1], reverse=True))
