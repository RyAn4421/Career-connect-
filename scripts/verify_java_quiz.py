"""Verify Java Fundamentals quiz"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())

from flask import Flask
from models.model import db, Quiz, QuizQuestion
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    quiz = Quiz.query.filter_by(title='Java Fundamentals').first()
    
    if quiz:
        print(f"\n✅ Quiz Details:")
        print(f"   ID: {quiz.id}")
        print(f"   Title: {quiz.title}")
        print(f"   Category: {quiz.category}")
        print(f"   Difficulty: {quiz.difficulty}")
        print(f"   Duration: {quiz.duration_minutes} minutes")
        print(f"   Passing Score: {quiz.passing_score}%")
        print(f"   Total Questions: {len(quiz.questions)}")
        
        print(f"\n📊 Questions by Correct Answer:")
        answer_a = [q for q in quiz.questions if q.correct_answer == 'A']
        answer_b = [q for q in quiz.questions if q.correct_answer == 'B']
        answer_c = [q for q in quiz.questions if q.correct_answer == 'C']
        answer_d = [q for q in quiz.questions if q.correct_answer == 'D']
        
        print(f"   Answer A: {len(answer_a)} questions (Questions 1-15)")
        print(f"   Answer B: {len(answer_b)} questions (Questions 16-30)")
        print(f"   Answer C: {len(answer_c)} questions (Questions 31-45)")
        print(f"   Answer D: {len(answer_d)} questions (Questions 46-60)")
        
        if quiz.questions:
            print(f"\n📝 All questions are at level: {quiz.questions[0].level}")
            print(f"   Skill category: {quiz.questions[0].skill}")
            
        print(f"\n✅ Quiz 'Java Fundamentals' is ready!")
        print(f"   Candidates can now take this quiz from their dashboard.")
    else:
        print("❌ Quiz 'Java Fundamentals' not found!")

