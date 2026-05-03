from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database import engine
from app.models import Base
from app.routers import emails, stats, replies
from app.services.scheduler import start_scheduler, process_inbox
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created/verified.")

    # Seed default company config
    seed_company_config()

    # Start background email polling
    scheduler = start_scheduler()
    yield
    scheduler.shutdown()

def seed_company_config():
    """Insert default company config if not exists."""
    from app.database import SessionLocal
    from app.models import CompanyConfig
    db = SessionLocal()
    try:
        if not db.query(CompanyConfig).first():
            db.add(CompanyConfig())
            db.commit()
            logger.info("Default company config seeded.")
    finally:
        db.close()

app = FastAPI(
    title="MailAI API",
    description="AI-powered email auto-responder for OdaTech Solutions",
    version="1.0.0",
    lifespan=lifespan,
)

# Allow frontend to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(emails.router)
app.include_router(stats.router)
app.include_router(replies.router)

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "MailAI API"}

@app.post("/api/process")
def trigger_process():
    """Manually trigger inbox processing."""
    process_inbox()
    return {"message": "Inbox processed"}
