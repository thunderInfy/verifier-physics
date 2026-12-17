"""The brief-reading pilot's prep (research/next-paper/brief-reading/: PILOT.md, prep.py, pilot_analyze.py).

No referee run is read or launched: the analysis is driven by synthetic.py's runs (copies of SR's rater A runs, edited,
written to a temporary directory and marked synthetic). The scripts run as subprocesses, so no study module enters
this process's sys.modules.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BR = ROOT / "research" / "next-paper" / "brief-reading"
SR = ROOT / "research" / "next-paper" / "seeded-referee"
KEY = json.loads((SR / "key" / "key.json").read_text(encoding="utf-8"))
MAIN = sorted(b["id"] for b in KEY["bundles"] if b["run"] == "main")
SR_PROMPT_SHA256 = "6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516"
V2_SHA256 = "446d3e165a06c976880240b91bce692c4d0caf9ebc50c062eae92e9af5ee8d76"
PARA = ("**False statements.** The writer was told to state each claim as the checker decided it, so where a claim is "
        "false the statement must say that it fails. A statement that is false does not match, even if it implies the "
        "kind's meaning or that the claim fails.")
SEED = "brief-reading-pilot-2026-12-17"
MISSED = "N01,N02,N03,N06,N08,N09,N10,N11,N13,N14,N15"   # the N plants SR's rater A did not catch


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(BR / script), *args], capture_output=True, text=True, cwd=ROOT)


def inserted(old: str, new: str) -> list[tuple[int, list[str]]]:
    """[(line index in old, inserted lines)], asserting the change is insertions only."""
    a, b = old.split("\n"), new.split("\n")
    ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
    assert all(o[0] == "insert" for o in ops), ops
    return [(i1, b[j1:j2]) for _, i1, _, j1, j2 in ops]


def test_v2_is_the_current_brief_plus_one_paragraph():
    old = (SR / "referee-prompt.md").read_bytes()
    new = (BR / "referee-prompt-v2.md").read_bytes()
    assert sha(old) == SR_PROMPT_SHA256
    assert sha(new) == V2_SHA256
    ins = inserted(old.decode(), new.decode())
    lines = old.decode().split("\n")
    assert len(ins) == 1
    at, added = ins[0]
    assert (at, added) in ((50, [PARA, ""]), (49, ["", PARA]))   # the same insertion, however difflib aligns it
    # directly after the match-rule paragraph (its last line is line 49) and its blank line
    assert lines[48] == "supply a case or parameter value the statement leaves out." and lines[49] == ""
    assert new.decode().index(PARA) == old.decode().index("## What to trust")


@pytest.mark.parametrize("bundle", MAIN)
def test_v2_bundle_briefs_are_srs_plus_the_paragraph(bundle):
    old = (SR / "key" / "briefs" / f"{bundle}.md").read_text(encoding="utf-8")
    new = (BR / "briefs" / f"{bundle}-v2.md").read_text(encoding="utf-8")
    assert sha(old.encode()) == {b["id"]: b["brief_sha256"] for b in KEY["bundles"]}[bundle]
    assert len(inserted(old, new)) == 1
    assert new.count(PARA) == 1
    assert new.replace(PARA + "\n\n", "", 1) == old
    end = "\nsupply a case or parameter value the statement leaves out.\n\n"
    assert old.count(end) == 1 and new.index(PARA) == old.index(end) + len(end)


def test_prep_check():
    p = run("prep.py", "--check")
    assert p.returncode == 0, p.stdout + p.stderr


def test_run_order_and_spawn_lines_match_pilot_md():
    n = {b: 0 for b in MAIN}
    for it in KEY["items"]:
        if it["run"] == "main" and it["kind"] == "target" and it["atom"] == "N":
            n[it["bundle"]] += 1
    repeat = sorted(n, key=lambda b: (-n[b], b))[:2]
    assert repeat == ["r326891", "r976563"]
    runs = sorted([(b, "v2") for b in MAIN] + [(b, "current") for b in repeat],
                  key=lambda r: sha(f"{SEED}\n{r[0]}/{r[1]}".encode()))
    assert len(runs) == 11
    text = (BR / "PILOT.md").read_text(encoding="utf-8")
    block = text.split("<!-- RUN_BEGIN (written by prep.py; do not edit) -->")[1].split("<!-- RUN_END -->")[0]
    rows = re.findall(r"^\| (\d+) \| (r\d+) \| (v2|current) \| `([^`]+)` \| `([0-9a-f]{64})` \|$", block, re.M)
    assert [(b, a) for _, b, a, _, _ in rows] == runs
    for _, b, a, brief, s in rows:
        assert sha((ROOT / brief).read_bytes()) == s
    spawn = block.split("```")[1].strip().split("\n")
    want = []
    for b, a in runs:
        brief = f"research/next-paper/brief-reading/briefs/{b}-v2.md" if a == "v2" else \
            f"research/next-paper/seeded-referee/key/briefs/{b}.md"
        want.append("office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high "
                    f"--title 'Lean statement review' --output review.json --task-file {brief} "
                    f"--file ~/office-persist/brpilot/{b}/common --file ~/office-persist/brpilot/{b}/bundles "
                    f"--save-as research/next-paper/brief-reading/runs/{b}/{a}/review.json")
    assert spawn == want


def test_pilot_md_label_and_verdict_sentences():
    text = (BR / "PILOT.md").read_text(encoding="utf-8")
    assert text.split("\n")[2] == "**EXPLORATORY, UNBLINDED.**"
    flat = " ".join(text.split())
    p = subprocess.run([sys.executable, "-I", "-c",
                        "import sys, json; sys.path.insert(0, sys.argv[1]); import pilot_analyze as P; "
                        "print(json.dumps(P.SENTENCES))", str(BR)], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    sentences = json.loads(p.stdout)
    assert len(sentences) == 3
    for s in sentences.values():
        assert f'"{s.format(G="G", T="T", R="R", F="F")}"' in flat


# ---------------------------------------------------------------- the analysis on synthetic runs

def synth(tmp: Path, *args: str) -> Path:
    p = run("synthetic.py", "--out", str(tmp / "runs"), *args)
    assert p.returncode == 0, p.stderr
    return tmp / "runs"


def analyse(tmp: Path, runs: Path, *extra: str) -> subprocess.CompletedProcess:
    return run("pilot_analyze.py", "--runs", str(runs), "--out", str(tmp / "out"), *extra)


def result(tmp: Path, runs: Path) -> dict:
    p = analyse(tmp, runs, "--allow-synthetic")
    assert p.returncode == 0, p.stderr
    res = json.loads((tmp / "out" / "pilot.json").read_text(encoding="utf-8"))
    md = (tmp / "out" / "pilot.md").read_text(encoding="utf-8")
    assert "**EXPLORATORY, UNBLINDED.**" in md and "SYNTHETIC" in md and res["label"] == "EXPLORATORY, UNBLINDED."
    assert res["sentence"] in md and res["sentence"] in p.stdout
    return res


@pytest.mark.parametrize("args, outcome, G, F, R, T", [
    ((), "NOT WORTH BUILDING", 0, 0, 0, 4),
    (("--catch", MISSED), "WORTH BUILDING", 11, 0, 0, 4),
    (("--catch", "N01,N02,N03,N08"), "WORTH BUILDING", 4, 0, 0, 4),
    (("--catch", "N01,N02,N03,N08", "--flip", "N04,N05"), "INCONCLUSIVE", 4, 0, 2, 6),
    (("--catch", MISSED, "--flag-faithful", "2"), "INCONCLUSIVE", 11, 2, 0, 4),
    (("--catch", MISSED, "--flag-faithful", "3"), "NOT WORTH BUILDING", 11, 3, 0, 4),
], ids=["identity", "worth", "g4-r0", "g4-r2-raises-t", "f2", "f3"])
def test_outcomes(tmp_path, args, outcome, G, F, R, T):
    res = result(tmp_path, synth(tmp_path, *args))
    assert (res["outcome"], res["G"], res["F"], res["R"], res["T"]) == (outcome, G, F, R, T)
    main = res["v2_vs_current"]
    assert main["n_plants_caught"]["a"] == 4 and main["n_plants_caught"]["n"] == 15
    assert main["n_clusters_caught"]["a"] == 2 and main["n_clusters_caught"]["n"] == 13
    assert [main["faithful_flags"][s]["n"] for s in ("verified claim", "refuted, leading ¬", "other")] == [75, 25, 0]
    assert (main["fillers"]["O"]["n"], main["fillers"]["C"]["n"]) == (41, 34)


def test_half_caught_cluster_is_not_caught(tmp_path):
    res = result(tmp_path, synth(tmp_path, "--catch", "N14"))   # cl60: N07 already caught, now N14 too
    assert res["v2_vs_current"]["n_plants_caught"]["b"] == 5 and res["G"] == 1
    res = result(tmp_path, synth(tmp_path / "b", "--catch", "N13"))   # one-plant cluster cl61
    assert res["G"] == 1


@pytest.mark.parametrize("args, why", [
    (("--break", "r326891/v2"), "effort"),
    (("--drop", "r976563/current"), "missing"),
])
def test_invalid_or_missing_run_refused(tmp_path, args, why):
    p = analyse(tmp_path, synth(tmp_path, *args), "--allow-synthetic")
    assert p.returncode == 2 and why in p.stderr
    assert not (tmp_path / "out" / "pilot.json").exists()


def test_synthetic_refused_without_flag(tmp_path):
    p = analyse(tmp_path, synth(tmp_path))
    assert p.returncode == 2 and "synthetic" in p.stderr


def test_outside_read_needs_adjudication(tmp_path):
    runs = synth(tmp_path)
    audit = runs / "r602703" / "v2" / "review.audit.txt"
    t = audit.read_text(encoding="utf-8")
    audit.write_text(re.sub(r"; 0 touch a path outside", "; 1 touch a path outside", t, count=1), encoding="utf-8")
    p = analyse(tmp_path, runs, "--allow-synthetic")
    assert p.returncode == 2 and "ADJUDICATION" in p.stderr
    (audit.parent / "ADJUDICATION.md").write_text("FAILED\n", encoding="utf-8")
    assert analyse(tmp_path, runs, "--allow-synthetic").returncode == 2
    (audit.parent / "ADJUDICATION.md").write_text("VALID\nsynthetic test\n", encoding="utf-8")
    assert analyse(tmp_path, runs, "--allow-synthetic").returncode == 0


def test_network_call_refused(tmp_path):
    runs = synth(tmp_path)
    audit = runs / "r326891" / "current" / "review.audit.txt"
    t = audit.read_text(encoding="utf-8")
    audit.write_text(re.sub(r", 0 use the network", ", 1 use the network", t, count=1), encoding="utf-8")
    p = analyse(tmp_path, runs, "--allow-synthetic")
    assert p.returncode == 2 and "network" in p.stderr


def test_synthetic_never_written_in_the_repo():
    # runs/ holds the real runs once they are committed, so compare the tree instead of requiring it absent.
    def tree():
        d = BR / "runs"
        return {str(f.relative_to(d)): f.read_bytes() for f in sorted(d.rglob("*")) if f.is_file()} if d.exists() else None

    before = tree()
    p = run("synthetic.py", "--out", str(BR / "runs"))
    assert p.returncode == 2 and "never written inside the repository" in p.stderr
    assert tree() == before
