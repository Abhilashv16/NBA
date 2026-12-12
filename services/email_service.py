import smtplib
from email.message import EmailMessage
from config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS

def build_invitation(candidate_name: str, role: str, company: str = "Acme Tech") -> tuple[str, str]:
    subject = f"Interview Invitation – {role}"
    body = f"""Hello {candidate_name},

Thank you for your interest in the {role} position at {company}.
We would like to invite you to the next stage of our recruitment process.

Please reply with your availability for an interview.

Regards,
Recruitment Team
{company}
"""
    return subject, body

def send_email(recipient: str, subject: str, body: str) -> None:
    msg = EmailMessage()
    msg["From"] = SMTP_USER or "recruiter@nba-analyser.local"
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as server:
        if SMTP_USER and SMTP_PASS:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
        server.send_message(msg)