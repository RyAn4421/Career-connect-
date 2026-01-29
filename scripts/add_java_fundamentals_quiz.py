"""
Script to add Java Fundamentals quiz with 60 questions
Run this script to create the quiz and add all questions
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set console encoding to UTF-8
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from models.model import db, Quiz, QuizQuestion, Admin
from config import Config

# Create minimal Flask app for database operations
app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

def add_java_fundamentals_quiz():
    """Add Java Fundamentals quiz with all questions"""
    with app.app_context():
        # Get the first admin user (or create one if doesn't exist)
        admin = Admin.query.first()
        if not admin:
            print("No admin user found. Please create an admin first.")
            return
        
        # Check if quiz already exists
        existing_quiz = Quiz.query.filter_by(title="Java Fundamentals").first()
        if existing_quiz:
            print(f"Quiz 'Java Fundamentals' already exists with ID {existing_quiz.id}")
            # Delete existing questions if any
            QuizQuestion.query.filter_by(quiz_id=existing_quiz.id).delete()
            quiz = existing_quiz
        else:
            # Create new quiz
            quiz = Quiz(
                title="Java Fundamentals",
                description="Comprehensive Java fundamentals quiz covering core concepts, OOP, collections, and more",
                category="Java",
                difficulty="hard",
                duration_minutes=90,
                passing_score=70,
                is_active=True,
                created_by=admin.id
            )
            db.session.add(quiz)
            db.session.flush()  # Get the quiz ID
        
        # Questions data - Correct Answer A (1-15)
        questions_a = [
            {
                "question_text": "What is Java primarily used for?",
                "option_a": "Developing platform-independent applications",
                "option_b": "Designing hardware circuits",
                "option_c": "Managing databases only",
                "option_d": "Writing assembly-level programs",
                "correct_answer": "A"
            },
            {
                "question_text": "Which company originally developed Java?",
                "option_a": "Sun Microsystems",
                "option_b": "Microsoft",
                "option_c": "Oracle",
                "option_d": "IBM",
                "correct_answer": "A"
            },
            {
                "question_text": "Which keyword is used to define a class in Java?",
                "option_a": "class",
                "option_b": "define",
                "option_c": "struct",
                "option_d": "object",
                "correct_answer": "A"
            },
            {
                "question_text": "Java source files are saved with which extension?",
                "option_a": ".java",
                "option_b": ".class",
                "option_c": ".exe",
                "option_d": ".jar",
                "correct_answer": "A"
            },
            {
                "question_text": "Which method is the entry point of a Java program?",
                "option_a": "main()",
                "option_b": "start()",
                "option_c": "run()",
                "option_d": "init()",
                "correct_answer": "A"
            },
            {
                "question_text": "Which of these is a valid Java identifier?",
                "option_a": "totalCount",
                "option_b": "2count",
                "option_c": "total-count",
                "option_d": "total count",
                "correct_answer": "A"
            },
            {
                "question_text": "Java is a ______ language.",
                "option_a": "Object-Oriented",
                "option_b": "Assembly",
                "option_c": "Procedural only",
                "option_d": "Machine-level",
                "correct_answer": "A"
            },
            {
                "question_text": "Which keyword is used to create an object in Java?",
                "option_a": "new",
                "option_b": "create",
                "option_c": "object",
                "option_d": "alloc",
                "correct_answer": "A"
            },
            {
                "question_text": "Which of the following is a primitive data type?",
                "option_a": "int",
                "option_b": "String",
                "option_c": "Array",
                "option_d": "Object",
                "correct_answer": "A"
            },
            {
                "question_text": "Java programs are compiled into ______.",
                "option_a": "Bytecode",
                "option_b": "Machine code",
                "option_c": "Assembly code",
                "option_d": "Source code",
                "correct_answer": "A"
            },
            {
                "question_text": "Which JVM component executes bytecode?",
                "option_a": "Execution Engine",
                "option_b": "Class Loader",
                "option_c": "Compiler",
                "option_d": "Interpreter only",
                "correct_answer": "A"
            },
            {
                "question_text": "Which operator is used for addition in Java?",
                "option_a": "+",
                "option_b": "add",
                "option_c": "plus",
                "option_d": "sum",
                "correct_answer": "A"
            },
            {
                "question_text": "Which statement is used to print output?",
                "option_a": "System.out.println()",
                "option_b": "print()",
                "option_c": "echo()",
                "option_d": "write()",
                "correct_answer": "A"
            },
            {
                "question_text": "Java supports which memory management technique?",
                "option_a": "Garbage Collection",
                "option_b": "Manual deletion",
                "option_c": "Pointer arithmetic",
                "option_d": "Stack-only memory",
                "correct_answer": "A"
            },
            {
                "question_text": "Which keyword is used to stop inheritance?",
                "option_a": "final",
                "option_b": "static",
                "option_c": "private",
                "option_d": "protected",
                "correct_answer": "A"
            }
        ]
        
        # Questions data - Correct Answer B (16-30)
        questions_b = [
            {
                "question_text": "Which keyword is used to inherit a class?",
                "option_a": "implement",
                "option_b": "extends",
                "option_c": "inherits",
                "option_d": "uses",
                "correct_answer": "B"
            },
            {
                "question_text": "Which access modifier makes a member visible everywhere?",
                "option_a": "private",
                "option_b": "public",
                "option_c": "protected",
                "option_d": "default",
                "correct_answer": "B"
            },
            {
                "question_text": "Which loop executes at least once?",
                "option_a": "for",
                "option_b": "do-while",
                "option_c": "while",
                "option_d": "foreach",
                "correct_answer": "B"
            },
            {
                "question_text": "Which keyword is used to handle exceptions?",
                "option_a": "catch",
                "option_b": "try",
                "option_c": "throw",
                "option_d": "throws",
                "correct_answer": "B"
            },
            {
                "question_text": "Which collection does not allow duplicate elements?",
                "option_a": "List",
                "option_b": "Set",
                "option_c": "ArrayList",
                "option_d": "Vector",
                "correct_answer": "B"
            },
            {
                "question_text": "Which package is automatically imported in Java?",
                "option_a": "java.io",
                "option_b": "java.lang",
                "option_c": "java.util",
                "option_d": "java.net",
                "correct_answer": "B"
            },
            {
                "question_text": "Which keyword refers to the current object?",
                "option_a": "current",
                "option_b": "this",
                "option_c": "super",
                "option_d": "self",
                "correct_answer": "B"
            },
            {
                "question_text": "Which of these is not an OOP principle?",
                "option_a": "Inheritance",
                "option_b": "Compilation",
                "option_c": "Polymorphism",
                "option_d": "Encapsulation",
                "correct_answer": "B"
            },
            {
                "question_text": "Which keyword is used to call parent class constructor?",
                "option_a": "this",
                "option_b": "super",
                "option_c": "parent",
                "option_d": "base",
                "correct_answer": "B"
            },
            {
                "question_text": "Which exception occurs when dividing by zero?",
                "option_a": "NullPointerException",
                "option_b": "ArithmeticException",
                "option_c": "NumberFormatException",
                "option_d": "IOException",
                "correct_answer": "B"
            },
            {
                "question_text": "Which interface is used to create threads?",
                "option_a": "Thread",
                "option_b": "Runnable",
                "option_c": "Executor",
                "option_d": "Callable",
                "correct_answer": "B"
            },
            {
                "question_text": "Which keyword is used to define constants?",
                "option_a": "static",
                "option_b": "final",
                "option_c": "const",
                "option_d": "immutable",
                "correct_answer": "B"
            },
            {
                "question_text": "Which data structure follows FIFO?",
                "option_a": "Stack",
                "option_b": "Queue",
                "option_c": "Tree",
                "option_d": "Graph",
                "correct_answer": "B"
            },
            {
                "question_text": "Which keyword is used to exit a loop?",
                "option_a": "stop",
                "option_b": "break",
                "option_c": "exit",
                "option_d": "return",
                "correct_answer": "B"
            },
            {
                "question_text": "Which operator compares two values?",
                "option_a": "=",
                "option_b": "==",
                "option_c": "equals",
                "option_d": "compare",
                "correct_answer": "B"
            }
        ]
        
        # Questions data - Correct Answer C (31-45)
        questions_c = [
            {
                "question_text": "Which collection allows duplicate values?",
                "option_a": "Set",
                "option_b": "Map",
                "option_c": "List",
                "option_d": "Tree",
                "correct_answer": "C"
            },
            {
                "question_text": "Which exception is unchecked?",
                "option_a": "IOException",
                "option_b": "SQLException",
                "option_c": "NullPointerException",
                "option_d": "ClassNotFoundException",
                "correct_answer": "C"
            },
            {
                "question_text": "Which keyword is used to define an interface?",
                "option_a": "class",
                "option_b": "abstract",
                "option_c": "interface",
                "option_d": "implements",
                "correct_answer": "C"
            },
            {
                "question_text": "Which memory area stores objects?",
                "option_a": "Stack",
                "option_b": "Register",
                "option_c": "Heap",
                "option_d": "Cache",
                "correct_answer": "C"
            },
            {
                "question_text": "Which class is the superclass of all classes?",
                "option_a": "Class",
                "option_b": "Main",
                "option_c": "Object",
                "option_d": "Root",
                "correct_answer": "C"
            },
            {
                "question_text": "Which keyword prevents method overriding?",
                "option_a": "static",
                "option_b": "private",
                "option_c": "final",
                "option_d": "abstract",
                "correct_answer": "C"
            },
            {
                "question_text": "Which method converts string to integer?",
                "option_a": "toInt()",
                "option_b": "convert()",
                "option_c": "Integer.parseInt()",
                "option_d": "valueOfInt()",
                "correct_answer": "C"
            },
            {
                "question_text": "Which Java feature supports multiple inheritance?",
                "option_a": "Classes",
                "option_b": "Abstract classes",
                "option_c": "Interfaces",
                "option_d": "Objects",
                "correct_answer": "C"
            },
            {
                "question_text": "Which stream is used for byte data?",
                "option_a": "Reader",
                "option_b": "Writer",
                "option_c": "InputStream",
                "option_d": "Scanner",
                "correct_answer": "C"
            },
            {
                "question_text": "Which keyword is used to create packages?",
                "option_a": "include",
                "option_b": "module",
                "option_c": "package",
                "option_d": "import",
                "correct_answer": "C"
            },
            {
                "question_text": "Which operator is used for logical AND?",
                "option_a": "&",
                "option_b": "and",
                "option_c": "&&",
                "option_d": "||",
                "correct_answer": "C"
            },
            {
                "question_text": "Which collection stores key-value pairs?",
                "option_a": "List",
                "option_b": "Set",
                "option_c": "Map",
                "option_d": "Queue",
                "correct_answer": "C"
            },
            {
                "question_text": "Which keyword allows method overriding?",
                "option_a": "static",
                "option_b": "final",
                "option_c": "virtual",
                "option_d": "override",
                "correct_answer": "C"
            },
            {
                "question_text": "Which class handles user input?",
                "option_a": "Input",
                "option_b": "Reader",
                "option_c": "Scanner",
                "option_d": "System",
                "correct_answer": "C"
            },
            {
                "question_text": "Which keyword is used to throw an exception?",
                "option_a": "catch",
                "option_b": "try",
                "option_c": "throw",
                "option_d": "throws",
                "correct_answer": "C"
            }
        ]
        
        # Questions data - Correct Answer D (46-60)
        questions_d = [
            {
                "question_text": "Which Java feature ensures security?",
                "option_a": "Compilation",
                "option_b": "Multithreading",
                "option_c": "Inheritance",
                "option_d": "Bytecode verification",
                "correct_answer": "D"
            },
            {
                "question_text": "Which method starts a thread?",
                "option_a": "execute()",
                "option_b": "run()",
                "option_c": "init()",
                "option_d": "start()",
                "correct_answer": "D"
            },
            {
                "question_text": "Which operator is used for modulus?",
                "option_a": "/",
                "option_b": "*",
                "option_c": "-",
                "option_d": "%",
                "correct_answer": "D"
            },
            {
                "question_text": "Which keyword is used for abstraction?",
                "option_a": "interface",
                "option_b": "virtual",
                "option_c": "static",
                "option_d": "abstract",
                "correct_answer": "D"
            },
            {
                "question_text": "Which class is used for file handling?",
                "option_a": "FileReader",
                "option_b": "FileWriter",
                "option_c": "Path",
                "option_d": "File",
                "correct_answer": "D"
            },
            {
                "question_text": "Which loop is best when iteration count is known?",
                "option_a": "while",
                "option_b": "do-while",
                "option_c": "foreach",
                "option_d": "for",
                "correct_answer": "D"
            },
            {
                "question_text": "Which keyword allows access within the same package?",
                "option_a": "public",
                "option_b": "private",
                "option_c": "protected",
                "option_d": "default",
                "correct_answer": "D"
            },
            {
                "question_text": "Which tool compiles Java code?",
                "option_a": "JVM",
                "option_b": "JRE",
                "option_c": "JDK",
                "option_d": "javac",
                "correct_answer": "D"
            },
            {
                "question_text": "Which exception is thrown when array index is invalid?",
                "option_a": "NullPointerException",
                "option_b": "ArithmeticException",
                "option_c": "IOException",
                "option_d": "ArrayIndexOutOfBoundsException",
                "correct_answer": "D"
            },
            {
                "question_text": "Which method compares string content?",
                "option_a": "==",
                "option_b": "compare",
                "option_c": "match",
                "option_d": "equals()",
                "correct_answer": "D"
            },
            {
                "question_text": "Which concept allows same method name with different parameters?",
                "option_a": "Inheritance",
                "option_b": "Overriding",
                "option_c": "Abstraction",
                "option_d": "Overloading",
                "correct_answer": "D"
            },
            {
                "question_text": "Which keyword is used to import packages?",
                "option_a": "include",
                "option_b": "using",
                "option_c": "require",
                "option_d": "import",
                "correct_answer": "D"
            },
            {
                "question_text": "Which collection is synchronized?",
                "option_a": "ArrayList",
                "option_b": "HashSet",
                "option_c": "HashMap",
                "option_d": "Vector",
                "correct_answer": "D"
            },
            {
                "question_text": "Which Java feature supports portability?",
                "option_a": "Platform dependency",
                "option_b": "Native execution",
                "option_c": "Machine code",
                "option_d": "JVM",
                "correct_answer": "D"
            },
            {
                "question_text": "Which architecture does Java follow?",
                "option_a": "Compiler-based",
                "option_b": "Interpreter-based",
                "option_c": "Procedural",
                "option_d": "WORA (Write Once, Run Anywhere)",
                "correct_answer": "D"
            }
        ]
        
        # Combine all questions
        all_questions = questions_a + questions_b + questions_c + questions_d
        
        # Add all questions to the quiz
        for question_data in all_questions:
            question = QuizQuestion(
                quiz_id=quiz.id,
                question_text=question_data["question_text"],
                option_a=question_data["option_a"],
                option_b=question_data["option_b"],
                option_c=question_data["option_c"],
                option_d=question_data["option_d"],
                correct_answer=question_data["correct_answer"],
                level=2,  # Hard level as requested
                skill="Java",
                difficulty_weight=1.5  # Higher weight for hard questions
            )
            db.session.add(question)
        
        db.session.commit()
        print(f"✅ Successfully created 'Java Fundamentals' quiz with {len(all_questions)} questions!")
        print(f"Quiz ID: {quiz.id}")
        print(f"Difficulty: {quiz.difficulty}")
        print(f"Category: {quiz.category}")
        print(f"Duration: {quiz.duration_minutes} minutes")
        print(f"Passing Score: {quiz.passing_score}%")

if __name__ == '__main__':
    add_java_fundamentals_quiz()

