from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

try:
    from pydantic import BaseModel

    class LLMClassification(BaseModel):
        category: str
        reason: str
        reply_subject: Optional[str] = None
        reply_body: Optional[str] = None
        schedule_title: Optional[str] = None
        schedule_time: Optional[str] = None

except ImportError:
    LLMClassification = None


class Category(str, Enum):
    SPAM = "spam"
    NO_RESPONSE = "no_response"
    DECISION_REQUIRED = "decision_required"
    AUTO_REPLY = "auto_reply"
    SCHEDULE_ADD = "schedule_add"


@dataclass
class Email:
    msg_id: str
    sender_name: str
    sender_email: str
    subject: str
    body: str
    received_at: str


@dataclass
class Classification:
    category: Category
    reason: str
    confidence: float = 1.0
    event_title: Optional[str] = None
    event_time: Optional[str] = None
    reply_subject: Optional[str] = None
    reply_body: Optional[str] = None


@dataclass
class ProcessResult:
    agent_id: int
    email: Email
    classification: Classification
    action: str
    output_path: Optional[str] = None
