import os
import sys
from collections import Counter
from typing import List

from models import Category, ProcessResult

if os.name == "nt":
    os.system("")

R = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
GRAY = "\033[90m"
WHITE = "\033[97m"

_CATEGORY_META = {
    Category.SPAM:             (RED,     "✗", "SPAM  "),
    Category.NO_RESPONSE:      (GRAY,    "○", "SKIP  "),
    Category.DECISION_REQUIRED:(YELLOW,  "!", "ACTION"),
    Category.AUTO_REPLY:       (GREEN,   "↩", "REPLY "),
    Category.SCHEDULE_ADD:     (CYAN,    "◈", "SCHED "),
}


def _bar(value: float, width: int = 8) -> str:
    filled = round(value * width)
    return "█" * filled + "░" * (width - filled)


def print_banner() -> None:
    print(f"""
{CYAN}{BOLD}╔══════════════════════════════════════════════════════╗
║         이메일 멀티 에이전트 처리 시스템 v1.0          ║
╚══════════════════════════════════════════════════════╝{R}
""")


def print_section(title: str) -> None:
    print(f"{BLUE}{BOLD}▶  {title}{R}")
    print(f"{DIM}{'─' * 56}{R}")


def print_result(result: ProcessResult) -> None:
    cat = result.classification.category
    color, icon, label = _CATEGORY_META.get(cat, (WHITE, "?", "??????"))
    conf = result.classification.confidence
    subject = result.email.subject[:38]
    sender  = result.email.sender_email[:32]

    print(f"  {color}{BOLD}{icon} [{label}]{R}  {BOLD}{subject}{R}")
    print(f"       {DIM}발신: {sender:<33} Agent #{result.agent_id}{R}")
    print(f"       {GRAY}{_bar(conf)} {conf * 100:.0f}%   {result.action}{R}")
    print()


def print_summary(results: List[ProcessResult], elapsed: float) -> None:
    counts = Counter(r.classification.category for r in results)
    total  = len(results)

    print(f"\n{CYAN}{BOLD}╔══════════════════════════════════════════════════════╗")
    print(f"║                    처리 완료 요약                     ║")
    print(f"╚══════════════════════════════════════════════════════╝{R}\n")
    print(f"  {BOLD}총 처리:{R} {total}건   {BOLD}소요 시간:{R} {elapsed:.2f}초\n")

    max_count = max(counts.values(), default=1)
    scale = min(1.0, 10 / max(max_count, 1))

    for cat, (color, icon, label) in _CATEGORY_META.items():
        n = counts.get(cat, 0)
        bar = "■" * round(n * scale * 10) + "□" * (10 - round(n * scale * 10))
        print(f"  {color}{icon}  {label}{R}  {bar}  {n}건")

    print()
