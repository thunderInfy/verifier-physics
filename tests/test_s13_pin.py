"""The PIN s13 line: sha256 of section 13 of benchmark/ARTIFACT_PREREG.md as it stood at main 1bb04dc.

Byte rule: from the first byte of the line starting '## 13. ' to the end of the line before the PIN line, that line's
newline included (UTF-8 bytes as stored). Later dated lines may follow the PIN line; they are not hashed.
s13 was the last section until s14 (round 4) was added: the PIN line must lie in s13 (no '## ' heading between
s13's and the PIN line, or between it and s13's end), the section after s13 is s14, and the only heading after s14's is
s15's (round 5), which ends the file."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

DOC = Path(__file__).resolve().parent.parent / "benchmark" / "ARTIFACT_PREREG.md"
PIN_PREFIX = b"- 2026-12-04 PIN s13 (before any round-3 probe, recogniser, mutant or harvest code exists): at main 1bb04dc,"
S14_HEADING = b"## 14. Round 4 (preregistered 2026-12-05, after the round-3 hand check; items pinned one at a time)"
S15_HEADING = b"## 15. Round 5 (preregistered 2026-12-06, after the round-4 scored run; stage A docs-only claim files, stage B numerics)"
EXPECTED = "f12f37e5e08281e5945ec1f52a22c3944c44d3c4ca8509d7e843c7f8e275ca1b"


def test_s13_pin_line_names_the_hash():
    data = DOC.read_bytes()
    start = data.index(b"\n## 13. ") + 1
    pin = data.index(b"\n" + PIN_PREFIX, start) + 1
    nxt = data.find(b"\n## ", start)
    assert nxt > pin  # no section heading between s13's and the PIN line: the PIN line is in s13
    assert data[nxt:].startswith(b"\n" + S14_HEADING + b"\n")  # the section after s13 is s14
    nxt15 = data.find(b"\n## ", nxt + 1)  # s14 was the last section until s15 (round 5) followed it
    assert data[nxt15:].startswith(b"\n" + S15_HEADING + b"\n")
    assert data.find(b"\n## ", nxt15 + 1) == -1  # and s15 is the last section
    got = hashlib.sha256(data[start:pin]).hexdigest()
    assert got == EXPECTED
    line = data[pin:data.index(b"\n", pin)].decode()
    assert re.search(r"= ([0-9a-f]{64})\.", line).group(1) == got
