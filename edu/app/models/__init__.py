from flask_sqlalchemy import SQLAlchemy

# Initialize db globally
db = SQLAlchemy()

# Import all models to register them with the SQLAlchemy metadata
from app.models.user import User
from app.models.note import Notes, Note
from app.models.flashcard import Summary, Flashcard
from app.models.quiz import Quiz, QuizQuestion, QuizResult, QuizAttempt
from app.models.planner import StudyPlanner, StudySession
from app.models.performance import Performance
from app.models.notification import Notification
from app.models.report import Report
