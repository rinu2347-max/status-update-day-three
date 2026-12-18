#!/usr/bin/env python3
"""Write the one-line status update to the make.fun output directory.

The entry is deliberately kept in exactly one place in this file (``ENTRY``)
and mirrored in ``entry.txt``. Running this script validates the line before
writing it, so a future edit that breaks the bounty format fails loudly
instead of silently submitting a multi-line or over-length entry.

Usage:
    python3 main.py

Output:
    ``$MAKEFUN_OUTPUT_DIR/entry.txt`` when ``MAKEFUN_OUTPUT_DIR`` is set,
    otherwise ``/output/entry.txt``. The file contains the entry plus one
    trailing newline (the newline terminates the line; it is not a second
    line).

Troubleshooting:
    - ``ValueError: entry must be exactly one line``: ``ENTRY`` contains a
      newline or carriage return. Keep it to a single sentence on one line.
    - ``ValueError: entry is N characters``: shorten ``ENTRY`` to at most
      160 characters (counted as Unicode code points; the entry is also
      checked to encode as UTF-8).
    - ``PermissionError`` writing to ``/output``: you are probably running
      locally outside the make.fun sandbox. Set ``MAKEFUN_OUTPUT_DIR`` to a
      writable directory, e.g. ``MAKEFUN_OUTPUT_DIR=./out python3 main.py``.
    - Output looks stale: check which directory was used — the script prints
      the exact path it wrote.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ENTRY = (
    "Day 3 of the five-minute task: still 90% done, as it was on Tuesday; "
    "the last 10% has names now and they aren't speaking."
)
MAX_CHARS = 160

# Troubleshooting -- keeping ENTRY and entry.txt in sync (status-day3):
# This script never reads the committed entry.txt; it only writes ENTRY
# (plus a newline) to the output directory. So if the two copies drift --
# say someone tweaks "90%" or "Tuesday" in entry.txt alone, or rewords
# ENTRY here alone -- nothing raises: the run still succeeds, but the
# judged output silently follows ENTRY while the repo's entry.txt (and
# the README quote / 121-character claim) describes a different line.
# To repair drift, decide which wording is canonical, copy it verbatim
# into BOTH places (mind the ASCII apostrophe in "aren't"), then rerun
# with MAKEFUN_OUTPUT_DIR pointed at a scratch folder and diff that
# output against entry.txt; only submit when diff prints nothing.


def validate(entry: str) -> str:
    """Return ``entry`` if it is a valid one-liner, else raise ValueError."""
    if not entry:
        raise ValueError("entry must not be empty")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be exactly one line (no newline characters)")
    if entry != entry.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    # Raises UnicodeEncodeError (a ValueError subclass) if not UTF-8 encodable.
    entry.encode("utf-8")
    if len(entry) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(entry)} characters; maximum is {MAX_CHARS}"
        )
    return entry


def main() -> int:
    entry = validate(ENTRY)
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "entry.txt"
    output_path.write_text(entry + "\n", encoding="utf-8")

    # Verify what landed on disk matches what we meant to write.
    written = output_path.read_text(encoding="utf-8")
    if written != entry + "\n":
        raise RuntimeError(f"verification failed: {output_path} content mismatch")

    print(f"Wrote {len(entry)}-character entry to {output_path}")
    print(entry)
    return 0


if __name__ == "__main__":
    sys.exit(main())
