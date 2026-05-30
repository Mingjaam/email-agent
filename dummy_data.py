from config import DUMMY_DIR, INBOX_PATH
from storage import read_json, write_json

_EMAILS = [
    {
        "msg_id":       "msg-1001",
        "sender_name":  "복권 당첨 알림",
        "sender_email": "winner@promo.ru",
        "subject":      "축하합니다! 1억원 당첨!",
        "body":         "귀하는 특별 추첨에서 당첨되셨습니다. 무료 수령을 위해 링크를 클릭하세요. 비트코인 투자 수익도 보장됩니다.",
        "received_at":  "2026-05-30T09:00:00",
    },
    {
        "msg_id":       "msg-1002",
        "sender_name":  "GitHub",
        "sender_email": "noreply@github.com",
        "subject":      "빌드 성공: main 브랜치",
        "body":         "CI/CD 파이프라인이 성공적으로 완료되었습니다. 모든 테스트가 통과되었습니다.",
        "received_at":  "2026-05-30T09:15:00",
    },
    {
        "msg_id":       "msg-1003",
        "sender_name":  "박부장",
        "sender_email": "park.team@company.com",
        "subject":      "Q2 예산안 결재 요청",
        "body":         "안녕하세요. Q2 예산안 검토 후 승인 부탁드립니다. 금번 예산 규모는 5천만원입니다. 확인 부탁드립니다.",
        "received_at":  "2026-05-30T09:30:00",
    },
    {
        "msg_id":       "msg-1004",
        "sender_name":  "이팀장",
        "sender_email": "lee.team@company.com",
        "subject":      "프로젝트 킥오프 미팅",
        "body":         "내일 오후 2시에 프로젝트 킥오프 회의를 진행하고자 합니다. 참석 부탁드립니다.",
        "received_at":  "2026-05-30T10:00:00",
    },
    {
        "msg_id":       "msg-1005",
        "sender_name":  "영업팀 김대리",
        "sender_email": "sales.kim@company.com",
        "subject":      "제품 브로셔 자료 요청",
        "body":         "안녕하세요. 고객사 미팅 준비를 위해 최신 제품 브로셔 자료를 요청드립니다. 빠른 회신 부탁드립니다.",
        "received_at":  "2026-05-30T10:30:00",
    },
    {
        "msg_id":       "msg-1006",
        "sender_name":  "HR 팀",
        "sender_email": "hr@company.com",
        "subject":      "연간 교육 이수 안내",
        "body":         "전 직원 대상 안전 교육 이수 마감일 안내입니다. 이번 달 말까지 완료 부탁드립니다.",
        "received_at":  "2026-05-30T11:00:00",
    },
    {
        "msg_id":       "msg-1007",
        "sender_name":  "Crypto Pro",
        "sender_email": "invest@free-bitcoin.biz",
        "subject":      "긴급! 오늘만 특별 투자 기회",
        "body":         "urgent transfer required. 비트코인 투자로 월 30% 수익 보장. 지금 바로 클릭하세요!",
        "received_at":  "2026-05-30T11:30:00",
    },
    {
        "msg_id":       "msg-1008",
        "sender_name":  "최대리",
        "sender_email": "choi@partner.co.kr",
        "subject":      "견적 조건 최종 확인 요청",
        "body":         "지난번 협의한 견적 조건에 대한 최종 선택을 부탁드립니다. 이번 주 내로 결정이 필요합니다.",
        "received_at":  "2026-05-30T12:00:00",
    },
]


def create_dummy_inbox() -> list:
    emails_file = DUMMY_DIR / "emails.json"
    if emails_file.exists():
        data = read_json(emails_file, _EMAILS)
    else:
        data = _EMAILS
        write_json(emails_file, data)
    write_json(INBOX_PATH, data)
    return data
