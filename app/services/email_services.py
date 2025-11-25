# utils/email_sender.py (or similar name)
import smtplib
from email.message import EmailMessage
from jinja2 import Environment, FileSystemLoader, select_autoescape
from app.config.config import SMTP_CONFIG

env = Environment(
    loader=FileSystemLoader("app/templates/email"),
    autoescape=select_autoescape(['html', 'xml'])
)

def send_email(subject: str, to_email: str, template_name: str, context: dict) -> bool:
    try:
        template = env.get_template(template_name)
        html_content = template.render(**context)

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = SMTP_CONFIG["FROM_EMAIL"]
        msg["To"] = to_email
        msg.set_content("Please enable HTML to view this email.")
        msg.add_alternative(html_content, subtype="html")

        with smtplib.SMTP(SMTP_CONFIG["SMTP_HOST"], SMTP_CONFIG["SMTP_PORT"]) as server:
            server.starttls()
            server.login(SMTP_CONFIG["SMTP_USER"], SMTP_CONFIG["SMTP_PASSWORD"])
            server.send_message(msg)

        print(f"✅ Email sent to {to_email}")
        return True # Indicate success

    except Exception as e:
        print(f"❌ Failed to send email to {to_email}: {e}")
        # Re-raise the exception or return False, depending on desired error propagation
        raise # Re-raise the exception to be caught by the calling function (e.g., FastAPI endpoint)
        # return False # Alternatively, return False if the calling function should handle it without an exception