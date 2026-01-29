"""
Clear all quizzes helper.

This script will:
 1. Export current quizzes, questions, attempts, and certificates to a timestamped JSON backup in `scripts/`.
 2. Prompt you to CONFIRM by typing DELETE.
 3. Remove certificates related to quiz attempts, delete quiz attempts, delete quiz questions, and delete quizzes.

Run with:
    .ai\Scripts\activate
    python scripts/clear_quizzes.py

WARNING: This is destructive. Use the backup file to restore if needed.
"""

import json
import os
from datetime import datetime

from app import app, db
from models.model import Quiz, QuizQuestion, QuizAttempt, Certificate

BACKUP_DIR = os.path.join(os.path.dirname(__file__), '')


def backup_all():
    with app.app_context():
        quizzes = Quiz.query.all()
        data = []
        for q in quizzes:
            qdict = {
                'id': q.id,
                'title': q.title,
                'description': q.description,
                'category': q.category,
                'difficulty': q.difficulty,
                'duration_minutes': q.duration_minutes,
                'passing_score': q.passing_score,
                'is_active': q.is_active,
                'created_at': q.created_at.isoformat() if q.created_at else None,
                'questions': [],
                'attempts': []
            }

            for qq in q.questions:
                qdict['questions'].append({
                    'id': qq.id,
                    'question_text': qq.question_text,
                    'option_a': qq.option_a,
                    'option_b': qq.option_b,
                    'option_c': qq.option_c,
                    'option_d': qq.option_d,
                    'correct_answer': qq.correct_answer,
                    'level': qq.level,
                    'skill': qq.skill,
                    'explanation': qq.explanation
                })

            for att in q.attempts:
                att_dict = {
                    'id': att.id,
                    'candidate_id': att.candidate_id,
                    'score': att.score,
                    'total_questions': att.total_questions,
                    'correct_answers': att.correct_answers,
                    'start_time': att.start_time.isoformat() if att.start_time else None,
                    'end_time': att.end_time.isoformat() if att.end_time else None,
                    'answers': att.answers
                }
                # certificate (if any)
                if att.certificate:
                    att_dict['certificate'] = {
                        'id': att.certificate.id,
                        'certificate_number': att.certificate.certificate_number,
                        'issue_date': att.certificate.issue_date.isoformat() if att.certificate.issue_date else None,
                        'certificate_path': att.certificate.certificate_path,
                        'quiz_title': att.certificate.quiz_title,
                        'score': att.certificate.score
                    }
                qdict['attempts'].append(att_dict)

            data.append(qdict)

        ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
        fname = os.path.join(BACKUP_DIR, f'quizzes_backup_{ts}.json')
        with open(fname, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"Backup written to: {fname}")
        return fname


def clear_all():
    with app.app_context():
        quizzes = Quiz.query.all()
        quiz_ids = [q.id for q in quizzes]
        if not quiz_ids:
            print("No quizzes found. Nothing to delete.")
            return

        # Delete certificates for attempts belonging to these quizzes
        attempts = QuizAttempt.query.filter(QuizAttempt.quiz_id.in_(quiz_ids)).all()
        attempt_ids = [a.id for a in attempts]
        if attempt_ids:
            Certificate.query.filter(Certificate.quiz_attempt_id.in_(attempt_ids)).delete(synchronize_session=False)
            db.session.commit()
            print(f"Deleted certificates for {len(attempt_ids)} attempts")

        # Delete attempts
        QuizAttempt.query.filter(QuizAttempt.quiz_id.in_(quiz_ids)).delete(synchronize_session=False)
        db.session.commit()
        print(f"Deleted quiz attempts for quizzes: {quiz_ids}")

        # Delete questions
        QuizQuestion.query.filter(QuizQuestion.quiz_id.in_(quiz_ids)).delete(synchronize_session=False)
        db.session.commit()
        print(f"Deleted questions for quizzes: {quiz_ids}")

        # Delete quizzes
        Quiz.query.filter(Quiz.id.in_(quiz_ids)).delete(synchronize_session=False)
        db.session.commit()
        print(f"Deleted quizzes: {quiz_ids}")


if __name__ == '__main__':
    print("This will backup all quizzes then delete them. Type DELETE to proceed.")
    confirm = input('Type DELETE to continue: ').strip()
    if confirm != 'DELETE':
        print('Aborted.')
        exit(0)

    print('Backing up...')
    backup_file = backup_all()
    print('Backup complete.')

    print('Proceeding to delete quizzes...')
    clear_all()
    print('Done. If you need to restore, use the backup file:', backup_file)
