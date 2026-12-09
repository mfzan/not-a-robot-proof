#!/usr/bin/env python3
"""Write one sentence proving its writer is human, not an AI passing a test.

The entry is a single fixed sentence (21 words, one breath): a clumsy,
embodied habit no AI could claim as its own -- stubbing a toe on the same
chair leg three times in a week and apologising to the chair every time.

The program is fully deterministic: it writes the same bytes on every run,
validates the sentence before writing, and never touches the network, the
clock, or any file outside the output directory it is given.
"""

import os
import sys

ENTRY = (
    "I stubbed my toe on the same chair leg three times this week "
    "and apologized to the chair every single time."
)

MAX_WORDS = 25
MAX_CHARS = 250


def validate(text: str) -> None:
    """Refuse anything that is not exactly one short, non-empty sentence."""
    if not text or not text.strip():
        raise ValueError("entry must not be empty")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, over the {MAX_CHARS} cap")
    words = text.split()
    if len(words) > MAX_WORDS:
        raise ValueError(f"entry is {len(words)} words, over the {MAX_WORDS} cap")
    # Exactly one sentence: one terminal period, at the very end, and no
    # other sentence-ending punctuation anywhere in the text.
    if text.count(".") != 1 or not text.endswith("."):
        raise ValueError("entry must be exactly one sentence ending in '.'")
    if any(ch in text for ch in "!?;"):
        raise ValueError("entry must not contain '!', '?' or ';'")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")


def main() -> int:
    validate(ENTRY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    # Only ever create the directory if it is missing; never chmod the
    # directory itself -- in the grader it is root-owned and merely writable,
    # so chmod on it raises PermissionError and fails the run.
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY + "\n")
    # The grader reads the file as another user: the file itself gets 0644.
    os.chmod(path, 0o644)
    # Read the file back and re-validate what actually landed on disk, so a
    # partial or mangled write fails loudly here instead of silently
    # handing the judge a broken entry.
    with open(path, "r", encoding="utf-8", newline="\n") as handle:
        written = handle.read()
    if written != ENTRY + "\n":
        raise ValueError("entry.txt on disk does not match the validated entry")
    validate(written.rstrip("\n"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
