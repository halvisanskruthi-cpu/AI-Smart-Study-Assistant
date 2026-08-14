from app.models import db
import datetime

class Performance(db.Model):
    __tablename__ = 'performances'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    study_hours = db.Column(db.Float, default=0.0, nullable=False)
    quiz_average = db.Column(db.Float, default=0.0, nullable=False)
    flashcards_completed = db.Column(db.Integer, default=0, nullable=False)
    study_streak = db.Column(db.Integer, default=0, nullable=False)
    last_updated = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Performance User {self.user_id} Streak {self.study_streak}>"

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'study_hours': self.study_hours,
            'quiz_average': self.quiz_average,
            'flashcards_completed': self.flashcards_completed,
            'study_streak': self.study_streak,
            'last_updated': self.last_updated.strftime('%Y-%m-%d %H:%M:%S')
        }
