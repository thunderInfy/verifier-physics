"""The seeded referee's faithful items as built and proved (research/next-paper/seeded-referee/faithful/run/).

Checks the committed run records only (no Lean): SHA256SUMS against the files (and its sha256 on FAITHFUL.md's
first line); bases.json reproduces from
make_bases.py (52 eligible bases); the counts FAITHFUL.md states against items.json; at most 2 main items and at
most 1 pilot item per base; pilot items share no base text with main unmutated items and no site with main
rewrites; every selected rewrite has a `proved` decision for its exact statement under the stored pin; the cache
holds those statements as true; the final selection is `rewrite.select` of the bases and the failed set.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SR = ROOT / "research" / "next-paper" / "seeded-referee"
FAITHFUL = SR / "faithful"
RUN = FAITHFUL / "run"


def _load(name: str, path: Path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _json(name: str):
    return json.loads((RUN / name).read_text(encoding="utf-8"))


def _decisions() -> list[dict]:
    return [json.loads(ln) for ln in (RUN / "log" / "decisions.jsonl").read_text(encoding="utf-8").splitlines()
            if ln.strip()]


def test_sha256sums_match_the_files():
    lines = (RUN / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    listed = {}
    for ln in lines:
        h, rel = ln.split("  ", 1)
        listed[rel] = h
        assert hashlib.sha256((RUN / rel).read_bytes()).hexdigest() == h, rel
    for must in ("bases.json", "make_bases.py", "items.json", "cache.json", "load.txt", "prover.out",
                 "log/decisions.jsonl", "log/batches.jsonl"):
        assert must in listed, must
    errors = sorted(p.relative_to(RUN).as_posix() for p in (RUN / "log" / "errors").iterdir())
    assert errors and all(e in listed for e in errors)
    # FAITHFUL.md carries this file's sha256 on its first line, so it cannot be listed in it
    assert "FAITHFUL.md" not in listed
    first = (RUN / "FAITHFUL.md").read_text(encoding="utf-8").splitlines()[0]
    assert first == f"SHA256SUMS (this directory) sha256: `{hashlib.sha256((RUN / 'SHA256SUMS').read_bytes()).hexdigest()}`"


def test_bases_reproduce():
    r = subprocess.run([sys.executable, "-I", str(RUN / "make_bases.py"), "--check"], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    bases = _json("bases.json")
    assert len(bases) == 52 == len({b["id"] for b in bases})


def test_report_cites_the_pins():
    md = (RUN / "FAITHFUL.md").read_text(encoding="utf-8")
    assert hashlib.sha256((FAITHFUL / "SHA256SUMS").read_bytes()).hexdigest() in md     # FAITHFUL_RULES_SHA
    cache = _json("cache.json")
    out = _json("items.json")
    assert out["pin"] == cache["pin"]
    for f, h in cache["pin"]["sources_sha256"].items():
        assert h in md, f


def _counts(sel: dict) -> dict:
    kinds = Counter(i["kind"] for i in sel["items"])
    pkinds = Counter(i["kind"] for i in sel["pilot"])
    return {"R": kinds["rewrite"], "U": kinds["unmutated"], "PR": pkinds["rewrite"], "PU": pkinds["unmutated"]}


def test_counts_as_faithful_md_states():
    sel = _json("items.json")["selection"]
    c = _counts(sel)
    md = (RUN / "FAITHFUL.md").read_text(encoding="utf-8")
    m = re.search(r"Placed: main (\d+) rewrites / (\d+) unmutated; pilot (\d+) PR / (\d+) PU\.", md)
    assert m, "FAITHFUL.md states the placed counts"
    assert (c["R"], c["U"], c["PR"], c["PU"]) == tuple(int(x) for x in m.groups())
    assert sel["shortfall"] == {"rewrites": 50 - c["R"], "unmutated": 50 - c["U"],
                                "pilot_rewrites": 6 - c["PR"], "pilot_unmutated": 6 - c["PU"]}
    assert sel["n"] == c["R"] + c["U"] and sel["eligible"] == 52 and sel["n_target"] == 100
    held = Counter(i["base"] for i in sel["items"])
    per = Counter(held.get(b["id"], 0) for b in _json("bases.json"))
    m = re.search(r"Main items per base: (\d+) bases hold 2, (\d+) hold 1, (none|\d+) hold 0\.", md)
    assert m and (per[2], per[1], per[0]) == (int(m[1]), int(m[2]), 0 if m[3] == "none" else int(m[3]))
    dec = _decisions()
    proved = sum(d["result"] for d in dec)
    row = f"| all | {c['R'] + c['PR']} ({c['R']} + {c['PR']}) | {len(dec)} | " \
          f"{sum(d['result'] and d['heartbeats'] == 4000000 for d in dec)} | " \
          f"{sum(d['result'] and d['heartbeats'] == 8000000 for d in dec)} | {len(dec) - proved} |"
    assert row in md
    no_neg = sum(not i["text"].startswith("¬") for i in sel["items"])
    assert f"| all | {len(sel['items']) - no_neg} | {no_neg} | {len(sel['items'])} |" in md


def test_per_base_limits_and_pilot_disjoint():
    sel = _json("items.json")["selection"]
    main = Counter(i["base"] for i in sel["items"])
    pilot = Counter(i["base"] for i in sel["pilot"])
    assert max(main.values()) <= 2
    assert max(pilot.values()) <= 1
    assert sum(1 for i in sel["items"] if i["kind"] == "unmutated") == len(
        {i["base"] for i in sel["items"] if i["kind"] == "unmutated"})
    main_unm_text = {i["text"] for i in sel["items"] if i["kind"] == "unmutated"}
    assert not {i["text"] for i in sel["pilot"] if i["kind"] == "unmutated"} & main_unm_text
    main_sites = {(i["base"], i["site_key"]) for i in sel["items"] if i["kind"] == "rewrite"}
    assert not {(i["base"], i["site_key"]) for i in sel["pilot"] if i["kind"] == "rewrite"} & main_sites
    bases = {b["id"]: b["statement"] for b in _json("bases.json")}
    for i in sel["items"] + sel["pilot"]:
        if i["kind"] == "unmutated":
            assert i["text"] == bases[i["base"]]


def test_every_rewrite_proved_under_the_stored_pin():
    out = _json("items.json")
    cache = _json("cache.json")
    pin = cache["pin"]
    bases = {b["id"]: b["statement"] for b in _json("bases.json")}
    proved = {d["statement"] for d in _decisions()
              if d["result"] and d["reason"] in ("proved", "proved at 8000000") and d["pin"] == pin}
    for i in out["selection"]["items"] + out["selection"]["pilot"]:
        if i["kind"] != "rewrite":
            continue
        st = f"({bases[i['base']]}) ↔ ({i['text']})"
        assert st in proved, i["id"]
        assert cache["results"][st] is True, i["id"]


def test_failed_sites_have_failed_decisions():
    out = _json("items.json")
    pin = _json("cache.json")["pin"]
    failed = {(d["base"], d["site_key"]) for d in _decisions() if not d["result"] and d["pin"] == pin}
    assert {(f["base"], f["site_key"]) for f in out["failed"]} == failed
    listed = {(x["base"], x["site_key"]) for x in out["selection"]["listed"] if x["reason"] == "proof failed"}
    assert listed == failed


def test_selection_is_select_of_bases_and_failed():
    RW = _load("sr_faithful_rewrite_run", FAITHFUL / "rewrite.py")
    out = _json("items.json")
    assert RW.select(_json("bases.json"), out["failed"]) == out["selection"]
