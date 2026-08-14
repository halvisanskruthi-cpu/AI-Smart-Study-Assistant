from app.models import db
import datetime
from sqlalchemy.ext.hybrid import hybrid_property

class Quiz(db.Model):
    __tablename__ = 'quizzes'

    id = db.Column(db.Integer, primary_key=True)
    note_id = db.Column(db.Integer, db.ForeignKey('notes.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    difficulty = db.Column(db.String(50), default='medium')
    total_questions = db.Column(db.Integer, default=15)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)

    # Relationships
    questions = db.relationship('QuizQuestion', backref='quiz', lazy=True, cascade="all, delete-orphan")
    results = db.relationship('QuizResult', backref='quiz', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Quiz {self.title} for Note {self.note_id}>"


class QuizQuestion(db.Model):
    __tablename__ = 'quiz_questions'

    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id', ondelete='CASCADE'), nullable=False)
    question = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=False)
    option_b = db.Column(db.String(255), nullable=False)
    option_c = db.Column(db.String(255), nullable=False)
    option_d = db.Column(db.String(255), nullable=False)
    correct_answer = db.Column(db.Integer, nullable=False)  # 0: A, 1: B, 2: C, 3: D
    explanation = db.Column(db.Text, nullable=True)

    # UI backward compatibility properties
    @property
    def question_text(self):
        return self.question

    @question_text.setter
    def question_text(self, value):
        self.question = value

    @property
    def correct_option(self):
        return self.correct_answer

    @correct_option.setter
    def correct_option(self, value):
        self.correct_answer = value

    def __repr__(self):
        return f"<QuizQuestion {self.id} for Quiz {self.quiz_id}>"

    def to_dict(self):
        return {
            'id': self.id,
            'question': self.question,
            'options': [self.option_a, self.option_b, self.option_c, self.option_d],
            'answer': self.correct_answer,
            'explanation': self.explanation
        }


class QuizResult(db.Model):
    __tablename__ = 'quiz_results'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id', ondelete='CASCADE'), nullable=False)
    score = db.Column(db.String(20), nullable=False)  # e.g. "3/4"
    percentage = db.Column(db.Integer, nullable=False)
    time_taken = db.Column(db.Integer, nullable=True)  # in seconds
    attempt_date = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)

    # UI backward compatibility properties
    @property
    def note(self):
        return self.quiz.notes if self.quiz else None

    @property
    def note_id(self):
        return self.quiz.note_id if self.quiz else None

    @note_id.setter
    def note_id(self, value):
        if value:
            q = Quiz.query.filter_by(note_id=value).first()
            if q:
                self.quiz_id = q.id

    @property
    def date(self):
        return self.attempt_date.strftime('%Y-%m-%d %H:%M:%S')

    @date.setter
    def date(self, value):
        pass

    @hybrid_property
    def created_at(self):
        return self.attempt_date

    def __repr__(self):
        return f"<QuizResult {self.id} User {self.user_id} Score {self.score}>"

    def to_dict(self):
        return {
            'id': self.id,
            'noteName': self.note.filename if self.note else 'Deleted PDF',
            'score': self.score,
            'percentage': self.percentage,
            'date': self.date,
            'time_taken': self.time_taken
        }

# Alias for backward compatibility
QuizAttempt = QuizResult
