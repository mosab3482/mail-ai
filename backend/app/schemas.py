from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# --- Reply schemas ---
class ReplyBase(BaseModel):
    reply_body: str

class ReplyOut(ReplyBase):
    id: int
    email_id: int
    sent_at: Optional[datetime]
    status: str

    class Config:
        from_attributes = True

# --- Email schemas ---
class EmailOut(BaseModel):
    id: int
    message_id: str
    sender: str
    subject: str
    body: str
    language: str
    category: str
    status: str
    received_at: datetime
    replies: List[ReplyOut] = []

    class Config:
        from_attributes = True

class EmailListItem(BaseModel):
    id: int
    sender: str
    subject: str
    language: str
    category: str
    status: str
    received_at: datetime

    class Config:
        from_attributes = True

# --- Stats schema ---
class CategoryStat(BaseModel):
    category: str
    count: int

class StatsOut(BaseModel):
    total: int
    replied: int
    pending: int
    failed: int
    reply_rate: float
    categories: List[CategoryStat]

# --- Reply edit schema ---
class ReplyEditRequest(BaseModel):
    reply_body: str
