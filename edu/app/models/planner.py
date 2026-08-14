from app.models import db
import datetime
from sqlalchemy.ext.hybrid import hybrid_property

class StudyPlanner(db.Model):
    __tablename__ = 'study_planners'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    subject = db.Column(db.String(150), nullable=False)
    exam_date = db.Column(db.String(50), nullable=False)  # target date YYYY-MM-DD
    study_hours = db.Column(db.String(100), nullable=False)  # maps to study time range
    priority = db.Column(db.String(50), default='medium')
    generated_plan = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)

    # UI backward compatibility fields
    is_done = db.Column(db.Boolean, default=False, nullable=False)

    @hybrid_property
    def title(self):
        return self.subject

    @title.setter
    def title(self, value):
        self.subject = value

    @hybrid_property
    def description(self):
        return self.generated_plan

    @description.setter
    def description(self, value):
        self.generated_plan = value

    @hybrid_property
    def date(self):
        return self.exam_date

    @date.setter
    def date(self, value):
        self.exam_date = value

    @hybrid_property
    def time_range(self):
        return self.study_hours

    @time_range.setter
    def time_range(self, value):
        self.study_hours = value

    def __repr__(self):
        return f"<StudyPlanner {self.subject} User {self.user_id}>"

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.subject,
            'desc': self.generated_plan,
            'date': self.exam_date,
            'time': self.study_hours,
            'priority': self.priority,
            'done': self.is_done
        }

# Alias for backward compatibility
StudySession = StudyPlanner
