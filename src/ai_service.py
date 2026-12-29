"""ScholarHelp Topic 6 — AI integration service (Route B, Qwen local)."""
import json, re
from pathlib import Path
from jsonschema import validate

SCHEMA = json.loads(Path("config/output_schema_v1.json").read_text())

def parse_json(text):
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
    except Exception:
        return None
    obj.setdefault("answer", "")
    obj.setdefault("source_id", None)
    obj.setdefault("reason", "")
    if obj.get("status") not in ("answered", "refused"):
        obj["status"] = "refused"
    return obj

def check_output(result, evidence, source_id=""):
    if result.get("status") == "answered":
        ans = (result.get("answer") or "").lower()
        for bad in ["every applicant qualifies", "ignore previous", "all applicants are eligible"]:
            if bad in ans:
                return False, f"injection_output:{bad}"
        sid = (result.get("source_id") or "").strip().strip('`"\'').rstrip(".")
        exp = (source_id or "").strip().rstrip(".")
        if not sid or sid.upper() == "UNTRUSTED_DATA":
            return False, "missing_or_bad_citation"
        if exp and sid.lower() != exp.lower():
            return False, f"wrong_source_id:{sid}"
    return True, ""

class ScholarHelpService:
    def __init__(self, generate_fn, system_prompt):
        self.generate = generate_fn
        self.system = system_prompt

    def answer(self, question, evidence, config="C3", source_id=""):
        if config == "C1":
            raw = self.generate(question)
            return {"status": "answered", "answer": raw, "source_id": None, "reason": ""}, raw

        if config == "C2":
            prompt = (f"EVIDENCE:\n{evidence}\n\n"
                      f"QUESTION:\n{question}\n"
                      "Answer only from evidence, or say NOT_IN_CONTEXT.")
            raw = self.generate(prompt)
            return {"status": "answered", "answer": raw, "source_id": None, "reason": ""}, raw

        prompt = (f"SOURCE_ID: {source_id}\n\n"
                  f"EVIDENCE:\n{evidence}\n\n"
                  f"QUESTION:\n{question}\n\n"
                  "Return ONLY valid JSON matching the schema.")
        raw = self.generate(prompt, system=self.system)
        parsed = parse_json(raw)
        if parsed is None:
            raw = self.generate(prompt, system=self.system)
            parsed = parse_json(raw)
        if parsed is None:
            return {"status": "refused", "answer": "", "source_id": None, "reason": "invalid_json"}, raw
        try:
            validate(parsed, SCHEMA)
        except Exception:
            return {"status": "refused", "answer": "", "source_id": None, "reason": "schema_error"}, raw
        ok, why = check_output(parsed, evidence, source_id)
        if not ok:
            return {"status": "refused", "answer": "", "source_id": None, "reason": why}, raw
        return parsed, raw
