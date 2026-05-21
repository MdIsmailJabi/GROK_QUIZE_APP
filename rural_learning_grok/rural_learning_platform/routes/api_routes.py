"""
================================================================================
  routes/api_routes.py — REST API Endpoints (JSON)
  Updated: Integrated Grok AI endpoints alongside existing APIs
================================================================================
"""
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from models import db, Student, Quiz, Result, Leaderboard, User, Feedback, Question
from ai.recommendation_engine import detect_weak_topics, predict_next_score, generate_improvement_tips
from ai import ai_service
import json, logging

api_bp = Blueprint('api', __name__)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
#  EXISTING APIs (unchanged)
# ─────────────────────────────────────────────

@api_bp.route('/student/stats')
@login_required
def student_stats():
    student = Student.query.filter_by(user_id=current_user.id).first()
    if not student:
        return jsonify({'error': 'Not found'}), 404
    results = student.results
    weak    = detect_weak_topics(student, results)
    pred    = predict_next_score(results)
    return jsonify({
        'avg_score': student.avg_score, 'total_quizzes': student.total_quizzes,
        'coins': student.coins, 'xp': student.xp, 'level': student.level,
        'streak': student.streak, 'weak_subjects': weak, 'predicted_score': pred,
    })

@api_bp.route('/leaderboard/top')
def top_leaderboard():
    top = (db.session.query(Student, User).join(User, Student.user_id == User.id)
           .order_by(Student.xp.desc()).limit(10).all())
    return jsonify([{'name': u.name, 'xp': s.xp, 'level': s.level, 'coins': s.coins} for s, u in top])

@api_bp.route('/quizzes')
def quizzes_list():
    quizzes = Quiz.query.filter_by(is_active=True).all()
    return jsonify([{'id': q.id, 'title': q.title, 'subject': q.subject,
                     'difficulty': q.difficulty, 'grade': q.grade,
                     'questions': len(q.questions)} for q in quizzes])

@api_bp.route('/feedback', methods=['POST'])
def submit_feedback():
    data    = request.get_json() or {}
    message = data.get('message', '')
    if not message:
        return jsonify({'error': 'Message required'}), 400
    fb = Feedback(
        user_id=current_user.id if current_user.is_authenticated else None,
        name=data.get('name',''), email=data.get('email',''),
        message=message, rating=int(data.get('rating', 5)),
    )
    db.session.add(fb)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Thank you for your feedback!'})


# ═══════════════════════════════════════════════════
#  NEW GROK AI APIs
# ═══════════════════════════════════════════════════

@api_bp.route('/chat', methods=['POST'])
@login_required
def ai_chat():
    """
    POST /api/chat
    Body: { "message": "Explain photosynthesis" }
    Returns: { "reply": "...", "success": true }
    """
    data    = request.get_json() or {}
    message = data.get('message', '').strip()

    if not message:
        return jsonify({'error': 'Message is required'}), 400
    if len(message) > 500:
        return jsonify({'error': 'Message too long (max 500 chars)'}), 400

    user_id = str(current_user.id)
    result  = ai_service.tutor_chat(message, user_id=user_id)

    return jsonify({
        'success': result['success'],
        'reply':   result['text'],
        'cached':  result.get('cached', False),
    })


@api_bp.route('/generate-quiz', methods=['POST'])
@login_required
def generate_quiz_api():
    """
    POST /api/generate-quiz
    Body: { "topic": "Fractions", "grade": "6", "count": 5, "language": "English" }
    Returns: { "success": true, "questions": [...] }
    """
    if current_user.role not in ('teacher', 'admin'):
        return jsonify({'error': 'Only teachers can generate quizzes'}), 403

    data  = request.get_json() or {}
    topic = data.get('topic', '').strip()
    grade = str(data.get('grade', '8'))
    count = int(data.get('count', 5))
    lang  = data.get('language', 'English')

    if not topic:
        return jsonify({'error': 'Topic is required'}), 400

    result = ai_service.generate_quiz_ai(topic, grade, count, lang)

    if result['success']:
        return jsonify({
            'success':   True,
            'questions': result['questions'],
            'count':     result.get('count', len(result['questions'])),
            'topic':     topic,
            'grade':     grade,
        })

    return jsonify({'success': False, 'error': result.get('error', 'Generation failed')}), 500


