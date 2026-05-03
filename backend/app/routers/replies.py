from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Email, Reply
from app.schemas import ReplyOut
from typing import List

router = APIRouter(prefix="/api/replies", tags=["replies"])

@router.get("/{email_id}", response_model=List[ReplyOut])
def get_replies(email_id: int, db: Session = Depends(get_db)):
    """Get all replies for a given email."""
    replies = db.query(Reply).filter(Reply.email_id == email_id).all()
    if not replies:
        raise HTTPException(status_code=404, detail="No replies found")
    return replies
