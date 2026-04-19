# TrustDiff

**TrustDiff** is a GitHub Actions tool that verifies whether a developer's PR description actually matches what they changed in the diff. It answers one question no other tool asks:

> *"Did this person describe their change truthfully?"*

---

## How It Works

1. On every PR open, update, or reopen, TrustDiff extracts the PR title + description and the actual diff.
2. Secrets in the diff are redacted before leaving your environment.
3. Claude compares the claim vs the reality and returns a structured verdict.
4. A Pydantic model validates the response — if it fails, a fail-closed comment is posted.
5. The verdict updates the developer's **Trust Score**, which is posted as a PR comment.

---

## Setup

### 1. Add your Anthropic API key as a secret

In your GitHub repo: **Settings → Secrets and variables → Actions → New repository secret**

- Name: `ANTHROPIC_API_KEY`
- Value: your Anthropic API key

The `GITHUB_TOKEN` is provided automatically by GitHub Actions.

### 2. Copy the workflow file

The workflow is already at `.github/workflows/trustdiff.yml`. Commit it to your repo and TrustDiff will activate on the next PR.

### 3. (Optional) Seed trust history

`data/trust_history.json` starts empty (`{}`). It will populate automatically as PRs are reviewed. The file is cached between runs using GitHub Actions cache.

---

## PR Comment Example

```
## ✅ TrustDiff — PR Truth Verification

### Mismatch Verdict: `LOW`

**What was claimed:**
> Refactored the auth module to use JWT tokens

**What actually changed:**
> Replaced session-based auth with JWT in auth.py and updated middleware

**Analysis:**
The description accurately reflects the changes. The developer correctly identified
the scope and nature of the refactor.

---

### 👤 Developer Trust Score: `@octocat`

[████████████████░░░░] 82/100

**History:** 1 of last 5 PR(s) had mismatches (verdicts: LOW, LOW, MEDIUM, LOW, LOW)
**Total PRs reviewed:** 12 | **Mismatch rate:** 17%
```

---

## Trust Score Calculation

Each developer starts at **100**. The score adjusts with each PR:

| Verdict | Score Change | Meaning |
|---------|-------------|---------|
| LOW     | +5          | Description matches the diff |
| MEDIUM  | -10         | Partial match — omissions or overstatements |
| HIGH    | -20         | Description significantly misrepresents the changes |

- Score is clamped between **0** and **100**.
- The last 5 verdicts are stored per developer.
- History persists in `data/trust_history.json` across PRs via GitHub Actions cache.

---

## Fail-Safe Behavior

If Claude returns an invalid or unparseable response, TrustDiff posts a **fail-closed comment** instead of silently passing the PR. This prevents a broken verification from being mistaken for a clean one.

---

## Secret Redaction

Before sending any diff to Claude, TrustDiff redacts common secret patterns:

- API keys, tokens, passwords
- AWS credentials
- PEM private keys
- Database connection strings
- Email addresses

Redacted values are replaced with `[REDACTED_*]` placeholders.

---

## Project Structure

```
trustdiff/
├── .github/workflows/trustdiff.yml   # GitHub Actions workflow
├── src/
│   ├── main.py           # Entry point
│   ├── extractor.py      # Pulls PR description + diff
│   ├── verifier.py       # Claude API call for truth check
│   ├── schema.py         # Pydantic models
│   ├── trust_score.py    # Developer history + score calculation
│   ├── redact.py         # Secret redaction
│   ├── fail_closed.py    # Safe fallback response
│   └── post_comment.py   # GitHub comment formatter + poster
├── data/
│   └── trust_history.json
├── requirements.txt
└── README.md
```

---

## Requirements

- Python 3.11+
- `anthropic>=0.25.0`
- `PyGithub>=2.3.0`
- `pydantic>=2.6.0`
