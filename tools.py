from datetime import datetime
from models import Email, Classification, Category
from storage import append_json, upsert_by_key
from config import SPAM_PATH, SCHEDULE_PATH, SENT_PATH, NOTIFICATIONS_PATH


def mark_spam(email: Email, classification: Classification) -> str:
    upsert_by_key(
        SPAM_PATH,
        {
            "email":       email.sender_email,
            "name":        email.sender_name,
            "reason":      classification.reason,
            "detected_at": datetime.now().isoformat(),
        },
        key="email",
    )
    return f"스팸 차단: {email.sender_email}"


def add_schedule(email: Email, classification: Classification) -> str:
    append_json(
        SCHEDULE_PATH,
        {
            "title":     classification.event_title or email.subject,
            "time":      classification.event_time  or "미정",
            "organizer": email.sender_email,
            "added_at":  datetime.now().isoformat(),
        },
    )
    return f"일정 추가: {classification.event_title or email.subject}"


def save_reply(email: Email, classification: Classification) -> str:
    draft = {
        "to":         email.sender_email,
        "subject":    classification.reply_subject or f"Re: {email.subject}",
        "body":       classification.reply_body    or "안녕하세요, 확인 후 답변 드리겠습니다.",
        "created_at": datetime.now().isoformat(),
        "status":     "draft",
    }
    append_json(SENT_PATH, draft)
    return f"회신 초안 저장: {draft['subject']}"


def notify(email: Email, classification: Classification) -> str:
    level = "decision_required" if classification.category == Category.DECISION_REQUIRED else "info"
    append_json(
        NOTIFICATIONS_PATH,
        {
            "level":       level,
            "email_id":    email.msg_id,
            "subject":     email.subject,
            "from":        email.sender_email,
            "reason":      classification.reason,
            "notified_at": datetime.now().isoformat(),
        },
    )
    return f"알림 저장: [{level}] {email.subject}"


def execute_action(email: Email, classification: Classification) -> str:
    dispatch = {
        Category.SPAM:             mark_spam,
        Category.SCHEDULE_ADD:     add_schedule,
        Category.AUTO_REPLY:       save_reply,
        Category.NO_RESPONSE:      notify,
        Category.DECISION_REQUIRED:notify,
    }
    return dispatch[classification.category](email, classification)
