"""
================================================================================
  ai/ai_service.py — Unified AI Service Router
  
  Smart router:
    → If GROK_API_KEY present and provider=grok → use Grok API
    → Else → fallback to local recommendation_engine.py

  This is the SINGLE entry point for all AI features in RuralLearn.
  Import from here, never import grok_service directly in routes.
================================================================================
"""

import os
import logging
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# ── Provider Selection ─────────────────────────────────────────
AI_PROVIDER       = os.getenv('AI_PROVIDER', 'grok').lower()
FALLBACK_ENABLED  = os.getenv('AI_FALLBACK_ENABLED', 'true').lower() == 'true'
GROK_API_KEY      = os.getenv('GROK_API_KEY', '')

_grok_available = bool(GROK_API_KEY and GROK_API_KEY.startswith('xai-'))


def _use_grok() -> bool:
    """Decide whether to use Grok API or local fallback."""
    return AI_PROVIDER == 'grok' and _grok_available


# ══════════════════════════════════════════════════════════════
#  1. TUTOR CHAT
# ══════════════════════════════════════════════════════════════

def tutor_chat(prompt: str, user_id: str = 'global') -> dict:
    """
    Student asks a doubt → Grok explains it simply.
    Falls back to a local static response if Grok unavailable.
    """
    if _use_grok():
        from ai.grok_service import ask_grok
        return ask_grok(prompt, user_id=user_id)

    # Local fallback
    return {
        'success': True,
        'text': (
            "📚 I'm your AI tutor! Right now I'm working in offline mode.\n\n"
            "For your question, I recommend:\n"
            "1. Check your NCERT textbook for this topic\n"
            "2. Search on Diksha app (free government learning app)\n"
            "3. Ask your teacher tomorrow\n\n"
            "💪 Keep asking questions — that's how great students learn!"
        ),
        'cached': False,
        'error': None,
    }


# ══════════════════════════════════════════════════════════════
#  2. QUIZ GENERATION
# ══════════════════════════════════════════════════════════════

def generate_quiz_ai(topic: str, grade: str, count: int = 5, language: str = 'English') -> dict:
    """
    Teacher requests auto-generated MCQ quiz.
    Returns structured question list.
    """
    if _use_grok():
        from ai.grok_service import generate_quiz
        return generate_quiz(topic, grade, count, language)

    # Local fallback — sample structure
    return {
        'success': False,
        'questions': [],
        'error': 'AI quiz generation requires Grok API. Please configure GROK_API_KEY in .env',
    }


# ══════════════════════════════════════════════════════════════
#  3. WRONG ANSWER EXPLANATION
# ══════════════════════════════════════════════════════════════

def explain_wrong_answer(question: str, correct: str, student_answer: str = '', subject: str = '') -> dict:
    """
    After quiz: explain why student's answer was wrong.
    """
    if _use_grok():
        from ai.grok_service import explain_answer
        return explain_answer(question, correct, student_answer, subject)

    # Local fallback
    return {
        'success': True,
        'text': (
            f"✅ The correct answer is: {correct}\n\n"
            "💡 Review this topic in your NCERT textbook.\n"
            "🧠 Try to understand the concept, not just memorize.\n"
            "💪 You'll get it right next time!"
        ),
        'cached': False,
        'error': None,
    }


# ══════════════════════════════════════════════════════════════
#  4. STUDY PLAN
# ══════════════════════════════════════════════════════════════

def get_study_plan(subject: str, score: float, grade: str = '8', name: str = 'Student') -> dict:
    """
    Generate personalized 7-day study improvement plan.
    Integrates with existing recommendation_engine for base data.
    """
    if _use_grok():
        from ai.grok_service import study_plan
        result = study_plan(subject, score, grade, name)
        if result['success']:
            return result

    # Local fallback using recommendation_engine logic
    if score >= 80:
        tips_text = (
            f"📅 Day 1-2: Practice advanced problems beyond textbook\n"
            f"📅 Day 3-4: Attempt previous year Class {grade} exam papers\n"
            f"📅 Day 5-6: Teach concepts to a classmate (best revision!)\n"
            f"📅 Day 7: Full mock test — aim for 90%+\n"
            f"🎯 Goal: Maintain above 85% and help classmates"
        )
    elif score >= 50:
        tips_text = (
            f"📅 Day 1: Re-read Chapter basics from NCERT\n"
            f"📅 Day 2-3: Solve all NCERT exercise questions\n"
            f"📅 Day 4-5: Practice 20 extra problems daily\n"
            f"📅 Day 6: Revise notes and formulas\n"
            f"📅 Day 7: Take the quiz again — aim for 70%+\n"
            f"🎯 Goal: Improve score by 15-20% in one week"
        )
    else:
        tips_text = (
            f"📅 Day 1-2: Start from Class {int(grade)-1} basics\n"
            f"📅 Day 3: Understand 3 core concepts only — quality over quantity\n"
            f"📅 Day 4-5: Practice 10 easy problems each day\n"
            f"📅 Day 6: Watch Diksha app videos on this topic\n"
            f"📅 Day 7: Retake quiz — even 10% improvement is a win!\n"
            f"🎯 Goal: Build confidence and improve by 10-15%"
        )

    return {
        'success': True,
        'text': f"📚 7-Day {subject} Improvement Plan for {name}:\n\n{tips_text}",
        'plan_days': [l for l in tips_text.split('\n') if l.startswith('📅')],
        'cached': False,
        'error': None,
    }


