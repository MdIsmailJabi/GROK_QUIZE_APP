"""
================================================================================
  RURAL INDIA INTELLIGENT LEARNING PLATFORM
  app.py — Main Flask Application Entry Point
  Author: Final Year Project | Empowering Rural India Through AI
================================================================================
"""

from flask import Flask, redirect, url_for
from flask_login import LoginManager
from models import db, User
from routes.auth_routes import auth_bp
from routes.student_routes import student_bp
from routes.teacher_routes import teacher_bp
from routes.admin_routes import admin_bp
from routes.quiz_routes import quiz_bp
from routes.api_routes import api_bp
import os
from dotenv import load_dotenv

# Load .env FIRST — before anything else reads environment variables
load_dotenv()

# ─────────────────────────────────────────────
#  Application Factory
# ─────────────────────────────────────────────
def create_app():
    app = Flask(__name__)

    # ── Configuration ──────────────────────────
    app.config['SECRET_KEY'] = 'rural-india-edu-secret-2024'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///rural_learning.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['WTF_CSRF_ENABLED'] = False  # For demo; enable in production

    # ── Extensions ─────────────────────────────
    db.init_app(app)

    login_manager = LoginManager(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '🔒 Please login to access this page.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ── Blueprints ──────────────────────────────
    app.register_blueprint(auth_bp,    url_prefix='/auth')
    app.register_blueprint(student_bp, url_prefix='/student')
    app.register_blueprint(teacher_bp, url_prefix='/teacher')
    app.register_blueprint(admin_bp,   url_prefix='/admin')
    app.register_blueprint(quiz_bp,    url_prefix='/quiz')
    app.register_blueprint(api_bp,     url_prefix='/api')

    # ── Root Route ─────────────────────────────
    @app.route('/')
    def index():
        from flask import render_template
        return render_template('landing.html')

    # ── Database Init ───────────────────────────
    with app.app_context():
        db.create_all()
        from data.seed_data import seed_database
        seed_database()

    return app


# ─────────────────────────────────────────────
#  Run
# ─────────────────────────────────────────────
if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
