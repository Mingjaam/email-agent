import sys
import time

from ui import print_banner, print_section, print_summary


def main() -> None:
    print_banner()
    print_section("이메일 소스 선택")
    print("  1. 더미 테스트 이메일 사용")
    print("  2. Gmail 실제 이메일 가져오기")
    print()

    choice = input("  선택 (1/2): ").strip()

    if choice == "2":
        print()
        print_section("Gmail 연동 중...")
        try:
            from gmail_adapter import fetch_real_emails
            emails_data = fetch_real_emails()
            print(f"  → {len(emails_data)}개 이메일 가져옴\n")
        except FileNotFoundError:
            print("  data/account.json 파일이 없습니다.")
            print("  Google Cloud Console에서 OAuth 자격증명을 다운로드하여 data/account.json 으로 저장하세요.")
            sys.exit(1)
        except Exception as e:
            print(f"  Gmail 연동 오류: {e}")
            sys.exit(1)
    else:
        print()
        print_section("더미 이메일 로드 중...")
        from dummy_data import create_dummy_inbox
        emails_data = create_dummy_inbox()
        print(f"  → {len(emails_data)}개 테스트 이메일 준비 완료\n")

    print_section("에이전트 처리 시작")
    print()

    from models import Email
    from orchestrator import run

    emails = [Email(**e) for e in emails_data]

    start = time.time()
    results = run(emails)
    elapsed = time.time() - start

    print_summary(results, elapsed)
    print("  보고서 저장 완료: report/email_report.md\n")


if __name__ == "__main__":
    main()
