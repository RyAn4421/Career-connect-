import os
from datetime import timedelta

class Config:
    # Core Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'careerconnect_secret_key_change_in_production'
    DEBUG = False
    
    # ============================
    # Database Configuration
    # ============================
    # Using SQLite (no MySQL needed, no mysql command, no password)
    # This will create a file named "career_connect.db" in your project folder.
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///career_connect.db'
    # If in future you install MySQL and want to use it, you can change the above line to:
    # SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:YOUR_PASSWORD@localhost/career_connect'
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_recycle': 3600,
        'pool_pre_ping': True,
    }
    
    # Session Configuration
    SESSION_PERMANENT = False
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Upload Directories
    UPLOAD_DIR = "static/uploads"
    RESUME_UPLOAD_FOLDER = os.path.join(UPLOAD_DIR, "resumes")
    PROFILE_IMAGE_UPLOAD_FOLDER = os.path.join(UPLOAD_DIR, "profile_images")
    CERTIFICATE_UPLOAD_FOLDER = os.path.join(UPLOAD_DIR, "certificates")
    COMPANY_LOGO_UPLOAD_FOLDER = os.path.join(UPLOAD_DIR, "company_logos")
    PROJECT_FILES_UPLOAD_FOLDER = os.path.join(UPLOAD_DIR, "project_files")
    
    # File Upload Limits
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Allowed File Extensions
    ALLOWED_EXTENSIONS = {"pdf", "doc", "docx"}
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}
    ALLOWED_PROJECT_FILES = {"pdf", "doc", "docx", "txt", "zip", "rar", "png", "jpg", "jpeg"}
    
    # SocketIO Configuration
    SOCKETIO_ASYNC_MODE = 'eventlet'
    SOCKETIO_CORS_ALLOWED_ORIGINS = "*"
    SOCKETIO_PING_TIMEOUT = 60
    SOCKETIO_PING_INTERVAL = 25
    
    # ML/Quiz Configuration
    ML_MODEL_DIR = "ml_models"
    QUIZ_QUESTIONS_PER_ATTEMPT = 60
    MIN_PASS_PERCENTAGE = 60
    QUIZ_TIME_LIMIT = 30  # Minutes per quiz
    
    # Certificate Configuration
    CERTIFICATE_TEMPLATE_PATH = os.path.join("static", "templates", "certificate_template.pdf")
    
    # Pagination
    ITEMS_PER_PAGE = 10
    
    # Interview Configuration
    INTERVIEW_SLOT_DURATION = 60  # Minutes
    INTERVIEW_BUFFER_TIME = 15  # Minutes between interviews
    MAX_INTERVIEWS_PER_DAY = 8
    
    # Email Configuration (for future use)
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', True)
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@careerconnect.com')
    
    # Logging Configuration
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'app.log'
    
    # Security Configuration
    PASSWORD_MIN_LENGTH = 8
    PASSWORD_REQUIRE_UPPERCASE = True
    PASSWORD_REQUIRE_NUMBERS = True
    PASSWORD_REQUIRE_SPECIAL = True

    # Blockchain Configuration
    BLOCKCHAIN_NETWORK = os.environ.get('BLOCKCHAIN_NETWORK') or 'ganache'
    GANACHE_URL = os.environ.get('GANACHE_URL') or 'http://127.0.0.1:7545'
    PRIVATE_KEY = os.environ.get('PRIVATE_KEY') or '0xa947c7825deac468f06e87d84b7b1a7e5d7e49ac73eaf6848971064713342930'
    CONTRACT_ADDRESS = os.environ.get('CONTRACT_ADDRESS') or '0xC4eCC1D66b9DaBAAe50Cb3e03aec1e946AeF0080'


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


# Export config dictionary for use in app.py
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
