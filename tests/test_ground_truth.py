"""Ground-truth regression tests for the chatbot.

Each case in ground_truth.json is sent to a fresh chat session (no shared history).
A case passes when the answer contains, for every group in `must_include`, at least
one of the group's alternatives, and none of the strings in `must_not_include`.
Matching ignores case and accents ("Néerlandais" matches "neerlandais").
"""

import json
import os
import time
import unicodedata
from pathlib import Path

import pytest

GROUND_TRUTH = json.loads(
    (Path(__file__).parent / "ground_truth.json").read_text(encoding="utf-8")
)

if not os.getenv("GENAI_API_KEY"):
    from dotenv import load_dotenv

    load_dotenv()
    if not os.getenv("GENAI_API_KEY"):
        pytest.exit("GENAI_API_KEY is not set: cannot run the ground-truth tests.", returncode=1)

import chatbot  # noqa: E402  (needs the API key in the environment)
from google.genai import errors  # noqa: E402

RATE_LIMIT_WAITS = [15, 30, 60]  # seconds to wait after each "429 Too Many Requests"


def ask(question: str) -> str:
    """Ask in a fresh session, waiting and retrying when the API rate limit is hit."""
    for wait in [*RATE_LIMIT_WAITS, None]:
        try:
            return chatbot.create_session().send_message(question).text or ""
        except errors.APIError as e:
            if e.code != 429 or wait is None:
                raise
            time.sleep(wait)


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower().replace("’", "'"))
    return "".join(c for c in text if not unicodedata.combining(c))


@pytest.mark.parametrize("case", GROUND_TRUTH, ids=[c["id"] for c in GROUND_TRUTH])
def test_ground_truth(case):
    answer = ask(case["question"])
    normalized = normalize(answer)

    missing = [
        group
        for group in case.get("must_include", [])
        if not any(normalize(option) in normalized for option in group)
    ]
    forbidden = [
        term for term in case.get("must_not_include", []) if normalize(term) in normalized
    ]

    assert not missing and not forbidden, (
        f"\nQuestion: {case['question']}\n"
        f"Answer: {answer}\n"
        f"Missing (one of each group expected): {missing}\n"
        f"Forbidden terms found: {forbidden}"
    )