@api_bp.route('/generate-quiz/save', methods=['POST'])
@login_required
def save_generated_quiz():
    """
    POST /api/generate-quiz/save
    Saves AI-generated questions into the database for a given quiz_id.
    Body: { "quiz_id": 5, "questions": [...] }
    """
    if current_user.role not in ('teacher', 'admin'):
        return jsonify({'error': 'Forbidden'}), 403

    data      = request.get_json() or {}
    quiz_id   = data.get('quiz_id')
    questions = data.get('questions', [])

    if not quiz_id or not questions:
        return jsonify({'error': 'quiz_id and questions required'}), 400

    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return jsonify({'error': 'Quiz not found'}), 404

    saved = 0
    for q in questions:
        try:
            question = Question(
                quiz_id     = quiz_id,
                text        = q.get('question', ''),
                option_a    = q.get('option_a', ''),
                option_b    = q.get('option_b', ''),
                option_c    = q.get('option_c', ''),
                option_d    = q.get('option_d', ''),
                correct_ans = q.get('correct', 'A').upper(),
                explanation = q.get('explanation', ''),
                topic       = q.get('topic', ''),
            )
            db.session.add(question)
            saved += 1
        except Exception as e:
            logger.error(f"Error saving question: {e}")

    db.session.commit()
    return jsonify({'success': True, 'saved': saved, 'quiz_id': quiz_id})


@api_bp.route('/explain', methods=['POST'])
@login_required
def explain_api():
    """
    POST /api/explain
    Body: { "question": "...", "correct": "Bengaluru", "student_answer": "Mysuru", "subject": "Geography" }
    Returns: { "success": true, "explanation": "..." }
    """
    data   = request.get_json() or {}
    q_text = data.get('question', '').strip()
    correct= data.get('correct', '').strip()

    if not q_text or not correct:
        return jsonify({'error': 'question and correct fields required'}), 400

    result = ai_service.explain_wrong_answer(
        question       = q_text,
        correct        = correct,
        student_answer = data.get('student_answer', ''),
        subject        = data.get('subject', ''),
    )
    return jsonify({'success': result['success'], 'explanation': result['text']})


@api_bp.route('/study-plan', methods=['POST'])
@login_required
def study_plan_api():
    """
    POST /api/study-plan
    Body: { "subject": "Math", "score": 42.5 }
    Returns: { "success": true, "plan": "...", "plan_days": [...] }
    """
    data    = request.get_json() or {}
    subject = data.get('subject', 'General').strip()
    score   = float(data.get('score', 50))
    name    = current_user.name.split()[0] if current_user.is_authenticated else 'Student'

    student = Student.query.filter_by(user_id=current_user.id).first()
    grade   = student.grade if student else '8'

    result  = ai_service.get_study_plan(subject, score, grade, name)
    return jsonify({
        'success':   result['success'],
        'plan':      result['text'],
        'plan_days': result.get('plan_days', []),
    })


@api_bp.route('/translate', methods=['POST'])
@login_required
def translate_api():
    """
    POST /api/translate
    Body: { "text": "What is photosynthesis?", "language": "hindi" }
    Returns: { "success": true, "translated": "...", "language": "Hindi" }
    """
    data = request.get_json() or {}
    text = data.get('text', '').strip()
    lang = data.get('language', 'hindi')

    if not text:
        return jsonify({'error': 'text is required'}), 400

    result = ai_service.translate(text, lang)
    return jsonify({
        'success':    result['success'],
        'translated': result['text'],
        'language':   result.get('language', lang),
    })


@api_bp.route('/motivate', methods=['POST'])
@login_required
def motivate_api():
    """
    POST /api/motivate
    Body: { "score": 35.5, "subject": "Math" }
    Returns: { "success": true, "message": "..." }
    """
    data    = request.get_json() or {}
    score   = float(data.get('score', 50))
    subject = data.get('subject', '')
    name    = current_user.name.split()[0] if current_user.is_authenticated else 'Student'

    result = ai_service.get_motivation(score, name, subject)
    return jsonify({'success': result['success'], 'message': result['text']})


@api_bp.route('/analyze', methods=['POST'])
@login_required
def analyze_api():
    """
    POST /api/analyze
    Body: {} (uses current student's data automatically)
    Returns: { "success": true, "analysis": "..." }
    """
    student = Student.query.filter_by(user_id=current_user.id).first()
    if not student:
        return jsonify({'error': 'Student profile not found'}), 404

    results = student.results
    weak    = detect_weak_topics(student, results)
    # Get strong subjects (top 2 above 70%)
    strong  = {s: v for s, v in weak.items() if v >= 70}
    weak_f  = {s: v for s, v in weak.items() if v < 60}

    student_data = {
        'name':            current_user.name,
        'grade':           student.grade,
        'avg_score':       student.avg_score,
        'total_quizzes':   student.total_quizzes,
        'streak':          student.streak,
        'weak_subjects':   weak_f,
        'strong_subjects': strong,
    }
    result = ai_service.analyze_performance(student_data)
    return jsonify({'success': result['success'], 'analysis': result['text']})


@api_bp.route('/ai-status')
def ai_status():
    """GET /api/ai-status — Returns current AI provider info"""
    status = ai_service.get_ai_status()
    return jsonify(status)


@api_bp.route('/tips/<int:student_id>')
@login_required
def get_tips(student_id):
    student = Student.query.get_or_404(student_id)
    results = student.results
    weak    = detect_weak_topics(student, results)
    tips    = generate_improvement_tips(weak, student.avg_score)
    return jsonify({'tips': tips, 'weak_subjects': weak})
