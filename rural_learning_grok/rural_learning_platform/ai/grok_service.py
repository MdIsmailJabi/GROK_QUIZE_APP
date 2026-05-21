"""
================================================================================
  ai/grok_service.py — xAI Grok API Integration
  Endpoint:  https://api.x.ai/v1/responses
  Model:     grok-4-0709 (grok-4.20-reasoning)
  Security:  API key loaded from .env — NEVER hardcoded

  Functions:
    ask_grok(prompt)              → General AI tutor chat
    generate_quiz(topic, grade, n)→ Auto-generate MCQ questions
    explain_answer(q, correct, wrong) → Wrong answer explanation
    study_plan(subject, score)    → 7-day improvement plan
    translate_text(text, lang)    → Hindi / Kannada / English
    motivate_student(score, name) → Encouragement message
    analyze_student(data)         → Deep performance analysis
================================================================================
"""

import os
import json
import time
import logging
import hashlib
from datetime import datetime
from functools import wraps

import requests
from dotenv import load_dotenv
from cachetools import TTLCache

# ── Load .env ─────────────────────────────────────────────────
load_dotenv()

# ── Logging Setup ─────────────────────────────────────────────
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] grok_service: %(message)s'
)

# ── Config from .env ───────────────────────────────────────────
GROK_API_KEY  = os.getenv('GROK_API_KEY', '')
GROK_MODEL    = os.getenv('GROK_MODEL', 'grok-4-0709')
GROK_API_URL  = os.getenv('GROK_API_URL', 'https://api.x.ai/v1/responses')
GROK_TIMEOUT  = int(os.getenv('GROK_TIMEOUT', 30))
GROK_MAX_TOK  = int(os.getenv('GROK_MAX_TOKENS', 1000))

# ── Response Cache (TTL = 1 hour, max 200 entries) ─────────────
_cache = TTLCache(maxsize=200, ttl=3600)

# ── Rate Limiter (simple in-memory) ───────────────────────────
_rate_store: dict = {}
RATE_LIMIT_PER_MIN = int(os.getenv('AI_RATE_LIMIT', 30))


# ══════════════════════════════════════════════════════════════
#  INTERNAL HELPERS
# ══════════════════════════════════════════════════════════════

def _cache_key(prompt: str) -> str:
    """Generate a short hash key for cache lookup."""
    return hashlib.md5(prompt.encode()).hexdigest()


def _check_rate_limit(user_id: str = 'global') -> bool:
    """Return True if request is allowed, False if rate-limited."""
    now   = time.time()
    key   = f'rl_{user_id}'
    entry = _rate_store.get(key, {'count': 0, 'reset': now + 60})
    if now > entry['reset']:
        entry = {'count': 0, 'reset': now + 60}
    if entry['count'] >= RATE_LIMIT_PER_MIN:
        return False
    entry['count'] += 1
    _rate_store[key] = entry
    return True


