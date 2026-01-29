from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_socketio import SocketIO, emit, join_room, leave_room
from werkzeug.utils import secure_filename
from models.model import Shortlist, Interview, Message, ChatRoom, Notification, FriendRequest
from blockchain_integration import store_certificate_on_blockchain, verify_certificate_from_blockchain, get_blockchain_status

from datetime import datetime
import json
import random
import os
import time
from config import Config

from sqlalchemy import or_, func
from sqlalchemy.orm import joinedload
# Import ALL models including the quiz ones
from models.model import (
    db,
    Candidate,
    Job,
    Admin,
    Recruiter,
    Shortlist,
    Interview,
    Message,
    ChatRoom,
    Quiz,
    QuizQuestion,
    QuizAttempt,
    Certificate
)
app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
bcrypt = Bcrypt(app)
db.init_app(app)

# Initialize SocketIO for real-time chat
socketio = SocketIO(
    app,
    cors_allowed_origins=app.config['SOCKETIO_CORS_ALLOWED_ORIGINS'],
    async_mode=app.config['SOCKETIO_ASYNC_MODE']
)

# Initialize Flask-Login
login_manager = LoginManager(app)
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    # Parse user_id format: "role_id" e.g., "candidate_1", "admin_1", "recruiter_1"
    if "_" not in user_id:
        return None
    role, uid_str = user_id.split("_", 1)
    try:
        uid = int(uid_str)
    except Exception:
        return None

    if role == "candidate":
        user = Candidate.query.get(uid)
        if user:
            session["role"] = "candidate"
            return user
    elif role == "admin":
        user = Admin.query.get(uid)
        if user:
            session["role"] = "admin"
            return user
    elif role == "recruiter":
        user = Recruiter.query.get(uid)
        if user:
            session["role"] = "recruiter"
            return user

    return None

def compute_match_score(candidate, required_skills=None, min_experience=None):
    """
    Simple ranking function combining:
    - skill match %
    - normalized experience
    - highest quiz score
    """
    # --- 1. Skill match ---
    skill_score = 0
    if required_skills:
        cand_skills = (candidate.skills or "").lower()
        req_list = [s.strip().lower() for s in required_skills.split(",") if s.strip()]
        if req_list:
            matched = [s for s in req_list if s in cand_skills]
            skill_score = (len(matched) / len(req_list)) * 100

    # --- 2. Experience score (very rough) ---
    exp_score = 0
    try:
        cand_exp = float(str(candidate.experience).split()[0])  # e.g. "2 years"
    except Exception:
        cand_exp = 0.0

    # assume 5+ years = full 100
    exp_score = min(cand_exp / 5.0, 1.0) * 100

    # --- 3. Quiz highest score ---
    quiz_score = candidate.get_highest_score() or 0

     # weighted total (you can tweak weights)
    total = 0.5 * skill_score + 0.3 * exp_score + 0.2 * quiz_score
    return round(total, 2)

def get_unread_notifications():
    if session.get("role") == "candidate" and current_user.is_authenticated:
        from models.model import Notification
        return Notification.query.filter_by(
            recipient_id=current_user.id,
            is_read=False
        ).count()
    return 0

def send_notification(candidate_id, sender_id, sender_type, notif_type, title, message, link=None):
    """
    Helper to create a Notification row and commit.
    sender_type should be 'candidate' or 'recruiter'
    notif_type should be one of: 'shortlisted', 'hired', 'rejected', 'friend_request', etc.
    """
    try:
        notif = Notification(
            recipient_id=candidate_id,
            sender_id=sender_id,
            sender_type=sender_type,
            notification_type=notif_type,
            title=title,
            message=message,
            link=link
        )
        db.session.add(notif)
        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Failed to create notification: %s", e)
        return False

# Ensure all upload folders exist
def create_upload_folders():
    folders = [
        app.config['RESUME_UPLOAD_FOLDER'],
        app.config['PROFILE_IMAGE_UPLOAD_FOLDER'],
        app.config['CERTIFICATE_UPLOAD_FOLDER'],
        app.config['COMPANY_LOGO_UPLOAD_FOLDER'],
        app.config['PROJECT_FILES_UPLOAD_FOLDER'],
        app.config['ML_MODEL_DIR']
    ]
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
    print("✓ All upload folders created successfully")


create_upload_folders()


def ensure_admin_columns():
    """Ensure the `admin` table has `first_name` and `last_name` columns.
    This is a small, safe runtime migration for SQLite used in development.
    """
    try:
        with app.app_context():
            conn = db.engine.connect()
            res = conn.execute("PRAGMA table_info(admin)")
            cols = [row[1] for row in res]
            if 'first_name' not in cols:
                conn.execute("ALTER TABLE admin ADD COLUMN first_name VARCHAR(100)")
            if 'last_name' not in cols:
                conn.execute("ALTER TABLE admin ADD COLUMN last_name VARCHAR(100)")
            conn.close()
    except Exception as e:
        app.logger.debug("ensure_admin_columns: %s", e)


ensure_admin_columns()


def allowed_file(filename, allowed_extensions_set):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions_set


@app.route("/admin/add-job", methods=["GET", "POST"])
def add_job():
    if "role" not in session or session["role"] != "admin":
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form.get("title")
        company = request.form.get("company")
        location = request.form.get("location")
        salary = request.form.get("salary")
        skills_required = request.form.get("skills_required")

        new_job = Job(
            title=title,
            company=company,
            location=location,
            salary=salary,
            skills_required=skills_required
        )
        db.session.add(new_job)
        db.session.commit()

        flash("Job posted successfully", "success")
        return redirect(url_for("admin_dashboard"))

    return render_template("add_job.html")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        print("Login attempt:", email, password)

        # Check Candidate
        user = Candidate.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            session.permanent = True
            session["role"] = "candidate"
            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for("candidate_dashboard"))

        admin = Admin.query.filter_by(email=email).first()
        print(f"DEBUG: Admin object found for email '{email}': {admin is not None}")
        if admin and bcrypt.check_password_hash(admin.password, password):
            print("DEBUG: Admin password check successful.")
            session.permanent = True
            session["role"] = "admin"
            login_user(admin)
            flash("Admin login successful!", "success")
            return redirect(url_for("admin_dashboard"))

        recruiter = Recruiter.query.filter_by(email=email).first()
        print(f"DEBUG: Recruiter object found for email '{email}': {recruiter is not None}")
        if recruiter and bcrypt.check_password_hash(recruiter.password, password):
            print("DEBUG: Recruiter password check successful.")
            session.permanent = True
            session["role"] = "recruiter"
            login_user(recruiter)
            flash("Recruiter login successful!", "success")
            return redirect(url_for("recruiter_dashboard"))

        flash("Invalid email or password", "danger")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/register-candidate", methods=["GET", "POST"])
def register_candidate():
    if request.method == "POST":
        try:
            first_name = request.form.get("first_name")
            last_name = request.form.get("last_name")
            email = request.form.get("email")
            phone = request.form.get("phone")
            password = request.form.get("password")
            confirm_password = request.form.get("confirm_password")
            education = request.form.get("education")
            experience = request.form.get("experience")
            skills = request.form.get("skills")
            bio = request.form.get("bio")
            linkedin = request.form.get("linkedin")
            resume_file = request.files.get("resume")

            print("Received data:", first_name, last_name, email, phone, password)

            # Required field validation
            if not all([first_name, last_name, email, phone, password, education, experience, skills]):
                flash("All required fields must be filled", "warning")
                return redirect(url_for("register_candidate"))

            if password != confirm_password:
                flash("Passwords do not match!", "danger")
                return redirect(url_for("register_candidate"))

            # Password strength validation
            if len(password) < 8:
                flash("Password must be at least 8 characters long.", "danger")
                return redirect(url_for("register_candidate"))

            if not any(c.isupper() for c in password):
                flash("Password must include at least one uppercase letter.", "danger")
                return redirect(url_for("register_candidate"))

            if not any(c.islower() for c in password):
                flash("Password must include at least one lowercase letter.", "danger")
                return redirect(url_for("register_candidate"))

            if not any(c.isdigit() for c in password):
                flash("Password must include at least one number.", "danger")
                return redirect(url_for("register_candidate"))

            # Email exists check
            if Candidate.query.filter_by(email=email).first():
                flash("Email already registered, please login.", "warning")
                return redirect(url_for("register_candidate"))

            # Resume handling
            filename = None
            if resume_file and allowed_file(resume_file.filename, app.config['ALLOWED_EXTENSIONS']):
                print("Resume OK:", resume_file.filename)
                filename = secure_filename(str(int(time.time())) + "_" + resume_file.filename)
                resume_path = os.path.join(app.config["RESUME_UPLOAD_FOLDER"], filename)
                print("Saving resume at:", resume_path)
                resume_file.save(resume_path)
                print("Resume saved successfully")
            else:
                flash("Invalid resume file type. Use PDF, DOC, DOCX only.", "danger")
                return redirect(url_for("register_candidate"))

            hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

            # Create new record
            new_candidate = Candidate(
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone=phone,
                password=hashed_password,
                education=education,
                experience=experience,
                skills=skills,
                bio=bio,
                linkedin=linkedin,
                resume=filename
            )

            print("Before DB save object:", new_candidate)
            db.session.add(new_candidate)
            db.session.commit()
            print("Data saved successfully")

            # Log the user in automatically after registration
            session["role"] = "candidate"
            login_user(new_candidate)
            flash("Registration successful! You are now logged in.", "success")
            return redirect(url_for("candidate_dashboard"))

        except Exception as e:
            print("Error:", e)
            flash(f"Error occurred: {str(e)}", "danger")
            return redirect(url_for("register_candidate"))

    print("GET request - rendering page")
    return render_template("register_candidate.html")


@app.route("/register-recruiter", methods=["GET", "POST"])
def register_recruiter():
    if request.method == "POST":
        try:
            company_name = request.form.get("company_name")
            email = request.form.get("email")
            password = request.form.get("password")
            confirm_password = request.form.get("confirm_password")
            designation = request.form.get("designation")
            company_website = request.form.get("company_website")
            company_logo_file = request.files.get("company_logo")

            if not all([company_name, email, password, confirm_password]):
                flash("Please fill all required fields.", "danger")
                return redirect(url_for("register_recruiter"))

            if password != confirm_password:
                flash("Passwords do not match!", "danger")
                return redirect(url_for("register_recruiter"))

            if Recruiter.query.filter_by(email=email).first():
                flash("Email already registered.", "warning")
                return redirect(url_for("register_recruiter"))

            logo_filename = None
            if company_logo_file and allowed_file(company_logo_file.filename, app.config['ALLOWED_IMAGE_EXTENSIONS']):
                logo_filename = secure_filename(str(int(time.time())) + "_" + company_logo_file.filename)
                logo_path = os.path.join(app.config["COMPANY_LOGO_UPLOAD_FOLDER"], logo_filename)
                company_logo_file.save(logo_path)

            hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

            new_recruiter = Recruiter(
                company_name=company_name,
                email=email,
                password=hashed_password,
                designation=designation,
                company_website=company_website,
                company_logo=logo_filename
            )

            db.session.add(new_recruiter)
            db.session.commit()

            flash("Recruiter account created successfully! Please login.", "success")
            return redirect(url_for("login"))

        except Exception as e:
            flash(f"An error occurred: {e}", "danger")
            return redirect(url_for("register_recruiter"))

    return render_template("register_recruiter.html")


