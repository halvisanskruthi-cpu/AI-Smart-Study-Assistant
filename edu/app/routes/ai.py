import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime

from app.models import db
from app.models.note import Note
from app.models.flashcard import Summary, Flashcard
from app.models.quiz import Quiz, QuizQuestion, QuizAttempt
from app.services.gemini_service import generate_study_assets
from app.services.pdf_service import extract_text_from_pdf

ai_bp = Blueprint('ai', __name__)

@ai_bp.route('/ai/summary')
@login_required
def summary_index():
    first_note = Note.query.filter_by(user_id=current_user.id).order_by(Note.created_at.desc()).first()
    if first_note:
        return redirect(url_for('ai.summary', note_id=first_note.id))
    return render_template('summary.html', note=None, all_notes=[], summary=None)

@ai_bp.route('/ai/quiz')
@login_required
def quiz_index():
    first_note = Note.query.filter_by(user_id=current_user.id).order_by(Note.created_at.desc()).first()
    if first_note:
        return redirect(url_for('ai.quiz', note_id=first_note.id))
    return render_template('quiz.html', note=None, all_notes=[], quiz=None, questions_data=[])

@ai_bp.route('/ai/flashcards')
@login_required
def flashcards_index():
    first_note = Note.query.filter_by(user_id=current_user.id).order_by(Note.created_at.desc()).first()
    if first_note:
        return redirect(url_for('ai.flashcards', note_id=first_note.id))
    return render_template('flashcards.html', note=None, all_notes=[], flashcards=[], cards_data=[])

@ai_bp.route('/ai/summary/<int:note_id>')
@login_required
def summary(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('main.notes'))

    all_notes = Note.query.filter_by(user_id=current_user.id).order_by(Note.created_at.desc()).all()
    note_summary = Summary.query.filter_by(note_id=note_id).first()

    return render_template('summary.html',
                           note=note,
                           all_notes=all_notes,
                           summary=note_summary)

@ai_bp.route('/ai/summary/generate/<int:note_id>', methods=['POST'])
@login_required
def generate_summary(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403

    try:
        # Check if assets exist
        existing_summary = Summary.query.filter_by(note_id=note_id).first()
        if existing_summary:
            db.session.delete(existing_summary)

        # Re-parse text and generate
        pdf_text = ""
        if os.path.exists(note.filepath):
            pdf_text = extract_text_from_pdf(note.filepath)
        
        ai_data = generate_study_assets(pdf_text, filename=note.filename)

        if 'summary' in ai_data:
            sum_data = ai_data['summary']
            new_summary = Summary(
                note_id=note.id,
                summary_text=sum_data.get('summaryText', '')
            )
            new_summary.takeaways = sum_data.get('takeaways', [])
            if 'mainTopics' in sum_data:
                new_summary.main_topics = sum_data.get('mainTopics', [])
            db.session.add(new_summary)
            db.session.commit()
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Failed to generate summary data'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/ai/quiz/<int:note_id>')
@login_required
def quiz(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('main.notes'))

    all_notes = Note.query.filter_by(user_id=current_user.id).order_by(Note.created_at.desc()).all()
    quiz_obj = Quiz.query.filter_by(note_id=note_id).first()
    questions = QuizQuestion.query.filter_by(quiz_id=quiz_obj.id).all() if quiz_obj else []

    # Map questions to list of dicts for JS use
    questions_data = [q.to_dict() for q in questions]

    return render_template('quiz.html',
                           note=note,
                           all_notes=all_notes,
                           quiz=quiz_obj,
                           questions_data=questions_data)

@ai_bp.route('/ai/quiz/generate/<int:note_id>', methods=['POST'])
@login_required
def generate_quiz(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403

    try:
        # Check and delete existing quiz
        existing_quiz = Quiz.query.filter_by(note_id=note_id).first()
        if existing_quiz:
            db.session.delete(existing_quiz)

        pdf_text = ""
        if os.path.exists(note.filepath):
            pdf_text = extract_text_from_pdf(note.filepath)

        ai_data = generate_study_assets(pdf_text, filename=note.filename)

        if 'quiz' in ai_data and len(ai_data['quiz']) > 0:
            new_quiz = Quiz(note_id=note.id, title=f"Evaluation: {note.filename}")
            db.session.add(new_quiz)
            db.session.commit()

            for q in ai_data['quiz']:
                options = q.get('options', ['', '', '', ''])
                while len(options) < 4:
                    options.append('')
                question = QuizQuestion(
                    quiz_id=new_quiz.id,
                    question=q.get('question', ''),
                    option_a=options[0],
                    option_b=options[1],
                    option_c=options[2],
                    option_d=options[3],
                    correct_answer=q.get('answer', 0)
                )
                db.session.add(question)
            db.session.commit()
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Failed to generate quiz'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/ai/quiz/submit/<int:note_id>', methods=['POST'])
@login_required
def quiz_submit(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    if not data or 'score' not in data or 'percentage' not in data:
        return jsonify({'error': 'Invalid request body'}), 400

    quiz_obj = Quiz.query.filter_by(note_id=note.id).first()
    if not quiz_obj:
        quiz_obj = Quiz(note_id=note.id, title=f"Evaluation: {note.filename}")
        db.session.add(quiz_obj)
        db.session.commit()

    attempt = QuizAttempt(
        user_id=current_user.id,
        quiz_id=quiz_obj.id,
        score=str(data.get('score')),
        percentage=int(data.get('percentage', 0))
    )
    db.session.add(attempt)
    db.session.commit()

    return jsonify({'success': True})

@ai_bp.route('/ai/flashcards/<int:note_id>')
@login_required
def flashcards(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('main.notes'))

    all_notes = Note.query.filter_by(user_id=current_user.id).order_by(Note.created_at.desc()).all()
    cards = Flashcard.query.filter_by(note_id=note_id).all()
    cards_data = [c.to_dict() for c in cards]

    return render_template('flashcards.html',
                           note=note,
                           all_notes=all_notes,
                           flashcards=cards,
                           cards_data=cards_data)

@ai_bp.route('/ai/flashcards/generate/<int:note_id>', methods=['POST'])
@login_required
def generate_flashcards(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403

    try:
        # Delete existing cards
        Flashcard.query.filter_by(note_id=note_id).delete()

        pdf_text = ""
        if os.path.exists(note.filepath):
            pdf_text = extract_text_from_pdf(note.filepath)

        ai_data = generate_study_assets(pdf_text, filename=note.filename)

        if 'flashcards' in ai_data:
            for card in ai_data['flashcards']:
                flashcard = Flashcard(
                    note_id=note.id,
                    question=card.get('front', 'Term'),
                    answer=card.get('back', 'Definition')
                )
                db.session.add(flashcard)
            db.session.commit()
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Failed to generate flashcards'}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
