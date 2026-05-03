import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from app.config import settings
import logging

logger = logging.getLogger(__name__)

def send_reply(to: str, subject: str, body: str, language: str = "en") -> bool:
    """Send an email reply via SMTP SSL."""
    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = settings.SMTP_USER
        msg["To"] = to
        msg["Subject"] = f"Re: {subject}"

        # Set charset for Arabic support
        charset = "utf-8"
        direction = "rtl" if language == "ar" else "ltr"

        # Plain text part
        text_part = MIMEText(body, "plain", charset)

        # HTML part with proper RTL styling for Arabic
        html_body = f"""
        <html>
          <body style="direction:{direction}; font-family: Arial, sans-serif; font-size: 14px; color: #333;">
            <p style="white-space: pre-line;">{body}</p>
          </body>
        </html>
        """
        html_part = MIMEText(html_body, "html", charset)

        msg.attach(text_part)
        msg.attach(html_part)

        with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.SMTP_USER, to, msg.as_string())

        logger.info(f"Reply sent to {to}")
        return True

    except Exception as e:
        logger.error(f"SMTP error sending to {to}: {e}")
        return False
