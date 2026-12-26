"""Stop a commit that holds a key, a personal detail or a private file.

Put your own names and ids, one per line, in .private-words (never committed).
A line that starts with ! is fine to publish, like the account the project lives in.
Found values are never printed, only where they are.
"""
import re
import subprocess
import sys
from pathlib import Path

RULES = {
    "Google key": r"AIza[\w-]{30,}",
    "GitHub token": r"gh[pousr]_\w{30,}|github_pat_\w{30,}",
    "AI service key": r"\bsk-[\w-]{20,}|\bhf_\w{30,}",
    "Meta token": r"\bEAA[A-Za-z0-9]{40,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE" + " KEY",
    "email address": r"\b[\w.+-]+@(?!example\.|users\.noreply\.)[\w-]+\.[a-z]{2,}\b",
    "home folder path": r"(?i:[a-z]:[\\/]+users[\\/]+\w)|/(?:Users|home)/(?!runner)\w",
}
BAD_FILE = re.compile(r"(^|/)(\.env[^/]*|\.private-words|[^/]*\.(pem|key|db|sqlite3?|log|mp4|wav|csv))$", re.I)


def problems(name: str, text: str, words: list[str]) -> list[str]:
    fine = [w[1:] for w in words if w.startswith("!")]
    words = [w for w in words if not w.startswith("!")]
    for w in fine:
        text = re.sub(re.escape(w), "", text, flags=re.I)
    out = [f"{name}: this kind of file must not be committed"] if BAD_FILE.search(name) else []
    for n, line in enumerate(text.splitlines(), 1):
        out += [f"{name}:{n}: {what}" for what, rule in RULES.items() if re.search(rule, line)]
        out += [f"{name}:{n}: private word" for w in words if w.lower() in line.lower()]
    out += [f"{name}: private word in the file name" for w in words if w.lower() in name.lower()]
    return out


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout.decode("utf-8", "replace")


def main() -> int:
    top = Path(git("rev-parse", "--show-toplevel").strip())
    own = top / ".private-words"
    words = [w.strip() for w in own.read_text("utf-8").splitlines() if w.strip()] if own.exists() else []
    found = []
    for name in filter(None, git("-C", str(top), "ls-files", "-z").split("\0")):
        found += problems(name, git("-C", str(top), "show", ":" + name), words)
    print("\n".join(found) if found else "No private data found.")
    return bool(found)


if __name__ == "__main__":
    sys.exit(main())
