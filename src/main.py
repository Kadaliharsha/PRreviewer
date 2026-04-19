import os
import sys
import json
from pydantic import ValidationError

from src.extractor import get_pull_request, extract_description, extract_diff
from src.redact import redact_secrets
from src.verifier import verify_pr
from src.trust_score import update_trust_score
from src.post_comment import build_comment, post_comment
from src.fail_closed import get_fail_closed_comment


def main():
    github_token = os.environ["GITHUB_TOKEN"]
    anthropic_api_key = os.environ["ANTHROPIC_API_KEY"]
    repo_name = os.environ["GITHUB_REPOSITORY"]
    pr_number = int(os.environ["PR_NUMBER"])

    print(f"[TrustDiff] Analyzing PR #{pr_number} in {repo_name}")

    pr = get_pull_request(github_token, repo_name, pr_number)
    author = pr.user.login

    description = extract_description(pr)
    diff = extract_diff(pr)
    diff = redact_secrets(diff)

    print(f"[TrustDiff] Description length: {len(description)} chars")
    print(f"[TrustDiff] Diff length (after redaction): {len(diff)} chars")

    try:
        result = verify_pr(description, diff, anthropic_api_key)
        print(f"[TrustDiff] Verdict: {result.mismatch_score}")
    except (ValidationError, ValueError, KeyError, json.JSONDecodeError) as e:
        print(f"[TrustDiff] Verification failed: {e}", file=sys.stderr)
        post_comment(pr, get_fail_closed_comment())
        sys.exit(0)

    record = update_trust_score(author, result.mismatch_score)
    print(f"[TrustDiff] Trust score for @{author}: {record.trust_score:.0f}")

    comment = build_comment(result, record)
    post_comment(pr, comment)
    print("[TrustDiff] Comment posted successfully.")


if __name__ == "__main__":
    main()
