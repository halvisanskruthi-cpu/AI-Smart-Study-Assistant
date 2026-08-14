import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta

from app.models import db
from app.models.user import User
from app.models.note import Note
from app.models.planner import StudySession
from app.models.quiz import Quiz, QuizQuestion, QuizAttempt
from app.models.flashcard import Summary, Flashcard
from app.utils.forms import SettingsForm, PlannerForm
from app.services.pdf_service import extract_text_from_pdf
from app.services.gemini_service import generate_study_assets

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))

@main_bp.route('/dashboard')
@login_required
def dashboard():
    notes = Note.query.filter_by(user_id=current_user.id).order_by(Note.created_at.desc()).all()
    
    # Calculate stats
    total_notes = len(notes)
    total_summaries = Summary.query.join(Note).filter(Note.user_id == current_user.id).count()
    total_quizzes = Quiz.query.join(Note).filter(Note.user_id == current_user.id).count()
    
    total_flashcards = Flashcard.query.join(Note).filter(Note.user_id == current_user.id).count()
    upcoming_sessions = StudySession.query.filter_by(user_id=current_user.id, is_done=False).count()

    # Get planner sessions for today YYYY-MM-DD
    today_str = datetime.now().strftime('%Y-%m-%d')
    today_sessions = StudySession.query.filter_by(user_id=current_user.id, date=today_str).all()

    # Get attempts
    attempts = QuizAttempt.query.filter_by(user_id=current_user.id).order_by(QuizAttempt.created_at.desc()).limit(3).all()

    return render_template('dashboard.html',
                           notes=notes[:4],  # show top 4 on dashboard
                           total_notes=total_notes,
                           total_summaries=total_summaries,
                           total_quizzes=total_quizzes,
                           total_flashcards=total_flashcards,
                           upcoming_sessions=upcoming_sessions,
                           today_sessions=today_sessions,
                           attempts=attempts)

@main_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'Empty filename'}), 400

        if file and file.filename.lower().endswith('.pdf'):
            filename = secure_filename(file.filename)
            upload_dir = current_app.config['UPLOAD_FOLDER']
            
            # Ensure upload folder directory exists
            os.makedirs(upload_dir, exist_ok=True)
            
            file_path = os.path.join(upload_dir, filename)
            
            # If file already exists, let's append timestamp to prevent overwriting
            if os.path.exists(file_path):
                base, ext = os.path.splitext(filename)
                filename = f"{base}_{int(datetime.now().timestamp())}{ext}"
                file_path = os.path.join(upload_dir, filename)

            file.save(file_path)

            # Get size formatted
            size_bytes = os.path.getsize(file_path)
            size_mb = f"{size_bytes / (1024 * 1024):.1f} MB"

            # Parse PDF text
            pdf_text = extract_text_from_pdf(file_path)
            
            # Save Note
            new_note = Note(
                user_id=current_user.id,
                title=file.filename,
                filename=file.filename,
                filepath=file_path,
                filesize=size_mb
            )
            db.session.add(new_note)
            db.session.commit() # commit to get new_note.id

            # Call AI generation service
            try:
                ai_data = generate_study_assets(pdf_text, filename=file.filename)
                
                # Save Summary
                if 'summary' in ai_data:
                    sum_data = ai_data['summary']
                    summary = Summary(
                        note_id=new_note.id,
                        summary_text=sum_data.get('summaryText', '')
                    )
                    summary.takeaways = sum_data.get('takeaways', [])
                    if 'mainTopics' in sum_data:
                        summary.main_topics = sum_data.get('mainTopics', [])
                    db.session.add(summary)

                # Save Quiz
                if 'quiz' in ai_data and len(ai_data['quiz']) > 0:
                    quiz = Quiz(note_id=new_note.id, title=f"Evaluation: {file.filename}")
                    db.session.add(quiz)
                    db.session.commit() # get quiz.id
                    
                    for q in ai_data['quiz']:
                        options = q.get('options', ['', '', '', ''])
                        # Make sure option list is 4 elements
                        while len(options) < 4:
                            options.append('')
                        
                        question = QuizQuestion(
                            quiz_id=quiz.id,
                            question=q.get('question', ''),
                            option_a=options[0],
                            option_b=options[1],
                            option_c=options[2],
                            option_d=options[3],
                            correct_answer=q.get('answer', 0)
                        )
                        db.session.add(question)

                # Save Flashcards
                if 'flashcards' in ai_data:
                    for card in ai_data['flashcards']:
                        flashcard = Flashcard(
                            note_id=new_note.id,
                            question=card.get('front', 'Term'),
                            answer=card.get('back', 'Definition')
                        )
                        db.session.add(flashcard)

                db.session.commit()
            except Exception as e:
                db.session.rollback()
                print(f"Error generating study assets: {e}")
                return jsonify({'error': f'AI Generation failed: {str(e)}'}), 500

            return jsonify({'success': 'Uploaded and parsed note'}), 200
        else:
            return jsonify({'error': 'Only PDF uploads are supported'}), 400

    return render_template('upload.html')

