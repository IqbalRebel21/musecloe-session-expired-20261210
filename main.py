#!/usr/bin/env python3
"""Your Session Has Expired: The One-Line Version That Hurts.

Writes one line (1-199 characters) to /output/entry.txt: the
'your session has expired, please log in again' notice, rewritten
as funny and as painful as possible.
"""

import os
import sys
import tempfile

LINE = "Your session has expired. Please log in again. Good news: your unsaved afternoon has been successfully transferred to nobody."

OUTPUT = "/output/entry.txt"
MIN_LEN = 1
MAX_LEN = 199


def check_line(line):
    """Reject a line that would fail the gate: newline or out of range."""
    if "\n" in line or "\r" in line:
        print("error: entry must be a single line", file=sys.stderr)
        return False
    if not MIN_LEN <= len(line) <= MAX_LEN:
        print(
            f"error: entry must be {MIN_LEN}-{MAX_LEN} characters, got {len(line)}",
            file=sys.stderr,
        )
        return False
    if not line.strip():
        print("error: entry must not be only whitespace", file=sys.stderr)
        return False
    return True


def write_verified(line):
    """Write atomically and verify byte-for-byte, readable by any user."""
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    data = line.encode("utf-8")
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(OUTPUT))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, OUTPUT)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    with open(OUTPUT, "rb") as f:
        if f.read() != data:
            print("error: read-back verification failed", file=sys.stderr)
            return False
    return True


def main():
    if not check_line(LINE):
        return 1
    if not write_verified(LINE):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
