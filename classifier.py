import re
from models import Email, Classification, Category

_SPAM_KW = ["당첨", "무료", "할인", "비트코인", "urgent transfer", "winner", "lottery", "투자 수익", "클릭하세요"]
_SPAM_DOM = [".ru", ".biz", "promo", "free", "winner"]
_DECISION_KW = ["승인", "결재", "결정", "검토 부탁", "확인 부탁", "선택", "견적", "승인 요청", "최종 확인"]
_SCHEDULE_KW = ["회의", "미팅", "일정", "예약", "세미나", "meeting", "conference"]
_TIME_RE = re.compile(r"\d{1,2}[시:]\d{0,2}|오전|오후|내일|다음 주|월요일|화요일|수요일|목요일|금요일|다음주")
_AUTO_KW = ["가능하신가요", "요청드립니다", "문의", "회신", "자료 요청", "알려주세요", "부탁드립니다"]
_NO_RESP_KW = ["공지", "안내", "완료", "뉴스레터", "notification", "no-reply", "noreply", "알림", "처리되었습니다"]


def _rule_classify(email: Email) -> Classification:
    text   = f"{email.subject} {email.body}".lower()
    sender = email.sender_email.lower()

    if any(k in text for k in _SPAM_KW) or any(d in sender for d in _SPAM_DOM):
        return Classification(Category.SPAM, "스팸 키워드 또는 의심 도메인 감지", confidence=0.90)

    if any(k in text for k in _SCHEDULE_KW) and _TIME_RE.search(text):
        m = _TIME_RE.search(email.body)
        return Classification(
            Category.SCHEDULE_ADD,
            "일정 키워드 및 시간 정보 감지",
            confidence=0.85,
            event_title=email.subject,
            event_time=m.group() if m else None,
        )

    if any(k in text for k in _DECISION_KW):
        return Classification(Category.DECISION_REQUIRED, "결정/승인 키워드 감지", confidence=0.85)

    if any(k in text for k in _AUTO_KW):
        return Classification(
            Category.AUTO_REPLY,
            "자동 회신 가능한 문의 감지",
            confidence=0.80,
            reply_subject=f"Re: {email.subject}",
            reply_body=(
                f"안녕하세요 {email.sender_name}님,\n\n"
                "문의 주신 내용 확인했습니다. 빠른 시일 내 답변 드리겠습니다.\n\n감사합니다."
            ),
        )

    if any(k in text for k in _NO_RESP_KW) or "no-reply" in sender or "noreply" in sender:
        return Classification(Category.NO_RESPONSE, "공지/알림 이메일 감지", confidence=0.90)

    return Classification(Category.DECISION_REQUIRED, "기본 분류 (규칙 미적용)", confidence=0.50)


def _llm_classify(email: Email) -> Classification:
    try:
        from llm import get_llm_chain

        chain  = get_llm_chain()
        result = chain.invoke({
            "sender": f"{email.sender_name} <{email.sender_email}>",
            "subject": email.subject,
            "body":    email.body[:1000],
        })

        _MAP = {
            "spam":              Category.SPAM,
            "no_response":       Category.NO_RESPONSE,
            "no_reply_needed":   Category.NO_RESPONSE,
            "no_decision_needed":Category.NO_RESPONSE,
            "decision_required": Category.DECISION_REQUIRED,
            "decision_needed":   Category.DECISION_REQUIRED,
            "auto_reply":        Category.AUTO_REPLY,
            "schedule_add":      Category.SCHEDULE_ADD,
        }

        if isinstance(result, dict):
            cat = _MAP.get(result.get("category", ""), Category.DECISION_REQUIRED)
            return Classification(
                category=cat,
                reason=result.get("reason", "LLM 분류"),
                confidence=0.95,
                event_title=result.get("schedule_title"),
                event_time=result.get("schedule_time"),
                reply_subject=result.get("reply_subject"),
                reply_body=result.get("reply_body"),
            )
    except Exception:
        pass

    return _rule_classify(email)


def classify(email: Email) -> Classification:
    return _llm_classify(email)
