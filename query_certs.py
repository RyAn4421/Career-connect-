from app import app, db, Certificate

with app.app_context():
    certificates = Certificate.query.all()
    cert_ids = [c.id for c in certificates]
    print("Certificate IDs:", cert_ids)
