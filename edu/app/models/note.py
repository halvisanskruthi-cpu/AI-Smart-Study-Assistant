from app.models import db
import datetime
from sqlalchemy.ext.hybrid import hybrid_property


class Notes(db.Model):
    __tablename__ = 'notes'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    subject = db.Column(db.String(100), nullable=True)
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(500), nullable=False)
    filesize = db.Column(db.String(50), nullable=False)
    total_pages = db.Column(db.Integer, default=1)
    uploaded_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow, nullable=False)

    # Relationships
    summary = db.relationship('Summary', backref='notes', uselist=False, cascade="all, delete-orphan")
    quizzes = db.relationship('Quiz', backref='notes', lazy=True, cascade="all, delete-orphan")
    flashcards = db.relationship('Flashcard', backref='notes', lazy=True, cascade="all, delete-orphan")

    # Has many Quiz Questions (indirectly via Quiz)
    quiz_questions = db.relationship('QuizQuestion', secondary='quizzes', viewonly=True)

    # Backward compatibility properties for main routes
    @property
    def file_path(self):
        return self.filepath

    @file_path.setter
    def file_path(self, val):
        self.filepath = val

    @property
    def file_size(self):
        return self.filesize

    @file_size.setter
    def file_size(self, val):
        self.filesize = val

    @property
    def upload_time(self):
        return self.uploaded_at.strftime('%Y-%m-%d %H:%M:%S')

    @hybrid_property
    def created_at(self):
        return self.uploaded_at

    @property
    def ai_summary(self):
        return self.summary

    def __repr__(self):
        return f"<Notes {self.filename}>"

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.filename,
            'title': self.title,
            'subject': self.subject,
            'file_path': self.filepath,
            'size': self.filesize,
            'time': self.upload_time,
            'total_pages': self.total_pages
        }

# Alias for backward compatibility
Note = Notes
