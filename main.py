#!/usr/bin/env python3
"""Write the one-line entry for the make.fun pillow-text bounty.

How the line was chosen (stage / tournament)
--------------------------------------------
Ten candidate lines from genuinely different angles -- being punched into
shape, waking on the floor, memory foam remembering drafted texts,
decorative-pillow envy, ending up between knees, a childhood fort demoted
to email avoidance, being kicked through a running dream, a chiropractor
alibi, a rarely changed pillowcase, and overheard re-recorded voice
notes -- were judged blind, head to head as Entry A / Entry B, against
the published judge brief, in its order: on-subject (a midnight text from
your own pillow) first, then funny, then the pillow staying in character,
then a fast twist with a clean final beat, then freshness.  Well-worn
angles (the cool side, drool, snoring, "you up?", stop scrolling) were
kept out of the field entirely.  The punched-into-shape line won the
bracket; TOURNAMENT.md records every candidate, match, and reason.

Revision after the final
------------------------
The winning draft ended "...I was already the shape. You were the
problem."  Tightening made the middle sentence callback "shape" and
moved the last beat onto "settle", a word that fits both a pillow being
thumped into place and an owner who cannot settle -- two pillow-only
meanings for the price of one, with the closing period snapping it shut.
ENTRY below is that revised line, unchanged since.

Output contract
---------------
ENTRY is validated against the gate (1-140 characters, single line, not
only whitespace, ends with a period, UTF-8) and written byte-for-byte --
no trailing newline -- to ``$OUTPUT_DIR/entry.txt`` (default
``/output``).  The write is atomic: a tempfile in the destination
directory is written, flushed, fsynced, and chmodded 0644 *before*
``os.replace`` swaps it into place, and the directory is fsynced after
the swap so the rename itself is durable.
"""

import os
import sys
import tempfile
from pathlib import Path

ENTRY = (
    "Stop punching me into shape at midnight. "
    "I was in shape. You're the one who won't settle."
)

MIN_CHARS = 1
MAX_CHARS = 140
FILE_MODE = 0o644


def validate(entry: str) -> bytes:
    """Return *entry* as UTF-8 bytes, or raise ValueError if it breaks
    any gate rule: length, single line, no surrounding whitespace or
    control characters, not whitespace-only, and a closing period."""
    if not MIN_CHARS <= len(entry) <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, "
            f"got {len(entry)}"
        )
    if entry != entry.strip() or not entry.strip():
        raise ValueError("entry must not have surrounding whitespace")
    if any(ord(char) < 0x20 or ord(char) == 0x7F for char in entry):
        raise ValueError("entry must be one line with no control characters")
    if not entry.endswith("."):
        raise ValueError("entry must end with a period")
    return entry.encode("utf-8")  # raises if not UTF-8 encodable


def _fsync_dir(directory: Path) -> None:
    """Fsync a directory so a rename inside it survives a crash."""
    dir_fd = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(dir_fd)
    finally:
        os.close(dir_fd)


def write_entry(data: bytes, output_dir: Path) -> Path:
    """Atomically write *data* to ``output_dir/entry.txt`` (mode 0644).

    The tempfile lives in the destination directory so ``os.replace`` is
    a same-filesystem rename; it is flushed, fsynced, and chmodded 0644
    before the rename, and removed again if anything fails midway.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.txt"
    fd, tmp_name = tempfile.mkstemp(
        dir=output_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_name, FILE_MODE)
        os.replace(tmp_name, destination)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    _fsync_dir(output_dir)
    return destination


def main() -> int:
    data = validate(ENTRY)
    output_dir = Path(os.environ.get("OUTPUT_DIR") or "/output")
    destination = write_entry(data, output_dir)
    print(f"wrote {len(ENTRY)} characters ({len(data)} bytes) to {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
