from apscheduler.schedulers.background import BackgroundScheduler
from app.services.imap_service import fetch_unseen_emails
from app.services.ai_service import classify_email, generate_reply
from app.services.smtp_service import send_reply
from app.utils.language import detect_language
from app.models import Email, Reply
from app.database import SessionLocal
from app.config import settings
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def process_inbox():
    """Full pipeline: fetch → classify → generate reply → send → save."""
    logger.info("Running inbox poll...")
    db = SessionLocal()
    try:
        raw_emails = fetch_unseen_emails()

        for raw in raw_emails:
            # Skip if already stored (dedup by Message-ID)
            exists = db.query(Email).filter(Email.message_id == raw["message_id"]).first()
            if exists:
                continue

            logger.info(f"Classifying email {raw['message_id']}...")
            language = detect_language(raw["body"] + " " + raw["subject"])
            category = classify_email(raw["subject"], raw["body"], language)
            logger.info(f"Classified as {category} ({language})")

            # Save email to DB
            email_obj = Email(
                message_id=raw["message_id"],
                sender=raw["sender"],
                subject=raw["subject"],
                body=raw["body"],
                language=language,
                category=category,
                status="pending",
                received_at=datetime.utcnow(),
            )
            db.add(email_obj)
            db.flush()  # get the ID

            # Generate AI reply
            logger.info(f"Generating AI reply for {raw['message_id']}...")
            reply_text = generate_reply(raw["subject"], raw["body"], language)
            logger.info("AI reply generated.")

            # Send reply via SMTP
            logger.info(f"Sending SMTP reply to {raw['sender']}...")
            sent = send_reply(raw["sender"], raw["subject"], reply_text, language)
            logger.info(f"SMTP send result: {sent}")

            reply_obj = Reply(
                email_id=email_obj.id,
                reply_body=reply_text,
                sent_at=datetime.utcnow() if sent else None,
                status="sent" if sent else "failed",
            )
            db.add(reply_obj)

            email_obj.status = "replied" if sent else "failed"
            db.commit()
            logger.info(f"Processed email from {raw['sender']} — status: {email_obj.status}")

    except Exception as e:
        logger.error(f"Scheduler error: {e}")
        db.rollback()
    finally:
        db.close()


def start_scheduler():
    """Start the background polling scheduler."""
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        process_inbox,
        trigger="interval",
        seconds=settings.POLL_INTERVAL,
        id="inbox_poll",
        replace_existing=True,
    )
    scheduler.start()
    logger.info(f"Scheduler started — polling every {settings.POLL_INTERVAL}s")
    return scheduler
