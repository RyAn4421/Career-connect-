from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from sqlalchemy import and_
from sqlalchemy.orm import foreign

db = SQLAlchemy()

# ======================================================
# RECRUITER MODEL
# ======================================================
class Recruiter(db.Model, UserMixin):
    __tablename__ = 'recruiter'
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    designation = db.Column(db.String(100))
    company_website = db.Column(db.String(255))
    company_logo = db.Column(db.String(255))
    company_description = db.Column(db.Text)
    role = db.Column(db.String(50), default='recruiter')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_id(self):
        return f"recruiter_{self.id}"

    interviews = db.relationship('Interview', backref='recruiter', lazy=True, foreign_keys='Interview.recruiter_id')
    shortlists = db.relationship('Shortlist', backref='recruiter', lazy=True)

    notifications_sent = db.relationship(
        'Notification',
        backref='sender_recruiter',
        lazy=True,
        primaryjoin="and_(foreign(Notification.sender_id) == Recruiter.id, Notification.sender_type == 'recruiter')"
    )

# ======================================================
# CANDIDATE MODEL
# ======================================================
class Candidate(db.Model, UserMixin):
    __tablename__ = 'candidate'
    id = db.Column(db.Integer, primary_key=True)

    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    password = db.Column(db.String(200), nullable=False)

    education = db.Column(db.String(100), nullable=False)
    experience = db.Column(db.String(50), nullable=False)
    skills = db.Column(db.Text, nullable=False)
    bio = db.Column(db.Text)
    linkedin = db.Column(db.String(255))
    resume = db.Column(db.String(255), nullable=False)
    profile_image = db.Column(db.String(255))

    privacy_setting = db.Column(db.String(50), default='public')
    role = db.Column(db.String(50), default='candidate')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_id(self):
        return f"candidate_{self.id}"

    quiz_attempts = db.relationship('QuizAttempt', backref='candidate', lazy=True)
    certificates = db.relationship('Certificate', backref='candidate', lazy=True)

    interviews = db.relationship(
        'Interview',
        backref='candidate',
        lazy=True,
        foreign_keys='Interview.candidate_id'
    )

    # ❌ REMOVED invalid relationship (fix #2)
    # messages_sent = db.relationship(...)

    project_memberships = db.relationship('ProjectMember', backref='candidate', lazy=True)

    notifications = db.relationship(
        'Notification',
        backref='recipient_candidate',
        lazy=True,
        foreign_keys='Notification.recipient_id'
    )

    notifications_sent = db.relationship(
        'Notification',
        backref='sender_candidate',
        lazy=True,
        primaryjoin="and_(foreign(Notification.sender_id) == Candidate.id, Notification.sender_type == 'candidate')"
    )

    shortlisted_by = db.relationship('Shortlist', backref='candidate', lazy=True)

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_highest_score(self):
        scores = [a.score for a in self.quiz_attempts if a.score is not None]
        return max(scores) if scores else 0

    def get_average_score(self):
        scores = [a.score for a in self.quiz_attempts if a.score is not None]
        return sum(scores) / len(scores) if scores else 0

# ======================================================
# JOB MODEL
# ======================================================
class Job(db.Model):
    __tablename__ = 'job'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    company = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    salary = db.Column(db.String(50))
    skills_required = db.Column(db.String(200))
    description = db.Column(db.Text)
    recruiter_id = db.Column(db.Integer, db.ForeignKey('recruiter.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

# ======================================================
# ADMIN MODEL
# ======================================================
class Admin(db.Model, UserMixin):
    __tablename__ = 'admin'
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(50), default='admin')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_id(self):
        return f"admin_{self.id}"

# ======================================================
# QUIZ MODELS
# ======================================================
class Quiz(db.Model):
    __tablename__ = 'quiz'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(100))
    difficulty = db.Column(db.String(50), default='medium')
    duration_minutes = db.Column(db.Integer, default=30)
    passing_score = db.Column(db.Integer, default=60)
    is_active = db.Column(db.Boolean, default=True)
    created_by = db.Column(db.Integer, db.ForeignKey('admin.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    questions = db.relationship('QuizQuestion', backref='quiz', lazy=True, cascade='all, delete-orphan')
    attempts = db.relationship('QuizAttempt', backref='quiz', lazy=True)

class QuizQuestion(db.Model):
    __tablename__ = 'quiz_question'
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(500), nullable=False)
    option_b = db.Column(db.String(500), nullable=False)
    option_c = db.Column(db.String(500), nullable=False)
    option_d = db.Column(db.String(500), nullable=False)
    correct_answer = db.Column(db.String(1), nullable=False)
    level = db.Column(db.Integer, default=1)  # Levels 1 to 6
    skill = db.Column(db.String(100), nullable=False)  # Skill category (e.g., Python, JavaScript, C++, Soft Skills)
    explanation = db.Column(db.Text)
    difficulty_weight = db.Column(db.Float, default=1.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class QuizAttempt(db.Model):
    __tablename__ = 'quiz_attempt'
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime)
    score = db.Column(db.Float)
    total_questions = db.Column(db.Integer)
    correct_answers = db.Column(db.Integer)
    time_taken_minutes = db.Column(db.Integer)
    is_completed = db.Column(db.Boolean, default=False)
    selected_questions = db.Column(db.Text)
    answers = db.Column(db.Text)

    certificate = db.relationship('Certificate', backref='quiz_attempt', uselist=False, lazy=True)

class Certificate(db.Model):
    __tablename__ = 'certificate'
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=False)
    quiz_attempt_id = db.Column(db.Integer, db.ForeignKey('quiz_attempt.id'), nullable=False)
    certificate_number = db.Column(db.String(100), unique=True, nullable=False)
    issue_date = db.Column(db.DateTime, default=datetime.utcnow)
    certificate_path = db.Column(db.String(255))
    quiz_title = db.Column(db.String(200))
    score = db.Column(db.Float)
    is_public = db.Column(db.Boolean, default=True)
    # Blockchain metadata
    blockchain_tx_hash = db.Column(db.String(100))
    blockchain_cert_hash = db.Column(db.String(200))
    blockchain_stored = db.Column(db.Boolean, default=False)

