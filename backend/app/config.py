import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://mailai:password@postgres:5432/mailai"

    # Groq AI
    GROQ_API_KEY: str = ""

    # IMAP (reading emails)
    IMAP_HOST: str = "imap.gmail.com"
    IMAP_PORT: int = 993
    IMAP_USER: str = ""
    IMAP_PASSWORD: str = ""

    # SMTP (sending emails)
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 465
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""

    # Polling interval in seconds
    POLL_INTERVAL: int = 60

    # Company info
    COMPANY_NAME: str = "OdaTech Solutions"
    COMPANY_SIGNATURE_EN: str = "Best regards,\nOdaTech Solutions Support Team\nsupport@odatech.com"
    COMPANY_SIGNATURE_AR: str = "مع أطيب التحيات،\nفريق دعم OdaTech Solutions\nsupport@odatech.com"

    class Config:
        env_file = ".env"

settings = Settings()