def _call_grok(prompt: str, system: str = '', use_cache: bool = True, user_id: str = 'global') -> dict:
    """
    Core function: Send a request to xAI Grok API.

    Uses the /v1/responses endpoint as shown in xAI console.
    Implements: caching, rate limiting, retry, error handling.

    Returns: { 'success': bool, 'text': str, 'error': str|None }
    """
    # ── API Key Check ──────────────────────────────────────────
    if not GROK_API_KEY or not GROK_API_KEY.startswith('xai-'):
        logger.error("GROK_API_KEY missing or invalid in .env")
        return _fallback("API key not configured. Please set GROK_API_KEY in .env")

    # ── Rate Limit Check ───────────────────────────────────────
    if not _check_rate_limit(user_id):
        logger.warning(f"Rate limit hit for user: {user_id}")
        return _fallback("Too many requests. Please wait a moment.")

    # ── Cache Check ────────────────────────────────────────────
    full_prompt = f"{system}\n{prompt}".strip()
    cache_key   = _cache_key(full_prompt)
    if use_cache and cache_key in _cache:
        logger.info(f"Cache HIT for prompt hash: {cache_key[:8]}")
        return {'success': True, 'text': _cache[cache_key], 'cached': True, 'error': None}

    # ── Build Request ──────────────────────────────────────────
    headers = {
        'Content-Type':  'application/json',
        'Authorization': f'Bearer {GROK_API_KEY}',
    }

    # xAI /v1/responses payload (as shown in console screenshot)
    payload = {
        'model': GROK_MODEL,
        'input': full_prompt,
    }

    # ── Send with Retry (up to 2 retries) ─────────────────────
    max_retries = 2
    for attempt in range(max_retries + 1):
        try:
            logger.info(f"Grok API call attempt {attempt+1} | model: {GROK_MODEL}")
            response = requests.post(
                GROK_API_URL,
                headers=headers,
                json=payload,
                timeout=GROK_TIMEOUT
            )
            response.raise_for_status()
            data = response.json()

            # ── Parse xAI /v1/responses format ────────────────
            # Response structure: { output: [ { content: [ { text: "..." } ] } ] }
            text = _extract_text(data)
            if not text:
                raise ValueError("Empty response from Grok API")

            # Store in cache
            if use_cache:
                _cache[cache_key] = text

            logger.info(f"✅ Grok API success | {len(text)} chars returned")
            return {'success': True, 'text': text, 'cached': False, 'error': None}

        except requests.exceptions.Timeout:
            logger.warning(f"Grok API timeout (attempt {attempt+1})")
            if attempt < max_retries:
                time.sleep(1.5 * (attempt + 1))  # Exponential backoff

        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response else 0
            logger.error(f"Grok HTTP error {status}: {e}")
            if status == 401:
                return _fallback("Invalid API key. Check GROK_API_KEY in .env")
            if status == 429:
                return _fallback("Grok API quota exceeded. Try again later.")
            if status == 403:
                return _fallback("API access denied. Check your xAI account allowlist.")
            break

        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to api.x.ai — check internet connection")
            if attempt < max_retries:
                time.sleep(2)

        except (json.JSONDecodeError, ValueError, KeyError) as e:
            logger.error(f"Grok response parsing error: {e}")
            break

        except Exception as e:
            logger.error(f"Unexpected Grok error: {e}")
            break

    return _fallback("AI service temporarily unavailable. Please try again shortly.")


def _extract_text(data: dict) -> str:
    """
    Parse text from xAI /v1/responses API response.
    Handles both the responses format and chat/completions format.
    """
    try:
        # Format 1: /v1/responses → { output: [{ content: [{ text: "..." }] }] }
        if 'output' in data:
            for item in data.get('output', []):
                for content in item.get('content', []):
                    if content.get('type') == 'output_text':
                        return content.get('text', '').strip()
                    if 'text' in content:
                        return content['text'].strip()

        # Format 2: /v1/chat/completions → { choices: [{ message: { content: "..." } }] }
        if 'choices' in data:
            return data['choices'][0]['message']['content'].strip()

        # Format 3: Direct text field
        if 'text' in data:
            return data['text'].strip()

        # Format 4: content field
        if 'content' in data:
            content = data['content']
            if isinstance(content, list):
                return content[0].get('text', '').strip()
            return str(content).strip()

    except (KeyError, IndexError, TypeError):
        pass
    return ''


def _fallback(message: str) -> dict:
    """Return a graceful fallback response without crashing the app."""
    return {
        'success': False,
        'text':    message,
        'cached':  False,
        'error':   message,
    }


# ══════════════════════════════════════════════════════════════
#  PUBLIC API FUNCTIONS
# ══════════════════════════════════════════════════════════════

def ask_grok(prompt: str, user_id: str = 'global') -> dict:
    """
    AI Tutor Chatbot — Student asks any academic doubt.

    Example:
        ask_grok("Explain photosynthesis in simple words for Class 7")

    Returns dict: { success, text, cached, error }
    """
    system = """You are a friendly, encouraging AI tutor for rural Indian students (Class 6 to 12).
Your name is Vidya — an AI tutor who cares deeply about rural students.

Rules:
- Use VERY simple, clear English that Class 6 students can understand
- Give short answers (max 150 words unless asked for more)
- Use emojis to make it engaging 📚✨
- Always relate examples to rural Indian daily life (farming, nature, village)
- End every answer with one encouraging sentence
- If asked in Hindi/Kannada, reply in that language
- Never give wrong information
- For Math: show step-by-step working
- For Science: use simple real-world examples"""

    full_prompt = f"{system}\n\nStudent Question: {prompt}"
    return _call_grok(full_prompt, use_cache=True, user_id=user_id)