# ══════════════════════════════════════════════════════════════
#  5. TRANSLATION
# ══════════════════════════════════════════════════════════════

def translate(text: str, target_language: str) -> dict:
    """
    Translate educational content to Hindi/Kannada/English.
    """
    if _use_grok():
        from ai.grok_service import translate_text
        return translate_text(text, target_language)

    # Local fallback
    return {
        'success': False,
        'text': 'Translation requires Grok AI. Please configure GROK_API_KEY in .env',
        'language': target_language,
        'error': 'Grok API not configured',
    }


# ══════════════════════════════════════════════════════════════
#  6. MOTIVATIONAL MESSAGE
# ══════════════════════════════════════════════════════════════

def get_motivation(score: float, name: str = 'Student', subject: str = '') -> dict:
    """
    Generate encouraging message, especially for low-scoring students.
    """
    if _use_grok():
        from ai.grok_service import motivate_student
        return motivate_student(score, name, subject)

    # Smart local fallback
    if score >= 80:
        text = f"🌟 Excellent work, {name}! You scored {score}% — that's outstanding! Keep up this brilliant performance and you'll go far!"
    elif score >= 60:
        text = f"👍 Good effort, {name}! {score}% is solid. A little more practice and you'll be at the top. You're on the right path!"
    elif score >= 40:
        text = f"💪 Don't give up, {name}! {score}% shows you're trying. Every expert was once a beginner. Study the explanations and try again!"
    else:
        text = f"🌱 {name}, remember — even the tallest trees started as small seeds. {score}% today means there's exciting room to grow. I believe in you!"

    return {'success': True, 'text': text, 'cached': False, 'error': None}


# ══════════════════════════════════════════════════════════════
#  7. STUDENT ANALYSIS
# ══════════════════════════════════════════════════════════════

def analyze_performance(student_data: dict) -> dict:
    """
    Deep AI analysis of student performance data.
    Combines Grok AI with local recommendation_engine.
    """
    if _use_grok():
        from ai.grok_service import analyze_student_performance
        return analyze_student_performance(student_data)

    # Local fallback using existing recommendation_engine
    from ai.recommendation_engine import generate_improvement_tips, detect_weak_topics

    avg = student_data.get('avg_score', 0)
    name = student_data.get('name', 'Student')
    weak = student_data.get('weak_subjects', {})
    tips = generate_improvement_tips(weak, avg)

    text = f"📊 {name}'s Performance Analysis:\n\n"
    text += f"Average Score: {avg}% | Quizzes: {student_data.get('total_quizzes', 0)}\n\n"
    text += "📌 Improvement Tips:\n"
    for tip in tips:
        text += f"• {tip}\n"

    return {'success': True, 'text': text, 'cached': False, 'error': None}


# ══════════════════════════════════════════════════════════════
#  STATUS / HEALTH
# ══════════════════════════════════════════════════════════════

def get_ai_status() -> dict:
    """Returns the current AI provider status."""
    if _use_grok():
        from ai.grok_service import check_grok_health
        health = check_grok_health()
        return {
            'provider': 'Grok (xAI)',
            'model': os.getenv('GROK_MODEL', 'grok-4-0709'),
            'status': health.get('status', 'unknown'),
            'message': health.get('message', ''),
            'fallback_enabled': FALLBACK_ENABLED,
        }
    return {
        'provider': 'Local Fallback',
        'model': 'recommendation_engine.py',
        'status': 'ok',
        'message': 'Running on local AI. Set GROK_API_KEY to enable Grok.',
        'fallback_enabled': FALLBACK_ENABLED,
    }
