from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, ARRAY
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(String, unique=True, index=True)  # IMAP Message-ID for dedup
    sender = Column(String, nullable=False)
    subject = Column(Text, default="(no subject)")
    body = Column(Text, nullable=False)
    language = Column(String(10), default="en")  # 'ar' or 'en'
    category = Column(String(50), default="General Inquiry")  # classification result
    status = Column(String(20), default="pending")  # pending / replied / failed
    received_at = Column(DateTime, default=datetime.utcnow)

    replies = relationship("Reply", back_populates="email", cascade="all, delete")


class Reply(Base):
    __tablename__ = "replies"

    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(Integer, ForeignKey("emails.id"), nullable=False)
    reply_body = Column(Text, nullable=False)
    sent_at = Column(DateTime, nullable=True)
    status = Column(String(20), default="draft")  # draft / sent / failed

    email = relationship("Email", back_populates="replies")


class CompanyConfig(Base):
    __tablename__ = "company_config"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, default="OdaTech Solutions")
    tone = Column(String, default="professional")
    signature = Column(Text, default="Best regards,\nOdaTech Solutions Support Team")
    supported_languages = Column(ARRAY(String), default=["en", "ar"])