def generate_quiz(topic: str, grade: str, count: int = 5, language: str = 'English') -> dict:
    """
    Auto Quiz Generator — Teacher inputs topic, Grok generates MCQs.

    Example:
        generate_quiz("Photosynthesis", "7", 5, "English")

    Returns dict with 'questions' list on success.
    """
    count = min(max(int(count), 1), 15)  # Clamp between 1 and 15

    prompt = f"""Generate exactly {count} multiple choice questions for the following:

Topic: {topic}
Class/Grade: {grade}
Language: {language}
Curriculum: Indian CBSE/State Board

STRICT OUTPUT FORMAT — Return ONLY valid JSON, no extra text:
{{
  "questions": [
    {{
      "question": "Question text here?",
      "option_a": "First option",
      "option_b": "Second option",
      "option_c": "Third option",
      "option_d": "Fourth option",
      "correct": "A",
      "explanation": "Brief explanation why this is correct (1-2 sentences)",
      "difficulty": "easy"
    }}
  ]
}}

Rules:
- Make questions age-appropriate for Class {grade} students in India
- One clearly correct answer, three plausible distractors
- Vary difficulty: mix easy, medium, hard
- Explanations must be simple and educational
- correct field must be exactly A, B, C, or D
- Return ONLY the JSON object, no markdown, no extra text"""

    result = _call_grok(prompt, use_cache=False, user_id='teacher')

    if result['success']:
        try:
            # Clean up response — remove markdown code blocks if present
            raw = result['text'].strip()
            if raw.startswith('```'):
                raw = raw.split('```')[1]
                if raw.startswith('json'):
                    raw = raw[4:]
            raw = raw.strip()

            parsed = json.loads(raw)
            questions = parsed.get('questions', [])
            if not questions:
                raise ValueError("No questions in response")

            return {
                'success':   True,
                'questions': questions,
                'count':     len(questions),
                'topic':     topic,
                'grade':     grade,
                'error':     None,
            }
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            logger.error(f"Quiz parse error: {e}\nRaw: {result['text'][:200]}")
            return {
                'success':   False,
                'questions': [],
                'error':     f"Could not parse quiz questions. Try again.",
            }

    return {'success': False, 'questions': [], 'error': result['error']}


def explain_answer(question: str, correct_answer: str, student_answer: str = '', subject: str = '') -> dict:
    """
    Wrong Answer Explainer — Shows student why their answer was wrong.

    Example:
        explain_answer(
            "What is the capital of Karnataka?",
            "Bengaluru",
            student_answer="Mysuru"
        )

    Returns dict: { success, text, error }
    """
    prompt = f"""A rural Indian student answered a quiz question incorrectly.

Question: {question}
Correct Answer: {correct_answer}
Student's Wrong Answer: {student_answer or "Not provided"}
Subject: {subject or "General"}

Explain to the student:
1. ✅ Why "{correct_answer}" is correct (2-3 sentences, very simple)
2. 💡 The core concept behind this answer (1-2 sentences)
3. 🧠 A simple trick to remember this in future (1 sentence)
4. 💪 One encouraging line to keep them motivated

Keep total response under 120 words. Use simple English. Use emojis.
Relate examples to rural Indian village life where possible."""

    return _call_grok(prompt, use_cache=True, user_id='student')


def study_plan(subject: str, score: float, grade: str = '8', name: str = 'Student') -> dict:
    """
    Personalized 7-Day Study Plan based on student's score.

    Example:
        study_plan("Mathematics", 42.5, grade="8", name="Priya")

    Returns dict: { success, text, plan_days, error }
    """
    if score >= 80:
        level = "advanced — they are doing well but want to master the subject"
    elif score >= 60:
        level = "intermediate — they understand basics but need improvement"
    elif score >= 40:
        level = "beginner-intermediate — they have significant gaps to fill"
    else:
        level = "beginner — they need foundational help from basics"

    prompt = f"""Create a motivating 7-day study improvement plan for a rural Indian student.

Student Name: {name}
Subject: {subject}
Current Score: {score}%
Class: Grade {grade}
Level: {level}

Create a structured 7-day plan with:
- Day 1 to Day 7 specific tasks
- Each day: what to study, how long (in minutes), what activity
- Include: reading, practice problems, revision, mock test
- Keep tasks simple and achievable for a village student
- Mention free resources like NCERT, Diksha app, YouTube

Format exactly like this:
📅 Day 1 — [Topic]: [Task] (Time: XX min)
📅 Day 2 — [Topic]: [Task] (Time: XX min)
...
📅 Day 7 — [Topic]: [Task] (Time: XX min)

🎯 Goal: What score they should aim for after 7 days
💡 Pro Tip: One powerful study tip

Keep total under 200 words. Be encouraging and realistic."""

    result = _call_grok(prompt, use_cache=True, user_id='student')
    if result['success']:
        # Parse days for structured display
        lines = result['text'].split('\n')
        plan_days = [l.strip() for l in lines if l.strip().startswith('📅')]
        result['plan_days'] = plan_days
    return result


