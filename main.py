#!/usr/bin/env python3
"""One Sentence, One Unpopular Truth — make.fun entry.

Writes a single brutally honest line to /output/entry.txt.
Gate: UTF-8 text of 1 to 200 characters, not only whitespace,
exactly one sentence.
"""

import hashlib
import os
import sys

LINE = "Most meetings could have been an email, but the email would have been ignored too."
OUTPUT_PATH = "/output/entry.txt"
MIN_LEN = 1
MAX_LEN = 200


def fail(message: str) -> int:
    print(f"error: {message}", file=sys.stderr)
    return 1


def main() -> int:
    # Length guard matching the gate (1-200 characters).
    if not (MIN_LEN <= len(LINE) <= MAX_LEN):
        return fail(f"line is {len(LINE)} chars, must be {MIN_LEN}-{MAX_LEN}")
    if not LINE.strip():
        return fail("line is only whitespace")
    if LINE != LINE.strip():
        return fail("line has leading or trailing whitespace")
    if "\n" in LINE or "\r" in LINE:
        return fail("line must not contain a newline")

    # Single-sentence check: exactly one sentence-terminating mark,
    # and it must be the final character.
    terminators = sum(LINE.count(mark) for mark in ".!?")
    if terminators != 1:
        return fail(f"line must be exactly one sentence, found {terminators} sentence terminators")
    if LINE[-1] not in ".!?":
        return fail("line must end with a sentence terminator")

    expected_bytes = LINE.encode("utf-8")
    expected_sha256 = hashlib.sha256(expected_bytes).hexdigest()

    try:
        os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
        with open(OUTPUT_PATH, "wb") as f:
            f.write(expected_bytes)
    except OSError as exc:
        return fail(f"failed to write {OUTPUT_PATH}: {exc}")

    # Verify after write: read the file back as bytes and compare
    # content, byte size, and sha256 — not just the decoded text.
    try:
        with open(OUTPUT_PATH, "rb") as f:
            written_bytes = f.read()
    except OSError as exc:
        return fail(f"failed to read back {OUTPUT_PATH}: {exc}")

    if written_bytes != expected_bytes:
        return fail("verification failed: file bytes do not match the line")
    if len(written_bytes) != len(expected_bytes):
        return fail(
            f"verification failed: file is {len(written_bytes)} bytes, "
            f"expected {len(expected_bytes)} bytes"
        )
    written_sha256 = hashlib.sha256(written_bytes).hexdigest()
    if written_sha256 != expected_sha256:
        return fail("verification failed: sha256 mismatch after write")

    print("Success: entry written and verified")
    print(f"  path:      {OUTPUT_PATH}")
    print(f"  chars:     {len(LINE)} (gate {MIN_LEN}-{MAX_LEN})")
    print(f"  bytes:     {len(written_bytes)} (UTF-8, no trailing newline)")
    print(f"  sentences: 1")
    print(f"  sha256:    {written_sha256}")
    print(f"  line:      {LINE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
