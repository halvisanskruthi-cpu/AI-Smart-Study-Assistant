from app.models import db
import datetime
import json

class Summary(db.Model):
    __tablename__ = 'summaries'

    id = db.Column(db.Integer, primary_key=True)
    note_id = db.Column(db.Integer, db.ForeignKey('notes.id', ondelete='CASCADE'), nullable=False)
    summary_text = db.Column(db.Text, nullable=False)
    key_points = db.Column(db.Text, nullable=True)  # stored as JSON list
    important_topics = db.Column(db.Text, nullable=True)  # stored as JSON list
    revision_tips = db.Column(db.Text, nullable=True)  # stored as JSON list
    generated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)

    # UI backward compatibility property mapping takeaways to key_points
    @property
    def takeaways(self):
        try:
            return json.loads(self.key_points) if self.key_points else []
        except Exception:
            return []

    @takeaways.setter
    def takeaways(self, value):
        self.key_points = json.dumps(value)

    @property
    def main_topics(self):
        try:
            return json.loads(self.important_topics) if self.important_topics else []
        except Exception:
            return []

    @main_topics.setter
    def main_topics(self, value):
        self.important_topics = json.dumps(value)

    @property
    def title(self):
        return f"AI Summary"

    @title.setter
    def title(self, value):
        pass

    def __repr__(self):
        return f"<Summary for Note {self.note_id}>"

    def to_dict(self):
        return {
            'id': self.id,
            'note_id': self.note_id,
            'summaryText': self.summary_text,
            'takeaways': self.takeaways,
            'important_topics': json.loads(self.important_topics) if self.important_topics else [],
            'revision_tips': json.loads(self.revision_tips) if self.revision_tips else [],
            'generated_at': self.generated_at.strftime('%Y-%m-%d %H:%M:%S')
        }


class Flashcard(db.Model):
    __tablename__ = 'flashcards'

    id = db.Column(db.Integer, primary_key=True)
    note_id = db.Column(db.Integer, db.ForeignKey('notes.id', ondelete='CASCADE'), nullable=False)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)

    # UI backward compatibility properties mapping front/back to question/answer
    @property
    def front(self):
        return self.question

    @front.setter
    def front(self, value):
        self.question = value

    @property
    def back(self):
        return self.answer

    @back.setter
    def back(self, value):
        self.answer = value

    def __repr__(self):
        return f"<Flashcard {self.id} for Note {self.note_id}>"

    def to_dict(self):
        return {
            'id': self.id,
            'note_id': self.note_id,
            'front': self.question,
            'back': self.answer,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
