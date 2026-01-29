from app import app, db, bcrypt, Admin
import os

def create_admin(email, password):
    """Creates a new admin user."""
    with app.app_context():
        # Check if admin already exists
        if Admin.query.filter_by(email=email).first():
            print(f"Admin with email {email} already exists.")
            return

        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        new_admin = Admin(email=email, password=hashed_password)
        db.session.add(new_admin)
        db.session.commit()
        print(f"Admin user {email} created successfully.")

if __name__ == '__main__':
    import sys
    if len(sys.argv) != 3:
        print("Usage: python create_admin.py <email> <password>")
        sys.exit(1)

    email = sys.argv[1]
    password = sys.argv[2]
    
    create_admin(email, password)
