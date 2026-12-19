"""Download the CV from a public Google Doc and inject it into me.md.

The CV is written between the CV_START / CV_END markers; the rest of me.md
(hand-written profile) is never touched. If the markers are missing, the
section is appended at the end of the file.

Usage:
    python scripts/update_cv.py   (with CV_DOC_ID set in .env or the environment)

The Google Doc must be shared as "Anyone with the link can view".
"""

import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ME_PATH = ROOT / "me.md"

# Locally, read CV_DOC_ID from .env; in GitHub Actions it comes from the secret.
try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except ImportError:
    pass
CV_START = "<!-- CV:START -->"
CV_END = "<!-- CV:END -->"
EXPORT_URL = "https://docs.google.com/document/d/{doc_id}/export?format={fmt}"


def download_cv(doc_id: str) -> str:
    """Export the Google Doc as Markdown, falling back to plain text."""
    last_error = None
    for fmt in ("md", "txt"):
        url = EXPORT_URL.format(doc_id=doc_id, fmt=fmt)
        try:
            with urllib.request.urlopen(url, timeout=30) as resp:
                content_type = resp.headers.get("Content-Type", "")
                body = resp.read().decode("utf-8-sig")
        except urllib.error.URLError as e:
            last_error = e
            continue
        # A private doc redirects to a Google sign-in HTML page instead of failing.
        if "text/html" in content_type or body.lstrip().startswith("<!DOCTYPE"):
            last_error = RuntimeError(
                "Got an HTML page instead of the document: is the Google Doc "
                "shared as 'Anyone with the link'?"
            )
            continue
        return body.strip()
    raise RuntimeError(f"Could not download the CV: {last_error}")


def inject_cv(me_text: str, cv_text: str) -> str:
    block = f"{CV_START}\n**CV**\n\n{cv_text}\n{CV_END}"
    pattern = re.compile(re.escape(CV_START) + r".*?" + re.escape(CV_END), re.DOTALL)
    if pattern.search(me_text):
        return pattern.sub(lambda _: block, me_text)
    return me_text.rstrip() + "\n\n" + block + "\n"


def main() -> int:
    doc_id = os.getenv("CV_DOC_ID")
    if not doc_id:
        print("CV_DOC_ID environment variable is not set.", file=sys.stderr)
        return 1

    cv_text = download_cv(doc_id)
    if not cv_text:
        print("Downloaded CV is empty, me.md left unchanged.", file=sys.stderr)
        return 1

    current = ME_PATH.read_text(encoding="utf-8")
    updated = inject_cv(current, cv_text)
    if updated == current:
        print("CV unchanged, nothing to do.")
        return 0

    ME_PATH.write_text(updated, encoding="utf-8")
    print("me.md updated with the latest CV.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
