import os
import sys
# Ensure project root is on PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, db
from models.model import Quiz, QuizQuestion


def add_python_fundamentals():
    with app.app_context():
        quiz = Quiz.query.filter_by(title="Python Fundamentals").first()
        if not quiz:
            quiz = Quiz(
                title="Python Fundamentals",
                description="Fundamental Python knowledge assessment (60 questions).",
                category="Python",
                duration_minutes=60,
                passing_score=85,
                difficulty="easy",
                created_by=1
            )
            db.session.add(quiz)
            db.session.commit()
            print(f"Created quiz: {quiz.title} (id={quiz.id})")
        else:
            print(f"Quiz already exists: {quiz.title} (id={quiz.id})")

        # Questions from the provided list
        questions = [
            # 1-15 Correct = A
            ("What does print(\"Hello\") do?", ["Prints text", "Reads input", "Creates variable", "Errors"], "A", 1),
            ("Which is a valid variable name?", ["my_value", "2value", "value-name", "value name"], "A", 1),
            ("What is the output of len(\"cat\")?", ["3", "2", "1", "Error"], "A", 1),
            ("Which of these is a Python keyword?", ["def", "main", "define", "func"], "A", 1),
            ("Which operator is used for exponentiation?", ["**", "^", "//", "%"], "A", 1),
            ("Which data type is a list?", ["[1,2,3]", "(1,2,3)", "{1,2,3}", "\"123\""], "A", 1),
            ("What is the output of print(5+5)?", ["10", "55", "\"10\"", "Error"], "A", 1),
            ("Which function converts to integer?", ["int()", "str()", "float()", "bool()"], "A", 1),
            ("What is the index of the first element in Python?", ["0", "1", "2", "-1"], "A", 1),
            ("Which is a boolean value?", ["True", "YES", "1==2", "truth"], "A", 1),
            ("What does input() do?", ["Reads user input", "Prints text", "Exits program", "Converts data"], "A", 1),
            ("Which symbol starts a comment?", ["#", "//", "<!-- -->", "**"], "A", 1),
            ("What is type(\"hello\")?", ["str", "int", "list", "function"], "A", 1),
            ("Which operator checks equality?", ["==", "=", "!=", ":="], "A", 1),
            ("Python files use extension:", [".py", ".python", ".pt", ".txt"], "A", 1),

            # 16-30 Correct = B
            ("What is the output of print(\"5\" + \"3\")?", ["8", "53", "Error", "None"], "B", 2),
            ("Which creates a tuple?", ["[]", "()", "{}", "tuple[]"], "B", 2),
            ("Which converts to string?", ["int()", "str()", "float()", "list()"], "B", 2),
            ("What is 3 // 2?", ["1.5", "1", "2", "0"], "B", 2),
            ("Which is a dictionary?", ["[]", "{\"a\":1}", "(1,2)", "{\"a\",\"b\"}"], "B", 2),
            ("What does range(3) produce?", ["[1,2,3]", "0,1,2", "(0,1,2,3)", "Error"], "B", 2),
            ("Which operator performs floor division?", ["/", "//", "%", "**"], "B", 2),
            ("What is the output of bool(0)?", ["True", "False", "0", "Error"], "B", 2),
            ("Which data type is immutable?", ["list", "tuple", "dict", "set"], "B", 2),
            ("Which loop is used for iterating over items?", ["while", "for", "loop", "iterate"], "B", 2),
            ("The correct syntax for a function is:", ["func my():", "def my():", "function my():", "create my():"], "B", 2),
            ("Output of \"hello\".upper()?", ["hello", "HELLO", "Hello", "hELLO"], "B", 2),
            ("The append() method works with:", ["tuple", "list", "string", "dict"], "B", 2),
            ("Which is used to handle errors?", ["repeat-except", "try-except", "do-except", "error-catch"], "B", 2),
            ("What does \"5\" * 3 output?", ["15", "555", "5*3", "Error"], "B", 2),

            # 31-45 Correct = C
            ("What is the output of print(type([]))?", ["tuple", "string", "list", "dict"], "C", 3),
            ("What does .pop() do in lists?", ["Inserts item", "Sorts list", "Removes last item", "Clears list"], "C", 3),
            ("{\"a\",\"b\",\"c\"} is a:", ["list", "tuple", "set", "dict"], "C", 3),
            ("What is indentation used for?", ["spacing only", "comments", "defining code blocks", "printing output"], "C", 3),
            ("Output of len([1,2,3,4])?", ["2", "3", "4", "5"], "C", 3),
            ("What does .keys() belong to?", ["list", "set", "dict", "tuple"], "C", 3),
            ("How do you start a class?", ["class: MyClass", "new class MyClass", "class MyClass:", "make class MyClass"], "C", 3),
            ("Output of print(min(3,7,1))?", ["7", "3", "1", "0"], "C", 3),
            ("What is slicing used for?", ["indentation", "comments", "extracting parts of sequence", "deleting variables"], "C", 3),
            ("Which function gives absolute value?", ["sum()", "round()", "abs()", "max()"], "C", 3),
            ("Output of \"abc\".replace(\"a\",\"z\"):", ["abc", "zbc", "azc", "cab"], "C", 3),
            ("Python uses which type of typing?", ["static", "manual", "dynamic", "secure"], "C", 3),
            ("What does list(\"hi\") produce?", ["[\"hi\"]", "error", "[\"h\",\"i\"]", "(\"h\",\"i\")"], "C", 3),
            ("What is 3 != 4?", ["False", "Error", "True", "None"], "C", 3),
            ("Which creates an empty list?", ["{}", "()", "[]", "empty()"], "C", 3),

            # 46-60 Correct = D
            ("Which method removes all elements of a list?", ["remove()", "pop()", "delete()", "clear()"], "D", 4),
            ("What is the output of print(type({}))?", ["set", "list", "tuple", "dict"], "D", 4),
            ("Which operator is NOT logical?", ["and", "or", "not", "plus (+)"], "D", 4),
            ("open(\"file.txt\") opens file in:", ["write mode", "append mode", "binary", "read mode by default"], "D", 4),
            ("Which ends a loop early?", ["stop", "exit", "skip", "break"], "D", 4),
            ("Which keyword is used in classes?", ["object", "classof", "blueprint", "class"], "D", 4),
            ("\"Hello\".find(\"z\") returns:", ["True", "0", "None", "-1"], "D", 4),
            ("What is the output of print(2 in [1,2,3])?", ["False", "None", "Error", "True"], "D", 4),
            ("Which operator concatenates strings?", ["*", "/", "-", "+"], "D", 4),
            ("Which method sorts a list in place?", ["trim()", "size()", "filter()", "sort()"], "D", 4),
            ("What does continue do?", ["ends loop", "repeats loop", "pauses loop", "skips to next iteration"], "D", 4),
            ("Output of print(bool(\"hello\"))?", ["False", "None", "0", "True"], "D", 4),
            ("Which creates an empty dictionary?", ["[]", "()", "set()", "{}"], "D", 4),
            ("What does \"Hello\".lower() return?", ["hello", "hEllO", "HELLO", "hello"], "D", 4),
            ("What is used to install packages?", ["python install", "add module", "pip new", "pip install"], "D", 4),
        ]

        added = 0
        for qtext, opts, correct, level in questions:
            existing = QuizQuestion.query.filter_by(quiz_id=quiz.id, question_text=qtext).first()
            if existing:
                continue
            q = QuizQuestion(
                quiz_id=quiz.id,
                question_text=qtext,
                option_a=opts[0],
                option_b=opts[1],
                option_c=opts[2],
                option_d=opts[3],
                correct_answer=correct,
                level=level,
                skill="Python",
                explanation="",
                difficulty_weight=1.0
            )
            db.session.add(q)
            added += 1

        db.session.commit()
        total = QuizQuestion.query.filter_by(quiz_id=quiz.id).count()
        print(f"Added {added} questions. Total questions for quiz (id={quiz.id}): {total}")


if __name__ == '__main__':
    add_python_fundamentals()
