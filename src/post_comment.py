from github.PullRequest import PullRequest
from src.schema import VerificationResult, TrustRecord

VERDICT_EMOJI = {
    "LOW": "✅",
    "MEDIUM": "⚠️",
    "HIGH": "🚨",
}

SCORE_BAR_LENGTH = 20


def _score_bar(score: float) -> str:
    filled = round(score / 100 * SCORE_BAR_LENGTH)
    empty = SCORE_BAR_LENGTH - filled
    return f"[{'█' * filled}{'░' * empty}] {score:.0f}/100"


def _history_summary(record: TrustRecord) -> str:
    recent = record.last_verdicts
    if not recent:
        return "No previous PRs recorded."
    mismatches = sum(1 for v in recent if v in ("MEDIUM", "HIGH"))
    return f"{mismatches} of last {len(recent)} PR(s) had mismatches (verdicts: {', '.join(recent)})"


def build_comment(result: VerificationResult, record: TrustRecord) -> str:
    emoji = VERDICT_EMOJI[result.mismatch_score]
    return f"""## {emoji} TrustDiff — PR Truth Verification

### Mismatch Verdict: `{result.mismatch_score}`

**What was claimed:**
> {result.claimed_summary}

**What actually changed:**
> {result.actual_summary}

**Analysis:**
{result.explanation}

---

### 👤 Developer Trust Score: `@{record.username}`

```
{_score_bar(record.trust_score)}
```

**History:** {_history_summary(record)}
**Total PRs reviewed:** {record.total_prs} | **Mismatch rate:** {record.mismatch_rate():.0%}

---
*Powered by [TrustDiff](https://github.com/trustdiff) — automated PR honesty verification*
"""


def post_comment(pr: PullRequest, body: str) -> None:
    pr.create_issue_comment(body)
