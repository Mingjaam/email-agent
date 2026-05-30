import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "output"
REPORT_DIR = ROOT / "report"
DUMMY_DIR = ROOT / "dummy_mails"

for d in (DATA_DIR, OUTPUT_DIR, REPORT_DIR, DUMMY_DIR):
    d.mkdir(exist_ok=True)

MAX_WORKERS = int(os.getenv("MAX_WORKERS", 4))
DEFAULT_LLM_PROVIDER = os.getenv("DEFAULT_LLM_PROVIDER", "openai")

CATEGORIES = {
    "spam": "스팸 메일 (광고, 피싱, 사기)",
    "no_response": "응답 불필요 (뉴스레터, 단순 알림, 공지)",
    "decision_required": "결정 필요 (승인 요청, 복잡한 판단)",
    "auto_reply": "자동 회신 가능 (단순 문의, 정보 요청)",
    "schedule_add": "일정 추가 필요 (회의, 미팅 요청)",
}

INBOX_PATH = DATA_DIR / "inbox.json"
SPAM_PATH = DATA_DIR / "spam_senders.json"
SCHEDULE_PATH = DATA_DIR / "schedule.json"
SENT_PATH = OUTPUT_DIR / "sent_mails.json"
NOTIFICATIONS_PATH = OUTPUT_DIR / "notifications.json"
RESULTS_PATH = OUTPUT_DIR / "results.json"
REPORT_PATH = REPORT_DIR / "email_report.md"
TOKEN_PATH = DATA_DIR / "token.json"
CREDENTIALS_PATH = DATA_DIR / "account.json"
