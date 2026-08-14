from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, IntegerField, TextAreaField, SelectField, ValidationError
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange

def password_strength_check(form, field):
    password = field.data
    if len(password) < 8:
        raise ValidationError('Password must be at least 8 characters.')
    if not any(c.isupper() for c in password):
        raise ValidationError('Password must contain at least one uppercase letter.')
    if not any(c.islower() for c in password):
        raise ValidationError('Password must contain at least one lowercase letter.')
    if not any(c.isdigit() for c in password):
        raise ValidationError('Password must contain at least one number.')

class LoginForm(FlaskForm):
    email = StringField('Email Address', validators=[
        DataRequired(),
        Email(message='Please enter a valid academic email.')
    ])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegisterForm(FlaskForm):
    fullName = StringField('Full Name', validators=[
        DataRequired(),
        Length(min=2, max=100)
    ])
    email = StringField('Email Address', validators=[
        DataRequired(),
        Email(message='Please enter a valid academic email.')
    ])
    phone = StringField('Phone Number', validators=[
        Length(max=20)
    ])
    college = StringField('College / University', validators=[
        Length(max=150)
    ])
    course = StringField('Course / Major', validators=[
        Length(max=100)
    ])
    year = StringField('Year of Study', validators=[
        Length(max=50)
    ])
    password = PasswordField('Password', validators=[
        DataRequired(),
        password_strength_check
    ])
    confirmPassword = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match.')
    ])
    adminKey = PasswordField('Secret Admin Key')
    submit = SubmitField('Create Account')

class ForgotPasswordForm(FlaskForm):
    email = StringField('Email Address', validators=[
        DataRequired(),
        Email(message='Please enter a valid academic email.')
    ])
    submit = SubmitField('Send OTP')

class VerifyOTPForm(FlaskForm):
    otp = StringField('Verification Code', validators=[
        DataRequired(),
        Length(min=6, max=6, message='OTP must be exactly 6 digits.')
    ])
    submit = SubmitField('Verify Code')

class ResetPasswordForm(FlaskForm):
    password = PasswordField('New Password', validators=[
        DataRequired(),
        password_strength_check
    ])
    confirmPassword = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match.')
    ])
    submit = SubmitField('Reset Password')

class ChangePasswordForm(FlaskForm):
    currentPassword = PasswordField('Current Password', validators=[DataRequired()])
    newPassword = PasswordField('New Password', validators=[
        DataRequired(),
        password_strength_check
    ])
    confirmPassword = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('newPassword', message='Passwords must match.')
    ])
    submit = SubmitField('Update Password')

class SettingsForm(FlaskForm):
    fullName = StringField('Full Name', validators=[
        DataRequired(),
        Length(min=2, max=100)
    ])
    email = StringField('Email Address', validators=[
        DataRequired(),
        Email(message='Please enter a valid academic email.')
    ])
    studyGoalTarget = IntegerField('Daily Goal Target (%)', validators=[
        DataRequired(),
        NumberRange(min=5, max=100, message='Goal must be between 5% and 100%.')
    ])
    submit = SubmitField('Save Changes')

class PlannerForm(FlaskForm):
    title = StringField('Subject / Title', validators=[
        DataRequired(),
        Length(max=150)
    ])
    description = TextAreaField('Description', validators=[
        Length(max=500)
    ])
    date = StringField('Date', validators=[DataRequired()])  # YYYY-MM-DD
    time = StringField('Start Time', validators=[DataRequired()])  # HH:MM
    duration = IntegerField('Duration (Minutes)', validators=[
        DataRequired(),
        NumberRange(min=15, max=300)
    ])
    submit = SubmitField('Save Session')
