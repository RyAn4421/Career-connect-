# Functions and Connections Documentation

This document lists all functions defined in each code file and their connections to other files in the AI Recruitment Platform project.

## add_blockchain_columns.py

### Functions:
- None (script file)

### Connections:
- Imports: `from app import app, db`
- Uses: `app.app_context()`, `db.engine.connect()`, `db.text()`, `conn.execute()`, `conn.commit()`

## add_column.py

### Functions:
- None (script file)

### Connections:
- Imports: `from app import app, db`
- Uses: `app.app_context()`, `db.engine.connect()`, `db.text()`, `conn.execute()`, `conn.commit()`

## add_quiz_questions.py

### Functions:
- `add_questions()`: Adds quiz questions to the database for CareerConnect Skill Aptitude Assessment, including Python, C, C++, and Soft Skills questions.

### Connections:
- Imports: `from app import app, db`, `from models.model import Quiz, QuizQuestion`
- Uses: `app.app_context()`, `Quiz.query.filter_by()`, `QuizQuestion.query.filter_by()`, `db.session.add()`, `db.session.commit()`

## add_sender_type_column.py

### Functions:
- None (script file)

### Connections:
- Imports: `from app import app, db`
- Uses: `app.app_context()`, `db.engine.connect()`, `db.text()`, `conn.execute()`, `conn.commit()`

## app.py

### Functions:
- `@app.route('/')`: Index route
- `@app.route('/login')`: Login page
- `@app.route('/register_candidate')`: Candidate registration
- `@app.route('/register_recruiter')`: Recruiter registration
- `@app.route('/register_admin')`: Admin registration
- `@app.route('/dashboard')`: User dashboard
- `@app.route('/candidate_dashboard')`: Candidate dashboard
- `@app.route('/recruiter_dashboard')`: Recruiter dashboard
- `@app.route('/admin_dashboard')`: Admin dashboard
- `@app.route('/logout')`: Logout
- `@app.route('/take_quiz/<int:quiz_id>')`: Take quiz
- `@app.route('/quiz_result/<int:attempt_id>')`: Quiz result
- `@app.route('/candidate_certificates')`: Candidate certificates
- `@app.route('/verify_certificate/<certificate_number>')`: Verify certificate
- `@app.route('/add_job')`: Add job
- `@app.route('/search_candidates')`: Search candidates
- `@app.route('/schedule_interview')`: Schedule interview
- `@app.route('/candidate_notifications')`: Candidate notifications
- `@app.route('/recruiter_notifications')`: Recruiter notifications
- `@app.route('/chat')`: Chat interface
- `@app.route('/projects')`: Projects page
- `@app.route('/create_project')`: Create project
- `@app.route('/join_project/<int:project_id>')`: Join project
- `@app.route('/candidate_profile')`: Candidate profile
- `@app.route('/recruiter_profile')`: Recruiter profile
- `@app.route('/update_candidate_profile')`: Update candidate profile
- `@app.route('/update_recruiter_profile')`: Update recruiter profile
- `@app.route('/add_quiz_questions')`: Add quiz questions
- `@app.route('/create_quiz')`: Create quiz
- `@app.route('/edit_quiz_question/<int:question_id>')`: Edit quiz question
- `@app.route('/start_quiz/<int:quiz_id>')`: Start quiz
- `@app.route('/submit_quiz/<int:attempt_id>')`: Submit quiz
- `@app.route('/generate_certificate/<int:attempt_id>')`: Generate certificate
- `@app.route('/download_certificate/<int:certificate_id>')`: Download certificate
- `@app.route('/admin_analytics')`: Admin analytics
- `@app.route('/candidate_analytics')`: Candidate analytics
- `@app.route('/recruiter_analytics')`: Recruiter analytics
- `@app.route('/interview_management')`: Interview management
- `@app.route('/reschedule_interview/<int:interview_id>')`: Reschedule interview
- `@app.route('/update_interview_status/<int:interview_id>')`: Update interview status
- `@app.route('/shortlist_candidate/<int:candidate_id>')`: Shortlist candidate
- `@app.route('/remove_from_shortlist/<int:shortlist_id>')`: Remove from shortlist
- `@app.route('/friend_request/<int:candidate_id>')`: Send friend request
- `@app.route('/accept_friend_request/<int:request_id>')`: Accept friend request
- `@app.route('/decline_friend_request/<int:request_id>')`: Decline friend request
- `@app.route('/courses')`: Courses page
- `@app.route('/generate_roadmap/<int:course_id>')`: Generate roadmap
- `@app.route('/update_course_progress/<int:candidate_course_id>')`: Update course progress
- `@app.route('/api/chat_messages/<int:room_id>')`: API for chat messages
- `@app.route('/api/send_message/<int:room_id>')`: API for sending messages
- `@app.route('/api/mark_messages_read/<int:room_id>')`: API for marking messages read
- `@app.route('/api/projects/<int:project_id>/members')`: API for project members
- `@app.route('/api/add_project_member/<int:project_id>')`: API for adding project member
- `@app.route('/api/remove_project_member/<int:project_id>/<int:candidate_id>')`: API for removing project member
- `@app.route('/api/notifications/<int:user_id>')`: API for notifications
- `@app.route('/api/mark_notification_read/<int:notification_id>')`: API for marking notification read
- `@app.route('/api/interviews/<int:user_id>')`: API for interviews
- `@app.route('/api/update_interview/<int:interview_id>')`: API for updating interview
- `@app.route('/api/candidates')`: API for candidates
- `@app.route('/api/jobs')`: API for jobs
- `@app.route('/api/quizzes')`: API for quizzes
- `@app.route('/api/certificates')`: API for certificates
- `@app.route('/api/blockchain_status')`: API for blockchain status
- `@app.route('/api/verify_certificate/<certificate_number>')`: API for verifying certificate