@app.route("/register-admin", methods=["GET", "POST"])
def register_admin():
    from models.model import Admin  # ensure loaded

    if request.method == "POST":
        first_name = request.form.get("first_name")
        last_name = request.form.get("last_name")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if not all([first_name, last_name, email, password, confirm_password]):
            flash("All fields are required.", "warning")
            return redirect(url_for("register_admin"))

        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for("register_admin"))

        existing = Admin.query.filter_by(email=email).first()
        if existing:
            flash("Admin already exists!", "warning")
            return redirect(url_for("register_admin"))

        hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")

        admin = Admin(
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=hashed_pw
        )

        db.session.add(admin)
        db.session.commit()

        flash("Admin created successfully! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register_admin.html")

@app.route("/recruiter/dashboard")
@login_required
def recruiter_dashboard():
    if current_user.role != "recruiter":
        return redirect(url_for("login"))

    jobs = Job.query.filter_by(recruiter_id=current_user.id).all()

    jobs_count = len(jobs)
    candidate_count = Candidate.query.count()

    interview_count = Interview.query.filter_by(recruiter_id=current_user.id).count()

    # ⭐ ADD THIS LINE
    interviews = Interview.query.filter_by(recruiter_id=current_user.id).all()

    shortlisted_count = Shortlist.query.filter_by(
        recruiter_id=current_user.id, status="shortlisted"
    ).count()

    hired_count = Shortlist.query.filter_by(
        recruiter_id=current_user.id, status="hired"
    ).count()

    rejected_count = Shortlist.query.filter_by(
        recruiter_id=current_user.id, status="rejected"
    ).count()

    message_count = Message.query.filter_by(
        sender_id=current_user.id,
        sender_type="recruiter"
    ).count()

    shortlisted_list = Shortlist.query.filter_by(
        recruiter_id=current_user.id
    ).all()

    return render_template(
        "recruiter_dashboard.html",
        jobs=jobs,
        jobs_count=jobs_count,
        candidate_count=candidate_count,
        interview_count=interview_count,

        # ⭐ VERY IMPORTANT — THIS FIXES THE EMPTY TABLE
        interviews=interviews,

        shortlisted_count=shortlisted_count,
        hired_count=hired_count,
        rejected_count=rejected_count,
        message_count=message_count,
        shortlisted_list=shortlisted_list,
        show_section="dashboard"
    )

@app.route('/recruiter/shortlisted')
@login_required
def recruiter_shortlisted():
    if current_user.role != "recruiter":
        return redirect(url_for("login"))

    shortlisted = Shortlist.query.filter_by(
        recruiter_id=current_user.id
    ).all()

    jobs = Job.query.filter_by(recruiter_id=current_user.id).all()

    return render_template(
        'recruiter_dashboard.html',
        shortlisted_list=shortlisted,
        show_section='shortlistedSection',   # ⭐ VERY IMPORTANT
        jobs=jobs,
        jobs_count=len(jobs),
        shortlisted_count=len(shortlisted),
        interview_count=Interview.query.filter_by(recruiter_id=current_user.id).count()
    )

@app.route("/candidate-dashboard")
@login_required
def candidate_dashboard():
    if not isinstance(current_user, Candidate):
        flash("You are not authorized to access this page.", "danger")
        return redirect(url_for("login"))

    candidate = current_user

    from models.model import QuizAttempt, Certificate, Notification

    # Quiz attempts
    attempts = QuizAttempt.query.filter_by(
        candidate_id=candidate.id,
        is_completed=True
    ).all()

    # Stats
    total_quizzes = len(attempts)
    total_certificates = Certificate.query.filter_by(candidate_id=candidate.id).count()

    scores = [a.score for a in attempts if a.score is not None]
    average_score = round(sum(scores) / len(scores), 1) if scores else 0

    total_time_minutes = sum([a.time_taken_minutes or 0 for a in attempts])
    total_time_hours = round(total_time_minutes / 60, 1) if total_time_minutes else 0

    stats = {
        "total_quizzes": total_quizzes,
        "total_certificates": total_certificates,
        "average_score": average_score,
        "total_time_hours": total_time_hours
    }

    # Unread notifications
    unread_notifications = Notification.query.filter_by(
        recipient_id=candidate.id,
        is_read=False
    ).count()

    # Latest status
    latest = Notification.query.filter_by(recipient_id=candidate.id) \
                               .order_by(Notification.created_at.desc()) \
                               .first()

    latest_status = None
    if latest:
        if latest.notification_type in ("shortlisted", "shortlist"):
            latest_status = "Shortlisted"
        elif latest.notification_type in ("hired", "hire"):
            latest_status = "Hired"
        elif latest.notification_type in ("rejected", "reject"):
            latest_status = "Rejected"

    # ⭐ Latest 5 notifications
    latest_notifications = Notification.query.filter_by(
        recipient_id=candidate.id
    ).order_by(Notification.created_at.desc()).limit(5).all()

    # Fetch all candidates for chat sidebar
    all_candidates = Candidate.query.filter(Candidate.id != candidate.id).all()

    # Fetch friend requests data
    from models.model import FriendRequest
    received_requests = FriendRequest.query.filter_by(
        receiver_id=candidate.id,
        status='pending'
    ).all()

    sent_requests = FriendRequest.query.filter_by(
        sender_id=candidate.id,
        status='pending'
    ).all()

    friends = FriendRequest.query.filter(
        ((FriendRequest.sender_id == candidate.id) | (FriendRequest.receiver_id == candidate.id)) &
        (FriendRequest.status == 'accepted')
    ).all()

    # Fetch direct chat rooms
    chat_rooms = ChatRoom.query.filter(ChatRoom.room_type == 'direct', ChatRoom.members.like(f'%{current_user.id}%')).all()
    chat_rooms_data = []
    for room in chat_rooms:
        last_message = Message.query.filter_by(chat_room_id=room.id).order_by(Message.created_at.desc()).first()
        # Parse members to find other user (fix parsing bug)
        member_ids = json.loads(room.members)
        other_id = member_ids[0] if member_ids[1] == current_user.id else member_ids[1]
        other_user = Candidate.query.get(other_id)
        chat_rooms_data.append({
            'room': room,
            'other_user': other_user,
            'last_message': last_message
        })

    # Fetch group chat rooms where current user is a member
    all_group_rooms = ChatRoom.query.filter_by(room_type='group').all()
    group_rooms_data = []
    for room in all_group_rooms:
        member_ids = json.loads(room.members)
        if current_user.id in member_ids:
            last_message = Message.query.filter_by(chat_room_id=room.id).order_by(Message.created_at.desc()).first()
            group_rooms_data.append({
                'room': room,
                'last_message': last_message
            })

    # Fetch recommended jobs (all active jobs)
    recommended_jobs = Job.query.filter_by(is_active=True).order_by(Job.created_at.desc()).all()
    
    # Get already applied jobs (shortlisted)
    applied_job_ids = [s.job_id for s in Shortlist.query.filter_by(candidate_id=candidate.id).all() if s.job_id]

    return render_template(
        "candidate_dashboard.html",
        user=candidate,
        stats=stats,
        unread_notifications=get_unread_notifications(),
        latest_status=latest_status,

        latest_notifs=latest_notifications,     # for the lower section
        latest_notifications=latest_notifications,  # for the top section
        all_candidates=all_candidates,  # for chat sidebar
        received_requests=received_requests,  # friend requests from others
        sent_requests=sent_requests,  # sent friend requests
        friends=friends,  # accepted friends
        chat_rooms_data=chat_rooms_data,  # direct chat rooms
        group_rooms_data=group_rooms_data,  # group chat rooms
        recommended_jobs=recommended_jobs,  # recommended jobs
        applied_job_ids=applied_job_ids  # jobs already applied
    )


