from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional, List
from app.database import get_db
from app.models import Email, Reply
from app.schemas import EmailOut, EmailListItem, ReplyEditRequest
from datetime import datetime

router = APIRouter(prefix="/api/emails", tags=["emails"])

@router.get("", response_model=List[EmailListItem])
def list_emails(
    category: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """List all emails with optional filters."""
    q = db.query(Email).order_by(desc(Email.received_at))
    if category:
        q = q.filter(Email.category == category)
    if language:
        q = q.filter(Email.language == language)
    if status:
        q = q.filter(Email.status == status)
    return q.all()


@router.get("/{email_id}", response_model=EmailOut)
def get_email(email_id: int, db: Session = Depends(get_db)):
    """Get single email with its reply."""
    email = db.query(Email).filter(Email.id == email_id).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    return email


@router.patch("/{email_id}/reply")
def edit_reply(email_id: int, body: ReplyEditRequest, db: Session = Depends(get_db)):
    """Edit the AI-generated draft reply before sending."""
    reply = db.query(Reply).filter(Reply.email_id == email_id).first()
    if not reply:
        raise HTTPException(status_code=404, detail="Reply not found")
    reply.reply_body = body.reply_body
    db.commit()
    return {"message": "Reply updated"}


@router.post("/{email_id}/send")
def send_email_reply(email_id: int, db: Session = Depends(get_db)):
    """Manually trigger sending of a reply."""
    from app.services.smtp_service import send_reply as do_send
    email = db.query(Email).filter(Email.id == email_id).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    reply = db.query(Reply).filter(Reply.email_id == email_id).first()
    if not reply:
        raise HTTPException(status_code=404, detail="No reply found for this email")

    sent = do_send(email.sender, email.subject, reply.reply_body, email.language)
    reply.status = "sent" if sent else "failed"
    reply.sent_at = datetime.utcnow() if sent else None
    email.status = "replied" if sent else "failed"
    db.commit()

    return {"message": "Sent" if sent else "Failed", "status": reply.status}
