import os
import re


PROMPT_TEMPLATE = """당신은 이메일 분류 전문가입니다. 아래 이메일을 분석하고 JSON 형식으로만 응답하세요.

분류 카테고리:
- spam             : 스팸/광고/피싱 메일
- no_response      : 응답 불필요 (뉴스레터, 단순 알림, 공지, 완료 통보)
- decision_required: 결정/승인 필요 (결재 요청, 선택, 견적 확인 등)
- auto_reply       : 자동 회신 가능 (단순 문의, 자료 요청 등)
- schedule_add     : 일정 추가 필요 (회의·미팅 요청 — schedule_title, schedule_time 필수)

특별 규칙: 회의/미팅 시간이 명시된 경우 반드시 schedule_add 로 분류하세요.

발신자: {sender}
제목: {subject}
본문: {body}

JSON:
{{
  "category": "",
  "reason": "",
  "reply_subject": null,
  "reply_body": null,
  "schedule_title": null,
  "schedule_time": null
}}"""


def _strip_thinking(text: str) -> str:
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()


def get_llm_chain():
    from langchain_core.prompts import PromptTemplate
    from langchain_core.output_parsers import JsonOutputParser

    prompt = PromptTemplate(
        template=PROMPT_TEMPLATE,
        input_variables=["sender", "subject", "body"],
    )
    parser = JsonOutputParser()

    provider = os.getenv("DEFAULT_LLM_PROVIDER", "openai")

    if provider == "openai" and os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    else:
        from langchain_ollama import ChatOllama
        llm = ChatOllama(model="deepseek-r1:8b", temperature=0)

    return prompt | llm | parser
