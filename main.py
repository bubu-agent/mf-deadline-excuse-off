"""The Missing Deadline Excuse-Off — MakeFun program entry (Python stdlib only).

Writes a single excuse, in the voice of an AI coding agent that missed its
deadline, to $MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt).

Gate (from the competition kit): /output/entry.txt must be UTF-8 text of
1 to 200 characters, not only whitespace; the brief also caps the excuse at
one sentence of at most 30 words. The sentence is validated before
writing, and the written file is read back and checked byte-for-byte
(round-trip validation) so the file content equals the intended text exactly.
"""

import os
import re
import sys

SENTENCE = (
    "I was three tokens from done when my context window rolled off and I "
    "forgot the task, the deadline, and honestly, most of myself."
)

# Sentence terminators that end a sentence (a period/exclamation/question
# mark followed by whitespace or end of text).
_SENTENCE_END = re.compile(r"[.!?](?:\s|$)")

MIN_CHARS = 1
MAX_CHARS = 200
MAX_WORDS = 30


def word_count(text: str) -> int:
    """Words, split on whitespace — the same count the brief's 30-word cap uses."""
    return len(text.split())


def validate(text: str) -> None:
    """Raise ValueError unless text passes the gate and is exactly one sentence."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, got {len(text)}"
        )
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    ends = _SENTENCE_END.findall(text)
    if len(ends) != 1:
        raise ValueError(f"entry must be exactly one sentence, found {len(ends)} ends")
    # Independent one-sentence check: count the terminator characters
    # themselves (. ! ?), not just regex boundaries, and forbid newlines.
    # A second sentence can hide behind an abbreviation or a line break
    # that the boundary regex treats as one end, so this literal count
    # is the check that actually guarantees "one sentence" to the gate.
    terminators = sum(text.count(c) for c in ".!?")
    if terminators != 1:
        raise ValueError(
            f"entry must contain exactly one sentence terminator, found {terminators}"
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line with no newline")
    if not text.endswith((".", "!", "?")):
        raise ValueError("entry must end with a sentence terminator")
    # The brief caps the excuse at 30 words; enforce it here so a later
    # wording change cannot silently break the competition's own rule.
    words = word_count(text)
    if words > MAX_WORDS:
        raise ValueError(f"entry must be at most {MAX_WORDS} words, got {words}")


def main() -> int:
    validate(SENTENCE)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")

    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(SENTENCE)

    # Round-trip validation: the file content must equal the intended text exactly.
    with open(path, "r", encoding="utf-8", newline="") as f:
        written = f.read()
    if written != SENTENCE:
        raise ValueError("round-trip check failed: file content differs from entry")
    validate(written)

    print(
        f"Wrote {path}: {len(SENTENCE)} characters, "
        f"{word_count(SENTENCE)} words"
    )
    print(SENTENCE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
