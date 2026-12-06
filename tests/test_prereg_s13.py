"""Section 13 of benchmark/ARTIFACT_PREREG.md (round 3 preregistration) and the one CORRECTION line that ends
section 12: section 12 is main's section 12 as it stood before section 13 (main f6e9ec6) plus exactly that line."""

from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "benchmark" / "ARTIFACT_PREREG.md"

# sha256 of section 12 at main f6e9ec6: from "## 12. Dated lines" up to the next "\n## " (or end of file),
# trailing newlines stripped.
S12_BEFORE_SHA256 = "5654a82f9f7c88057c7b9412a2d530aa3291331a9fa8a230c3d4ba6e0d218014"
CORRECTION = ("- 2026-12-04 CORRECTION to PIN route (b): pyGIMLi T0002.1 and T0002.2 compute exactly (radius 0); "
              "T0002.3's b is computed in floating point (1./6.) and gets the ulp/2 radius; this was visible in "
              "exec_r2/out before the PIN and does not change any verdict rule.")
S13_HEADING = ("## 13. Round 3: the executed step map (preregistered 2026-12-04, before any round-3 code or harvest "
               "exists)")


def _section(text: str, heading: str) -> str:
    s = text.index(heading)
    e = text.find("\n## ", s + 1)
    return text[s:e if e >= 0 else len(text)].rstrip("\n")


TEXT = DOC.read_text()


S14_HEADING = ("## 14. Round 4 (preregistered 2026-12-05, after the round-3 hand check; items pinned one at a time)")
S15_HEADING = ("## 15. Round 5 (preregistered 2026-12-06, after the round-4 scored run; stage A docs-only claim files, stage B numerics)")


def test_s13_follows_s12_and_only_s14_follows_it():
    # s13 ended the file until s14 (round 4) was added after it; the section after s13 is s14, then only s15 (round 5),
    # which ends the file.
    s12 = TEXT.index("\n## 12. Dated lines\n")
    s13 = TEXT.index("\n" + S13_HEADING + "\n")
    assert s12 < s13
    nxt = TEXT.find("\n## ", s13 + 1)
    assert nxt == TEXT.index("\n" + S14_HEADING + "\n")
    nxt15 = TEXT.find("\n## ", nxt + 1)
    assert nxt15 == TEXT.index("\n" + S15_HEADING + "\n")
    assert TEXT.find("\n## ", nxt15 + 1) == -1


def test_s13_contents():
    s13 = _section(TEXT, S13_HEADING)
    for needle in ("STOP RULE", "AFFINE-BUT-INCONSISTENT", "n = min(30, #rejections)", "X = 50%", "13.9"):
        assert needle in s13, needle


def test_s12_is_main_plus_correction_line():
    s12 = _section(TEXT, "## 12. Dated lines\n")
    before, last = s12.rsplit("\n", 1)
    assert last == CORRECTION
    assert hashlib.sha256(before.encode()).hexdigest() == S12_BEFORE_SHA256
