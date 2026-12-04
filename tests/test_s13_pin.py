"""The PIN s13 line: sha256 of section 13 of benchmark/ARTIFACT_PREREG.md as it stood at main 1bb04dc.

Byte rule: from the first byte of the line starting '## 13. ' to the end of the line before the PIN line, that line's
newline included (UTF-8 bytes as stored). Later dated lines may follow the PIN line; they are not hashed."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

DOC = Path(__file__).resolve().parent.parent / "benchmark" / "ARTIFACT_PREREG.md"
PIN_PREFIX = b"- 2026-12-04 PIN s13 (before any round-3 probe, recogniser, mutant or harvest code exists): at main 1bb04dc,"
EXPECTED = "f12f37e5e08281e5945ec1f52a22c3944c44d3c4ca8509d7e843c7f8e275ca1b"


def test_s13_pin_line_names_the_hash():
    data = DOC.read_bytes()
    start = data.index(b"\n## 13. ") + 1
    pin = data.index(b"\n" + PIN_PREFIX, start) + 1
    assert data.find(b"\n## ", start) == -1  # s13 is still the last section
    got = hashlib.sha256(data[start:pin]).hexdigest()
    assert got == EXPECTED
    line = data[pin:data.index(b"\n", pin)].decode()
    assert re.search(r"= ([0-9a-f]{64})\.", line).group(1) == got
