# AI Recruitment Platform - Complete Project Guide

## Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture & Technology Stack](#architecture--technology-stack)
3. [Database Models & Relationships](#database-models--relationships)
4. [Complete Routing Guide](#complete-routing-guide)
5. [Core Functionality Explanations](#core-functionality-explanations)
6. [Setup & Installation](#setup--installation)
7. [API Endpoints Reference](#api-endpoints-reference)
8. [Blockchain Integration](#blockchain-integration)
9. [Security Features](#security-features)

## Project Overview

The AI Recruitment Platform is a comprehensive web application built with Flask that connects job seekers (candidates) with employers (recruiters) through an intelligent matching system. The platform features AI-powered assessments, blockchain-verified certificates, real-time chat, and advanced analytics.

### Key Features
- **Multi-role Authentication**: Candidates, Recruiters, and Admins
- **AI-Powered Quiz System**: Adaptive assessments with skill-based questions
- **Blockchain Certificates**: Immutable certificate verification
- **Real-time Chat**: Direct and group messaging between candidates
- **Job Matching**: Intelligent candidate-job matching algorithms
- **Learning Roadmaps**: AI-generated personalized learning paths
- **Interview Scheduling**: Automated interview management
- **Analytics Dashboard**: Comprehensive performance tracking

## Architecture & Technology Stack

### Backend
- **Framework**: Flask 2.x with Flask-SQLAlchemy
- **Authentication**: Flask-Login with Flask-Bcrypt
- **Real-time Features**: Flask-SocketIO
- **Database**: SQLite (development) / MySQL (production)
- **File Handling**: Werkzeug secure filename handling
- **PDF Generation**: ReportLab for certificates

### Frontend
- **Templates**: Jinja2 templating with Bootstrap CSS
- **JavaScript**: Vanilla JS with Socket.IO client
- **Styling**: Bootstrap 5 with custom CSS

### Blockchain Integration
- **Network**: Ethereum (Ganache for development)
- **Smart Contracts**: Solidity for certificate storage
- **Web3 Integration**: Web3.py library

### External Services
- **File Storage**: Local filesystem with organized directories
- **Email**: SMTP configuration (future implementation)

## Database Models & Relationships

### Core User Models

#### Candidate Model
```python
class Candidate(db.Model, UserMixin):
    # Personal Information
    first_name, last_name, email, phone, password

    # Professional Details
    education, experience, skills, bio, linkedin
    resume, profile_image

    # Settings
    privacy_setting, role, created_at

    # Relationships
    quiz_attempts, certificates, interviews
    notifications, shortlisted_by, candidate_courses
```

#### Recruiter Model
```python
class Recruiter(db.Model, UserMixin):
    # Company Information
    company_name, email, password, designation
    company_website, company_logo, company_description

    # Relationships
    interviews, shortlists, notifications_sent
```

#### Admin Model
```python
class Admin(db.Model, UserMixin):
    first_name, last_name, email, password, role
```

### Assessment System Models

#### Quiz System
```python
class Quiz:
    title, description, category, difficulty
    duration_minutes, passing_score, is_active
    questions (relationship), attempts (relationship)

class QuizQuestion:
    quiz_id, question_text, option_a, option_b, option_c, option_d
    correct_answer, level, skill, explanation

class QuizAttempt:
    candidate_id, quiz_id, start_time, end_time
    score, total_questions, correct_answers
    selected_questions, answers, certificate (relationship)
```

#### Certificate Model
```python
class Certificate:
    candidate_id, quiz_attempt_id, certificate_number
    certificate_path, quiz_title, score, is_public

    # Blockchain fields
    blockchain_tx_hash, blockchain_cert_hash, blockchain_stored
```

### Business Logic Models

#### Job & Recruitment
```python
class Job:
    title, company, location, salary, skills_required
    description, recruiter_id, is_active

class Shortlist:
    recruiter_id, candidate_id, job_id, match_score
    status, notes

class Interview:
    candidate_id, recruiter_id, job_id
    technology, experience, scheduled_date
    interview_type, location, status, notes
```

#### Communication Models
```python
class ChatRoom:
    name, room_type, created_by, members, icon_color

class Message:
    chat_room_id, sender_id, sender_type
    message_text, is_read

class Notification:
    recipient_id, sender_id, sender_type
    notification_type, title, message, link, is_read
```

#### Social Features
```python
class FriendRequest:
    sender_id, receiver_id, status

class Project:
    title, description, category, skills_required
    max_members, created_by, status, members

class ProjectMember:
    project_id, candidate_id, role, contribution
```

#### Learning System
```python
class Course:
    name, description, category, icon, is_active

class CandidateCourse:
    candidate_id, course_id, roadmap_data
    current_level, progress_percentage, completed_steps
```

## Complete Routing Guide

### Authentication Routes

#### Public Routes
```python
@app.route("/")  # Home page
@app.route("/login", methods=["GET", "POST"])  # User login
@app.route("/register-candidate", methods=["GET", "POST"])  # Candidate registration
@app.route("/register-recruiter", methods=["GET", "POST"])  # Recruiter registration
@app.route("/register-admin", methods=["GET", "POST"])  # Admin registration
```

#### Protected Routes (Role-based Access)

##### Candidate Routes
```python
@app.route("/candidate-dashboard")  # Main dashboard
@app.route("/candidate/update_profile", methods=["GET", "POST"])  # Profile management
@app.route("/candidate/certificates")  # View certificates
@app.route("/candidate/analytics")  # Performance analytics
@app.route("/candidate/quizzes")  # Available quizzes
@app.route("/candidate/quiz/<int:quiz_id>/start")  # Start quiz
@app.route("/candidate/quiz/attempt/<int:attempt_id>")  # Take quiz
@app.route("/candidate/quiz/result/<int:attempt_id>")  # Quiz results
@app.route("/candidate/recommended-jobs")  # Job recommendations
@app.route("/candidate/apply-job/<int:job_id>")  # Job application
@app.route("/candidate/notifications")  # Notifications
@app.route("/candidate/change-password", methods=["POST"])  # Password change
@app.route("/candidate/delete-account", methods=["POST"])  # Account deletion
```

##### Recruiter Routes
```python
@app.route("/recruiter/dashboard")  # Main dashboard
@app.route("/recruiter/update-profile", methods=["GET", "POST"])  # Profile management
@app.route("/recruiter/search-candidates")  # Candidate search
@app.route("/recruiter/add-job", methods=["GET", "POST"])  # Job posting
@app.route("/recruiter/job/edit/<int:job_id>")  # Job editing
@app.route("/recruiter/job/delete/<int:job_id>")  # Job deletion
@app.route("/recruiter/shortlist-candidate", methods=["POST"])  # Shortlist candidate
@app.route("/recruiter/hire/<int:candidate_id>", methods=["POST"])  # Hire candidate
@app.route("/recruiter/reject/<int:candidate_id>", methods=["POST"])  # Reject candidate
@app.route("/recruiter/schedule-interview", methods=["GET", "POST"])  # Interview scheduling
@app.route("/recruiter/interview/edit/<int:interview_id>")  # Interview editing
@app.route("/recruiter/interview/delete/<int:interview_id>")  # Interview deletion
```

##### Admin Routes
```python
@app.route("/admin_dashboard")  # Admin dashboard
@app.route("/admin/add-job", methods=["GET", "POST"])  # Job creation
@app.route("/admin/quizzes")  # Quiz management
@app.route("/admin/create-quiz", methods=["GET", "POST"])  # Quiz creation
@app.route("/admin/quiz/<int:quiz_id>/add-questions")  # Add questions
@app.route("/admin/question/<int:question_id>/edit")  # Edit questions
@app.route("/admin/question/<int:question_id>/delete")  # Delete questions
@app.route("/admin/quiz/<int:quiz_id>/toggle-status")  # Toggle quiz status
@app.route("/admin/quiz/<int:quiz_id>/delete")  # Delete quiz
```

### Chat & Social Routes

#### Chat System
```python
@app.route("/candidate/create_chat/<int:recipient_id>")  # Create direct chat
@app.route("/candidate/create_group_chat", methods=["POST"])  # Create group chat
@app.route("/candidate/chat_rooms")  # Get chat rooms
@app.route("/candidate/chat_messages/<int:room_id>")  # Get messages
@app.route("/candidate/send_message/<int:room_id>")  # Send message
@app.route("/candidate/delete_chat/<int:chat_id>")  # Delete chat
@app.route("/candidate/get_group_members/<int:group_id>")  # Group members
@app.route("/candidate/delete_group_chat/<int:group_id>")  # Delete group chat
@app.route("/candidate/leave_group_chat/<int:group_id>")  # Leave group chat
```

#### Social Features
```python
@app.route("/candidate/send-friend-request/<int:receiver_id>")  # Send friend request
@app.route("/candidate/accept-friend-request/<int:request_id>")  # Accept request
@app.route("/candidate/decline-friend-request/<int:request_id>")  # Decline request
@app.route("/candidate/friend-requests")  # Get friend requests
```

### Learning & Assessment Routes

#### Course System
```python
@app.route("/candidate/courses")  # Available courses
@app.route("/candidate/roadmap")  # Learning roadmap
@app.route("/candidate/roadmap/update-progress")  # Update progress
```

#### Certificate Management
```python
@app.route("/certificate/download/<int:cert_id>")  # Download certificate
```

### Utility Routes
```python
@app.route("/logout")  # User logout
```

## Core Functionality Explanations

### 1. Authentication System

The authentication system uses Flask-Login with role-based access control:

```python
@login_manager.user_loader
def load_user(user_id):
    # Parse user_id format: "role_id" e.g., "candidate_1", "admin_1"
    role, uid_str = user_id.split("_", 1)
    uid = int(uid_str)

    if role == "candidate":
        return Candidate.query.get(uid)
    elif role == "admin":
        return Admin.query.get(uid)
    elif role == "recruiter":
        return Recruiter.query.get(uid)
```

### 2. Quiz System Implementation

The quiz system features adaptive questioning based on skill levels:

```python
def select_questions_for_quiz(quiz, candidate):
    all_questions = QuizQuestion.query.filter_by(quiz_id=quiz.id)\
                                     .order_by(QuizQuestion.level.asc()).all()

    if len(all_questions) <= QUIZ_QUESTIONS_PER_ATTEMPT:
        return all_questions

    # Random selection with level ordering
    selected_questions = random.sample(all_questions, QUIZ_QUESTIONS_PER_ATTEMPT)
    selected_questions.sort(key=lambda q: (q.level, q.id))
    return selected_questions
```

### 3. Matching Algorithm

The candidate-job matching uses a weighted scoring system:

```python
def compute_match_score(candidate, required_skills=None, min_experience=None):
    # Skill match (50% weight)
    skill_score = calculate_skill_match(candidate.skills, required_skills)

    # Experience score (30% weight)
    exp_score = calculate_experience_score(candidate.experience)

    # Quiz performance (20% weight)
    quiz_score = candidate.get_highest_score()

    total = 0.5 * skill_score + 0.3 * exp_score + 0.2 * quiz_score
    return round(total, 2)
```

### 4. Real-time Chat System

Uses Flask-SocketIO for real-time messaging:

```python
@socketio.on('send_message')
def handle_send_message(data):
    # Validate user and room membership
    # Create and save message
    # Emit to all room members
    emit('new_message', message_data, room=str(room_id))
```

### 5. Certificate Generation

Generates PDF certificates with blockchain integration:

```python
def generate_certificate(attempt):
    # Create PDF with ReportLab
    doc = SimpleDocTemplate(filepath, pagesize=A4)
    # Add styling and content
    doc.build(content)

    # Store on blockchain
    blockchain_result = store_certificate_on_blockchain(certificate)
    return certificate
```

## Setup & Installation

### Prerequisites
- Python 3.8+
- Node.js (for frontend dependencies)
- Ganache (for blockchain development)
- Git

### Installation Steps

1. **Clone Repository**
```bash
git clone <repository-url>
cd ai-recruitment-platform
```

2. **Create Virtual Environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Setup Database**
```bash
python app.py  # This will create tables automatically
```

5. **Configure Blockchain (Optional)**
```bash
# Start Ganache
ganache-cli -p 7545

# Deploy contract
python deploy_contract.py
```

6. **Run Application**
```bash
python app.py
```

### Configuration

Key configuration options in `config.py`:

```python
class Config:
    SECRET_KEY = 'your-secret-key'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///career_connect.db'
    UPLOAD_DIR = "static/uploads"
    BLOCKCHAIN_NETWORK = 'ganache'
    GANACHE_URL = 'http://127.0.0.1:7545'
```

## API Endpoints Reference

### REST API Endpoints

#### Job Management
- `GET /candidate/recommended-jobs` - Get recommended jobs
- `POST /candidate/apply-job/<job_id>` - Apply for job
- `POST /recruiter/add-job` - Post new job
- `GET /recruiter/search-candidates` - Search candidates

#### Quiz System
- `GET /candidate/quizzes` - Get available quizzes
- `POST /candidate/quiz/<quiz_id>/start` - Start quiz attempt
- `POST /candidate/quiz/attempt/<attempt_id>` - Submit quiz answers
- `GET /candidate/quiz/result/<attempt_id>` - Get quiz results

#### Chat System
- `POST /candidate/create_chat/<recipient_id>` - Create direct chat
- `POST /candidate/create_group_chat` - Create group chat
- `GET /candidate/chat_rooms` - Get user's chat rooms
- `GET /candidate/chat_messages/<room_id>` - Get room messages
- `POST /candidate/send_message/<room_id>` - Send message

#### Social Features
- `POST /candidate/send-friend-request/<receiver_id>` - Send friend request
- `POST /candidate/accept-friend-request/<request_id>` - Accept friend request
- `GET /candidate/friend-requests` - Get friend requests

## Blockchain Integration

### Certificate Storage Contract

The platform uses a Solidity smart contract to store certificate data immutably:

```solidity
contract CertificateStorage {
    struct Certificate {
        string certificateNumber;
        uint256 candidateId;
        string candidateName;
        string quizTitle;
        uint256 score;
        uint256 issueDate;
    }

    mapping(string => Certificate) public certificates;
    mapping(bytes32 => bool) public certificateHashes;

    function storeCertificate(...) public returns (bytes32) {
        // Store certificate data
        // Return transaction hash
    }

    function verifyCertificate(string memory certNumber)
        public view returns (bool, Certificate memory) {
        // Verify certificate authenticity
    }
}
```

### Integration Functions

```python
def store_certificate_on_blockchain(certificate):
    # Prepare data
    cert_data = {
        'certificate_number': certificate.certificate_number,
        'candidate_name': f"{certificate.candidate.first_name} {certificate.candidate.last_name}",
        'quiz_title': certificate.quiz_title,
        'score': certificate.score
    }

    # Store on blockchain
    result = blockchain_manager.store_certificate_on_blockchain(cert_data)
    return result

def verify_certificate_from_blockchain(certificate_number):
    return blockchain_manager.verify_certificate(certificate_number)
```

## Security Features

### Authentication & Authorization
- **Password Hashing**: Flask-Bcrypt with salt
- **Session Management**: Secure session cookies with expiration
- **Role-based Access**: Route protection based on user roles
- **CSRF Protection**: Built-in Flask-WTF CSRF tokens

### File Upload Security
- **File Type Validation**: Strict extension checking
- **Secure Filenames**: Werkzeug secure_filename usage
- **Size Limits**: MAX_CONTENT_LENGTH configuration
- **Directory Traversal Protection**: Path validation

### Data Validation
- **Input Sanitization**: Server-side validation for all forms
- **SQL Injection Prevention**: SQLAlchemy parameterized queries
- **XSS Protection**: Jinja2 auto-escaping

### Privacy & Data Protection
- **Privacy Settings**: User-controlled data visibility
- **Secure File Storage**: Organized directory structure
- **Audit Logging**: User action logging

## Deployment Considerations

### Production Setup
1. **Environment Variables**: Use environment variables for secrets
2. **Database**: Switch to MySQL/PostgreSQL
3. **File Storage**: Use cloud storage (AWS S3, Google Cloud Storage)
4. **SSL/TLS**: Enable HTTPS
5. **Load Balancing**: Multiple application instances
6. **Monitoring**: Application performance monitoring

### Scaling Strategies
- **Database Optimization**: Indexing, query optimization
- **Caching**: Redis for session and data caching
- **CDN**: Static file delivery
- **Background Jobs**: Celery for long-running tasks

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check SQLALCHEMY_DATABASE_URI configuration
   - Ensure database file permissions

2. **File Upload Issues**
   - Verify upload directories exist
   - Check file size limits
   - Validate allowed extensions

3. **SocketIO Connection Problems**
   - Check CORS settings
   - Verify SocketIO configuration
   - Ensure eventlet installation

4. **Blockchain Integration Issues**
   - Verify Ganache is running
   - Check contract deployment
   - Validate Web3 connection

### Debug Mode
Enable debug mode in development:
```python
app.config['DEBUG'] = True
```

### Logging
Configure logging levels in `config.py`:
```python
LOG_LEVEL = 'DEBUG'  # For development
LOG_LEVEL = 'INFO'   # For production
```

## Future Enhancements

### Planned Features
- **AI-Powered Matching**: Machine learning for better candidate-job matching
- **Video Interviews**: Integrated video calling for remote interviews
- **Advanced Analytics**: Predictive analytics for hiring success
- **Mobile App**: React Native mobile application
- **Multi-language Support**: Internationalization
- **Integration APIs**: Third-party HR system integrations

### Technical Improvements
- **Microservices Architecture**: Break down into smaller services
- **GraphQL API**: More flexible API design
- **Real-time Notifications**: Push notifications
- **Advanced Search**: Elasticsearch integration
- **Automated Testing**: Comprehensive test suite

---

This guide provides a comprehensive overview of the AI Recruitment Platform. For specific implementation details or troubleshooting help, refer to the inline code comments and documentation within each module.
