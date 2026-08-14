from app.models import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.orm import validates
import datetime

class User(db.Model, UserMixin):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='student', nullable=False)
    profile_image = db.Column(db.String(500), default='https://lh3.googleusercontent.com/aida-public/AB6AXuDiRA3kxRUp3EtY8oIkZsfNa1mzKBKZ-ZyQ9uR1iltMRwmoJgGA1IcDzpJahU7kd3YHUPapnKL6S_88eCGCnnwXetC6DBwua-S9xcNL_OTvWR_1pYH2Ca6300Go0KhTQhpcPnqAkHvaKdUfP5ub4MQGfKshYtfBOPQK_IldPrhPRDI8e2v0HdtyCL_bKxTHADFt9e4jPG7OkGEaUyRGGjfUwUWyyLn-u27iMDr6weIyA8Fi2gUL3o9RZE-ZudFj2NBLLCac5_qDaHU')
    phone = db.Column(db.String(20), nullable=True)
    college = db.Column(db.String(150), nullable=True)
    course = db.Column(db.String(100), nullable=True)
    year = db.Column(db.String(50), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow, nullable=False)
    last_login = db.Column(db.DateTime, nullable=True)

    # UI backward compatibility field
    study_goal_target = db.Column(db.Integer, default=39)

    # Database check constraint for role values
    __table_args__ = (
        db.CheckConstraint("role IN ('student', 'admin')", name="check_role_values"),
    )

    # Relationships (one-to-many with cascade delete-orphan)
    notes = db.relationship('Notes', backref='user', lazy=True, cascade="all, delete-orphan")
    quiz_results = db.relationship('QuizResult', backref='user', lazy=True, cascade="all, delete-orphan")
    study_plans = db.relationship('StudyPlanner', backref='user', lazy=True, cascade="all, delete-orphan")
    notifications = db.relationship('Notification', backref='user', lazy=True, cascade="all, delete-orphan")
    reports = db.relationship('Report', backref='user', lazy=True, cascade="all, delete-orphan")
    performance = db.relationship('Performance', backref='user', uselist=False, cascade="all, delete-orphan")

    # Many-to-many or indirect relationship: one user has many flashcards (via notes)
    flashcards = db.relationship('Flashcard', secondary='notes', viewonly=True)

    # Getters and Setters for backward compatibility with existing auth routes & templates
    @property
    def fullName(self):
        return self.full_name

    @fullName.setter
    def fullName(self, val):
        self.full_name = val

    @property
    def avatar(self):
        return self.profile_image

    @avatar.setter
    def avatar(self, val):
        self.profile_image = val

    @property
    def quiz_attempts(self):
        return self.quiz_results

    @property
    def is_admin(self):
        return self.role == 'admin'

    @is_admin.setter
    def is_admin(self, value):
        self.role = 'admin' if value else 'student'

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @validates('role')
    def validate_role(self, key, value):
        if value not in ['student', 'admin']:
            raise ValueError("Role must be 'student' or 'admin'.")
        return value

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"

    def to_dict(self):
        return {
            'id': self.id,
            'fullName': self.full_name,
            'email': self.email,
            'isAdmin': self.is_admin,
            'role': self.role,
            'avatar': self.profile_image,
            'study_goal_target': self.study_goal_target,
            'phone': self.phone,
            'college': self.college,
            'course': self.course,
            'year': self.year
        }
