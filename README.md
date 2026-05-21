# GROK_QUIZE_APP
# 🌾 RuralLearn — Empowering Rural India Through Intelligent Personalized Learning

![RuralLearn Platform](https://img.shields.io/badge/Platform-Flask%20%2B%20AI-green?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10%2B-yellow?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Production%20Ready-success?style=for-the-badge)

> **Mission:** Provide inclusive, high-quality AI-powered education to rural India — from a village in Karnataka to every state across Bharat.

---

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start (Run Locally)](#quick-start)
- [Demo Accounts](#demo-accounts)
- [Database Schema](#database-schema)
- [AI Engine Details](#ai-engine)
- [API Endpoints](#api-endpoints)
- [Deployment](#deployment)
- [Viva Questions & Answers](#viva-qa)
- [Revenue Model](#revenue-model)
- [Future Roadmap](#future-roadmap)
- [Government Integration](#government-integration)

---

## 🎯 Project Overview

**RuralLearn** is an AI-powered adaptive learning and quiz platform designed specifically for rural Indian students (Class 6–12). The system personalizes the learning experience using machine learning, adapts quiz difficulty in real-time, detects weak subjects, and provides intelligent study recommendations.

### 🌟 What Makes It Special

| Feature | Description |
|---|---|
| 🤖 Adaptive AI | Quiz difficulty adjusts automatically (Easy→Medium→Hard) |
| 🔍 Weak Topic Detection | AI finds subjects where each student struggles |
| 🔮 Score Prediction | Linear regression predicts next quiz score |
| 🌐 3 Languages | English · Hindi · Kannada with one-tap toggle |
| 📱 Mobile First | Optimized for low-cost Android phones |
| 📵 Low Bandwidth | Works on 2G connections |
| 🏆 Gamification | Coins · XP · Levels · Badges · Leaderboard |
| 👩‍🏫 Teacher Tools | Dashboard · Quiz creation · Student analytics |
| 🤖 AI Chatbot | Built-in study tutor powered by Claude AI |

---

## 🚀 Quick Start (Run Locally)

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Step-by-Step Setup

```bash
# 1. Clone or extract the project
cd rural_learning_platform

# 2. Create virtual environment (recommended)
python -m venv venv

# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

### 5. Open in Browser
```
http://localhost:5000
```

✅ The database is automatically created and seeded with sample data on first run!

---

## 🔑 Demo Accounts

| Role | Email | Password |
|---|---|---|
| 🎓 Student | student@rurallearn.in | student123 |
| 👩‍🏫 Teacher | teacher@rurallearn.in | teacher123 |
| ⚙️ Admin | admin@rurallearn.in | admin123 |

---

## ✨ Key Features

### 1. 🎓 Student Features
- **Personalized Dashboard** with score trends, weak subject analysis, AI recommendations
- **Adaptive Quiz Engine** — Easy → Medium → Hard based on performance
- **Gamification** — Earn coins, XP, level up, unlock 8 different badges
- **Village Leaderboard** — Compete with classmates
- **Progress Tracker** — Visual charts of score improvement over time
- **AI Study Tips** — Personalized suggestions to improve weak areas
- **Score Prediction** — Know your expected score before taking a quiz

### 2. 👩‍🏫 Teacher Features
- **Teacher Dashboard** — Overview of quiz performance and student analytics
- **Quiz Creator** — Create quizzes with custom questions, difficulty, time limits
- **Student Monitor** — Track each student's progress, scores, and engagement
- **CSV Export** — Download student performance reports
- **School Analytics** — Subject-wise performance charts

### 3. ⚙️ Admin Features
- **User Management** — Enable/disable student and teacher accounts
- **School Management** — Add schools, assign to villages
- **Platform Analytics** — Total usage statistics
- **Feedback Review** — See user feedback and ratings

### 4. 🤖 AI Features
- **Weak Topic Detection** — Identifies subjects below 60% threshold
- **Adaptive Difficulty** — Weighted average of last 5 scores
- **Score Prediction** — Linear regression trend analysis
- **Learning Path Generation** — Prioritized quiz recommendations
- **Improvement Tips** — Personalized, subject-specific study advice
- **AI Chatbot Tutor** — Claude-powered study assistant

### 5. 🌾 Rural-Friendly Features
- Low bandwidth mode (disables animations)
- Large font mode (accessibility)
- Text-to-speech (read aloud questions)
- Mobile-responsive design
- Offline-ready quiz caching (browser)
- 3-language support (English/Hindi/Kannada)

---

## 🛠️ Tech Stack

### Backend
| Component | Technology |
|---|---|
| Web Framework | Python Flask 3.0 |
| ORM | Flask-SQLAlchemy |
| Authentication | Flask-Login + Werkzeug |
| Database | SQLite (dev) → MySQL/PostgreSQL (prod) |
| AI/ML | NumPy, scikit-learn |

### Frontend
| Component | Technology |
|---|---|
| CSS Framework | Bootstrap 5.3 |
| Charts | Chart.js 4.4 |
| Icons | Bootstrap Icons |
| Fonts | Baloo 2 + Noto Sans (Google Fonts) |
| Language | Vanilla JavaScript ES6+ |

### AI/ML
| Feature | Algorithm |
|---|---|
| Difficulty Adaptation | Weighted Moving Average |
| Score Prediction | Linear Regression (NumPy polyfit) |
| Weak Topic Detection | Subject-wise Average Aggregation |
| Learning Path | Priority Queue + Filter Logic |

---

## 📁 Project Structure

```
rural_learning_platform/
│
├── app.py                      # Flask application factory
├── models.py                   # All SQLAlchemy database models
├── quiz_engine.py              # Quiz scoring + gamification logic
├── requirements.txt            # Python dependencies
│
├── routes/
│   ├── auth_routes.py          # Login, Register, Logout
│   ├── student_routes.py       # Student dashboard, progress, leaderboard
│   ├── teacher_routes.py       # Teacher dashboard, quiz creation, analytics
│   ├── admin_routes.py         # Admin panel, user management
│   ├── quiz_routes.py          # Quiz start, submit, results
│   └── api_routes.py           # REST API endpoints (JSON)
│
├── ai/
│   └── recommendation_engine.py  # Complete AI/ML logic
│
├── data/
│   └── seed_data.py            # Sample data (villages, schools, quizzes)
│
├── static/
│   ├── css/
│   │   └── main.css            # Custom styles + dark mode + animations
│   └── js/
│       └── main.js             # Chatbot, dark mode, language, TTS
│
└── templates/
    ├── base.html               # Base layout (navbar, footer, flash)
    ├── landing.html            # Landing page with hero, stats, features
    ├── login.html              # Login form
    ├── register.html           # Registration form
    ├── student/
    │   ├── dashboard.html      # Student dashboard with charts
    │   ├── quiz.html           # Quiz taking interface with timer
    │   ├── quiz_list.html      # Browse all quizzes
    │   ├── results.html        # Detailed results with explanations
    │   ├── progress.html       # Progress charts and analysis
    │   └── leaderboard.html    # Village leaderboard
    ├── teacher/
    │   ├── dashboard.html      # Teacher overview
    │   ├── create_quiz.html    # Create new quiz
    │   ├── add_question.html   # Add MCQ questions
    │   └── analytics.html     # Student performance table + CSV export
    └── admin/
        ├── dashboard.html      # Admin stats and overview
        ├── manage_users.html   # User list with enable/disable
        └── schools.html        # School + village management
```

---

## 🗄️ Database Schema

```sql
-- Core tables
users         (id, name, email, password, role, language, is_active, created_at, last_login)
students      (id, user_id, school_id, grade, coins, level, xp, streak, last_quiz_date)
teachers      (id, user_id, school_id, subject, verified)
villages      (id, name, district, state, pin_code)
schools       (id, name, village_id, medium)

-- Content tables
quizzes       (id, title, subject, difficulty, grade, language, teacher_id, time_limit, is_active)
questions     (id, quiz_id, text, option_a, option_b, option_c, option_d, correct_ans, explanation, topic, points)

-- Performance tables
results       (id, student_id, quiz_id, score, max_score, score_percent, time_taken, answers_json, completed_at)
recommendations (id, student_id, recommended_subject, recommended_quiz_id, reason, predicted_score, weak_topics)

-- Gamification tables
badges        (id, name, description, icon, criteria, xp_reward, coin_reward)
student_badges (id, student_id, badge_id, awarded_at)
leaderboards  (id, student_id, village_id, total_xp, total_coins, rank, week, updated_at)

-- Feedback
feedback      (id, user_id, name, email, message, rating, submitted_at)
```

---

## 🤖 AI Engine

### File: `ai/recommendation_engine.py`

| Function | Description |
|---|---|
| `detect_weak_topics(student, results)` | Returns subjects sorted by lowest average score |
| `get_next_difficulty(recent_scores)` | Returns 'easy'/'medium'/'hard' using weighted average |
| `predict_next_score(results, subject)` | Linear regression on last 10 results |
| `generate_learning_path(student, results, quizzes)` | Returns top 5 quiz recommendations |
| `generate_improvement_tips(weak_subjects, avg_score)` | Returns 5 personalized study tips |
| `calculate_rewards(score_pct, time_taken, difficulty)` | Returns coins and XP earned |
| `check_badge_eligibility(student, results)` | Returns list of newly earned badge names |
| `village_performance_report(students_data)` | Aggregates performance by village |

---

## 📡 API Endpoints

| Method | URL | Description |
|---|---|---|
| GET | `/api/student/stats` | Current student stats + AI analysis |
| GET | `/api/leaderboard/top` | Top 10 students by XP |
| GET | `/api/quizzes` | List all active quizzes |
| POST | `/api/feedback` | Submit feedback |
| GET | `/api/tips/<student_id>` | AI tips for a student |

---

## 🚀 Deployment

### Option 1: PythonAnywhere (Free)
```bash
# 1. Upload project to PythonAnywhere
# 2. Create a new Web App → Flask
# 3. Set WSGI file:
import sys
sys.path.insert(0, '/home/yourusername/rural_learning_platform')
from app import create_app
application = create_app()

# 4. Install requirements in console:
pip install --user -r requirements.txt
```

### Option 2: Railway / Render (Free tier)
```bash
# Add Procfile:
echo "web: python app.py" > Procfile

# Push to GitHub, connect to Railway/Render
# Set environment variables in dashboard
```

### Option 3: Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

### Production Checklist
- [ ] Change `SECRET_KEY` to a strong random key
- [ ] Switch SQLite → PostgreSQL
- [ ] Set `DEBUG=False`
- [ ] Enable HTTPS / SSL
- [ ] Set up CORS if needed
- [ ] Configure email for password reset

---

## 🎓 Viva Questions & Answers

### Q1: What is the core idea of your project?
**A:** RuralLearn is an AI-powered adaptive learning platform for rural Indian students. It combines Flask backend, SQLAlchemy database, and a custom AI engine to personalize quiz difficulty, detect weak subjects, and recommend learning paths for each student.

### Q2: How does the AI recommendation work?
**A:** The AI engine has 5 components:
1. **Weak Topic Detection** — aggregates score percentages per subject; flags those below 60%
2. **Adaptive Difficulty** — uses weighted average of last 5 scores (recent scores weighted higher) to pick Easy/Medium/Hard
3. **Score Prediction** — applies numpy's polyfit (linear regression) on last 10 results to project next score
4. **Learning Path Generation** — filters quizzes by weak subject + appropriate difficulty + grade, avoiding recently attempted quizzes
5. **Improvement Tips** — rule-based engine that generates subject-specific actionable advice

### Q3: Why Flask over Django?
**A:** Flask is lightweight, micro-framework, easier to understand and modify. For a project of this scope, Flask provides full control without unnecessary complexity. Django would be preferred for a large enterprise-scale deployment.

### Q4: How is the adaptive difficulty implemented?
**A:** In `ai/recommendation_engine.py → get_next_difficulty()`:
- Weighted average is computed (recent scores weigh more)
- avg ≥ 80% → Hard quiz
- avg 50–79% → Medium quiz
- avg < 50% → Easy quiz

### Q5: How does gamification encourage learning?
**A:** Students earn Coins and XP for every quiz based on score, speed, and difficulty multiplier. XP accumulates to increase Level every 500 XP. 8 badges are awarded for milestones (first quiz, 10 quizzes, 100% score, streaks). Village leaderboard creates healthy competition.

### Q6: How is multilingual support implemented?
**A:** A JavaScript translations dictionary holds key strings in English, Hindi, and Kannada. `setLanguage()` applies translations to all `data-i18n` attributed elements. User preference is stored in localStorage and synced to the backend via API.

### Q7: What is the database used and why?
**A:** SQLite for development (zero configuration, file-based). The SQLAlchemy ORM makes it trivial to switch to MySQL or PostgreSQL for production — just change one line in `app.config['SQLALCHEMY_DATABASE_URI']`.

### Q8: How does the quiz timer work?
**A:** Server-side: start time is stored in Flask session when quiz begins. On submit, elapsed time is calculated. Client-side: JavaScript countdown timer gives visual feedback. If timer reaches zero, form auto-submits.

### Q9: How is authentication handled?
**A:** Flask-Login manages sessions. Werkzeug's `generate_password_hash` / `check_password_hash` handles secure password storage (pbkdf2:sha256). Role-based access control checks `current_user.role` in each route.

### Q10: How can this scale to all of India?
**A:** The modular Blueprint architecture allows adding new modules without touching existing code. Switching to PostgreSQL handles millions of records. Redis can be added for session caching. A CDN serves static files. Each state can be added as a new Village/District/School in the database.

---

## 💰 Revenue Model (Startup Potential)

| Stream | Description | Potential |
|---|---|---|
| 🏫 School Subscription | Premium teacher tools per school | ₹2,000–₹5,000/school/year |
| 📱 Premium Student | Ad-free + advanced analytics | ₹99/month per student |
| 👩‍🏫 Teacher Certification | Verified teacher badge + PDF cert | ₹499 one-time |
| 📊 Government Data | Anonymized learning analytics to EdTech ministry | ₹5L–₹50L contracts |
| 📚 Content Marketplace | Teachers sell premium quiz packs | 30% commission |
| 🏅 Corporate CSR | Infosys, TCS, HDFC sponsor villages | ₹10L–₹1Cr CSR grants |

---

## 🗺️ Future Roadmap

### Phase 1 (Current — MVP)
- ✅ Adaptive quiz engine
- ✅ AI weak topic detection
- ✅ Teacher dashboard
- ✅ Gamification
- ✅ Multilingual support

### Phase 2 (3–6 months)
- [ ] Voice-based quiz (speech recognition API)
- [ ] PDF certificate generation (reportlab)
- [ ] SMS alerts to parents (Twilio/MSG91)
- [ ] Offline PWA support (Service Workers)
- [ ] Video lesson integration (YouTube API)

### Phase 3 (6–12 months)
- [ ] Android native app (Flutter)
- [ ] AI essay/assignment grading
- [ ] Parent mobile app
- [ ] Integration with DIKSHA (GOI platform)
- [ ] District-level analytics for education department

### Phase 4 (1–2 years)
- [ ] Pan-India expansion (all 28 states)
- [ ] 15 regional language support
- [ ] Government white-labeling
- [ ] Real-time tutoring marketplace
- [ ] CBSE/State board curriculum alignment

---

## 🏛️ Government Integration Ideas

1. **PM eVIDYA** — Align quizzes with DIKSHA's curriculum
2. **SWAYAM** — Connect to free online course content
3. **National Scholarship Portal** — Reward high-scoring students
4. **NEP 2020** — Support competency-based assessment framework
5. **Smart Cities Mission** — Deploy kiosks in gram panchayat offices
6. **Digital India** — Partner with CSC (Common Service Centres) for access
7. **Samagra Shiksha** — Analytics for state education departments
8. **NMMS Scholarship** — Prepare Class 8 students for NMMS exam

---

## 🏆 Unique Features That Judges Will Love

1. **Real AI** — Not a simulated "AI" button; actual linear regression + weighted algorithms
2. **Karnataka Focus** — Village names, Kannada language, local context (Hunsur, Piriyapatna, Mysuru)
3. **AI Chatbot Tutor** — Powered by Claude API, actually works live
4. **Revenue + Government Plan** — Shows product thinking, not just coding
5. **Accessibility** — Large font, text-to-speech, low bandwidth mode (shows empathy)
6. **Complete System** — Students + Teachers + Admin + AI all working together
7. **Gamification** — Coins + XP + Levels + 8 Badges + Village Leaderboard
8. **CSV Export** — Practical teacher feature for real-world use

---

## 📊 How to Present This Project in College

### 5-Minute Demo Flow
1. **Open landing page** → Point out mission, rural India theme, stats counter animation
2. **Login as Student** → Show dashboard: AI tips, weak topics, score prediction
3. **Take a Quiz** → Show adaptive timer, options, submit
4. **Show Results** → Score, explanations, coins earned, next difficulty suggestion
5. **Login as Teacher** → Show student analytics table, quiz creation
6. **Login as Admin** → Show platform stats
7. **Show AI code** → `recommendation_engine.py` — linear regression, weighted avg
8. **End with roadmap** → Voice quiz, SMS alerts, pan-India expansion

---

## 📜 License

MIT License. Free for educational and non-commercial use.  
Built for rural India's educational future. 🇮🇳

---

*Made with ❤️ for Karnataka's Village Students*  
*Dedicated to every first-generation learner in rural India*
