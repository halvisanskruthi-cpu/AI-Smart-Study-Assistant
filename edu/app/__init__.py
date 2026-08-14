import os
import logging
from flask import Flask, render_template
from flask_login import LoginManager
from app.models import db
from config import config
import numpy as np

myarr = np.array([[1, 2, 3, 74, 5]], dtype=np.int64)
print(myarr[0, 1])

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Configure Logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.ai import ai_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(ai_bp)

    # User loader hook
    from app.models.user import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Error handlers
    @app.errorhandler(403)
    def forbidden_error(e):
        return render_template('403.html'), 403

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('auth_base.html'), 404 # can fall back to login style page
        
    @app.errorhandler(500)
    def internal_server_error(e):
        return "Internal Server Error", 500

    # Auto-create SQLite database tables
    with app.app_context():
        db.create_all()
        # Seed default user if database is empty
        if User.query.count() == 0:
            default_user = User(
                fullName='Alex Rivers',
                email='alex@university.edu',
                is_admin=True,
                role='admin'
            )
            default_user.set_password('password')
            db.session.add(default_user)
            
            # Seed planner timeline default sessions
            from app.models.planner import StudySession
            session_1 = StudySession(
                user_id=1,
                title='Quantum Mechanics Review',
                description='Chapter 4 & 5 review',
                date='2026-07-15',
                time_range='09:00 AM - 10:30 AM',
                is_done=True
            )
            session_2 = StudySession(
                user_id=1,
                title='Organic Chemistry Quiz',
                description='Focus on Synthesis',
                date='2026-07-15',
                time_range='02:00 PM - 03:00 PM',
                is_done=False
            )
            session_3 = StudySession(
                user_id=1,
                title='Final Project Research',
                description='Literature Review',
                date='2026-07-15',
                time_range='07:00 PM - 09:00 PM',
                is_done=False
            )
            db.session.add_all([session_1, session_2, session_3])
            db.session.commit()
            logger.info("Successfully seeded database with default study assistant datasets.")

    return app
