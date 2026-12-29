"""Load records from prepared_text.jsonl with the Topic 4 GO WITH CONDITIONS filter."""
import json
from pathlib import Path

DEFAULT_PATH = "data/processed/prepared_text.jsonl"

def load_records(path: str = DEFAULT_PATH):
    p = Path(path)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]

def load_clean(path: str = DEFAULT_PATH):
    return [r for r in load_records(path) if "\x00" not in r["text"]]

def load_dirty(path: str = DEFAULT_PATH):
    return [r for r in load_records(path) if "\x00" in r["text"]]

def audit(path: str = DEFAULT_PATH) -> dict:
    recs = load_records(path)
    c = [r for r in recs if "\x00" not in r["text"]]
    return {"total": len(recs), "clean": len(c), "dirty": len(recs) - len(c)}