@main_bp.route('/notes')
@login_required
def notes():
    user_notes = Note.query.filter_by(user_id=current_user.id).order_by(Note.created_at.desc()).all()
    return render_template('my_notes.html', notes=user_notes)

@main_bp.route('/notes/delete/<int:note_id>', methods=['POST'])
@login_required
def delete_note(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        flash('Unauthorized action.', 'error')
        return redirect(url_for('main.notes'))

    try:
        # Delete local file
        if os.path.exists(note.file_path):
            os.remove(note.file_path)
    except Exception as e:
        print(f"Error removing physical PDF file: {e}")

    db.session.delete(note)
    db.session.commit()
    flash('Document deleted successfully.', 'success')
    return redirect(url_for('main.notes'))

@main_bp.route('/planner', methods=['GET', 'POST'])
@login_required
def planner():
    form = PlannerForm()
    
    # Selected date handles default calendar state
    selected_date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    if form.validate_on_submit():
        # Form time comes as "14:30" - calculate duration and format end range
        duration = form.duration.data
        time_str = form.time.data
        
        # Build end time string range
        try:
            h, m = map(int, time_str.split(':'))
            dt = datetime(2026, 7, 15, h, m)
            end_dt = dt + timedelta(minutes=duration)
            
            start_ampm = dt.strftime('%I:%M %p')
            end_ampm = end_dt.strftime('%I:%M %p')
            time_range = f"{start_ampm} - {end_ampm}"
        except Exception:
            time_range = f"{time_str} ({duration} mins)"

        session = StudySession(
            user_id=current_user.id,
            title=form.title.data,
            description=form.description.data,
            date=form.date.data,
            time_range=time_range
        )
        db.session.add(session)
        db.session.commit()
        flash('Study session scheduled successfully.', 'success')
        return redirect(url_for('main.planner', date=form.date.data))

    # Load sessions
    sessions = StudySession.query.filter_by(user_id=current_user.id).all()
    selected_sessions = StudySession.query.filter_by(user_id=current_user.id, date=selected_date).all()
    
    return render_template('planner.html', 
                           form=form, 
                           sessions=sessions, 
                           selected_sessions=selected_sessions,
                           selected_date=selected_date)

@main_bp.route('/planner/toggle/<int:session_id>', methods=['POST'])
@login_required
def toggle_session(session_id):
    session = StudySession.query.get_or_404(session_id)
    if session.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403

    session.is_done = not session.is_done
    
    # Dynamically impact goal target on success
    if session.is_done:
        current_user.study_goal_target = min(current_user.study_goal_target + 15, 100)
    else:
        current_user.study_goal_target = max(current_user.study_goal_target - 15, 0)
        
    db.session.commit()
    return jsonify({
        'success': True,
        'done': session.is_done,
        'new_target': current_user.study_goal_target
    })

@main_bp.route('/performance')
@login_required
def performance():
    attempts = QuizAttempt.query.filter_by(user_id=current_user.id).order_by(QuizAttempt.created_at.desc()).all()
    return render_template('performance.html', attempts=attempts)

@main_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    from app.utils.forms import ChangePasswordForm
    change_form = ChangePasswordForm()
    form = SettingsForm(obj=current_user)
    if form.validate_on_submit():
        # Check if email updated is unique
        if form.email.data != current_user.email:
            existing = User.query.filter_by(email=form.email.data).first()
            if existing:
                flash('Email address is already in use.', 'error')
                return render_template('settings.html', form=form, change_password_form=change_form)

        current_user.fullName = form.fullName.data
        current_user.email = form.email.data
        current_user.study_goal_target = form.studyGoalTarget.data
        db.session.commit()
        
        flash('Profile settings updated successfully!', 'success')
        return redirect(url_for('main.settings'))

    # Load defaults
    form.fullName.data = current_user.fullName
    form.email.data = current_user.email
    form.studyGoalTarget.data = current_user.study_goal_target

    return render_template('settings.html', form=form, change_password_form=change_form)
