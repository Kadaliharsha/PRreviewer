FAIL_CLOSED_COMMENT = """## 🔒 TrustDiff — Verification Failed

TrustDiff encountered an error while verifying this PR and could not produce a reliable result.

**This is a fail-closed response.** The PR description has not been verified against the diff.

> Please review this PR manually before merging.

---
*TrustDiff was unable to validate the Claude API response. This may be due to an API error, malformed response, or unexpected content.*
"""


def get_fail_closed_comment() -> str:
    return FAIL_CLOSED_COMMENT