def translate_text(text: str, target_language: str, context: str = 'education') -> dict:
    """
    Translate educational content to Hindi, Kannada, or English.

    Example:
        translate_text("What is photosynthesis?", "Hindi")

    Returns dict: { success, text, language, error }
    """
    lang_map = {
        'hi': 'Hindi (Devanagari script)',
        'kn': 'Kannada (ಕನ್ನಡ script)',
        'en': 'English',
        'hindi':   'Hindi (Devanagari script)',
        'kannada': 'Kannada (ಕನ್ನಡ script)',
        'english': 'English',
    }
    target = lang_map.get(target_language.lower(), f'{target_language}')

    prompt = f"""Translate the following educational text to {target}.

Text to translate:
{text}

Rules:
- Translate accurately while keeping it simple and student-friendly
- Maintain educational tone appropriate for school students in India
- Keep technical/scientific terms in their standard form
- Return ONLY the translated text, nothing else"""

    result = _call_grok(prompt, use_cache=True, user_id='translate')
    result['language'] = target
    return result


def motivate_student(score: float, name: str = 'Student', subject: str = '') -> dict:
    """
    Motivational message for low-scoring students.

    Example:
        motivate_student(35.0, name="Rahul", subject="Math")

    Returns dict: { success, text, error }
    """
    if score >= 80:
        tone = "celebrating their excellent performance"
    elif score >= 60:
        tone = "encouraging them to push harder toward excellence"
    elif score >= 40:
        tone = "gently motivating them — they are trying but need confidence"
    else:
        tone = "warmly encouraging a struggling student — they need hope and direction"

    prompt = f"""Write a short, warm, motivating message for a rural Indian school student.

Student Name: {name}
Score: {score}%
Subject: {subject or 'their quiz'}
Tone: {tone}

Write a message that:
- Addresses them by name
- Acknowledges their current score without being harsh
- Gives 2-3 specific, actionable steps to improve
- References something relatable to rural Indian life (nature, farming, village)
- Ends with a powerful, short motivational quote (Indian origin preferred)
- Total length: 80-100 words
- Use 1-2 emojis max
- Sound like a caring teacher from their village"""

    return _call_grok(prompt, use_cache=False, user_id='student')


def analyze_student_performance(student_data: dict) -> dict:
    """
    Deep AI analysis of student's overall performance.

    Example:
        analyze_student_performance({
            'name': 'Priya',
            'grade': '8',
            'avg_score': 58.3,
            'weak_subjects': {'Math': 42, 'English': 55},
            'strong_subjects': {'Science': 78, 'Digital': 82},
            'total_quizzes': 12,
            'streak': 5
        })

    Returns dict: { success, text, insights, error }
    """
    weak  = ', '.join([f"{s} ({v}%)" for s, v in student_data.get('weak_subjects', {}).items()])
    strong = ', '.join([f"{s} ({v}%)" for s, v in student_data.get('strong_subjects', {}).items()])

    prompt = f"""Analyze this rural Indian student's academic performance and give insights.

Student: {student_data.get('name', 'Student')}
Grade: {student_data.get('grade', '8')}
Average Score: {student_data.get('avg_score', 0)}%
Total Quizzes Taken: {student_data.get('total_quizzes', 0)}
Current Streak: {student_data.get('streak', 0)} days
Weak Subjects: {weak or 'None identified yet'}
Strong Subjects: {strong or 'None identified yet'}

Provide:
1. 📊 Quick Assessment (2 sentences): What this profile shows
2. 💪 Strengths to celebrate (1-2 points)
3. ⚠️ Priority areas to fix (top 2 subjects with specific advice)
4. 🎯 Realistic 30-day goal with target score
5. 📱 Free resource recommendation (NCERT, Diksha, YouTube channel)

Keep total under 180 words. Be specific, warm, and actionable."""

    result = _call_grok(prompt, use_cache=True, user_id='analysis')
    return result


# ══════════════════════════════════════════════════════════════
#  HEALTH CHECK
# ══════════════════════════════════════════════════════════════

def check_grok_health() -> dict:
    """Quick health check — returns status without caching."""
    if not GROK_API_KEY or not GROK_API_KEY.startswith('xai-'):
        return {
            'status':  'not_configured',
            'message': 'GROK_API_KEY not set in .env',
            'model':   GROK_MODEL,
        }

    result = _call_grok(
        "Reply with exactly: OK",
        use_cache=False,
        user_id='health'
    )
    return {
        'status':  'ok' if result['success'] else 'error',
        'message': result['text'],
        'model':   GROK_MODEL,
        'api_url': GROK_API_URL,
    }
