import imaplib
import email
from email.header import decode_header
from typing import List, Dict
from app.config import settings
import logging

logger = logging.getLogger(__name__)

def decode_str(value, encoding=None):
    """Safely decode email header strings."""
    if isinstance(value, bytes):
        return value.decode(encoding or "utf-8", errors="replace")
    return value or ""

def get_body(msg) -> str:
    """Extract plain text body from email message."""
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            ct = part.get_content_type()
            disp = str(part.get("Content-Disposition", ""))
            if ct == "text/plain" and "attachment" not in disp:
                charset = part.get_content_charset() or "utf-8"
                body = part.get_payload(decode=True).decode(charset, errors="replace")
                break
    else:
        charset = msg.get_content_charset() or "utf-8"
        body = msg.get_payload(decode=True).decode(charset, errors="replace")
    return body.strip()

def fetch_unseen_emails() -> List[Dict]:
    """Connect to IMAP and fetch all UNSEEN emails."""
    emails = []
    try:
        mail = imaplib.IMAP4_SSL(settings.IMAP_HOST, settings.IMAP_PORT)
        mail.login(settings.IMAP_USER, settings.IMAP_PASSWORD)
        mail.select("INBOX")

        # Search for unseen messages
        _, data = mail.search(None, "UNSEEN")
        ids = data[0].split()
        logger.info(f"Found {len(ids)} unseen email(s).")

        # Process at most 5 emails per poll to avoid timeouts and rate limits
        ids = ids[-5:]

        for num in ids:
            _, msg_data = mail.fetch(num, "(RFC822)")
            raw = msg_data[0][1]
            msg = email.message_from_bytes(raw)

            # Decode subject
            subj_parts = decode_header(msg["Subject"] or "")
            subject = " ".join(decode_str(t, enc) for t, enc in subj_parts)

            # Get sender
            sender = msg.get("From", "unknown")

            # Unique message ID
            message_id = msg.get("Message-ID", f"<{num.decode()}>").strip()

            body = get_body(msg)

            emails.append({
                "message_id": message_id,
                "sender": sender,
                "subject": subject,
                "body": body,
            })

        mail.logout()
    except Exception as e:
        logger.error(f"IMAP error: {e}")

    return emails
