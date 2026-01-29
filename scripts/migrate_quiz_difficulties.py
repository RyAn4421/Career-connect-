"""
Migration helper: normalize quiz difficulty values to six-level scheme.
Maps:
  "easy" -> "easy-1"
  "medium" -> "medium-1"
  "hard" -> "hard-1"

Run with:
    .ai\Scripts\activate   # (or activate your venv)
    python scripts/migrate_quiz_difficulties.py

This script uses the Flask app context from `app.py` and will commit changes.
"""

from app import app, db
from models.model import Quiz

MAPPING = {
    'easy': 'easy-1',
    'medium': 'medium-1',
    'hard': 'hard-1'
}

def normalize():
    with app.app_context():
        quizzes = Quiz.query.all()
        updated = []
        for q in quizzes:
            if q.difficulty:
                key = q.difficulty.strip().lower()
                if key in MAPPING:
                    new = MAPPING[key]
                    print(f"Updating Quiz(id={q.id}, title='{q.title}') {q.difficulty} -> {new}")
                    q.difficulty = new
                    db.session.add(q)
                    updated.append(q.id)
        if updated:
            try:
                db.session.commit()
                print(f"Committed {len(updated)} quizzes.")
            except Exception as e:
                db.session.rollback()
                print("Failed to commit changes:", e)
        else:
            print("No quizzes needed updating.")

if __name__ == '__main__':
    normalize()
