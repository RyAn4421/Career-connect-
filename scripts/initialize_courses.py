"""
Script to initialize default courses in the database
Run this script to add initial courses like Python, JavaScript, etc.
"""

from app import app
from models.model import db, Course

def initialize_courses():
    """Initialize default courses"""
    with app.app_context():
        # Check if courses already exist
        existing_courses = Course.query.all()
        if existing_courses:
            print(f"Found {len(existing_courses)} existing courses. Skipping initialization.")
            return
        
        courses_data = [
            {
                'name': 'Python',
                'description': 'Master Python programming from basics to advanced topics including web development, data science, and machine learning.',
                'category': 'Programming',
                'icon': '🐍'
            },
            {
                'name': 'JavaScript',
                'description': 'Learn JavaScript for frontend and backend development, including modern frameworks like React, Vue, and Node.js.',
                'category': 'Programming',
                'icon': '📜'
            },
            {
                'name': 'Java',
                'description': 'Comprehensive Java programming course covering OOP, Spring Framework, and enterprise development.',
                'category': 'Programming',
                'icon': '☕'
            },
            {
                'name': 'C++',
                'description': 'Learn C++ programming for system development, game development, and high-performance applications.',
                'category': 'Programming',
                'icon': '⚙️'
            },
            {
                'name': 'Data Science',
                'description': 'Master data science with Python, including data analysis, visualization, and machine learning.',
                'category': 'Data Science',
                'icon': '📊'
            },
            {
                'name': 'Web Development',
                'description': 'Full-stack web development covering HTML, CSS, JavaScript, and modern frameworks.',
                'category': 'Web Development',
                'icon': '🌐'
            },
            {
                'name': 'Machine Learning',
                'description': 'Deep dive into machine learning algorithms, neural networks, and AI applications.',
                'category': 'Artificial Intelligence',
                'icon': '🤖'
            },
            {
                'name': 'Cloud Computing',
                'description': 'Learn cloud platforms like AWS, Azure, and GCP for scalable application deployment.',
                'category': 'DevOps',
                'icon': '☁️'
            }
        ]
        
        for course_data in courses_data:
            course = Course(**course_data)
            db.session.add(course)
        
        db.session.commit()
        print(f"Successfully initialized {len(courses_data)} courses!")

if __name__ == '__main__':
    initialize_courses()

