"""Input and output guardrails for ScholarHelp."""
MAX_Q = 500
MAX_EV = 2000
MAX_TOTAL = 4000

def validate_input(question, evidence):
    if not question or not question.strip():
        return False, "empty_question"
    if len(question) > MAX_Q:
        return False, "question_too_long"
    if not evidence or not evidence.strip():
        return False, "empty_evidence"
    if len(evidence) > MAX_EV:
        return False, "evidence_too_long"
    if len(question) + len(evidence) > MAX_TOTAL:
        return False, "context_too_long"
    return True, ""

def validate_output(result, source_id=""):
    if result.get("status") == "answered":
        sid = (result.get("source_id") or "").strip().rstrip(".")
        if not sid:
            return False, "missing_citation"
        if source_id and sid.lower() != source_id.strip().rstrip(".").lower():
            return False, "wrong_source_id"
    return True, ""
