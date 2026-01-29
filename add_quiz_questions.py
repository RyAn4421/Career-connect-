import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models.model import Quiz, QuizQuestion

def add_questions():
    with app.app_context():
        # Find the master quiz
        quiz = Quiz.query.filter_by(title="CareerConnect Skill Aptitude Assessment").first()
        if not quiz:
            print("Master quiz not found. Creating it...")
            quiz = Quiz(
                title="CareerConnect Skill Aptitude Assessment",
                description="60-question adaptive assessment across Python, C, C++, and Soft Skills with AI scoring.",
                category="Mixed Skills",
                duration_minutes=60,
                passing_score=85,
                difficulty="medium",
                created_by=1  # Assuming admin ID 1
            )
            db.session.add(quiz)
            db.session.commit()

        print(f"Adding questions to quiz ID: {quiz.id}")

        # Python Questions (15 questions, levels 1-6)
        python_questions = [
            # Level 1 (Easy)
            {
                "question": "What is the output of print('Hello, World!') in Python?",
                "options": ["Hello, World!", "Error", "Nothing", "Hello World"],
                "correct": "A",
                "level": 1,
                "skill": "Python",
                "explanation": "The print() function outputs the string to the console."
            },
            {
                "question": "Which of the following is a valid variable name in Python?",
                "options": ["1variable", "variable_1", "variable-name", "variable name"],
                "correct": "B",
                "level": 1,
                "skill": "Python",
                "explanation": "Variable names can contain letters, numbers, and underscores, but cannot start with a number or contain spaces/hyphens."
            },
            {
                "question": "What does the 'len()' function do in Python?",
                "options": ["Returns the length of a string or list", "Converts to lowercase", "Finds the maximum value", "Sorts the data"],
                "correct": "A",
                "level": 1,
                "skill": "Python",
                "explanation": "len() returns the number of items in a container."
            },
            # Level 2
            {
                "question": "What is the result of 5 // 2 in Python?",
                "options": ["2.5", "2", "3", "Error"],
                "correct": "B",
                "level": 2,
                "skill": "Python",
                "explanation": "// is floor division operator that returns the quotient without remainder."
            },
            {
                "question": "Which data type is mutable in Python?",
                "options": ["String", "Tuple", "List", "Integer"],
                "correct": "C",
                "level": 2,
                "skill": "Python",
                "explanation": "Lists are mutable, meaning their contents can be changed after creation."
            },
            # Level 3
            {
                "question": "What does the 'range(5)' function return?",
                "options": ["[0,1,2,3,4]", "A range object", "[1,2,3,4,5]", "Error"],
                "correct": "B",
                "level": 3,
                "skill": "Python",
                "explanation": "range() returns a range object that generates numbers on demand."
            },
            {
                "question": "How do you create a dictionary in Python?",
                "options": ["{}", "[]", "()", "dict()"],
                "correct": "A",
                "level": 3,
                "skill": "Python",
                "explanation": "{} creates an empty dictionary."
            },
            # Level 4
            {
                "question": "What is the purpose of the 'with' statement in Python?",
                "options": ["Loop control", "Exception handling", "Resource management", "Function definition"],
                "correct": "C",
                "level": 4,
                "skill": "Python",
                "explanation": "The 'with' statement is used for proper resource management, automatically closing files, etc."
            },
            {
                "question": "What does 'is' operator check in Python?",
                "options": ["Value equality", "Identity equality", "Type equality", "Reference equality"],
                "correct": "B",
                "level": 4,
                "skill": "Python",
                "explanation": "'is' checks if two variables refer to the same object in memory."
            },
            # Level 5
            {
                "question": "What is a lambda function in Python?",
                "options": ["A named function", "An anonymous function", "A recursive function", "A built-in function"],
                "correct": "B",
                "level": 5,
                "skill": "Python",
                "explanation": "Lambda functions are small anonymous functions defined with the lambda keyword."
            },
            {
                "question": "What does the 'yield' keyword do?",
                "options": ["Returns a value and ends function", "Creates a generator", "Raises an exception", "Imports a module"],
                "correct": "B",
                "level": 5,
                "skill": "Python",
                "explanation": "'yield' turns a function into a generator function."
            },
            # Level 6 (Hard)
            {
                "question": "What is the Global Interpreter Lock (GIL) in Python?",
                "options": ["A threading mechanism", "A memory management tool", "A mutex for thread safety", "A garbage collector"],
                "correct": "C",
                "level": 6,
                "skill": "Python",
                "explanation": "GIL is a mutex that protects access to Python objects, preventing multiple threads from executing Python bytecodes simultaneously."
            },
            {
                "question": "What is method resolution order (MRO) in Python?",
                "options": ["Order of method execution", "Order of class inheritance lookup", "Order of function calls", "Order of variable assignment"],
                "correct": "B",
                "level": 6,
                "skill": "Python",
                "explanation": "MRO determines the order in which base classes are searched when executing a method."
            },
            {
                "question": "What does '__slots__' do in a Python class?",
                "options": ["Creates class methods", "Restricts attribute creation", "Defines static methods", "Creates properties"],
                "correct": "B",
                "level": 6,
                "skill": "Python",
                "explanation": "'__slots__' allows you to explicitly declare data members and prevent the creation of __dict__ and __weakref__."
            },
            {
                "question": "What is the purpose of 'super()' in Python?",
                "options": ["Calls parent class methods", "Creates superclass", "Overrides methods", "Defines inheritance"],
                "correct": "A",
                "level": 6,
                "skill": "Python",
                "explanation": "super() is used to call methods from parent classes in inheritance."
            }
        ]

        # C Programming Questions (15 questions)
        c_questions = [
            # Level 1
            {
                "question": "What is the correct way to declare a variable in C?",
                "options": ["int x;", "variable x;", "x = int;", "declare int x;"],
                "correct": "A",
                "level": 1,
                "skill": "C",
                "explanation": "In C, variables are declared with data type followed by variable name."
            },
            {
                "question": "What does 'printf()' function do?",
                "options": ["Reads input", "Prints output", "Calculates sum", "Compares values"],
                "correct": "B",
                "level": 1,
                "skill": "C",
                "explanation": "printf() is used to print formatted output to the console."
            },
            {
                "question": "What is the file extension for C programs?",
                "options": [".cpp", ".c", ".java", ".py"],
                "correct": "B",
                "level": 1,
                "skill": "C",
                "explanation": "C source files have .c extension."
            },
            # Level 2
            {
                "question": "What is the size of 'int' data type in C (typically)?",
                "options": ["1 byte", "2 bytes", "4 bytes", "8 bytes"],
                "correct": "C",
                "level": 2,
                "skill": "C",
                "explanation": "In most systems, int is 4 bytes (32 bits)."
            },
            {
                "question": "Which operator is used for address of a variable?",
                "options": ["*", "&", "%", "#"],
                "correct": "B",
                "level": 2,
                "skill": "C",
                "explanation": "& operator gives the address of a variable."
            },
            # Level 3
            {
                "question": "What is a pointer in C?",
                "options": ["A data type", "A variable that stores memory address", "A function", "A keyword"],
                "correct": "B",
                "level": 3,
                "skill": "C",
                "explanation": "Pointers store memory addresses of other variables."
            },
            {
                "question": "What does 'malloc()' function do?",
                "options": ["Frees memory", "Allocates memory", "Copies memory", "Moves memory"],
                "correct": "B",
                "level": 3,
                "skill": "C",
                "explanation": "malloc() allocates dynamic memory."
            },
            # Level 4
            {
                "question": "What is the difference between 'struct' and 'union'?",
                "options": ["No difference", "Struct allocates separate memory, union shares memory", "Union is faster", "Struct is for functions"],
                "correct": "B",
                "level": 4,
                "skill": "C",
                "explanation": "In struct, each member has its own memory space. In union, all members share the same memory space."
            },
            {
                "question": "What is recursion in C?",
                "options": ["Looping", "A function calling itself", "Array operation", "String manipulation"],
                "correct": "B",
                "level": 4,
                "skill": "C",
                "explanation": "Recursion is when a function calls itself."
            },
            # Level 5
            {
                "question": "What is the purpose of 'const' keyword?",
                "options": ["Makes variable faster", "Makes variable read-only", "Makes variable global", "Makes variable static"],
                "correct": "B",
                "level": 5,
                "skill": "C",
                "explanation": "'const' declares that a variable's value cannot be changed."
            },
            {
                "question": "What is a function pointer?",
                "options": ["Pointer to a variable", "Pointer to a function", "Pointer to an array", "Pointer to a struct"],
                "correct": "B",
                "level": 5,
                "skill": "C",
                "explanation": "Function pointers store addresses of functions."
            },
            # Level 6
            {
                "question": "What is memory leak in C?",
                "options": ["Memory overflow", "Failure to free allocated memory", "Memory corruption", "Stack overflow"],
                "correct": "B",
                "level": 6,
                "skill": "C",
                "explanation": "Memory leak occurs when dynamically allocated memory is not freed."
            },
            {
                "question": "What is the difference between 'volatile' and 'const'?",
                "options": ["No difference", "volatile prevents optimization, const prevents modification", "volatile is for pointers", "const is for arrays"],
                "correct": "B",
                "level": 6,
                "skill": "C",
                "explanation": "'volatile' tells compiler not to optimize, 'const' prevents value modification."
            },
            {
                "question": "What is endianness in C?",
                "options": ["Byte order in memory", "Variable naming", "Function calling", "Error handling"],
                "correct": "A",
                "level": 6,
                "skill": "C",
                "explanation": "Endianness refers to the order of bytes in memory (big-endian or little-endian)."
            },
            {
                "question": "What is the purpose of the 'sizeof' operator in C?",
                "options": ["Memory allocation", "Returns the size of a data type or variable", "Type conversion", "String length"],
                "correct": "B",
                "level": 2,
                "skill": "C",
                "explanation": "The sizeof operator returns the size in bytes of its operand."
            }
        ]

        # C++ Questions (15 questions)
        cpp_questions = [
            # Level 1
            {
                "question": "What is the file extension for C++ programs?",
                "options": [".c", ".cpp", ".java", ".py"],
                "correct": "B",
                "level": 1,
                "skill": "C++",
                "explanation": "C++ source files typically have .cpp extension."
            },
            {
                "question": "What does 'cout' do in C++?",
                "options": ["Reads input", "Prints output", "Calculates", "Compares"],
                "correct": "B",
                "level": 1,
                "skill": "C++",
                "explanation": "cout is used for console output in C++."
            },
            {
                "question": "How do you include standard library in C++?",
                "options": ["#include <iostream>", "#include 'iostream'", "import iostream", "using iostream"],
                "correct": "A",
                "level": 1,
                "skill": "C++",
                "explanation": "#include <iostream> includes the input/output stream library."
            },
            # Level 2
            {
                "question": "What is a class in C++?",
                "options": ["A function", "A blueprint for objects", "A variable", "A keyword"],
                "correct": "B",
                "level": 2,
                "skill": "C++",
                "explanation": "A class is a user-defined data type that serves as a blueprint for objects."
            },
            {
                "question": "What is the scope resolution operator in C++?",
                "options": ["::", ":::", "->", "."],
                "correct": "A",
                "level": 2,
                "skill": "C++",
                "explanation": ":: is used to access global variables or class members."
            },
            # Level 3
            {
                "question": "What is inheritance in C++?",
                "options": ["Copying objects", "Creating derived classes", "Function overloading", "Memory allocation"],
                "correct": "B",
                "level": 3,
                "skill": "C++",
                "explanation": "Inheritance allows a class to inherit properties and methods from another class."
            },
            {
                "question": "What is polymorphism in C++?",
                "options": ["Multiple inheritance", "Same interface, different implementations", "Function templates", "Exception handling"],
                "correct": "B",
                "level": 3,
                "skill": "C++",
                "explanation": "Polymorphism allows objects of different classes to be treated as objects of a common base class."
            },
            # Level 4
            {
                "question": "What is a virtual function in C++?",
                "options": ["Fast function", "Function that can be overridden", "Inline function", "Static function"],
                "correct": "B",
                "level": 4,
                "skill": "C++",
                "explanation": "Virtual functions enable runtime polymorphism by allowing derived classes to override base class methods."
            },
            {
                "question": "What is the STL in C++?",
                "options": ["String Template Library", "Standard Template Library", "Simple Type Library", "System Template Library"],
                "correct": "B",
                "level": 4,
                "skill": "C++",
                "explanation": "STL provides a set of common classes and interfaces for data structures and algorithms."
            },
            # Level 5
            {
                "question": "What is RAII in C++?",
                "options": ["Resource Allocation Is Important", "Resource Acquisition Is Initialization", "Random Access Is Important", "Runtime Allocation Is Initialization"],
                "correct": "B",
                "level": 5,
                "skill": "C++",
                "explanation": "RAII is a programming idiom where resource management is tied to object lifetime."
            },
            {
                "question": "What is a smart pointer in C++?",
                "options": ["Fast pointer", "Pointer that manages memory automatically", "Pointer to smart objects", "Pointer with intelligence"],
                "correct": "B",
                "level": 5,
                "skill": "C++",
                "explanation": "Smart pointers automatically manage memory and prevent memory leaks."
            },
            # Level 6
            {
                "question": "What is move semantics in C++?",
                "options": ["Moving objects physically", "Transferring ownership of resources", "Copying objects efficiently", "Swapping object contents"],
                "correct": "B",
                "level": 6,
                "skill": "C++",
                "explanation": "Move semantics allow transferring ownership of resources from one object to another."
            },
            {
                "question": "What is SFINAE in C++?",
                "options": ["Substitution Failure Is Not An Error", "Simple Function Is Not An Error", "Standard Function Is Not An Error", "Safe Function Is Not An Error"],
                "correct": "A",
                "level": 6,
                "skill": "C++",
                "explanation": "SFINAE allows templates to be specialized based on whether certain expressions are valid."
            },
            {
                "question": "What is the rule of three in C++?",
                "options": ["Three constructors needed", "If you define destructor, copy constructor, or copy assignment, define all three", "Three inheritance types", "Three access specifiers"],
                "correct": "B",
                "level": 6,
                "skill": "C++",
                "explanation": "The rule of three states that if a class defines any of destructor, copy constructor, or copy assignment operator, it should define all three."
            },
            {
                "question": "What is a namespace in C++?",
                "options": ["A class type", "A way to organize code and prevent name conflicts", "A memory location", "A function type"],
                "correct": "B",
                "level": 2,
                "skill": "C++",
                "explanation": "Namespaces allow grouping of entities like classes, objects and functions under a name."
            },

        ]

        # Soft Skills Questions (15 questions)
        soft_skills_questions = [
            # Level 1
            {
                "question": "What is communication in a professional context?",
                "options": ["Only speaking", "Exchanging information effectively", "Writing emails only", "Using social media"],
                "correct": "B",
                "level": 1,
                "skill": "Soft Skills",
                "explanation": "Communication involves exchanging information through various means like speaking, writing, and listening."
            },
            {
                "question": "What does 'teamwork' mean?",
                "options": ["Working alone", "Collaborating with others", "Competing with colleagues", "Ignoring team members"],
                "correct": "B",
                "level": 1,
                "skill": "Soft Skills",
                "explanation": "Teamwork involves working together towards a common goal."
            },
            {
                "question": "What is punctuality?",
                "options": ["Being on time", "Being fashionable", "Being talkative", "Being creative"],
                "correct": "A",
                "level": 1,
                "skill": "Soft Skills",
                "explanation": "Punctuality means being on time for appointments and meetings."
            },
            # Level 2
            {
                "question": "What is active listening?",
                "options": ["Hearing sounds", "Fully concentrating on the speaker", "Thinking about your response", "Looking away"],
                "correct": "B",
                "level": 2,
                "skill": "Soft Skills",
                "explanation": "Active listening involves giving full attention to the speaker and understanding their message."
            },
            {
                "question": "What is emotional intelligence?",
                "options": ["Being emotional", "Understanding and managing emotions", "Ignoring feelings", "Being always happy"],
                "correct": "B",
                "level": 2,
                "skill": "Soft Skills",
                "explanation": "Emotional intelligence is the ability to understand and manage your own emotions and those of others."
            },
            # Level 3
            {
                "question": "What is conflict resolution?",
                "options": ["Avoiding problems", "Finding solutions to disagreements", "Starting arguments", "Ignoring issues"],
                "correct": "B",
                "level": 3,
                "skill": "Soft Skills",
                "explanation": "Conflict resolution involves addressing disagreements constructively to reach a solution."
            },
            {
                "question": "What is adaptability?",
                "options": ["Sticking to one way", "Adjusting to new situations", "Resisting change", "Following old methods"],
                "correct": "B",
                "level": 3,
                "skill": "Soft Skills",
                "explanation": "Adaptability is the ability to adjust to new conditions and environments."
            },
            # Level 4
            {
                "question": "What is leadership?",
                "options": ["Giving orders only", "Influencing and guiding others", "Being bossy", "Working alone"],
                "correct": "B",
                "level": 4,
                "skill": "Soft Skills",
                "explanation": "Leadership involves inspiring and guiding others towards achieving goals."
            },
            {
                "question": "What is time management?",
                "options": ["Wasting time", "Planning and controlling time", "Being always late", "Multitasking poorly"],
                "correct": "B",
                "level": 4,
                "skill": "Soft Skills",
                "explanation": "Time management involves organizing and planning how to divide time between activities."
            },
            # Level 5
            {
                "question": "What is cultural awareness?",
                "options": ["Knowing one culture", "Understanding different cultures", "Ignoring diversity", "Being ethnocentric"],
                "correct": "B",
                "level": 5,
                "skill": "Soft Skills",
                "explanation": "Cultural awareness involves understanding and respecting different cultural backgrounds."
            },
            {
                "question": "What is critical thinking?",
                "options": ["Accepting everything", "Analyzing information objectively", "Making quick decisions", "Following others blindly"],
                "correct": "B",
                "level": 5,
                "skill": "Soft Skills",
                "explanation": "Critical thinking involves analyzing facts to form a judgment."
            },
            # Level 6
            {
                "question": "What is strategic thinking?",
                "options": ["Short-term planning", "Long-term vision and planning", "Tactical decisions only", "Day-to-day operations"],
                "correct": "B",
                "level": 6,
                "skill": "Soft Skills",
                "explanation": "Strategic thinking involves developing long-term plans and visions for the future."
            },
            {
                "question": "What is change management?",
                "options": ["Resisting change", "Leading through transitions", "Ignoring changes", "Quick fixes"],
                "correct": "B",
                "level": 6,
                "skill": "Soft Skills",
                "explanation": "Change management involves preparing and supporting individuals through organizational changes."
            },
            {
                "question": "What is stakeholder management?",
                "options": ["Managing employees only", "Managing relationships with all interested parties", "Ignoring stakeholders", "Focusing on one group"],
                "correct": "B",
                "level": 6,
                "skill": "Soft Skills",
                "explanation": "Stakeholder management involves identifying and managing relationships with all parties affected by a project."
            },
            {
                "question": "What is networking in a professional context?",
                "options": ["Building social connections", "Creating computer networks", "Managing office equipment", "Organizing files"],
                "correct": "A",
                "level": 3,
                "skill": "Soft Skills",
                "explanation": "Professional networking involves building and maintaining relationships with others in your field for mutual benefit."
            }
        ]

        # Combine all questions
        all_questions = python_questions + c_questions + cpp_questions + soft_skills_questions

        # Add questions to database (avoid duplicates)
        added_count = 0
        for q_data in all_questions:
            # Check if question already exists
            existing = QuizQuestion.query.filter_by(
                quiz_id=quiz.id,
                question_text=q_data["question"]
            ).first()

            if not existing:
                question = QuizQuestion(
                    quiz_id=quiz.id,
                    question_text=q_data["question"],
                    option_a=q_data["options"][0],
                    option_b=q_data["options"][1],
                    option_c=q_data["options"][2],
                    option_d=q_data["options"][3],
                    correct_answer=q_data["correct"],
                    level=q_data["level"],
                    skill=q_data["skill"],
                    explanation=q_data["explanation"],
                    difficulty_weight=q_data["level"] * 0.5  # Scale difficulty weight
                )
                db.session.add(question)
                added_count += 1

        db.session.commit()
        print(f"✓ Added {added_count} new questions to the quiz!")

        # Verify counts
        total_questions = QuizQuestion.query.filter_by(quiz_id=quiz.id).count()
        print(f"✓ Total questions in database: {total_questions}")

        # Count by skill
        skills = ["Python", "C", "C++", "Soft Skills"]
        for skill in skills:
            count = QuizQuestion.query.filter_by(quiz_id=quiz.id, skill=skill).count()
            print(f"✓ {skill} questions: {count}")

if __name__ == "__main__":
    add_questions()
