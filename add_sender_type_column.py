from flask import Flask
from models.model import db
import sqlite3

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///instance/career_connect.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

def add_sender_type_column():
    """Add the sender_type column to the notification table if it doesn't exist."""
    with app.app_context():
        try:
            # Connect to the database
            conn = sqlite3.connect('instance/career_connect.db')
            cursor = conn.cursor()

            # Check if the column exists
            cursor.execute("PRAGMA table_info(notification)")
            columns = cursor.fetchall()
            column_names = [col[1] for col in columns]

            if 'sender_type' not in column_names:
                print("Adding sender_type column to notification table...")
                # Add the column with a default value
                cursor.execute("ALTER TABLE notification ADD COLUMN sender_type VARCHAR(20) DEFAULT 'candidate'")
                conn.commit()
                print("✓ sender_type column added successfully!")
            else:
                print("✓ sender_type column already exists.")

            conn.close()

        except Exception as e:
            print(f"Error adding column: {e}")

if __name__ == "__main__":
    add_sender_type_column()
