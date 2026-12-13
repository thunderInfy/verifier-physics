"""Published claims, stage 2: the committed results, RESULTS.md and the paper's macro file are what score.py derives
from the raw run outputs and the frozen claims files; the frozen inputs are unchanged."""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "benchmark" / "published"


def test_score_check():
    r = subprocess.run([sys.executable, str(PUB / "score.py"), "--check"], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0 and r.stdout.strip() == "ok", r.stdout + r.stderr


def test_frozen_inputs_unchanged():
    """The pins the stage-2 run checked (CORRECTIONS.md): every original line except the four trimmed files, and
    SHA256SUMS_TRIM for those."""
    import hashlib
    trimmed = {"CANDIDATES.md", "CANDIDATES_1B_FV.md", "CANDIDATES_1B_SSP.md", "ADDENDUM_1B_SSP.md"}
    for name in ("SHA256SUMS", "SHA256SUMS_1B_FV", "SHA256SUMS_1B_SSP", "SHA256SUMS_TRIM"):
        for line in (PUB / name).read_text().splitlines():
            digest, path = line.split("  ", 1)
            p = ROOT / path if path.startswith("benchmark/") else PUB / path
            if name != "SHA256SUMS_TRIM" and p.name in trimmed:
                continue
            assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, (name, path)


def test_counts_match_frozen_documents():
    """Every reading and claim is scored; the candidate-row counts match the totals the frozen documents state."""
    res = json.loads((PUB / "run" / "results.json").read_text())
    n = {k: sum(r["stage"] == k for r in res["readings"]) for k in ("stage1", "stage1b_fv", "stage1b_ssp")}
    assert n == {"stage1": 48, "stage1b_fv": 27, "stage1b_ssp": 50}
    assert len(res["claims"]) == 22 + 20 + 22
    out = {}
    for key, cnt in res["candidates"].items():
        a = sum(v for s in cnt.values() for k, v in s.items() if k.startswith("OUT (a)"))
        b = sum(v for s in cnt.values() for k, v in s.items() if k.startswith("OUT (b)"))
        out[key] = (a, b)
    # PREREG.md s6 (39, 10); ADDENDUM_1B_FV.md 5.2 (521, 37); ADDENDUM_1B_SSP.md s8 (268, 66)
    assert out == {"stage1": (39, 10), "stage1b_fv": (521, 37), "stage1b_ssp": (268, 66)}
    assert all(x["same_verdicts"] for x in res["cross_stage"]) and len(res["cross_stage"]) == 9
    assert all(h["matches_checker"] and h["decreases"] and h["within_cfl"] for h in res["hand_checks"])


def test_slot_text_numbers_are_macros():
    """The slot text takes every count from published_numbers.tex, and every macro it uses is defined there."""
    paper = ROOT / "papers" / "workshop-exact-checker"
    slot = (paper / "published_slot.tex").read_text()
    defined = set(re.findall(r"\\newcommand\{\\(pub\w+)\}", (paper / "published_numbers.tex").read_text()))
    used = set(re.findall(r"\\(pub[A-Z]\w*)", slot))
    assert used <= defined, used - defined
    for key in ("One", "FV", "SSP"):   # per stage: claims, substantive apart from trivial, source agreement
        assert {f"pub{key}Claims", f"pub{key}Subst", f"pub{key}SubstSrcAgree", f"pub{key}SubstSrcDis"} <= used, key
    assert {"pubClaimsDis", "pubRunReadings", "pubPredMismatches", "pubSSPfourTable", "pubRusCfl"} <= used
    assert "\\input{published_numbers" in slot
    # no count typed by hand where a macro exists
    for typed in ("Three claims", "Both exceptions", "0.377", "notes, 2 papers"):
        assert typed not in slot, typed
    flat = " ".join(slot.split())
    for caveat in ("The readings are ours, not the authors' stated intent",
                   "the section choice was not blind",
                   "under the CFL bound we read from the notes' (4.10)",
                   "Our preregistered account of the gap",
                   "A refuted reading does not mean the source is wrong, and an instance that holds does not verify a "
                   "universal sentence."):
        assert caveat in flat, caveat


def test_summed_and_source_macros():
    """The macros the slot adds up are the sums of the per-block macros; the Table 6.1 value is the frozen quote's."""
    tex = (ROOT / "papers" / "workshop-exact-checker" / "published_numbers.tex").read_text()
    m = dict(re.findall(r"\\newcommand\{\\(pub\w+)\}\{([^}]*)\}", tex))
    blocks = ("One", "FV", "SSP")
    assert int(m["pubClaimsDis"]) == sum(int(m[f"pub{b}ClaimsDis"]) for b in blocks)
    assert int(m["pubRunReadings"]) == sum(int(m[f"pub{b}Readings"]) for b in blocks) == 48 + 27 + 50
    res = json.loads((PUB / "run" / "results.json").read_text())
    assert int(m["pubClaimsDis"]) == sum(c["intended_agrees_with_source"] == "no" for c in res["claims"])
    ssp = json.loads((PUB / "claims_1b_SSP.json").read_text())["claims"]
    quote = next(c["quote"] for c in ssp if c["id"] == "GKS-16")
    assert quote.startswith(f"SSPRK(5,4)  {m['pubSSPfourTable']}  ")
