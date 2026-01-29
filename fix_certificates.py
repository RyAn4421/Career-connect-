import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models.model import QuizAttempt, Certificate

def fix_missing_certificates():
    with app.app_context():
        # Find all completed quiz attempts with score >= 85 that don't have certificates
        attempts_without_certificates = QuizAttempt.query.filter(
            QuizAttempt.is_completed == True,
            QuizAttempt.score >= 85,
            ~QuizAttempt.certificate.has()  # No certificate associated
        ).all()

        print(f"Found {len(attempts_without_certificates)} attempts that need certificates")

        for attempt in attempts_without_certificates:
            print(f"Generating certificate for attempt {attempt.id} (score: {attempt.score}%)")
            cert = generate_certificate(attempt)
            if cert:
                print(f"Certificate generated: {cert.certificate_number}")
            else:
                print(f"Failed to generate certificate for attempt {attempt.id}")

def generate_certificate(attempt):
    """
    Generate text certificate for passed quiz
    """
    import uuid
    from datetime import datetime

    try:
        cert_dir = app.config['CERTIFICATE_UPLOAD_FOLDER']
        os.makedirs(cert_dir, exist_ok=True)

        cert_number = f"CERT-{uuid.uuid4().hex[:8].upper()}"

        # Create a simple text file as certificate
        filename = f"certificate_{cert_number}.txt"
        filepath = os.path.join(cert_dir, filename)

        candidate_name = f"{attempt.candidate.first_name} {attempt.candidate.last_name}"
        issue_date = datetime.utcnow().strftime("%B %d, %Y")

        # Create a simple text certificate
        certificate_content = f"""
CERTIFICATE OF ACHIEVEMENT

This is to certify that

{candidate_name}

has successfully completed the quiz

{attempt.quiz.title}

with a score of {attempt.score:.1f}%

Issued on: {issue_date}
Certificate Number: {cert_number}

CareerConnect Assessment Platform
"""

        with open(filepath, 'w') as f:
            f.write(certificate_content)

        certificate = Certificate(
            candidate_id=attempt.candidate_id,
            quiz_attempt_id=attempt.id,
            certificate_number=cert_number,
            certificate_path=filename,
            quiz_title=attempt.quiz.title,
            score=attempt.score,
            is_public=getattr(attempt.candidate, "privacy_setting", "public") == "public"
        )

        db.session.add(certificate)
        db.session.commit()

        print(f"Certificate generated successfully for attempt {attempt.id}")
        return certificate

    except Exception as e:
        print(f"Error generating certificate: {str(e)}")
        db.session.rollback()
        return None

if __name__ == "__main__":
    fix_missing_certificates()
