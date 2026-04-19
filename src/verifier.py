import json
import anthropic
from src.schema import VerificationResult
from pydantic import ValidationError

MODEL = "claude-sonnet-4-5"

SYSTEM_PROMPT = """You are TrustDiff, a PR truth verification system.
Your job is to compare what a developer CLAIMED in their PR description versus what they ACTUALLY changed in the diff.

Respond ONLY with valid JSON matching this exact schema:
{
  "mismatch_score": "LOW" | "MEDIUM" | "HIGH",
  "explanation": "plain English explanation of claim vs reality",
  "claimed_summary": "one sentence summary of what was claimed",
  "actual_summary": "one sentence summary of what actually changed"
}

Scoring guide:
- LOW: description accurately reflects the changes
- MEDIUM: description partially matches but omits or overstates some changes
- HIGH: description significantly misrepresents or contradicts the actual changes
"""


def verify_pr(description: str, diff: str, api_key: str) -> VerificationResult:
    client = anthropic.Anthropic(api_key=api_key)

    user_message = f"""PR DESCRIPTION:
{description}

ACTUAL DIFF:
{diff}

Compare the claim vs the reality and respond with JSON only."""

    message = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    raw = message.content[0].text.strip()

    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    data = json.loads(raw)
    return VerificationResult(**data)
