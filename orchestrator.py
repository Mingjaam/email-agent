import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import List

from agent import process_email
from config import MAX_WORKERS, RESULTS_PATH, REPORT_PATH
from models import Email, ProcessResult, Category
from storage import write_json
from ui import print_result

_CATEGORY_KO = {
    "spam":              "스팸",
    "no_response":       "응답 불필요",
    "decision_required": "결정 필요",
    "auto_reply":        "자동 회신",
    "schedule_add":      "일정 추가",
}


def run(email_list: List[Email]) -> List[ProcessResult]:
    results: List[ProcessResult] = []
    start = time.time()

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {
            pool.submit(process_email, i % MAX_WORKERS + 1, email): email
            for i, email in enumerate(email_list)
        }
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            print_result(result)

    elapsed = time.time() - start
    _save_results(results)
    _build_report(results, elapsed)
    return results


def _save_results(results: List[ProcessResult]) -> None:
    data = [
        {
            "agent_id":   r.agent_id,
            "msg_id":     r.email.msg_id,
            "sender":     r.email.sender_email,
            "subject":    r.email.subject,
            "category":   r.classification.category.value,
            "reason":     r.classification.reason,
            "confidence": r.classification.confidence,
            "action":     r.action,
        }
        for r in results
    ]
    write_json(RESULTS_PATH, data)


def _build_report(results: List[ProcessResult], elapsed: float) -> None:
    groups: dict = {}
    for r in results:
        groups.setdefault(r.classification.category.value, []).append(r)

    lines = [
        "# 이메일 처리 보고서",
        "",
        f"생성 일시: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"처리 시간: {elapsed:.2f}초",
        f"총 처리 건수: {len(results)}건",
        "",
        "## 분류별 결과",
        "",
    ]

    for cat, items in sorted(groups.items()):
        name = _CATEGORY_KO.get(cat, cat)
        lines.append(f"### {name} ({len(items)}건)")
        for r in items:
            lines += [
                f"- **[{r.email.msg_id}]** {r.email.subject}",
                f"  - 발신자: {r.email.sender_name} ({r.email.sender_email})",
                f"  - 사유: {r.classification.reason}",
                f"  - 처리: {r.action}",
                "",
            ]

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