@app.route("/candidate/update_profile", methods=["GET", "POST"])
@login_required
def update_candidate_profile():
    if session.get("role") != "candidate":
        flash("You are not authorized to access this page.", "danger")
        return redirect(url_for("login"))

    candidate = current_user

    if request.method == "POST":
        candidate.first_name = request.form.get("first_name", candidate.first_name)
        candidate.last_name = request.form.get("last_name", candidate.last_name)
        candidate.phone = request.form.get("phone", candidate.phone)
        candidate.education = request.form.get("education", candidate.education)
        candidate.experience = request.form.get("experience", candidate.experience)
        candidate.skills = request.form.get("skills", candidate.skills)
        candidate.bio = request.form.get("bio", candidate.bio)
        candidate.linkedin = request.form.get("linkedin", candidate.linkedin)
        candidate.privacy_setting = request.form.get("privacy_setting", candidate.privacy_setting)

        new_email = request.form.get("email")
        if new_email and new_email != candidate.email:
            existing_candidate = Candidate.query.filter_by(email=new_email).first()
            if existing_candidate and existing_candidate.id != candidate.id:
                flash("Email already registered by another user. Please use a different email.", "danger")
                return redirect(url_for("update_candidate_profile"))
            candidate.email = new_email

        new_password = request.form.get("new_password")
        confirm_new_password = request.form.get("confirm_new_password")

        if new_password:
            if new_password != confirm_new_password:
                flash("New passwords do not match!", "danger")
                return redirect(url_for("update_candidate_profile"))
            else:
                candidate.password = bcrypt.generate_password_hash(new_password).decode("utf-8")

        # Handle resume upload
        if "resume" in request.files:
            resume_file = request.files["resume"]
            if resume_file and allowed_file(resume_file.filename, app.config['ALLOWED_EXTENSIONS']):
                filename = secure_filename(str(int(time.time())) + "_" + resume_file.filename)
                resume_path = os.path.join(app.config["RESUME_UPLOAD_FOLDER"], filename)
                resume_file.save(resume_path)
                candidate.resume = filename
            elif resume_file.filename != '':
                flash("Invalid resume file type. Use PDF, DOC, DOCX only.", "danger")
                return redirect(url_for("update_candidate_profile"))

        # Handle profile image upload
        if "profile_image" in request.files:
            profile_image_file = request.files["profile_image"]
            if profile_image_file and allowed_file(profile_image_file.filename, app.config['ALLOWED_IMAGE_EXTENSIONS']):
                image_filename = secure_filename(str(int(time.time())) + "_" + profile_image_file.filename)
                image_path = os.path.join(app.config["PROFILE_IMAGE_UPLOAD_FOLDER"], image_filename)
                profile_image_file.save(image_path)
                candidate.profile_image = image_filename
            elif profile_image_file.filename != '':
                flash("Invalid image file type. Allowed types are configured.", "danger")
                return redirect(url_for("update_candidate_profile"))

        try:
            db.session.commit()
            flash("Profile updated successfully!", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Error updating profile: {str(e)}", "danger")
        return redirect(url_for("candidate_dashboard"))

    return render_template("update_candidate_profile.html", user=candidate)


@app.route("/recruiter/update-profile", methods=["GET", "POST"])
@login_required
def update_recruiter_profile():
    print("Accessing recruiter profile update")
    if session.get("role") != "recruiter":
        flash("You are not authorized to access this page.", "danger")
        return redirect(url_for("login"))

    recruiter = current_user

    if request.method == "POST":
        # Read form fields with fallback to existing values
        company_name = request.form.get("company_name")
        designation = request.form.get("designation")
        email = request.form.get("email")
        company_website = request.form.get("company_website")
        company_description = request.form.get("company_description")

        print("Form data received:", company_name, designation, email, company_website, company_description)

        # Validate required fields
        if not company_name:
            flash("Company name is required.", "danger")
            return redirect(url_for("update_recruiter_profile"))

        if not email:
            flash("Email is required.", "danger")
            return redirect(url_for("update_recruiter_profile"))

        # Check if new email already exists (but not for current user)
        if email != recruiter.email:
            existing_recruiter = Recruiter.query.filter_by(email=email).first()
            if existing_recruiter:
                flash("Email already registered by another recruiter.", "danger")
                return redirect(url_for("update_recruiter_profile"))

        # Update recruiter fields
        recruiter.company_name = company_name
        recruiter.designation = designation or recruiter.designation
        recruiter.email = email
        recruiter.company_website = company_website or recruiter.company_website
        recruiter.company_description = company_description or recruiter.company_description

        # Handle logo upload
        if "company_logo" in request.files:
            logo = request.files["company_logo"]
            if logo and logo.filename != "":
                if allowed_file(logo.filename, app.config['ALLOWED_IMAGE_EXTENSIONS']):
                    filename = secure_filename(str(int(time.time())) + "_" + logo.filename)
                    path = os.path.join(app.config["COMPANY_LOGO_UPLOAD_FOLDER"], filename)
                    logo.save(path)
                    recruiter.company_logo = filename
                else:
                    flash("Invalid logo file type. Use PNG, JPG, JPEG, GIF only.", "danger")
                    return redirect(url_for("update_recruiter_profile"))

        # Handle password change
        new_password = request.form.get("new_password")
        confirm_password = request.form.get("confirm_new_password")

        if new_password:
            if not confirm_password:
                flash("Please confirm your password.", "danger")
                return redirect(url_for("update_recruiter_profile"))

            if new_password != confirm_password:
                flash("Passwords do not match!", "danger")
                return redirect(url_for("update_recruiter_profile"))

            if len(new_password) < 8:
                flash("Password must be at least 8 characters long.", "danger")
                return redirect(url_for("update_recruiter_profile"))

            # Update password
            recruiter.password = bcrypt.generate_password_hash(new_password).decode("utf-8")

        # Save changes
        try:
            db.session.add(recruiter)
            db.session.commit()
            flash("Profile updated successfully!", "success")
            return redirect(url_for("recruiter_dashboard"))
        except Exception as e:
            db.session.rollback()
            flash(f"Error updating profile: {str(e)}", "danger")
            return redirect(url_for("update_recruiter_profile"))

    return render_template("update_recruiter_profile.html", user=recruiter)


@app.route("/admin_dashboard")
@login_required
def admin_dashboard():
    if session.get("role") != "admin":
        flash("You are not authorized to access this page.", "danger")
        return redirect(url_for("login"))

    from models.model import Quiz
    quizzes = Quiz.query.all()
    return render_template("admin_dashboard.html", user=current_user, quizzes=quizzes)


# Quiz Management Routes
@app.route("/admin/quizzes")
@login_required
def manage_quizzes():
    if session.get("role") != "admin":
        flash("You are not authorized to access this page.", "danger")
        return redirect(url_for("login"))

    from models.model import Quiz
    quizzes = Quiz.query.all()
    return render_template("admin_dashboard.html", user=current_user, quizzes=quizzes)


@app.route("/admin/create-quiz", methods=["GET", "POST"])
@login_required
def create_quiz():
    if session.get("role") != "admin":
        flash("You are not authorized to access this page.", "danger")
        return redirect(url_for("login"))

    from models.model import Quiz, db as _db

    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        category = request.form.get("category")
        difficulty = request.form.get("difficulty")
        duration_minutes = int(request.form.get("duration_minutes", 30))
        passing_score = int(request.form.get("passing_score", 80))

        # Validate required fields
        if not all([title, category, difficulty]):
            flash("Please fill all required fields.", "danger")
            return redirect(url_for("create_quiz"))

        # Create new quiz
        new_quiz = Quiz(
            title=title,
            description=description,
            category=category,
            difficulty=difficulty,
            duration_minutes=duration_minutes,
            passing_score=passing_score,
            created_by=current_user.id
        )

        try:
            _db.session.add(new_quiz)
            _db.session.commit()
            flash("Quiz created successfully!", "success")
            return redirect(url_for("manage_quizzes"))
        except Exception as e:
            _db.session.rollback()
            flash(f"Error creating quiz: {str(e)}", "danger")
            return redirect(url_for("create_quiz"))

    return render_template("create_quiz.html", user=current_user)



@app.route("/admin/quiz/<int:quiz_id>/add-questions", methods=["GET", "POST"])
@login_required
def add_quiz_questions(quiz_id):
    if session.get("role") != "admin":
        flash("You are not authorized to access this page.", "danger")
        return redirect(url_for("login"))

    from models.model import Quiz, QuizQuestion, db as _db

    quiz = Quiz.query.get_or_404(quiz_id)

    if request.method == "POST":
        question_text = request.form.get("question_text")
        option_a = request.form.get("option_a")
        option_b = request.form.get("option_b")
        option_c = request.form.get("option_c")
        option_d = request.form.get("option_d")
        correct_answer = request.form.get("correct_answer")
        level = int(request.form.get("level", 1))
        explanation = request.form.get("explanation")
        skill = request.form.get("skill", "")

        # Validate required fields
        if not all([question_text, option_a, option_b, option_c, option_d, correct_answer]):
            flash("Please fill all required fields.", "danger")
            return redirect(url_for("add_quiz_questions", quiz_id=quiz_id))

        # Validate correct answer
        if correct_answer not in ['A', 'B', 'C', 'D']:
            flash("Correct answer must be A, B, C, or D.", "danger")
            return redirect(url_for("add_quiz_questions", quiz_id=quiz_id))

        # Create new question
        new_question = QuizQuestion(
            quiz_id=quiz_id,
            question_text=question_text,
            option_a=option_a,
            option_b=option_b,
            option_c=option_c,
            option_d=option_d,
            correct_answer=correct_answer,
            skill=skill,
            level=level,
            explanation=explanation
        )

        try:
            _db.session.add(new_question)
            _db.session.commit()
            flash("Question added successfully!", "success")
            return redirect(url_for("add_quiz_questions", quiz_id=quiz_id))
        except Exception as e:
            _db.session.rollback()
            flash(f"Error adding question: {str(e)}", "danger")
            return redirect(url_for("add_quiz_questions", quiz_id=quiz_id))

    # Return questions ordered by level then id so admin sees them in level order
    questions = QuizQuestion.query.filter_by(quiz_id=quiz_id).order_by(QuizQuestion.level.asc(), QuizQuestion.id.asc()).all()
    return render_template("add_quiz_questions.html", user=current_user, quiz=quiz, questions=questions)

@app.route("/admin/question/<int:question_id>/edit", methods=["GET", "POST"])
@login_required
def edit_quiz_question(question_id):
    question = QuizQuestion.query.get_or_404(question_id)
    quiz = Quiz.query.get_or_404(question.quiz_id)

    if request.method == "POST":
        question.question_text = request.form.get("question_text")
        question.option_a = request.form.get("option_a")
        question.option_b = request.form.get("option_b")
        question.option_c = request.form.get("option_c")
        question.option_d = request.form.get("option_d")
        question.correct_answer = request.form.get("correct_answer")

        # Keep original column name = level ✔
        question.level = int(request.form.get("level", question.level))

        # Skill field (optional)
        question.skill = request.form.get("skill", question.skill)

        # Optional field ✔
        question.explanation = request.form.get("explanation", "")

        db.session.commit()
        return redirect(url_for("add_quiz_questions", quiz_id=quiz.id))

    return render_template("edit_quiz_question.html", quiz=quiz, question=question)



@app.route("/admin/question/<int:question_id>/delete", methods=["POST"])
@login_required
def delete_quiz_question(question_id):
    question = QuizQuestion.query.get_or_404(question_id)
    quiz_id = question.quiz_id

    db.session.delete(question)
    db.session.commit()
    return {"message": "Question deleted!"}


@app.route("/admin/quiz/<int:quiz_id>/toggle-status", methods=["POST"])
@login_required
def toggle_quiz_status(quiz_id):
    if session.get("role") != "admin":
        return {"error": "Unauthorized"}, 403

    from models.model import Quiz, db as _db

    quiz = Quiz.query.get_or_404(quiz_id)
    quiz.is_active = not quiz.is_active

    try:
        _db.session.commit()
        return {"success": True, "is_active": quiz.is_active}
    except Exception as e:
        _db.session.rollback()
        return {"error": str(e)}, 500


@app.route("/admin/quiz/<int:quiz_id>/delete", methods=["POST"])
@login_required
def delete_quiz(quiz_id):
    if session.get("role") != "admin":
        return {"error": "Unauthorized"}, 403

    from models.model import Quiz, QuizAttempt, QuizQuestion, Certificate, db as _db

    quiz = Quiz.query.get_or_404(quiz_id)

    try:
        # Delete certificates related to attempts for this quiz
        attempts = QuizAttempt.query.filter_by(quiz_id=quiz_id).all()
        attempt_ids = [a.id for a in attempts]
        if attempt_ids:
            _db.session.query(Certificate).filter(Certificate.quiz_attempt_id.in_(attempt_ids)).delete(synchronize_session=False)
        
        # Delete quiz attempts
        QuizAttempt.query.filter_by(quiz_id=quiz_id).delete(synchronize_session=False)
        
        # Delete quiz questions
        QuizQuestion.query.filter_by(quiz_id=quiz_id).delete(synchronize_session=False)
        
        # Delete quiz
        _db.session.delete(quiz)
        _db.session.commit()
        
        return {"success": True, "message": f"Quiz '{quiz.title}' deleted successfully!"}, 200
    except Exception as e:
        _db.session.rollback()
        return {"error": f"Error deleting quiz: {str(e)}"}, 500


# Candidate Quiz Routes
@app.route('/candidate/quizzes')
@login_required
def candidate_quizzes():
    # Show all active quizzes to candidate, sorted by difficulty.
    from models.model import Quiz

    # Ensure the master quiz exists (legacy fallback)
    master_quiz = Quiz.query.filter_by(title="CareerConnect Skill Aptitude Assessment").first()
    if not master_quiz:
        master_quiz = Quiz(
            title="CareerConnect Skill Aptitude Assessment",
            description="60-question adaptive assessment across Python, C, C++, and Soft Skills with AI scoring.",
            category="Mixed Skills",
            duration_minutes=60,
            passing_score=85,
            difficulty="medium",
            created_by=current_user.id if current_user.role == "admin" else None
        )
        db.session.add(master_quiz)
        db.session.commit()

    # Fetch all quizzes that are active
    quizzes = Quiz.query.filter_by(is_active=True).all()

    # Ensure master_quiz is present in the list
    if master_quiz and all(q.id != master_quiz.id for q in quizzes):
        quizzes.insert(0, master_quiz)

    # Normalize existing simple difficulties (easy/medium/hard) to level-1 (persist to DB)
    changed = False
    for q in quizzes:
        if q.difficulty and q.difficulty.lower() in ("easy", "medium", "hard"):
            base = q.difficulty.lower()
            q.difficulty = f"{base}-1"
            try:
                db.session.add(q)
                changed = True
            except Exception:
                pass
    if changed:
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()

    # Sort quizzes by base difficulty and sublevel number (easy -> medium -> hard, sublevels 1->2)
    def difficulty_key(q):
        val = (q.difficulty or "").lower()
        parts = val.split('-')
        base = parts[0] if parts else ''
        sub = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 1
        order = {"easy": 0, "medium": 1, "hard": 2}
        return (order.get(base, 99), sub)

    quizzes.sort(key=difficulty_key)

    return render_template("candidate_quizzes.html", quizzes=quizzes)


@app.route("/candidate/quiz/<int:quiz_id>/start", methods=["GET", "POST"])
@login_required
def start_quiz(quiz_id):
    if session.get("role") != "candidate":
        flash("You are not authorized to access this page.", "danger")
        return redirect(url_for("login"))

    from models.model import Quiz, QuizAttempt, QuizQuestion, db as _db
    import random
    import json

    quiz = Quiz.query.get_or_404(quiz_id)

    # Check if quiz is active
    if not quiz.is_active:
        flash("This quiz is not currently available.", "warning")
        return redirect(url_for("candidate_quizzes"))

    # Check if candidate already attempted this quiz
    existing_attempt = QuizAttempt.query.filter_by(
        candidate_id=current_user.id,
        quiz_id=quiz_id,
        is_completed=True
    ).first()

    if existing_attempt:
        flash("You have already completed this quiz.", "info")
        return redirect(url_for("candidate_quiz_result", attempt_id=existing_attempt.id))

    # Check for incomplete attempt
    incomplete_attempt = QuizAttempt.query.filter_by(
        candidate_id=current_user.id,
        quiz_id=quiz_id,
        is_completed=False
    ).first()

    if incomplete_attempt:
        # Resume incomplete quiz
        return redirect(url_for("take_quiz", attempt_id=incomplete_attempt.id))

    if request.method == "POST":
        # Start new quiz attempt
        questions = select_questions_for_quiz(quiz, current_user)
        selected_question_ids = [q.id for q in questions]

        # Create quiz attempt
        attempt = QuizAttempt(
            candidate_id=current_user.id,
            quiz_id=quiz_id,
            selected_questions=json.dumps(selected_question_ids),
            total_questions=len(questions)
        )

        try:
            _db.session.add(attempt)
            _db.session.commit()

            flash("Quiz started! Good luck!", "success")
            return redirect(url_for("take_quiz", attempt_id=attempt.id))

        except Exception as e:
            _db.session.rollback()
            flash(f"Error starting quiz: {str(e)}", "danger")
            return redirect(url_for("candidate_quizzes"))

    questions_count = QuizQuestion.query.filter_by(quiz_id=quiz_id).count()
    return render_template("start_quiz.html", user=current_user, quiz=quiz, questions_count=questions_count)

@app.route('/candidate/quiz/<int:quiz_id>/attempt')
@login_required
def initiate_quiz_attempt(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)

    attempt = QuizAttempt(
        candidate_id=current_user.id,
        quiz_id=quiz.id,
        is_completed=False,
        start_time=db.func.now()
    )
    db.session.add(attempt)
    db.session.commit()

    return redirect(url_for('take_quiz', attempt_id=attempt.id))


def select_questions_for_quiz(quiz, candidate):
    """
    Selects questions for quiz attempt
    """
    from models.model import QuizQuestion
    import random

    # Get all questions for this quiz ordered by level (1..6)
    all_questions = QuizQuestion.query.filter_by(quiz_id=quiz.id).order_by(QuizQuestion.level.asc(), QuizQuestion.id.asc()).all()

    print(f"DEBUG: Found {len(all_questions)} questions for quiz {quiz.id}")

    if len(all_questions) <= app.config['QUIZ_QUESTIONS_PER_ATTEMPT']:
        # Return all questions (already ordered by level)
        print(f"DEBUG: Returning all {len(all_questions)} questions")
        return all_questions

    # Select 10 random questions
    selected_questions = random.sample(all_questions, app.config['QUIZ_QUESTIONS_PER_ATTEMPT'])
    # After random selection, sort selected questions by level so user sees them in level order
    selected_questions.sort(key=lambda q: (q.level, q.id))
    print(f"DEBUG: Selected {len(selected_questions)} random questions (sorted by level)")

    return selected_questions


@app.route("/candidate/quiz/attempt/<int:attempt_id>", methods=["GET", "POST"])
@login_required
def take_quiz(attempt_id):
    if session.get("role") != "candidate":
        flash("You are not authorized to access this page.", "danger")
        return redirect(url_for("login"))

    from models.model import QuizAttempt, QuizQuestion, db as _db
    import json
    from datetime import datetime

    attempt = QuizAttempt.query.get_or_404(attempt_id)

    # Verify ownership
    if attempt.candidate_id != current_user.id:
        flash("You are not authorized to access this quiz.", "danger")
        return redirect(url_for("candidate_quizzes"))

    quiz = attempt.quiz

    selected_question_ids = json.loads(attempt.selected_questions or '[]')
    questions = QuizQuestion.query.filter(QuizQuestion.id.in_(selected_question_ids)).all()

    # If no questions selected (e.g., quiz started when no questions existed), select them now
    if not questions:
        questions = select_questions_for_quiz(quiz, current_user)
        selected_question_ids = [q.id for q in questions]
        attempt.selected_questions = json.dumps(selected_question_ids)
        attempt.total_questions = len(questions)
        db.session.commit()

    # Keep order
    question_order = {qid: i for i, qid in enumerate(selected_question_ids)}
    questions.sort(key=lambda q: question_order.get(q.id, 999))

    if request.method == "POST":
        answers = {}
        for key, value in request.form.items():
            if key.startswith('question_'):
                question_id = int(key.replace('question_', ''))
                answers[str(question_id)] = value

        correct_answers = 0
        total_questions = len(questions)

        for question in questions:
            user_answer = answers.get(str(question.id))
            if user_answer == question.correct_answer:
                correct_answers += 1

        score_percentage = (correct_answers / total_questions) * 100 if total_questions > 0 else 0

        attempt.score = score_percentage
        attempt.correct_answers = correct_answers
        attempt.total_questions = total_questions
        attempt.end_time = _db.func.now()
        attempt.is_completed = True
        attempt.answers = json.dumps(answers)

        try:
            _db.session.commit()

            if score_percentage >= quiz.passing_score:
                cert = generate_certificate(attempt)
                if not cert:
                    flash("Quiz completed, but there was an error generating your certificate. Please contact support.", "warning")

            flash(f"Quiz completed! Your score: {score_percentage:.1f}%", "success")
            return redirect(url_for("candidate_quiz_result", attempt_id=attempt.id))

        except Exception as e:
            _db.session.rollback()
            flash(f"Error submitting quiz: {str(e)}", "danger")
            return redirect(url_for("take_quiz", attempt_id=attempt_id))

    return render_template("take_quiz.html", user=current_user, quiz=quiz, attempt=attempt, questions=questions)


@app.route("/candidate/quiz/result/<int:attempt_id>")
@login_required
def candidate_quiz_result(attempt_id):
    if session.get("role") != "candidate":
        flash("You are not authorized to access this result.", "danger")
        return redirect(url_for("login"))

    from models.model import QuizAttempt, QuizQuestion
    import json

    attempt = QuizAttempt.query.get_or_404(attempt_id)

    if attempt.candidate_id != current_user.id:
        flash("You are not authorized to access this result.", "danger")
        return redirect(url_for("candidate_quizzes"))

    quiz = attempt.quiz

    answers = json.loads(attempt.answers or '{}')
    selected_question_ids = json.loads(attempt.selected_questions or '[]')
    questions = QuizQuestion.query.filter(QuizQuestion.id.in_(selected_question_ids)).all()

    question_details = []
    for question in questions:
        user_answer = answers.get(str(question.id))
        is_correct = user_answer == question.correct_answer
        question_details.append({
            'question': question,
            'user_answer': user_answer,
            'is_correct': is_correct
        })

    return render_template(
        "quiz_result.html",
        user=current_user,
        attempt=attempt,
        quiz=quiz,
        question_details=question_details
    )


def generate_certificate(attempt):
    """
    Generate PDF certificate for passed quiz with enhanced visual styling
    """
    from models.model import Certificate, db as _db
    import os
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.units import inch
    from reportlab.lib.colors import blue, gold, black, white, Color
    from reportlab.pdfgen import canvas
    from reportlab.lib import colors
    import uuid
    from datetime import datetime

    try:
        cert_dir = app.config['CERTIFICATE_UPLOAD_FOLDER']
        os.makedirs(cert_dir, exist_ok=True)

        cert_number = f"CERT-{uuid.uuid4().hex[:8].upper()}"

        filename = f"certificate_{cert_number}.pdf"
        filepath = os.path.join(cert_dir, filename)

        # Custom canvas for background and borders
        def add_background_and_border(canvas, doc):
            canvas.saveState()

            # Set page dimensions
            width, height = A4

            # Add gradient background (light blue to white)
            canvas.setFillColor(Color(0.95, 0.98, 1.0))  # Very light blue
            canvas.rect(0, 0, width, height, fill=1)

            # Add decorative border
            canvas.setStrokeColor(Color(0.2, 0.4, 0.8))  # Dark blue border
            canvas.setLineWidth(3)
            canvas.rect(20, 20, width-40, height-40, fill=0)

            # Add inner decorative border
            canvas.setStrokeColor(gold)
            canvas.setLineWidth(1)
            canvas.rect(30, 30, width-60, height-60, fill=0)

            # Add corner decorations (simple circles)
            canvas.setFillColor(gold)
            canvas.circle(50, height-50, 8, fill=1)
            canvas.circle(width-50, height-50, 8, fill=1)
            canvas.circle(50, 50, 8, fill=1)
            canvas.circle(width-50, 50, 8, fill=1)

            # Add seal-like circle in bottom right
            canvas.setStrokeColor(Color(0.8, 0.2, 0.2))  # Red-brown
            canvas.setFillColor(Color(0.95, 0.9, 0.9))  # Light pink
            canvas.setLineWidth(2)
            canvas.circle(width-100, 80, 25, fill=1, stroke=1)

            # Add "SEAL" text in the circle
            canvas.setFillColor(Color(0.8, 0.2, 0.2))
            canvas.setFont("Helvetica-Bold", 8)
            canvas.drawCentredString(width-100, 85, "SEAL")
            canvas.drawCentredString(width-100, 75, "CERTIFIED")

            canvas.restoreState()

        doc = SimpleDocTemplate(filepath, pagesize=A4)
        styles = getSampleStyleSheet()

        # Enhanced title style with better typography
        title_style = ParagraphStyle(
            'Title',
            parent=styles['Title'],
            fontSize=28,
            fontName='Helvetica-Bold',
            spaceAfter=40,
            alignment=1,
            textColor=Color(0.1, 0.3, 0.7),  # Dark blue
            leading=32
        )

        # Subtitle style
        subtitle_style = ParagraphStyle(
            'Subtitle',
            parent=styles['Normal'],
            fontSize=16,
            fontName='Helvetica-Bold',
            spaceAfter=20,
            alignment=1,
            textColor=Color(0.4, 0.4, 0.4),  # Gray
        )

        # Enhanced normal style
        normal_style = ParagraphStyle(
            'Normal',
            parent=styles['Normal'],
            fontSize=14,
            fontName='Helvetica',
            spaceAfter=15,
            alignment=1,
            textColor=black,
            leading=18
        )

        # Name style (larger and bold)
        name_style = ParagraphStyle(
            'Name',
            parent=styles['Normal'],
            fontSize=20,
            fontName='Helvetica-Bold',
            spaceAfter=20,
            alignment=1,
            textColor=Color(0.2, 0.2, 0.6),  # Dark blue
        )

        # Score style (highlighted)
        score_style = ParagraphStyle(
            'Score',
            parent=styles['Normal'],
            fontSize=16,
            fontName='Helvetica-Bold',
            spaceAfter=20,
            alignment=1,
            textColor=Color(0.1, 0.6, 0.1),  # Green
        )

        # Footer style
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=10,
            fontName='Helvetica',
            spaceAfter=5,
            alignment=1,
            textColor=Color(0.5, 0.5, 0.5),  # Gray
        )

        content = []

        # Add top spacing
        content.append(Spacer(1, 1.5 * inch))

        # Title with decorative elements
        content.append(Paragraph("🎓 Certificate of Achievement 🎓", title_style))
        content.append(Spacer(1, 0.3 * inch))

        # Subtitle
        content.append(Paragraph("This certifies that", subtitle_style))
        content.append(Spacer(1, 0.4 * inch))

        # Candidate name (prominent)
        candidate_name = f"{attempt.candidate.first_name} {attempt.candidate.last_name}"
        content.append(Paragraph(f"<b>{candidate_name}</b>", name_style))
        content.append(Spacer(1, 0.3 * inch))

        # Achievement description
        content.append(Paragraph("has successfully completed the assessment", normal_style))
        content.append(Spacer(1, 0.2 * inch))

        # Quiz title
        content.append(Paragraph(f"<b>{attempt.quiz.title}</b>", normal_style))
        content.append(Spacer(1, 0.3 * inch))

        # Score with special styling
        content.append(Paragraph(f"with a score of <b>{attempt.score:.1f}%</b>", score_style))
        content.append(Spacer(1, 0.5 * inch))

        # Issue date
        issue_date = datetime.utcnow().strftime("%B %d, %Y")
        content.append(Paragraph(f"Issued on: {issue_date}", normal_style))
        content.append(Spacer(1, 0.2 * inch))

        # Certificate number in a styled box
        cert_data = [[Paragraph(f"Certificate Number: <b>{cert_number}</b>", footer_style)]]
        cert_table = Table(cert_data, colWidths=[400])
        cert_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), Color(0.95, 0.95, 0.95)),
            ('BOX', (0, 0), (-1, -1), 1, colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        content.append(cert_table)

        # Add bottom spacing
        content.append(Spacer(1, 0.5 * inch))

        # Footer text
        content.append(Paragraph("CareerConnect Assessment Platform", footer_style))
        content.append(Paragraph("Excellence in Skill Assessment", footer_style))

        # Build document with background
        doc.build(content, onFirstPage=add_background_and_border, onLaterPages=add_background_and_border)

        certificate = Certificate(
            candidate_id=attempt.candidate_id,
            quiz_attempt_id=attempt.id,
            certificate_number=cert_number,
            certificate_path=filename,
            quiz_title=attempt.quiz.title,
            score=attempt.score,
            is_public=getattr(attempt.candidate, "privacy_setting", "public") == "public"
        )

        _db.session.add(certificate)
        _db.session.commit()

        # Store certificate on blockchain
        try:
            blockchain_result = store_certificate_on_blockchain(certificate)
            if blockchain_result.get('success'):
                app.logger.info(f"Certificate {certificate.certificate_number} stored on blockchain successfully")
            else:
                app.logger.warning(f"Failed to store certificate {certificate.certificate_number} on blockchain")
        except Exception as blockchain_error:
            app.logger.error(f"Blockchain storage error for certificate {certificate.certificate_number}: {str(blockchain_error)}")
            # Don't fail the certificate generation if blockchain storage fails

        return certificate

    except Exception as e:
        print(f"Error generating certificate: {str(e)}")
        return None


@app.route("/candidate/recommended-jobs")
@login_required
def candidate_recommended_jobs():
    """Get recommended jobs for candidate"""
    if not isinstance(current_user, Candidate):
        return {"success": False, "message": "Unauthorized"}, 403
    
    jobs = Job.query.filter_by(is_active=True).order_by(Job.created_at.desc()).all()
    applied_job_ids = [s.job_id for s in Shortlist.query.filter_by(candidate_id=current_user.id).all() if s.job_id]
    
    jobs_data = []
    for job in jobs:
        recruiter = Recruiter.query.get(job.recruiter_id) if job.recruiter_id else None
        jobs_data.append({
            'id': job.id,
            'title': job.title,
            'company': job.company,
            'location': job.location,
            'salary': job.salary,
            'skills_required': job.skills_required,
            'description': job.description,
            'created_at': job.created_at.strftime('%Y-%m-%d') if job.created_at else None,
            'recruiter_name': recruiter.company_name if recruiter else 'Unknown',
            'recruiter_id': job.recruiter_id,
            'is_applied': job.id in applied_job_ids
        })
    
    return {"success": True, "jobs": jobs_data}

@app.route("/candidate/apply-job/<int:job_id>", methods=["POST"])
@login_required
def candidate_apply_job(job_id):
    """Apply for a job"""
    if not isinstance(current_user, Candidate):
        return {"success": False, "message": "Unauthorized"}, 403
    
    job = Job.query.get_or_404(job_id)
    
    # Check if already applied
    existing_shortlist = Shortlist.query.filter_by(
        candidate_id=current_user.id,
        job_id=job_id
    ).first()
    
    if existing_shortlist:
        return {"success": False, "message": "You have already applied for this job"}, 400
    
    # Create shortlist entry (application)
    recruiter = Recruiter.query.get(job.recruiter_id) if job.recruiter_id else None
    if not recruiter:
        return {"success": False, "message": "Job recruiter not found"}, 404
    
    # Calculate match score based on skills
    candidate_skills = set([s.strip().lower() for s in current_user.skills.split(',') if s.strip()])
    required_skills = set([s.strip().lower() for s in job.skills_required.split(',') if s.strip()]) if job.skills_required else set()
    
    match_score = 0.0
    if required_skills:
        matching_skills = candidate_skills.intersection(required_skills)
        match_score = (len(matching_skills) / len(required_skills)) * 100
    
    new_shortlist = Shortlist(
        recruiter_id=recruiter.id,
        candidate_id=current_user.id,
        job_id=job_id,
        match_score=match_score,
        status='applied'
    )
    
    db.session.add(new_shortlist)
    
    # Send notification to recruiter
    send_notification(
        current_user.id,  # recipient (candidate gets confirmation)
        recruiter.id,
        "recruiter",
        "job_application",
        f"Application Submitted",
        f"You have successfully applied for {job.title} at {job.company}",
        link=url_for("candidate_dashboard")
    )
    
    db.session.commit()
    
    return {"success": True, "message": "Application submitted successfully!"}

@app.route("/candidate/certificates")
@login_required
def candidate_certificates():
    if session.get("role") != "candidate":
        flash("You are not authorized to access this page.", "danger")
        return redirect(url_for("login"))

    from models.model import Certificate
    certificates = Certificate.query.filter_by(candidate_id=current_user.id).all()
    return render_template("candidate_certificates.html", user=current_user, certificates=certificates)


@app.route("/candidate/analytics")
@login_required
def candidate_analytics():
    if session.get("role") != "candidate":
        flash("You are not authorized to access this page.", "danger")
        return redirect(url_for("login"))

    from models.model import QuizAttempt, Certificate
    from datetime import datetime, timedelta

    candidate = current_user

    completed_attempts = QuizAttempt.query.filter_by(
        candidate_id=candidate.id,
        is_completed=True
    ).all()

    total_quizzes = len(completed_attempts)
    total_certificates = Certificate.query.filter_by(candidate_id=candidate.id).count()

    scores = [attempt.score for attempt in completed_attempts if attempt.score is not None]
    average_score = round(sum(scores) / len(scores), 1) if scores else 0

    total_time_minutes = sum([
        attempt.time_taken_minutes or 0 for attempt in completed_attempts
        if getattr(attempt, "time_taken_minutes", None) is not None
    ])
    total_time_hours = round(total_time_minutes / 60, 1) if total_time_minutes else 0

    highest_score = max(scores) if scores else 0

    # Difficulty stats (if quiz has difficulty)
    difficulty_stats = {'easy': [], 'medium': [], 'hard': []}
    for attempt in completed_attempts:
        quiz = attempt.quiz
        if attempt.score is not None and hasattr(quiz, "difficulty"):
            difficulty_stats.setdefault(quiz.difficulty, []).append(attempt.score)

    difficulty_averages = {
        "easy": 0,
        "medium": 0,
        "hard": 0
    }
    for diff, score_list in difficulty_stats.items():
        if score_list:
            difficulty_averages[diff] = round(sum(score_list) / len(score_list), 1)
        else:
            difficulty_averages[diff] = 0

    # Last 10 attempts trend
    attempts_sorted = sorted(
        completed_attempts,
        key=lambda a: a.end_time or a.start_time or datetime.min
    )
    recent_attempts = attempts_sorted[-10:]

    performance_trend = [
        {
            "quiz_title": a.quiz.title,
            "score": a.score,
            "date": (a.end_time or a.start_time).strftime("%Y-%m-%d") if (a.end_time or a.start_time) else ""
        }
        for a in recent_attempts if a.score is not None
    ]

    return render_template(
        "candidate_analytics.html",
        user=candidate,
        total_quizzes=total_quizzes,
        total_certificates=total_certificates,
        average_score=average_score,
        total_time_hours=total_time_hours,
        highest_score=highest_score,
        difficulty_averages=difficulty_averages,
        performance_trend=performance_trend
    )



@app.route("/certificate/download/<int:cert_id>")
@login_required
def download_certificate(cert_id):
    if session.get("role") != "candidate":
        flash("You are not authorized to access this certificate.", "danger")
        return redirect(url_for("candidate_certificates"))

    from models.model import Certificate
    from flask import send_file

    certificate = Certificate.query.get_or_404(cert_id)

    if certificate.candidate_id != current_user.id:
        flash("You are not authorized to access this certificate.", "danger")
        return redirect(url_for("candidate_certificates"))

    cert_path = os.path.join(app.config['CERTIFICATE_UPLOAD_FOLDER'], certificate.certificate_path)
    if os.path.exists(cert_path):
        return send_file(
            cert_path,
            as_attachment=True,
            download_name=f"Certificate_{certificate.certificate_number}.pdf"
        )
    else:
        flash("Certificate file not found.", "danger")
        return redirect(url_for("candidate_certificates"))


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully", "info")
    return redirect(url_for("login"))


from sqlalchemy import or_

@app.route("/recruiter/search-candidates", methods=["GET"])
@login_required
def recruiter_search_candidates():
    name = (request.args.get("name") or "").strip()
    skills = (request.args.get("skills") or "").strip()
    education = (request.args.get("education") or "").strip()
    min_exp = (request.args.get("min_experience") or "").strip()

    # Base query
    query = Candidate.query.filter(Candidate.privacy_setting == "public")

    # --- NAME FILTER ---
    if name:
        parts = name.split()

        for part in parts:
            query = query.filter(
                Candidate.first_name.ilike(f"%{part}%") |
                Candidate.last_name.ilike(f"%{part}%") |
                Candidate.email.ilike(f"%{part}%")
            )


    # --- SKILLS FILTER ---
    if skills:
        skill_list = [s.strip() for s in skills.split(",")]
        for s in skill_list:
            query = query.filter(Candidate.skills.ilike(f"%{s}%"))

    # --- EDUCATION FILTER ---
    if education:
        query = query.filter(Candidate.education.ilike(f"%{education}%"))

    # --- EXPERIENCE FILTER (Special handling) ---
    if min_exp:
        try:
            min_exp_val = int(min_exp)

            if min_exp_val == 0:
                query = query.filter(Candidate.experience.ilike("%0-1%"))

            elif min_exp_val == 1:
                query = query.filter(
                    Candidate.experience.ilike("%1-3%") |
                    Candidate.experience.ilike("%3-5%") |
                    Candidate.experience.ilike("%5+%")
                )

            elif min_exp_val == 3:
                query = query.filter(
                    Candidate.experience.ilike("%3-5%") |
                    Candidate.experience.ilike("%5+%")
                )

            elif min_exp_val == 5:
                query = query.filter(Candidate.experience.ilike("%5+%"))
        except:
            pass

    # Fetch candidates
    candidates = query.all()

    # Prepare results with match score and quiz stats
    final_list = []
    for cand in candidates:
        item = {
            "candidate": cand,
            "match_score": 70,  # Later you can calculate ML score
            "highest_score": cand.get_highest_score(),
            "average_score": cand.get_average_score(),
        }
        final_list.append(item)

    return render_template(
        "search_candidates_results.html",
        candidates=final_list
    )
@app.route("/recruiter/add-job", methods=["GET", "POST"])
@login_required
def recruiter_add_job():
    if session.get("role") != "recruiter":
        flash("You are not authorized to access this page.", "danger")
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form.get("title")
        location = request.form.get("location")
        salary = request.form.get("salary")
        skills_required = request.form.get("skills_required")
        description = request.form.get("description")

        new_job = Job(
            title=title,
            company=current_user.company_name,
            location=location,
            salary=salary,
            skills_required=skills_required,
            description=description,
            recruiter_id=current_user.id,
            is_active=True
        )

        db.session.add(new_job)
        db.session.commit()

        # ⭐ NOTIFY ALL CANDIDATES ABOUT NEW JOB
        candidates = Candidate.query.all()
        for cand in candidates:
            send_notification(
                cand.id,
                current_user.id,
                "recruiter",
                "job_posted",
                f"New Job Posted: {title}",
                f"{current_user.company_name} has posted a new job: {title}. Check it out!",
                link=url_for("candidate_dashboard")
            )

        flash("Job posted successfully!", "success")
        return redirect(url_for("recruiter_dashboard"))

    return render_template("add_job.html")

@app.route('/recruiter/job/edit/<int:job_id>', methods=['GET', 'POST'])
@login_required
def recruiter_edit_job(job_id):
    job = Job.query.get_or_404(job_id)

    if request.method == 'POST':
        job.title = request.form['title']
        job.location = request.form['location']
        job.salary = request.form['salary']
        job.skills_required = request.form['skills']
        job.description = request.form['description']
        db.session.commit()
        return redirect(url_for('recruiter_dashboard'))

    return render_template('edit_job.html', job=job)

@app.route('/recruiter/job/delete/<int:job_id>', methods=['GET'])
@login_required
def recruiter_delete_job(job_id):
    job = Job.query.get_or_404(job_id)
    db.session.delete(job)
    db.session.commit()
    return redirect(url_for('recruiter_dashboard'))


@app.route('/recruiter/interview/edit/<int:interview_id>', methods=['GET', 'POST'])
@login_required
def edit_interview(interview_id):
    interview = Interview.query.get_or_404(interview_id)

    if request.method == 'POST':
        interview.technology = request.form.get("technology")
        interview.experience = request.form.get("experience")

        interview_date = request.form.get("date")
        interview_time = request.form.get("time")
        interview.scheduled_date = datetime.strptime(
            f"{interview_date} {interview_time}",
            "%Y-%m-%d %H:%M"
        )

        interview.interview_type = request.form.get("type")
        interview.location = request.form.get("location")
        interview.notes = request.form.get("notes")

        db.session.commit()
        flash("Interview updated successfully!", "success")
        return redirect(url_for('recruiter_dashboard'))

    return render_template("schedule_interview.html", interview=interview, edit_mode=True)

@app.route('/recruiter/interview/delete/<int:interview_id>')
@login_required
def delete_interview(interview_id):
    interview = Interview.query.get_or_404(interview_id)
    db.session.delete(interview)
    db.session.commit()

    flash("Interview deleted successfully!", "success")
    return redirect(url_for('recruiter_dashboard'))
@app.route('/recruiter/schedule-interview', methods=['GET', 'POST'])
@login_required
def recruiter_schedule_interview():
    if request.method == 'POST':
        technology = request.form.get("technology_role")
        experience = request.form.get("experience_required")

        date_str = request.form.get("interview_date")
        time_str = request.form.get("interview_time")

        interview_type = request.form.get("interview_type")
        location = request.form.get("location")
        notes = request.form.get("notes")

        if not date_str or not time_str:
            flash("Please select both date and time.", "danger")
            return redirect(url_for('recruiter_schedule_interview'))

        scheduled_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")

        interview = Interview(
            candidate_id=None,       
            recruiter_id=current_user.id,
            job_id=None,

            technology=technology,
            experience=experience,

            scheduled_date=scheduled_dt,
            duration_minutes=60,
            interview_type=interview_type,
            location=location,
            notes=notes
        )

        db.session.add(interview)
        db.session.commit()

        # ⭐ Notify ONLY shortlisted candidates
        shortlisted_candidates = Shortlist.query.filter_by(
            recruiter_id=current_user.id,
            status="shortlisted"
        ).all()

        for sl in shortlisted_candidates:
            send_notification(
                sl.candidate_id,
                current_user.id,
                "interview",
                f"Interview Scheduled for {technology}",
                f"Your interview for {technology} is scheduled on {scheduled_dt.strftime('%d %b %Y %I:%M %p')}",
                link=url_for("candidate_dashboard")
            )

        flash("Interview scheduled successfully.", "success")
        return redirect(url_for('recruiter_dashboard'))

    return render_template("schedule_interview.html")

@app.route("/recruiter/shortlist-candidate", methods=["POST"])
@login_required
def recruiter_shortlist_candidate():
    if session.get("role") != "recruiter":
        return {"success": False, "message": "Unauthorized"}, 403

    from models.model import Shortlist, Notification  # already available, safe to keep

    data = request.get_json(silent=True) or {}
    candidate_id = data.get("candidate_id")
    job_id = data.get("job_id")  # optional
    match_score = data.get("match_score")

    if not candidate_id:
        return {"success": False, "message": "candidate_id required"}, 400

    candidate = Candidate.query.get(int(candidate_id))
    if not candidate:
        return {"success": False, "message": "Candidate not found"}, 404

    # avoid duplicate shortlist for same recruiter + candidate + job
    existing = Shortlist.query.filter_by(
        recruiter_id=current_user.id,
        candidate_id=candidate.id,
        job_id=job_id
    ).first()

    if existing:
        return {"success": True, "message": "Already shortlisted"}

    try:
        sl = Shortlist(
            recruiter_id=current_user.id,
            candidate_id=candidate.id,
            job_id=job_id,
            match_score=match_score,
            status="shortlisted"
        )
        db.session.add(sl)
        db.session.commit()

        # send notification (standardized type = 'shortlisted')
        send_notification(
            candidate.id,
            current_user.id,
            "shortlisted",
            "You have been shortlisted!",
            f"{current_user.company_name} has shortlisted you for further evaluation.",
            link=url_for("candidate_dashboard")
        )

        return {"success": True, "message": "Candidate shortlisted successfully"}
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error in shortlist: %s", e)
        return {"success": False, "message": str(e)}, 500


@app.route("/recruiter/hire/<int:candidate_id>", methods=["POST"])
@login_required
def recruiter_hire_candidate(candidate_id):

    if candidate_id == 0:
        return {"success": False, "message": "Invalid candidate ID"}, 400

    sl = Shortlist.query.filter_by(
        recruiter_id=current_user.id,
        candidate_id=candidate_id
    ).first()

    if not sl:
        return {"success": False, "message": "Candidate not shortlisted yet"}, 400

    try:
        sl.status = "hired"
        db.session.commit()

        # send notification
        send_notification(
            candidate_id,
            current_user.id,
            "hired",
            "Congratulations! You are Hired!",
            f"{current_user.company_name} has hired you.",
            link=url_for("candidate_dashboard")
        )

        return {"success": True, "message": "Candidate hired"}
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error hiring candidate: %s", e)
        return {"success": False, "message": str(e)}, 500


@app.route("/recruiter/remove-shortlist/<int:candidate_id>", methods=["DELETE"])
@login_required
def remove_shortlist(candidate_id):

    # 🔥 IMPORTANT FIX: Prevent error when candidate_id = 0 (or missing)
    if candidate_id == 0:
        return {"success": False, "message": "Invalid candidate ID"}, 400

    # Find the shortlist entry
    sl = Shortlist.query.filter_by(
        recruiter_id=current_user.id,
        candidate_id=candidate_id
    ).first()

    if not sl:
        return {"success": False, "message": "Shortlist entry not found"}, 404

    # Delete entry
    db.session.delete(sl)
    db.session.commit()

    return {"success": True, "message": "Shortlist removed successfully"}

@app.route("/recruiter/reject/<int:candidate_id>", methods=["POST"])
@login_required
def recruiter_reject_candidate(candidate_id):
    if candidate_id == 0:
        return {"success": False, "message": "Invalid candidate ID"}, 400

    sl = Shortlist.query.filter_by(
        recruiter_id=current_user.id,
        candidate_id=candidate_id
    ).first()

    if not sl:
        return {"success": False, "message": "Candidate not shortlisted yet"}, 400

    try:
        sl.status = "rejected"
        db.session.commit()

        # send notification
        send_notification(
            candidate_id,
            current_user.id,
            "rejected",
            "Application Update",
            f"{current_user.company_name} has rejected your application.",
            link=url_for("candidate_dashboard")
        )

        return {"success": True, "message": "Candidate rejected"}
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error rejecting candidate: %s", e)
        return {"success": False, "message": str(e)}, 500

@app.route("/candidate/notifications")
@login_required
def candidate_notifications():
    if session.get("role") != "candidate":
        return redirect(url_for("login"))

    notifications = Notification.query.filter_by(
        recipient_id=current_user.id
    ).order_by(Notification.created_at.desc()).all()

    # mark all as read
    for n in notifications:
        n.is_read = True
    db.session.commit()

    return render_template("candidate_notifications.html", notifications=notifications)
# --------------------------
# CHANGE PASSWORD
# --------------------------
@app.route("/candidate/change-password", methods=["POST"])
@login_required
def candidate_change_password():
    old_pw = request.form.get("old_password")
    new_pw = request.form.get("new_password")

    if not old_pw or not new_pw:
        return {"success": False, "message": "Fill all fields"}

    if not bcrypt.check_password_hash(current_user.password, old_pw):
        return {"success": False, "message": "Old password incorrect"}

    current_user.password = bcrypt.generate_password_hash(new_pw).decode("utf-8")
    db.session.commit()

    return {"success": True, "message": "Password changed"}



# --------------------------
# DELETE ACCOUNT
# --------------------------
@app.route("/candidate/delete-account", methods=["POST"])
@login_required
def candidate_delete_account():
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    try:
        # Delete candidate record
        db.session.delete(current_user)
        db.session.commit()

        logout_user()
        session.clear()

        return redirect(url_for("home"))
    except Exception as e:
        db.session.rollback()
        return {"success": False, "message": str(e)}, 500

@app.route("/recruiter/change-password", methods=["POST"])
@login_required
def recruiter_change_password():
    if current_user.role != "recruiter":
        return {"success": False, "message": "Unauthorized"}, 403

    old_pw = request.form.get("current_password")
    new_pw = request.form.get("new_password")

    if not bcrypt.check_password_hash(current_user.password, old_pw):
        return {"success": False, "message": "Incorrect current password"}, 400

    current_user.password = bcrypt.generate_password_hash(new_pw).decode("utf-8")
    db.session.commit()

    return redirect(url_for("recruiter_dashboard"))

@app.route("/recruiter/delete-account", methods=["POST"])
@login_required
def recruiter_delete_account():
    recruiter = current_user

    # 1️⃣ Delete all interviews linked to this recruiter
    interviews = Interview.query.filter_by(recruiter_id=recruiter.id).all()
    for i in interviews:
        db.session.delete(i)

    # 2️⃣ Delete job posts
    jobs = Job.query.filter_by(recruiter_id=recruiter.id).all()
    for j in jobs:
        db.session.delete(j)

    # 3️⃣ Delete shortlist records
    shortlists = Shortlist.query.filter_by(recruiter_id=recruiter.id).all()
    for s in shortlists:
        db.session.delete(s)

    # 4️⃣ Delete the recruiter
    db.session.delete(recruiter)
    db.session.commit()

    logout_user()
    return redirect(url_for("login"))

# ======================================================
# FRIEND REQUEST ROUTES
# ======================================================

@app.route("/candidate/send-friend-request/<int:receiver_id>", methods=["POST"])
@login_required
def send_friend_request(receiver_id):
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    if current_user.id == receiver_id:
        return {"success": False, "message": "Cannot send friend request to yourself"}, 400

    # Check if receiver exists
    receiver = Candidate.query.get(receiver_id)
    if not receiver:
        return {"success": False, "message": "Candidate not found"}, 404

    # Check if friend request already exists
    existing_request = FriendRequest.query.filter(
        ((FriendRequest.sender_id == current_user.id) & (FriendRequest.receiver_id == receiver_id)) |
        ((FriendRequest.sender_id == receiver_id) & (FriendRequest.receiver_id == current_user.id))
    ).first()

    if existing_request:
        if existing_request.status == 'accepted':
            return {"success": False, "message": "Already friends"}, 400
        elif existing_request.status == 'pending':
            return {"success": False, "message": "Friend request already sent"}, 400

    try:
        friend_request = FriendRequest(
            sender_id=current_user.id,
            receiver_id=receiver_id,
            status='pending'
        )
        db.session.add(friend_request)
        db.session.commit()

        # Send notification to receiver
        send_notification(
            receiver_id,
            current_user.id,
            "candidate",
            "friend_request",
            "New Friend Request",
            f"{current_user.first_name} {current_user.last_name} sent you a friend request.",
            link=url_for("candidate_dashboard")
        )

        return {"success": True, "message": "Friend request sent successfully"}
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error sending friend request: %s", e)
        return {"success": False, "message": str(e)}, 500

@app.route("/candidate/accept-friend-request/<int:request_id>", methods=["POST"])
@login_required
def accept_friend_request(request_id):
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    friend_request = FriendRequest.query.get(request_id)
    if not friend_request:
        return {"success": False, "message": "Friend request not found"}, 404

    if friend_request.receiver_id != current_user.id:
        return {"success": False, "message": "Unauthorized"}, 403

    if friend_request.status != 'pending':
        return {"success": False, "message": "Request already processed"}, 400

    try:
        friend_request.status = 'accepted'
        friend_request.updated_at = db.func.now()
        db.session.commit()

        # Send notification to sender
        send_notification(
            friend_request.sender_id,
            current_user.id,
            "candidate",
            "friend_accepted",
            "Friend Request Accepted",
            f"{current_user.first_name} {current_user.last_name} accepted your friend request.",
            link=url_for("candidate_dashboard")
        )

        return {"success": True, "message": "Friend request accepted"}
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error accepting friend request: %s", e)
        return {"success": False, "message": str(e)}, 500

@app.route("/candidate/decline-friend-request/<int:request_id>", methods=["POST"])
@login_required
def decline_friend_request(request_id):
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    friend_request = FriendRequest.query.get(request_id)
    if not friend_request:
        return {"success": False, "message": "Friend request not found"}, 404

    if friend_request.receiver_id != current_user.id:
        return {"success": False, "message": "Unauthorized"}, 403

    if friend_request.status != 'pending':
        return {"success": False, "message": "Request already processed"}, 400

    try:
        friend_request.status = 'declined'
        friend_request.updated_at = db.func.now()
        db.session.commit()

        return {"success": True, "message": "Friend request declined"}
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error declining friend request: %s", e)
        return {"success": False, "message": str(e)}, 500

@app.route("/candidate/friend-requests")
@login_required
def get_friend_requests():
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    # Get pending friend requests received by current user
    received_requests = FriendRequest.query.filter_by(
        receiver_id=current_user.id,
        status='pending'
    ).all()

    # Get sent friend requests
    sent_requests = FriendRequest.query.filter_by(
        sender_id=current_user.id,
        status='pending'
    ).all()

    # Get accepted friends
    friends = FriendRequest.query.filter(
        ((FriendRequest.sender_id == current_user.id) | (FriendRequest.receiver_id == current_user.id)) &
        (FriendRequest.status == 'accepted')
    ).all()

    return {
        "received_requests": [
            {
                "id": req.id,
                "sender": {
                    "id": req.sender.id,
                    "first_name": req.sender.first_name,
                    "last_name": req.sender.last_name,
                    "email": req.sender.email
                },
                "created_at": req.created_at.isoformat()
            } for req in received_requests
        ],
        "sent_requests": [
            {
                "id": req.id,
                "receiver": {
                    "id": req.receiver.id,
                    "first_name": req.receiver.first_name,
                    "last_name": req.receiver.last_name,
                    "email": req.receiver.email
                },
                "created_at": req.created_at.isoformat()
            } for req in sent_requests
        ],
        "friends": [
            {
                "id": req.id,
                "friend": {
                    "id": req.receiver.id if req.sender_id == current_user.id else req.sender.id,
                    "first_name": req.receiver.first_name if req.sender_id == current_user.id else req.sender.first_name,
                    "last_name": req.receiver.last_name if req.sender_id == current_user.id else req.sender.last_name,
                    "email": req.receiver.email if req.sender_id == current_user.id else req.sender.email
                },
                "accepted_at": req.updated_at.isoformat()
            } for req in friends
        ]
    }


# ======================================================
# CHAT ROUTES AND SOCKETIO HANDLERS
# ======================================================

@app.route("/candidate/create_chat/<int:recipient_id>", methods=["POST"])
@login_required
def create_chat(recipient_id):
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    recipient = Candidate.query.get(recipient_id)
    if not recipient:
        return {"success": False, "message": "Recipient not found"}, 404

    # Check if they are friends
    friendship = FriendRequest.query.filter(
        ((FriendRequest.sender_id == current_user.id) & (FriendRequest.receiver_id == recipient_id)) |
        ((FriendRequest.sender_id == recipient_id) & (FriendRequest.receiver_id == current_user.id)),
        FriendRequest.status == 'accepted'
    ).first()

    if not friendship:
        return {"success": False, "message": "You can only chat with friends"}, 403

    # Check if chat room already exists between these two candidates
    existing_room = ChatRoom.query.filter(
        ChatRoom.room_type == "direct",
        ChatRoom.members.contains(f'[{current_user.id},{recipient_id}]') |
        ChatRoom.members.contains(f'[{recipient_id},{current_user.id}]')
    ).first()

    if existing_room:
        return {"success": True, "room_id": existing_room.id}

    # Create new chat room
    new_room = ChatRoom(
        name=f"{current_user.first_name} {current_user.last_name} & {recipient.first_name} {recipient.last_name}",
        room_type="direct",
        created_by=current_user.id,
        members=f'[{current_user.id},{recipient_id}]'
    )

    try:
        db.session.add(new_room)
        db.session.commit()
        return {"success": True, "room_id": new_room.id}
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error creating chat room: %s", e)
        return {"success": False, "message": str(e)}, 500

@app.route("/candidate/create_group_chat", methods=["POST"])
@login_required
def create_group_chat():
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    data = request.get_json()
    group_name = data.get("name")
    member_ids = data.get("member_ids", [])

    if not group_name or not member_ids:
        return {"success": False, "message": "Group name and members required"}, 400

    # Add current user to members if not already included
    if current_user.id not in member_ids:
        member_ids.append(current_user.id)

    # Define colors
    colors = [
        '#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6',
        '#ec4899', '#06b6d4', '#84cc16', '#f97316', '#6366f1'
    ]

    # Assign a unique color sequentially for the group icon
    group_count = ChatRoom.query.filter_by(room_type="group").count()
    selected_color = colors[group_count % len(colors)]

    # Create new group chat room with random icon_color
    new_room = ChatRoom(
        name=group_name,
        room_type="group",
        created_by=current_user.id,
        members=json.dumps(member_ids),
        icon_color=selected_color
    )

    try:
        db.session.add(new_room)
        db.session.commit()

        return {"success": True, "room_id": new_room.id}
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error creating group chat: %s", e)
        return {"success": False, "message": str(e)}, 500

@app.route("/candidate/chat_rooms")
@login_required
def get_chat_rooms():
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    # Get all chat rooms where current user is a member
    chat_rooms = ChatRoom.query.filter(
        ChatRoom.members.contains(f'[{current_user.id}]') |
        ChatRoom.members.contains(f',{current_user.id}]') |
        ChatRoom.members.contains(f'[{current_user.id},') |
        ChatRoom.members.contains(f',{current_user.id},')
    ).all()

    rooms_data = []
    for room in chat_rooms:
        # Get last message
        last_message = Message.query.filter_by(chat_room_id=room.id)\
                                   .order_by(Message.created_at.desc())\
                                   .first()

        # Get member info
        member_ids = json.loads(room.members) if room.room_type == "group" else eval(room.members)
        members = Candidate.query.filter(Candidate.id.in_(member_ids)).all()

        room_data = {
            "id": room.id,
            "name": room.name,
            "type": room.room_type,
            "members": [{"id": m.id, "name": f"{m.first_name} {m.last_name}"} for m in members],
            "last_message": {
                "text": last_message.message_text if last_message else None,
                "sender": last_message.sender_id if last_message else None,
                "time": last_message.created_at.isoformat() if last_message else None
            } if last_message else None
        }
        rooms_data.append(room_data)

    return {"success": True, "rooms": rooms_data}

@app.route("/candidate/chat_messages/<int:room_id>")
@login_required
def get_chat_messages(room_id):
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    # Verify user is member of this room
    room = ChatRoom.query.get_or_404(room_id)
    member_ids = json.loads(room.members) if room.room_type == "group" else eval(room.members)

    if current_user.id not in member_ids:
        return {"success": False, "message": "Not authorized to view this chat"}, 403

    # Get messages
    messages = Message.query.filter_by(chat_room_id=room_id)\
                           .order_by(Message.created_at.asc())\
                           .all()

    messages_data = []
    for msg in messages:
        sender = Candidate.query.get(msg.sender_id) if msg.sender_type == "candidate" else None
        messages_data.append({
            "id": msg.id,
            "text": msg.message_text,
            "sender": {
                "id": msg.sender_id,
                "name": sender.first_name + " " + sender.last_name if sender else "Unknown",
                "type": msg.sender_type
            },
            "time": msg.created_at.isoformat(),
            "is_read": msg.is_read
        })

    return {"success": True, "messages": messages_data}

@app.route("/candidate/send_message/<int:room_id>", methods=["POST"])
@login_required
def send_message(room_id):
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    data = request.get_json()
    message_text = data.get("message")

    if not message_text:
        return {"success": False, "message": "Message text required"}, 400

    # Verify user is member of this room
    room = ChatRoom.query.get_or_404(room_id)
    member_ids = json.loads(room.members) if room.room_type == "group" else eval(room.members)

    if current_user.id not in member_ids:
        return {"success": False, "message": "Not authorized to send messages to this chat"}, 403

    # Create message
    new_message = Message(
        chat_room_id=room_id,
        sender_id=current_user.id,
        sender_type="candidate",
        message_text=message_text
    )

    try:
        db.session.add(new_message)
        db.session.commit()

        # Emit message via SocketIO
        socketio.emit('new_message', {
            "id": new_message.id,
            "text": new_message.message_text,
            "sender": {
                "id": current_user.id,
                "name": f"{current_user.first_name} {current_user.last_name}",
                "type": "candidate"
            },
            "time": new_message.created_at.isoformat(),
            "room_id": room_id
        }, room=str(room_id))

        return {"success": True, "message_id": new_message.id}
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error sending message: %s", e)
        return {"success": False, "message": str(e)}, 500

# ======================================================
# SOCKETIO EVENT HANDLERS
# ======================================================

@socketio.on('join_room')
def handle_join_room(data):
    room_id = data.get('room_id')
    if not room_id:
        return

    # Get current user from session
    user_id = session.get('_user_id')
    if not user_id or "_" not in user_id:
        return

    role, uid_str = user_id.split("_", 1)
    try:
        uid = int(uid_str)
    except:
        return

    if role != "candidate":
        return

    user = Candidate.query.get(uid)
    if not user:
        return

    # Verify user is member of room
    room = ChatRoom.query.get(room_id)
    if not room:
        return

    member_ids = json.loads(room.members) if room.room_type == "group" else eval(room.members)
    if uid not in member_ids:
        return

    join_room(str(room_id))
    print(f"User {uid} joined room {room_id}")

@socketio.on('leave_room')
def handle_leave_room(data):
    room_id = data.get('room_id')
    if not room_id:
        return

    # Get current user from session
    user_id = session.get('_user_id')
    if not user_id or "_" not in user_id:
        return

    role, uid_str = user_id.split("_", 1)
    try:
        uid = int(uid_str)
    except:
        return

    if role != "candidate":
        return

    user = Candidate.query.get(uid)
    if not user:
        return

    # Verify user is member of room
    room = ChatRoom.query.get(room_id)
    if not room:
        return

    member_ids = json.loads(room.members) if room.room_type == "group" else eval(room.members)
    if uid not in member_ids:
        return

    leave_room(str(room_id))
    print(f"User {uid} left room {room_id}")

@socketio.on('send_message')
def handle_send_message(data):
    room_id = data.get('room_id')
    message_text = data.get('message')

    if not room_id or not message_text:
        return

    # Get current user from session
    user_id = session.get('_user_id')
    if not user_id or "_" not in user_id:
        return

    role, uid_str = user_id.split("_", 1)
    try:
        uid = int(uid_str)
    except:
        return

    if role != "candidate":
        return

    # Verify user is authenticated and member of room
    user = Candidate.query.get(uid)
    if not user:
        return

    room = ChatRoom.query.get(room_id)
    if not room:
        return

    member_ids = json.loads(room.members) if room.room_type == "group" else eval(room.members)
    if uid not in member_ids:
        return

    # Create message
    new_message = Message(
        chat_room_id=room_id,
        sender_id=uid,
        sender_type="candidate",
        message_text=message_text
    )

    try:
        db.session.add(new_message)
        db.session.commit()

        # Emit to all users in the room
        emit('new_message', {
            "id": new_message.id,
            "text": new_message.message_text,
            "sender": {
                "id": uid,
                "name": f"{user.first_name} {user.last_name}",
                "type": "candidate"
            },
            "time": new_message.created_at.isoformat(),
            "room_id": room_id
        }, room=str(room_id))

    except Exception as e:
        db.session.rollback()
        print(f"Error sending message: {e}")

# ======================================================
# ADDITIONAL CHAT ROUTES FOR FRONTEND COMPATIBILITY
# ======================================================

@app.route("/candidate/get_chat_messages/<int:room_id>")
@login_required
def get_chat_messages_frontend(room_id):
    """Alias route for frontend compatibility"""
    return get_chat_messages(room_id)

@app.route("/candidate/get_group_chat_messages/<int:group_id>")
@login_required
def get_group_chat_messages(group_id):
    """Get messages for a group chat"""
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    # Verify user is member of this group
    room = ChatRoom.query.get_or_404(group_id)
    if room.room_type != "group":
        return {"success": False, "message": "Not a group chat"}, 400

    member_ids = json.loads(room.members)
    if current_user.id not in member_ids:
        return {"success": False, "message": "Not authorized to view this group chat"}, 403

    # Get messages
    messages = Message.query.filter_by(chat_room_id=group_id)\
                           .order_by(Message.created_at.asc())\
                           .all()

    messages_data = []
    for msg in messages:
        sender = Candidate.query.get(msg.sender_id) if msg.sender_type == "candidate" else None
        messages_data.append({
            "id": msg.id,
            "message_text": msg.message_text,
            "sender_id": msg.sender_id,
            "sender_name": sender.first_name + " " + sender.last_name if sender else "Unknown",
            "created_at": msg.created_at.isoformat(),
            "is_read": msg.is_read
        })

    return {"success": True, "messages": messages_data}

@app.route("/candidate/delete_chat/<int:chat_id>", methods=["DELETE"])
@login_required
def delete_chat(chat_id):
    """Delete a direct chat"""
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    # Verify user is member of this chat
    room = ChatRoom.query.get_or_404(chat_id)
    if room.room_type != "direct":
        return {"success": False, "message": "Not a direct chat"}, 400

    member_ids = eval(room.members)  # For direct chats, members is stored as string representation of list
    if current_user.id not in member_ids:
        return {"success": False, "message": "Not authorized to delete this chat"}, 403

    try:
        # Delete all messages in the chat
        Message.query.filter_by(chat_room_id=chat_id).delete()

        # Delete the chat room
        db.session.delete(room)
        db.session.commit()

        return {"success": True, "message": "Chat deleted successfully"}
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error deleting chat: %s", e)
        return {"success": False, "message": str(e)}, 500

@app.route("/candidate/get_group_members/<int:group_id>")
@login_required
def get_group_members(group_id):
    """Get members of a group chat"""
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    # Verify user is member of this group
    room = ChatRoom.query.get_or_404(group_id)
    if room.room_type != "group":
        return {"success": False, "message": "Not a group chat"}, 400

    member_ids = json.loads(room.members)
    if current_user.id not in member_ids:
        return {"success": False, "message": "Not authorized to view this group"}, 403

    # Get member details
    members = Candidate.query.filter(Candidate.id.in_(member_ids)).all()

    members_data = []
    for member in members:
        members_data.append({
            "id": member.id,
            "first_name": member.first_name,
            "last_name": member.last_name,
            "email": member.email,
            "profile_image": member.profile_image
        })

    return {"success": True, "members": members_data}

@app.route("/candidate/delete_group_chat/<int:group_id>", methods=["DELETE"])
@login_required
def delete_group_chat(group_id):
    """Delete a group chat"""
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    # Verify user is member of this group
    room = ChatRoom.query.get_or_404(group_id)
    if room.room_type != "group":
        return {"success": False, "message": "Not a group chat"}, 400

    member_ids = json.loads(room.members)
    if current_user.id not in member_ids:
        return {"success": False, "message": "Not authorized to delete this group chat"}, 403

    try:
        # Delete all messages in the group chat
        Message.query.filter_by(chat_room_id=group_id).delete()

        # Delete the chat room
        db.session.delete(room)
        db.session.commit()

        return {"success": True, "message": "Group chat deleted successfully"}
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error deleting group chat: %s", e)
        return {"success": False, "message": str(e)}, 500

@app.route("/candidate/leave_group_chat/<int:group_id>", methods=["POST"])
@login_required
def leave_group_chat(group_id):
    """Leave a group chat"""
    if session.get("role") != "candidate":
        return {"success": False, "message": "Unauthorized"}, 403

    # Verify user is member of this group
    room = ChatRoom.query.get_or_404(group_id)
    if room.room_type != "group":
        return {"success": False, "message": "Not a group chat"}, 400

    member_ids = json.loads(room.members)
    if current_user.id not in member_ids:
        return {"success": False, "message": "Not a member of this group chat"}, 403

    try:
        # Remove current user from members
        member_ids.remove(current_user.id)

        if len(member_ids) == 0:
            # If no members left, delete the group chat
            Message.query.filter_by(chat_room_id=group_id).delete()
            db.session.delete(room)
        else:
            # Update members list
            room.members = json.dumps(member_ids)
            db.session.add(room)

        db.session.commit()

        return {"success": True, "message": "Left group chat successfully"}
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error leaving group chat: %s", e)
        return {"success": False, "message": str(e)}, 500

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("✓ Database tables created successfully!")

        # Create default admin if not exists
        if not Admin.query.filter_by(email='admin@test.com').first():
            hashed_password = bcrypt.generate_password_hash('admin1234').decode('utf-8')
            default_admin = Admin(
                first_name='Default',
                last_name='Admin',
                email='admin@test.com',
                password=hashed_password
            )
            db.session.add(default_admin)
            db.session.commit()
            print("✓ Default admin created: admin@test.com / admin1234")

    import webbrowser
    webbrowser.open("http://127.0.0.1:5000")

    socketio.run(app, debug=True, host='127.0.0.1', port=5000)
