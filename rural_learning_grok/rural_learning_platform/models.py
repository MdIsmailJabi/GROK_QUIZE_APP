"""
================================================================================
  models.py — All SQLAlchemy Database Models
  Tables: User, Student, Teacher, Admin, School, Village,
          Quiz, Question, Answer, Result, Badge, Leaderboard,
          Recommendation, Feedback
================================================================================
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


# ═══════════════════════════════════════════════════
#  USER (Base — All roles inherit from this)
# ═══════════════════════════════════════════════════
class User(db.Model, UserMixin):
    __tablename__ = 'users'

    id           = db.Column(db.Integer, primary_key=True)
    name         = db.Column(db.String(100), nullable=False)
    email        = db.Column(db.String(120), unique=True, nullable=False)
    password     = db.Column(db.String(200), nullable=False)
    role         = db.Column(db.String(20), default='student')   # student | teacher | admin
    language     = db.Column(db.String(10), default='en')        # en | hi | kn
    is_active    = db.Column(db.Boolean, default=True)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    last_login   = db.Column(db.DateTime, nullable=True)

    # Relationships
    student_profile = db.relationship('Student', backref='user', uselist=False, cascade='all, delete')
    teacher_profile = db.relationship('Teacher', backref='user', uselist=False, cascade='all, delete')

    def __repr__(self):
        return f'<User {self.name} [{self.role}]>'


# ═══════════════════════════════════════════════════
#  VILLAGE
# ═══════════════════════════════════════════════════
class Village(db.Model):
    __tablename__ = 'villages'

    id        = db.Column(db.Integer, primary_key=True)
    name      = db.Column(db.String(100), nullable=False)
    district  = db.Column(db.String(100), nullable=False)
    state     = db.Column(db.String(100), default='Karnataka')
    pin_code  = db.Column(db.String(10), nullable=True)

    schools   = db.relationship('School', backref='village', lazy=True)

    def __repr__(self):
        return f'<Village {self.name}, {self.district}>'


# ═══════════════════════════════════════════════════
#  SCHOOL
# ═══════════════════════════════════════════════════
class School(db.Model):
    __tablename__ = 'schools'

    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(150), nullable=False)
    village_id = db.Column(db.Integer, db.ForeignKey('villages.id'), nullable=True)
    medium     = db.Column(db.String(50), default='Kannada')   # Kannada | English | Hindi

    students   = db.relationship('Student', backref='school', lazy=True)
    teachers   = db.relationship('Teacher', backref='school', lazy=True)

    def __repr__(self):
        return f'<School {self.name}>'


# ═══════════════════════════════════════════════════
#  STUDENT
# ═══════════════════════════════════════════════════
class Student(db.Model):
    __tablename__ = 'students'

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    school_id  = db.Column(db.Integer, db.ForeignKey('schools.id'), nullable=True)
    grade      = db.Column(db.String(10), default='6')
    coins      = db.Column(db.Integer, default=0)
    level      = db.Column(db.Integer, default=1)
    xp         = db.Column(db.Integer, default=0)
    streak     = db.Column(db.Integer, default=0)  # Daily login streak
    last_quiz_date = db.Column(db.Date, nullable=True)

    # Relationships
    results        = db.relationship('Result', backref='student', lazy=True, cascade='all, delete')
    badges         = db.relationship('StudentBadge', backref='student', lazy=True, cascade='all, delete')
    recommendations = db.relationship('Recommendation', backref='student', lazy=True, cascade='all, delete')

    @property
    def avg_score(self):
        """Calculate average score across all quizzes."""
        if not self.results:
            return 0
        total = sum(r.score_percent for r in self.results)
        return round(total / len(self.results), 1)

    @property
    def total_quizzes(self):
        return len(self.results)

    def __repr__(self):
        return f'<Student {self.user.name} Grade {self.grade}>'


# ═══════════════════════════════════════════════════
#  TEACHER
# ═══════════════════════════════════════════════════
class Teacher(db.Model):
    __tablename__ = 'teachers'

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    school_id  = db.Column(db.Integer, db.ForeignKey('schools.id'), nullable=True)
    subject    = db.Column(db.String(100), default='General')
    verified   = db.Column(db.Boolean, default=False)

    quizzes    = db.relationship('Quiz', backref='teacher', lazy=True)

    def __repr__(self):
        return f'<Teacher {self.user.name}>'


# ═══════════════════════════════════════════════════
#  QUIZ
# ═══════════════════════════════════════════════════
class Quiz(db.Model):
    __tablename__ = 'quizzes'

    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    subject     = db.Column(db.String(100), nullable=False)  # Math | Science | English | Reasoning | Digital
    difficulty  = db.Column(db.String(20), default='easy')   # easy | medium | hard
    grade       = db.Column(db.String(10), default='6')
    language    = db.Column(db.String(10), default='en')
    teacher_id  = db.Column(db.Integer, db.ForeignKey('teachers.id'), nullable=True)
    time_limit  = db.Column(db.Integer, default=600)   # seconds (10 min)
    is_active   = db.Column(db.Boolean, default=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    questions   = db.relationship('Question', backref='quiz', lazy=True, cascade='all, delete')
    results     = db.relationship('Result', backref='quiz', lazy=True, cascade='all, delete')

    def __repr__(self):
        return f'<Quiz {self.title} [{self.difficulty}]>'


# ═══════════════════════════════════════════════════
#  QUESTION
# ═══════════════════════════════════════════════════
class Question(db.Model):
    __tablename__ = 'questions'

    id           = db.Column(db.Integer, primary_key=True)
    quiz_id      = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)
    text         = db.Column(db.Text, nullable=False)
    option_a     = db.Column(db.String(300), nullable=False)
    option_b     = db.Column(db.String(300), nullable=False)
    option_c     = db.Column(db.String(300), nullable=False)
    option_d     = db.Column(db.String(300), nullable=False)
    correct_ans  = db.Column(db.String(1), nullable=False)   # A | B | C | D
    explanation  = db.Column(db.Text, nullable=True)
    topic        = db.Column(db.String(100), nullable=True)  # Sub-topic within subject
    points       = db.Column(db.Integer, default=10)

    def __repr__(self):
        return f'<Question {self.id}: {self.text[:50]}>'


# ═══════════════════════════════════════════════════
#  RESULT (Quiz Attempt)
# ═══════════════════════════════════════════════════
class Result(db.Model):
    __tablename__ = 'results'

    id            = db.Column(db.Integer, primary_key=True)
    student_id    = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    quiz_id       = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False)
    score         = db.Column(db.Integer, default=0)          # Raw score (points earned)
    max_score     = db.Column(db.Integer, default=100)        # Max possible points
    score_percent = db.Column(db.Float, default=0.0)          # Percentage
    time_taken    = db.Column(db.Integer, default=0)          # Seconds
    answers_json  = db.Column(db.Text, nullable=True)         # JSON: {q_id: chosen_option}
    completed_at  = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Result Student:{self.student_id} Quiz:{self.quiz_id} Score:{self.score_percent}%>'


# ═══════════════════════════════════════════════════
#  BADGE
# ═══════════════════════════════════════════════════
class Badge(db.Model):
    __tablename__ = 'badges'

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300), nullable=True)
    icon        = db.Column(db.String(50), default='🏆')    # Emoji or icon class
    criteria    = db.Column(db.String(200), nullable=True)  # e.g., "score >= 90"
    xp_reward   = db.Column(db.Integer, default=50)
    coin_reward = db.Column(db.Integer, default=10)

    awarded_to  = db.relationship('StudentBadge', backref='badge', lazy=True)


class StudentBadge(db.Model):
    __tablename__ = 'student_badges'

    id          = db.Column(db.Integer, primary_key=True)
    student_id  = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    badge_id    = db.Column(db.Integer, db.ForeignKey('badges.id'), nullable=False)
    awarded_at  = db.Column(db.DateTime, default=datetime.utcnow)


# ═══════════════════════════════════════════════════
#  LEADERBOARD
# ═══════════════════════════════════════════════════
class Leaderboard(db.Model):
    __tablename__ = 'leaderboards'

    id          = db.Column(db.Integer, primary_key=True)
    student_id  = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    village_id  = db.Column(db.Integer, db.ForeignKey('villages.id'), nullable=True)
    total_xp    = db.Column(db.Integer, default=0)
    total_coins = db.Column(db.Integer, default=0)
    rank        = db.Column(db.Integer, default=0)
    week        = db.Column(db.String(20), nullable=True)   # e.g., "2024-W01"
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow)


# ═══════════════════════════════════════════════════
#  RECOMMENDATION (AI Output)
# ═══════════════════════════════════════════════════
class Recommendation(db.Model):
    __tablename__ = 'recommendations'

    id             = db.Column(db.Integer, primary_key=True)
    student_id     = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    recommended_subject = db.Column(db.String(100), nullable=True)
    recommended_quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=True)
    reason         = db.Column(db.String(300), nullable=True)
    predicted_score= db.Column(db.Float, nullable=True)
    weak_topics    = db.Column(db.Text, nullable=True)   # comma-separated
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)
    is_seen        = db.Column(db.Boolean, default=False)


# ═══════════════════════════════════════════════════
#  FEEDBACK
# ═══════════════════════════════════════════════════
class Feedback(db.Model):
    __tablename__ = 'feedback'

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    name        = db.Column(db.String(100), nullable=True)
    email       = db.Column(db.String(120), nullable=True)
    message     = db.Column(db.Text, nullable=False)
    rating      = db.Column(db.Integer, default=5)   # 1–5
    submitted_at= db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Feedback from {self.name} rating={self.rating}>'
