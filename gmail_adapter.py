import base64
from email.mime.text import MIMEText

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from config import CREDENTIALS_PATH, INBOX_PATH, TOKEN_PATH
from models import Email
from storage import write_json

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
]


def _get_service():
    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_PATH.parent.mkdir(parents=True, exist_ok=True)
        TOKEN_PATH.write_text(creds.to_json())
    return build("gmail", "v1", credentials=creds)


def fetch_real_emails(max_results: int = 10) -> list:
    service = _get_service()
    resp = service.users().messages().list(
        userId="me", labelIds=["INBOX"], q="is:unread", maxResults=max_results
    ).execute()
    messages = resp.get("messages", [])

    emails = []
    for msg_ref in messages:
        msg = service.users().messages().get(
            userId="me", id=msg_ref["id"], format="full"
        ).execute()
        headers = {h["name"]: h["value"] for h in msg["payload"].get("headers", [])}

        body = ""
        if "parts" in msg["payload"]:
            for part in msg["payload"]["parts"]:
                if part.get("mimeType") == "text/plain":
                    raw = part["body"].get("data", "")
                    body = base64.urlsafe_b64decode(raw).decode("utf-8", errors="ignore")
                    break
        elif "data" in msg["payload"].get("body", {}):
            body = base64.urlsafe_b64decode(
                msg["payload"]["body"]["data"]
            ).decode("utf-8", errors="ignore")

        sender_raw = headers.get("From", "unknown@unknown.com")
        if "<" in sender_raw:
            sender_name  = sender_raw.split("<")[0].strip().strip('"')
            sender_email = sender_raw.split("<")[1].rstrip(">").strip()
        else:
            sender_name  = sender_raw
            sender_email = sender_raw

        emails.append({
            "msg_id":       f"gmail-{msg_ref['id'][:8]}",
            "sender_name":  sender_name,
            "sender_email": sender_email,
            "subject":      headers.get("Subject", "(제목 없음)"),
            "body":         body[:1000],
            "received_at":  headers.get("Date", ""),
        })

    write_json(INBOX_PATH, emails)
    return emails


def send_real_email(to: str, subject: str, body: str) -> None:
    service = _get_service()
    msg = MIMEText(body, _charset="utf-8")
    msg["to"]      = to
    msg["subject"] = subject
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()
