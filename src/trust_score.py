import json
import os
from src.schema import TrustRecord

HISTORY_PATH = os.environ.get("TRUST_HISTORY_PATH", "data/trust_history.json")

# Score deltas per verdict
SCORE_DELTA = {
    "LOW": +5.0,
    "MEDIUM": -10.0,
    "HIGH": -20.0,
}


def _load_history() -> dict[str, dict]:
    if not os.path.exists(HISTORY_PATH):
        return {}
    with open(HISTORY_PATH, "r") as f:
        return json.load(f)


def _save_history(history: dict[str, dict]) -> None:
    os.makedirs(os.path.dirname(HISTORY_PATH), exist_ok=True)
    with open(HISTORY_PATH, "w") as f:
        json.dump(history, f, indent=2)


def update_trust_score(username: str, verdict: str) -> TrustRecord:
    history = _load_history()

    raw = history.get(username, {})
    record = TrustRecord(
        username=username,
        total_prs=raw.get("total_prs", 0),
        mismatch_count=raw.get("mismatch_count", 0),
        trust_score=raw.get("trust_score", 100.0),
        last_verdicts=raw.get("last_verdicts", []),
    )

    record.total_prs += 1
    if verdict in ("MEDIUM", "HIGH"):
        record.mismatch_count += 1

    delta = SCORE_DELTA.get(verdict, 0)
    record.trust_score = max(0.0, min(100.0, record.trust_score + delta))

    record.last_verdicts.append(verdict)
    record.last_verdicts = record.last_verdicts[-5:]

    history[username] = record.model_dump()
    _save_history(history)

    return record


def get_trust_record(username: str) -> TrustRecord:
    history = _load_history()
    raw = history.get(username, {})
    return TrustRecord(
        username=username,
        total_prs=raw.get("total_prs", 0),
        mismatch_count=raw.get("mismatch_count", 0),
        trust_score=raw.get("trust_score", 100.0),
        last_verdicts=raw.get("last_verdicts", []),
    )