### Connections:
- Imports: `from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_file`, `from flask_login import LoginManager, login_user, login_required, logout_user, current_user`, `from flask_bcrypt import Bcrypt`, `from flask_socketio import SocketIO, emit, join_room, leave_room`, `from werkzeug.utils import secure_filename`, `import os`, `import json`, `import uuid`, `from datetime import datetime, timedelta`, `from config import config`, `from models.model import db, Recruiter, Candidate, Admin, Job, Quiz, QuizQuestion, QuizAttempt, Certificate, Interview, ChatRoom, Message, Project, ProjectMember, Notification, FriendRequest, Shortlist, Course, CandidateCourse`, `from blockchain_integration import store_certificate_on_blockchain, verify_certificate_from_blockchain, get_blockchain_status`, `import logging`
- Uses: `db`, various model classes, blockchain functions, Flask functions

## blockchain_integration.py

### Functions:
- `store_certificate_on_blockchain(certificate)`: Stores certificate data on blockchain
- `verify_certificate_from_blockchain(certificate_number)`: Verifies certificate from blockchain
- `get_blockchain_status()`: Gets blockchain connection status

### Connections:
- Imports: `from blockchain import blockchain_manager`, `from models.model import Certificate, db as _db`, `from flask import flash`, `import logging`
- Uses: `blockchain_manager.is_connected()`, `blockchain_manager.store_certificate_on_blockchain()`, `blockchain_manager.verify_certificate()`, `Certificate`, `_db.session.add()`, `_db.session.commit()`

## blockchain.py

### Functions:
- `BlockchainManager.__init__(self)`: Initializes blockchain manager
- `BlockchainManager.is_connected(self)`: Checks blockchain connection
- `BlockchainManager.get_contract(self)`: Gets smart contract instance
- `BlockchainManager.store_certificate_on_blockchain(self, cert_data)`: Stores certificate on blockchain
- `BlockchainManager.verify_certificate(self, certificate_number)`: Verifies certificate from blockchain

### Connections:
- Imports: `from web3 import Web3`, `from config import config`, `import json`, `import hashlib`, `import logging`
- Uses: `Web3`, config values

## check_admin.py

### Functions:
- None (script file)

### Connections:
- Imports: `from app import app`, `from models.model import Admin`, `from flask_bcrypt import Bcrypt`
- Uses: `app.app_context()`, `Admin.query.filter_by()`, `Bcrypt(app)`, `bcrypt.check_password_hash()`

## cleanup_duplicates.py