# ======================================================
# INTERVIEW MODEL
# ======================================================
class Interview(db.Model):
    __tablename__ = 'interview'
    id = db.Column(db.Integer, primary_key=True)

    candidate_id = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=True)
    recruiter_id = db.Column(db.Integer, db.ForeignKey('recruiter.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'))

    technology = db.Column(db.String(100))
    experience = db.Column(db.String(50))

    scheduled_date = db.Column(db.DateTime, nullable=False)
    duration_minutes = db.Column(db.Integer, default=60)

    interview_type = db.Column(db.String(50))
    location = db.Column(db.String(255))

    status = db.Column(db.String(50), default='pending')
    notes = db.Column(db.Text)
    feedback = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    reschedule_requested_by = db.Column(db.String(50))
    reschedule_reason = db.Column(db.Text)
    original_date = db.Column(db.DateTime)

# ======================================================
# CHAT ROOM
# ======================================================
class ChatRoom(db.Model):
    __tablename__ = 'chat_room'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    room_type = db.Column(db.String(50), default='direct')
    created_by = db.Column(db.Integer, db.ForeignKey('candidate.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    icon_color = db.Column(db.String(7), default='#3b82f6')  # Default blue color

    messages = db.relationship('Message', backref='chat_room', lazy=True)
    members = db.Column(db.Text)

# ======================================================
# MESSAGE MODEL (fixed)
# ======================================================
class Message(db.Model):
    __tablename__ = 'message'
    id = db.Column(db.Integer, primary_key=True)

    chat_room_id = db.Column(db.Integer, db.ForeignKey('chat_room.id'), nullable=False)

    # FIXED: allow candidate OR recruiter
    sender_id = db.Column(db.Integer)
    sender_type = db.Column(db.String(20))  # 'candidate' or 'recruiter'

    message_text = db.Column(db.Text)
    message_type = db.Column(db.String(50), default='text')
    file_path = db.Column(db.String(255))
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ======================================================
# PROJECT + MEMBER
# ======================================================
class Project(db.Model):
    __tablename__ = 'project'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(100))
    skills_required = db.Column(db.Text)
    max_members = db.Column(db.Integer, default=5)
    created_by = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=False)
    status = db.Column(db.String(50), default='open')
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    members = db.relationship('ProjectMember', backref='project', lazy=True)
    chat_room_id = db.Column(db.Integer, db.ForeignKey('chat_room.id'))

class ProjectMember(db.Model):
    __tablename__ = 'project_member'
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=False)
    role = db.Column(db.String(50), default='member')
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    contribution = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)

# ======================================================
# NOTIFICATIONS
# ======================================================
class Notification(db.Model):
    __tablename__ = 'notification'
    id = db.Column(db.Integer, primary_key=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=False)
    sender_id = db.Column(db.Integer)  # Can be candidate or recruiter ID
    sender_type = db.Column(db.String(20))  # 'candidate' or 'recruiter'
    notification_type = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    link = db.Column(db.String(255))
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ======================================================
# FRIEND REQUEST
# ======================================================
class FriendRequest(db.Model):
    __tablename__ = 'friend_request'
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=False)
    status = db.Column(db.String(50), default='pending')  # pending, accepted, declined
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    sender = db.relationship('Candidate', foreign_keys=[sender_id], backref='sent_friend_requests')
    receiver = db.relationship('Candidate', foreign_keys=[receiver_id], backref='received_friend_requests')

# ======================================================
# SHORTLIST
# ======================================================
class Shortlist(db.Model):
    __tablename__ = 'shortlist'
    id = db.Column(db.Integer, primary_key=True)
    recruiter_id = db.Column(db.Integer, db.ForeignKey('recruiter.id'), nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidate.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'))
    match_score = db.Column(db.Float)
    notes = db.Column(db.Text)
    status = db.Column(db.String(50), default='shortlisted')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
