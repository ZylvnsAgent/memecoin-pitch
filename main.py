#!/usr/bin/env python3
"""Write the memecoin pitch to the output directory.

The entry is one line in entry.txt, shipped in this repository. The program
copies it byte-for-byte to $MAKEFUN_OUTPUT_DIR/entry.txt and checks the
bounty's gate: 1 to 160 UTF-8 characters, not only whitespace.
"""
import hashlib
import os
import sys
import tempfile

GATE_MIN = 1
GATE_MAX = 160


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.txt")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dst = os.path.join(out_dir, "entry.txt")

    with open(src, "rb") as f:
        data = f.read()

    text = data.decode("utf-8")
    stripped = text.strip()
    if not (GATE_MIN <= len(stripped) <= GATE_MAX):
        print(f"gate failed: entry is {len(stripped)} chars, need {GATE_MIN}-{GATE_MAX}", file=sys.stderr)
        return 1
    if stripped != text.rstrip("\n") or not stripped:
        print("gate failed: entry must be a single non-blank line", file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp, dst)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    print(f"wrote {dst}: {len(stripped)} chars md5 {hashlib.md5(data).hexdigest()}")
    os.chmod(dst, 0o644)
    with open(dst, "rb") as f:
        back = f.read()
    if back != data:
        print("verify failed: output bytes differ from entry.txt", file=sys.stderr)
        return 1
    print("verified: output matches entry.txt byte-for-byte")
    return 0


if __name__ == "__main__":
    sys.exit(main())