### Functions:
- `cleanup_duplicates()`: Cleans up duplicate quiz questions

### Connections:
- Imports: `import os`, `import sys`, `sys.path.append()`, `from app import app, db`, `from models.model import Quiz, QuizQuestion`, `from sqlalchemy import text`
- Uses: `app.app_context()`, `Quiz.query.filter_by()`, `QuizQuestion.query.filter_by()`, `db.session.delete()`, `db.session.commit()`

## config.py

### Functions:
- None (configuration file with Config class)

### Connections:
- Imports: `import os`, `from datetime import timedelta`
- Uses: None (configuration only)

## create_admin.py

### Functions:
- None (script file)

### Connections:
- Imports: `from app import app, db`, `from models.model import Admin`, `from flask_bcrypt import Bcrypt`
- Uses: `app.app_context()`, `Admin.query.filter_by()`, `Bcrypt(app)`, `bcrypt.generate_password_hash()`, `db.session.add()`, `db.session.commit()`

## deploy_contract.py

### Functions:
- `deploy_contract()`: Deploys smart contract to blockchain

### Connections:
- Imports: `import json`, `import os`, `from web3 import Web3`, `from solcx import compile_source, install_solc`, `from config import config`
- Uses: `Web3`, `compile_source`, `install_solc`, config values

## fix_certificates.py

### Functions:
- None (script file)

### Connections:
- Imports: `from app import app, db`, `from models.model import Certificate`
- Uses: `app.app_context()`, `Certificate.query.all()`, `db.session.add()`, `db.session.commit()`

## models/model.py

### Functions:
- `Recruiter.get_id(self)`: Returns prefixed ID for Recruiter
- `Candidate.get_id(self)`: Returns prefixed ID for Candidate
- `Candidate.full_name(self)`: Property for full name
- `Candidate.get_highest_score(self)`: Gets highest quiz score
- `Candidate.get_average_score(self)`: Gets average quiz score
- `Admin.get_id(self)`: Returns prefixed ID for Admin

### Connections:
- Imports: `from flask_sqlalchemy import SQLAlchemy`, `from flask_login import UserMixin`, `from datetime import datetime`, `from sqlalchemy import and_`, `from sqlalchemy.orm import foreign`
- Uses: `SQLAlchemy`, `UserMixin`, `datetime`, SQLAlchemy functions

## query_certs.py

### Functions:
- None (script file)

### Connections:
- Imports: `from app import app, db, Certificate`
- Uses: `app.app_context()`, `Certificate.query.all()`

## scripts/add_python_fundamentals_quiz.py

### Functions:
- `add_python_fundamentals()`: Adds Python fundamentals quiz questions

### Connections:
- Imports: `import os`, `import sys`, `sys.path.insert()`, `from app import app, db`, `from models.model import Quiz, QuizQuestion`
- Uses: `app.app_context()`, `Quiz.query.filter_by()`, `QuizQuestion.query.filter_by()`, `db.session.add()`, `db.session.commit()`

## scripts/clear_quizzes.py

### Functions:
- `backup_all()`: Backs up all quizzes and related data
- `clear_all()`: Clears all quizzes and related data

### Connections:
- Imports: `import json`, `import os`, `from datetime import datetime`, `from app import app, db`, `from models.model import Quiz, QuizQuestion, QuizAttempt, Certificate`
- Uses: `app.app_context()`, `Quiz.query.all()`, `QuizAttempt.query.filter()`, `Certificate.query.filter()`, `db.session.delete()`, `db.session.commit()`

## scripts/initialize_courses.py

### Functions:
- `initialize_courses()`: Initializes default courses in the database

### Connections:
- Imports: `import sys`, `import os`, `sys.path.insert()`, `from app import app`, `from models.model import db, Course`
- Uses: `app.app_context()`, `Course.query.all()`, `db.session.add()`, `db.session.commit()`

## scripts/migrate_quiz_difficulties.py

### Functions:
- `normalize()`: Normalizes quiz difficulty values

### Connections:
- Imports: `from app import app, db`, `from models.model import Quiz`
- Uses: `app.app_context()`, `Quiz.query.all()`, `db.session.add()`, `db.session.commit()`
