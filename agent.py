from models import Email, ProcessResult
from classifier import classify
from tools import execute_action


def process_email(agent_id: int, email: Email) -> ProcessResult:
    classification = classify(email)
    action = execute_action(email, classification)
    return ProcessResult(
        agent_id=agent_id,
        email=email,
        classification=classification,
        action=action,
    )
