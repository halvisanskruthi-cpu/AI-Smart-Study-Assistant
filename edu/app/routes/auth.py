from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from functools import wraps
import random
import time
import logging

from app.models import db
from app.models.user import User
from app.utils.forms import (
    LoginForm, RegisterForm, ForgotPasswordForm, 
    VerifyOTPForm, ResetPasswordForm, ChangePasswordForm
)

auth_bp = Blueprint('auth', __name__)
logger = logging.getLogger(__name__)

# Access Control Decorators
def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'student':
            return render_template('403.html'), 403
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            return render_template('403.html'), 403
        return f(*args, **kwargs)
    return decorated_function


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    form = RegisterForm()
    if form.validate_on_submit():
        # Unique email validation
        existing_user = User.query.filter_by(email=form.email.data).first()
        if existing_user:
            flash('Email address is already in use.', 'error')
            return render_template('register.html', form=form)

        # Admin key validation check
        admin_key = form.adminKey.data
        if admin_key:
            if admin_key != 'SECRET_KEY_LUMINOUS':
                flash('Invalid Secret Admin Key. Registration failed.', 'error')
                return render_template('register.html', form=form)
            role = 'admin'
        else:
            role = 'student'

        new_user = User(
            fullName=form.fullName.data,
            email=form.email.data,
            phone=form.phone.data,
            college=form.college.data,
            course=form.course.data,
            year=form.year.data,
            role=role,
            is_active=True
        )
        new_user.set_password(form.password.data)

        db.session.add(new_user)
        db.session.commit()

        flash('Account created successfully! Please sign in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html', form=form)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        # Verify credentials
        if user and user.check_password(form.password.data):
            # Check account status
            if not user.is_active:
                flash('Your account has been deactivated. Please contact support.', 'error')
                return render_template('login.html', form=form)

            # Log in
            login_user(user, remember=form.remember.data)
            
            # Update last login timestamp
            import datetime
            user.last_login = datetime.datetime.utcnow()
            db.session.commit()

            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid email or password.', 'error')

    return render_template('login.html', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.login'))


# Forgot Password Flow
@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    form = ForgotPasswordForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            # Generate 6-digit numeric OTP
            otp = f"{random.randint(100000, 999999)}"
            session['reset_email'] = form.email.data
            session['reset_otp'] = otp
            session['reset_expires'] = time.time() + 300  # 5 minutes expiry

            # Log code in terminal for verification
            logger.info("========================================")
            logger.info(f"PASSWORD RESET REQUEST FOR: {form.email.data}")
            logger.info(f"OTP CODE: {otp} (Expires in 5 minutes)")
            logger.info("========================================")
            print(f"\n>>> PASSWORD RESET OTP FOR {form.email.data}: {otp} <<<\n")

            flash('A verification code has been dispatched to your email.', 'success')
            return redirect(url_for('auth.verify_otp'))
        else:
            flash('No account found with that email address.', 'error')

    return render_template('forgot_password.html', form=form)


@auth_bp.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    # Confirm session holds email details
    if 'reset_email' not in session or 'reset_otp' not in session:
        flash('Session expired or invalid request.', 'error')
        return redirect(url_for('auth.forgot_password'))

    form = VerifyOTPForm()
    if form.validate_on_submit():
        # Validate Expiry
        expires = session.get('reset_expires', 0)
        if time.time() > expires:
            flash('Verification code has expired. Please try again.', 'error')
            return redirect(url_for('auth.forgot_password'))

        # Verify Code
        if session.get('reset_otp') == form.otp.data:
            session['otp_verified'] = True
            flash('Code verified. Set your new password.', 'success')
            return redirect(url_for('auth.reset_password'))
        else:
            flash('Invalid verification code.', 'error')

    return render_template('verify_otp.html', form=form)


@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if not session.get('otp_verified') or 'reset_email' not in session:
        flash('Unauthorized attempt.', 'error')
        return redirect(url_for('auth.forgot_password'))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=session.get('reset_email')).first()
        if user:
            user.set_password(form.password.data)
            db.session.commit()

            # Destroy reset parameters
            session.pop('reset_email', None)
            session.pop('reset_otp', None)
            session.pop('reset_expires', None)
            session.pop('otp_verified', None)

            flash('Your password has been reset successfully. Please sign in.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('Account lookup failed during reset.', 'error')

    return render_template('reset_password.html', form=form)


@auth_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        # Verify current password
        if current_user.check_password(form.currentPassword.data):
            current_user.set_password(form.newPassword.data)
            db.session.commit()
            flash('Your password has been updated successfully!', 'success')
        else:
            flash('Current password verification failed. Password not changed.', 'error')
    else:
        # Pass validation errors to message area
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{form[field].label.text}: {error}", 'error')

    return redirect(url_for('main.settings'))
