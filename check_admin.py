from app import app
from models.model import Admin
from flask_bcrypt import Bcrypt

with app.app_context():
    bcrypt = Bcrypt(app)
    admin = Admin.query.filter_by(email='admin@test.com').first()
    print('Admin exists:', admin is not None)
    if admin:
        print('Password check:', bcrypt.check_password_hash(admin.password, 'admin1234'))
        print('Password hash:', admin.password)
