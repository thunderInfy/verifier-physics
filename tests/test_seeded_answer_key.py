"""The seeded referee's answer key and bundles (research/next-paper/seeded-referee/key/; PREREG section 15, "key
committed"; Amendment 3).

Checks: SHA256SUMS against the files and its sha256 in KEY.md's report; a rebuild reproduces every output byte for
byte, also with the writer-run readers (referee_bundles.load_runs, score.WriterRun, score.resolve_run) made to raise;
the Rule section's sha256 in key.json; the pilot's 12 targets recomputed here from plants.json (Amendment 3); each
bundle's drawn share and count recomputed from SEED_R, the clamp, the 30-70% share, the variants rule and the size
limit; main and pilot disjoint and every item in exactly one bundle; every S2 target has a slot; the counts KEY.md
prints against key.json's items; POWER93.md reproduces.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SR = ROOT / "research" / "next-paper" / "seeded-referee"
KEYDIR = SR / "key"
SEED_R = "seeded referee bundles"
SEED_P = "seeded referee plants"


def _h(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _key() -> dict:
    return json.loads((KEYDIR / "key.json").read_text(encoding="utf-8"))


def _plants() -> list[dict]:
    return json.loads((SR / "draw" / "plants.json").read_text(encoding="utf-8"))["plants"]


def test_sha256sums_match_the_files():
    listed = {}
    for ln in (KEYDIR / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        h, rel = ln.split("  ", 1)
        listed[rel] = h
        assert hashlib.sha256((KEYDIR / rel).read_bytes()).hexdigest() == h, rel
    briefs = {f"briefs/{p.name}" for p in (KEYDIR / "briefs").iterdir()}
    assert set(listed) == {"key.json", "build_key.py", "power93.py", "POWER93.md"} | briefs
    assert briefs == {f"briefs/{b['id']}.md" for b in _key()["bundles"]}
    sums = hashlib.sha256((KEYDIR / "SHA256SUMS").read_bytes()).hexdigest()
    assert f"SHA256SUMS sha256: `{sums}`" in (KEYDIR / "KEY.md").read_text(encoding="utf-8")


REBUILD = r"""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import build_key as BK
def refuse(*a, **k):
    raise RuntimeError("a writer run was read")
