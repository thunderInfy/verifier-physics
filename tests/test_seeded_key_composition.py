"""The per-bundle composition table of the seeded-referee key (research/next-paper/seeded-referee/key/composition.py,
COMPOSITION.md) and the PREREG record line on the bundle shares (2026-12-17).

Checks: `--check` reproduces COMPOSITION.md byte for byte and its first line is the sha256 of the rest; key.json's
sha256 equals its SHA256SUMS line, and the script stops on a key that does not; each run's column totals equal
key.json's `counts` and KEY.md's "Counts" table; the frozen key is untouched (SHA256SUMS and KEY.md at their committed
sha256s, every SHA256SUMS line true of its file, and SHA256SUMS lists neither new file); the PREREG record names exactly
the bundles key.json marks clamped, with their drawn and held counts. No Lean, no referee.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SR = ROOT / "research" / "next-paper" / "seeded-referee"
KEYDIR = SR / "key"
SCRIPT = KEYDIR / "composition.py"
OUT = KEYDIR / "COMPOSITION.md"

# The frozen key as committed (KEY.md's report carries the SHA256SUMS sha256; KEY.md itself is not in SHA256SUMS).
SUMS_SHA256 = "e946ba9f16f68b50c07846f0e3326bee0162b863f9e2bf24cc12b4caf3a16cb9"
KEY_MD_SHA256 = "56150dc96631a9a5fc4f1b598a44590a056d65200ddd7f3c97bcae169c37b4f7"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _mod():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("seeded_key_composition", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _key() -> dict:
    return json.loads((KEYDIR / "key.json").read_text(encoding="utf-8"))


def test_check_reproduces_the_file():
    r = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--check"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.strip() == "ok"
    head, body = OUT.read_text(encoding="utf-8").split("\n", 1)
    assert head == f"sha256 of the lines below: `{hashlib.sha256(body.encode('utf-8')).hexdigest()}`"


def test_key_json_sha_is_its_sha256sums_line_and_a_changed_key_stops(tmp_path):
    lines = [ln for ln in (KEYDIR / "SHA256SUMS").read_text(encoding="utf-8").splitlines() if ln.endswith("  key.json")]
    assert lines == [f"{_sha(KEYDIR / 'key.json')}  key.json"]
    m = _mod()
    _, got = m.load_key()
    assert got == _sha(KEYDIR / "key.json")
    bad = tmp_path / "key.json"
    bad.write_bytes((KEYDIR / "key.json").read_bytes() + b"\n")
    m.KEY = bad
    with pytest.raises(m.Stop, match="is not SHA256SUMS"):
        m.load_key()


def _key_md_counts() -> dict[str, dict[str, int]]:
    text = (KEYDIR / "KEY.md").read_text(encoding="utf-8")
    block = text.split("\n### Counts\n", 1)[1].split("\n### ", 1)[0]
    out: dict[str, dict[str, int]] = {"pilot": {}, "main": {}}
    for ln in block.splitlines():
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) == 3 and cells[1].isdigit():
            out["pilot"][cells[0]], out["main"][cells[0]] = int(cells[1]), int(cells[2])
    return out


def test_totals_equal_key_json_counts_and_key_md():
    m = _mod()
    key = _key()
    rs = m.rows(key)
    m.check_totals(key, rs)                          # raises Stop on any difference from key.json's counts
    md = _key_md_counts()
    for run in ("pilot", "main"):
        t, c = m.totals(rs, run), md[run]
        assert (t["n"], t["targets"], t["faithful"], t["bundles"]) == \
            (c["items"], c["targets"], c["faithful items"], c["bundles"])
        for a, v in t["atoms"].items():
            assert v == c[f"targets, atom {a}"], (run, a)
        strata = dict(t["strata"])
        if run == "pilot":                           # the table counts the pilot's S2 targets under "pilot"
            strata["S2"], strata["pilot"] = strata["pilot"], 0
        assert strata.pop("pilot") == 0
        for s, v in strata.items():
            assert v == c.get(f"targets, stratum {s}", 0), (run, s)
        assert t["U"] == c["faithful, family unmutated"]
        assert t["R"] == sum(v for k, v in c.items() if re.fullmatch(r"faithful, family F\d", k))
    # every bundle row adds up, and the table's rows are the key's bundles in number order
    assert [r["id"] for r in rs] == [b["id"] for b in sorted(key["bundles"], key=lambda b: b["number"])]
    for r in rs:
        assert sum(r["strata"].values()) == sum(r["atoms"].values()) == r["targets"]
        assert r["R"] + r["U"] == r["faithful"] == r["n"] - r["targets"]


def test_frozen_key_untouched():
    assert _sha(KEYDIR / "SHA256SUMS") == SUMS_SHA256
    assert _sha(KEYDIR / "KEY.md") == KEY_MD_SHA256
    listed = {}
    for ln in (KEYDIR / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        h, rel = ln.split("  ", 1)
        listed[rel] = h
        assert _sha(KEYDIR / rel) == h, rel
    assert "composition.py" not in listed and "COMPOSITION.md" not in listed


def test_prereg_record_names_the_clamped_bundles():
    prereg = (SR / "PREREG.md").read_text(encoding="utf-8")
    rec = prereg.split("\n### Record (2026-12-17): the bundle shares the committed key holds\n", 1)[1]
    rec = " ".join(rec.split("\n## ", 1)[0].split())
    key = _key()
    clamped = [b for b in sorted(key["bundles"], key=lambda b: b["number"]) if b["clamped"]]
    named = re.findall(r"(r\d{6}) \((pilot|main), (\d+) drawn, (\d+) held\)", rec)
    assert named == [(b["id"], b["run"], str(b["drawn_count"]), str(b["targets"])) for b in clamped]
    held = len(key["bundles"]) - len(clamped)
    assert f"held for {held} of the {len(key['bundles'])} bundles. The other {len(clamped)} " in rec
    assert f"`key/SHA256SUMS` is {SUMS_SHA256}" in rec
    assert "exploratory, not confirmatory" in rec
