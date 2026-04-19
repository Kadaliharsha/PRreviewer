import re

# Patterns for common secrets
_PATTERNS = [
    (r"(?i)(api[_-]?key|apikey)\s*[:=]\s*\S+", "[REDACTED_API_KEY]"),
    (r"(?i)(secret|password|passwd|pwd)\s*[:=]\s*\S+", "[REDACTED_SECRET]"),
    (r"(?i)(token|auth[_-]?token|access[_-]?token)\s*[:=]\s*\S+", "[REDACTED_TOKEN]"),
    (r"(?i)(aws[_-]?access[_-]?key[_-]?id)\s*[:=]\s*\S+", "[REDACTED_AWS_KEY]"),
    (r"(?i)(aws[_-]?secret[_-]?access[_-]?key)\s*[:=]\s*\S+", "[REDACTED_AWS_SECRET]"),
    (r"AKIA[0-9A-Z]{16}", "[REDACTED_AWS_KEY_ID]"),
    (r"(?i)(private[_-]?key)\s*[:=]\s*\S+", "[REDACTED_PRIVATE_KEY]"),
    (r"-----BEGIN [A-Z ]+PRIVATE KEY-----[\s\S]+?-----END [A-Z ]+PRIVATE KEY-----", "[REDACTED_PEM_KEY]"),
    (r"(?i)(database[_-]?url|db[_-]?url|connection[_-]?string)\s*[:=]\s*\S+", "[REDACTED_DB_URL]"),
    (r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", "[REDACTED_EMAIL]"),
]


def redact_secrets(text: str) -> str:
    for pattern, replacement in _PATTERNS:
        text = re.sub(pattern, replacement, text)
    return text
