from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import Email
from app.schemas import StatsOut, CategoryStat

router = APIRouter(prefix="/api/stats", tags=["stats"])

@router.get("", response_model=StatsOut)
def get_stats(db: Session = Depends(get_db)):
    """Return aggregate statistics for the dashboard."""
    total = db.query(Email).count()
    replied = db.query(Email).filter(Email.status == "replied").count()
    pending = db.query(Email).filter(Email.status == "pending").count()
    failed = db.query(Email).filter(Email.status == "failed").count()

    # Category breakdown
    rows = db.query(Email.category, func.count(Email.id)).group_by(Email.category).all()
    categories = [CategoryStat(category=r[0], count=r[1]) for r in rows]

    reply_rate = round((replied / total * 100) if total > 0 else 0, 1)

    return StatsOut(
        total=total,
        replied=replied,
        pending=pending,
        failed=failed,
        reply_rate=reply_rate,
        categories=categories,
    )
