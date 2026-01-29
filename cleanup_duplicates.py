import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models.model import Quiz, QuizQuestion
from sqlalchemy import text

def cleanup_duplicates():
    with app.app_context():
        # Find the master quiz
        quiz = Quiz.query.filter_by(title="CareerConnect Skill Aptitude Assessment").first()
        if not quiz:
            print("Master quiz not found.")
            return

        print(f"Cleaning up duplicates for quiz ID: {quiz.id}")

        # Get all questions for this quiz
        questions = QuizQuestion.query.filter_by(quiz_id=quiz.id).all()

        # Group by question text to find duplicates
        seen_questions = {}
        duplicates = []

        for question in questions:
            if question.question_text in seen_questions:
                duplicates.append(question.id)
            else:
                seen_questions[question.question_text] = question.id

        if duplicates:
            print(f"Found {len(duplicates)} duplicate questions. Removing them...")

            # Delete duplicates
            for dup_id in duplicates:
                db.session.delete(QuizQuestion.query.get(dup_id))

            db.session.commit()
            print(f"✓ Removed {len(duplicates)} duplicate questions!")
        else:
            print("No duplicates found.")

        # Verify final counts
        total_questions = QuizQuestion.query.filter_by(quiz_id=quiz.id).count()
        print(f"✓ Total questions after cleanup: {total_questions}")

        # Count by skill
        skills = ["Python", "C", "C++", "Soft Skills"]
        for skill in skills:
            count = QuizQuestion.query.filter_by(quiz_id=quiz.id, skill=skill).count()
            print(f"✓ {skill} questions: {count}")

if __name__ == "__main__":
    cleanup_duplicates()
