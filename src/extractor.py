from github import Github
from github.PullRequest import PullRequest

MAX_DIFF_CHARS = 4000


def get_pull_request(token: str, repo_name: str, pr_number: int) -> PullRequest:
    gh = Github(token)
    repo = gh.get_repo(repo_name)
    return repo.get_pull(pr_number)


def extract_description(pr: PullRequest) -> str:
    title = pr.title or ""
    body = pr.body or ""
    return f"Title: {title}\n\nDescription:\n{body}".strip()


def extract_diff(pr: PullRequest) -> str:
    files = pr.get_files()
    diff_parts = []
    total_chars = 0

    for f in files:
        patch = f.patch or ""
        header = f"--- {f.filename} ---\n"
        chunk = header + patch + "\n"

        if total_chars + len(chunk) > MAX_DIFF_CHARS:
            remaining = MAX_DIFF_CHARS - total_chars
            if remaining > len(header):
                diff_parts.append(header + patch[: remaining - len(header)])
            diff_parts.append("\n[diff truncated]")
            break

        diff_parts.append(chunk)
        total_chars += len(chunk)

    return "".join(diff_parts)