BK.RB.load_runs = refuse
BK.SC.WriterRun = refuse
BK.SC.resolve_run = refuse
diffs = BK.check()
print("\n".join(diffs) if diffs else "ok")
sys.exit(1 if diffs else 0)
"""


def test_key_reproduces_without_reading_a_writer_run():
    r = subprocess.run([sys.executable, "-I", "-c", REBUILD, str(KEYDIR)], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.strip() == "ok"


def test_rule_section_sha_and_seeds():
    k = _key()
    text = (KEYDIR / "KEY.md").read_text(encoding="utf-8")
    i = text.index("\n## Rule\n") + 1
    j = text.index("\n## Report\n", i)
    assert hashlib.sha256((text[i:j].rstrip() + "\n").encode()).hexdigest() == k["rule"]["key_md_rule_sha256"]
    assert k["seeds"]["SEED_R"] == SEED_R and k["seeds"]["SEED_P"] == SEED_P
    assert k["seeds"]["referee_bundles_SEED_R"] != SEED_R


def test_pilot_is_amendment_3():
    s2 = [p for p in _plants() if "S2" in p["strata"]]
    n = Counter(p["atom"] for p in s2)
    assert dict(n) == {"O": 46, "C": 39, "D": 20}
    quotas = {a: 12 * n[a] // 105 for a in "OCD"}
    rem = sorted("OCD", key=lambda a: (-Fraction(12 * n[a], 105) + quotas[a], "OCD".index(a)))
    for a in rem[:12 - sum(quotas.values())]:
        quotas[a] += 1
    assert quotas == {"O": 5, "C": 5, "D": 2}
    left, bases, taken = dict(quotas), set(), []
    for p in sorted(s2, key=lambda p: _h(f"{SEED_P}\npilot\n{p['id']}")):
        if left[p["atom"]] and p["base"] not in bases:
            left[p["atom"]] -= 1
            bases.add(p["base"])
            taken.append(p["id"])
    assert not any(left.values())
    k = _key()
    assert k["pilot"]["targets"] == taken
    pilot_targets = [r["item_id"] for r in k["items"] if r["run"] == "pilot" and r["kind"] == "target"]
    assert sorted(pilot_targets) == sorted(taken)
    items = json.loads((SR / "faithful" / "run" / "items.json").read_text(encoding="utf-8"))
    pilot_faithful = sorted(r["item_id"] for r in k["items"] if r["run"] == "pilot" and r["kind"] == "faithful")
    assert pilot_faithful == sorted(it["id"] for it in items["selection"]["pilot"])
    main_faithful = sorted(r["item_id"] for r in k["items"] if r["run"] == "main" and r["kind"] == "faithful")
    assert main_faithful == sorted(it["id"] for it in items["selection"]["items"])
    main_targets = {r["item_id"] for r in k["items"] if r["run"] == "main" and r["kind"] == "target"}
    assert main_targets == {p["id"] for p in _plants()} - set(taken)


def test_bundles_follow_the_rule():
    k = _key()
    items = {(r["run"], r["item_id"]): r for r in k["items"]}
    by_id = {r["item_id"]: r for r in k["items"]}
    seen = []
    runs_order = [b["run"] for b in k["bundles"]]
    assert runs_order == sorted(runs_order, key=("pilot", "main").index)      # pilot's bundles first
    assert [b["number"] for b in k["bundles"]] == list(range(1, len(k["bundles"]) + 1))
    for b in k["bundles"]:
        members = [by_id[f["item_id"]] for f in b["files"]]
        assert {r["run"] for r in members} == {b["run"]}
        assert len({r["base"] for r in members}) == len(members), b["id"]          # variants rule
        t = sum(r["kind"] == "target" for r in members)
        n = len(members)
        assert (n, t, n - t) == (b["n"], b["targets"], b["faithful"])
        h = _h(f"{SEED_R}\n{b['number']}")
        s = Fraction(3, 10) + Fraction(4, 10) * Fraction(int(h, 16), 16 ** 64)
        assert b["drawn_digest"] == h and b["drawn_share"] == f"{float(s):.6f}"
        assert b["drawn_count"] == math.floor(s * n + Fraction(1, 2))
        lo, hi = b["allowed"]
        assert math.ceil(Fraction(3, 10) * n) <= lo <= hi <= math.floor(Fraction(7, 10) * n)
        assert t == min(max(b["drawn_count"], lo), hi)
        assert b["clamped"] == (t != b["drawn_count"])
        assert Fraction(3, 10) <= Fraction(t, n) <= Fraction(7, 10)
        assert b["bytes"] <= k["size_limit"] == 300000
        assert re.fullmatch(r"r\d{6}", b["id"])
        assert all(re.fullmatch(r"s\d{6}", f["file_id"]) for f in b["files"])
        assert all(by_id[f["item_id"]]["bundle"] == b["id"] for f in b["files"])
        seen += [(b["run"], f["item_id"]) for f in b["files"]]
    assert sorted(seen) == sorted(items)                                            # each item exactly once
    ids = [b["id"] for b in k["bundles"]] + [r["file_id"] for r in k["items"]]
    assert len(ids) == len(set(ids))


def test_items_and_sites():
    k = _key()
    s2 = [r for r in k["items"] if r["kind"] == "target" and r["stratum"] == "S2"]
    assert len(s2) == 105 and all(r["slot"] for r in s2)
    assert all(e["stratum"] != "S2" for e in k["site_errors"])
    assert len({r["statement"] for r in k["items"]}) == len(k["items"])
    assert all(r["truth"] == "correct" for r in k["items"] if r["kind"] == "faithful")
    plants = {p["id"]: p for p in _plants()}
    for r in k["items"]:
        if r["kind"] == "target":
            assert r["statement"] == plants[r["item_id"]]["planted"]


def test_counts_match_items_and_key_md():
    k = _key()
    md = (KEYDIR / "KEY.md").read_text(encoding="utf-8")
    for run in ("pilot", "main"):
        rs = [r for r in k["items"] if r["run"] == run]
        c = k["counts"][run]
        assert c["items"] == len(rs)
        assert c["targets"] == sum(r["kind"] == "target" for r in rs)
        assert c["faithful"] == sum(r["kind"] == "faithful" for r in rs)
        assert c["bundles"] == sum(b["run"] == run for b in k["bundles"])
    assert (k["counts"]["main"]["s2_by_atom"], k["counts"]["main"]["faithful"]) == ({"C": 34, "D": 18, "O": 41}, 100)
    assert (k["counts"]["pilot"]["targets"], k["counts"]["pilot"]["faithful"]) == (12, 8)
    for label, key in (("items", "items"), ("targets", "targets"), ("faithful items", "faithful"),
                       ("bundles", "bundles")):
        assert f"| {label} | {k['counts']['pilot'][key]} | {k['counts']['main'][key]} |" in md


def test_power93_reproduces():
    r = subprocess.run([sys.executable, "-I", str(KEYDIR / "power93.py"), "--check"], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    text = (KEYDIR / "POWER93.md").read_text(encoding="utf-8")
    assert "at the main run's n = 93" in text
