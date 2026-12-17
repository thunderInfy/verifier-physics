"""The confirmatory brief-reading study's commit 1 (research/next-paper/brief-confirm/: PREREG.md, generate.py,
analyze.py, synthetic.py, power.py).

No referee session is read or launched and no Lean runs. The plan is built once (a subprocess writes the planned key,
the briefs, the item texts and a staged copy to a temporary directory); the analysis is driven by synthetic.py's runs,
written to a temporary directory and marked synthetic. Every script runs as a subprocess, so no study module enters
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
BC = ROOT / "research" / "next-paper" / "brief-confirm"
SR = ROOT / "research" / "next-paper" / "seeded-referee"
SR_PROMPT_SHA256 = "6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516"
V2_SHA256 = "446d3e165a06c976880240b91bce692c4d0caf9ebc50c062eae92e9af5ee8d76"
PARA = ("**False statements.** The writer was told to state each claim as the checker decided it, so where a claim is "
        "false the statement must say that it fails. A statement that is false does not match, even if it implies the "
        "kind's meaning or that the claim fails.")
END = "\nsupply a case or parameter value the statement leaves out.\n\n"
ROLE = re.compile(r"pre-?fix|target|decoy|plant|filler|neg|faithful|mutant|broken|refuted|verified", re.I)
HAND = ["¬ (∀ x : ℝ, 0 ≤ x → 0 ≤ x ^ 2)", "∀ x : ℝ, ¬ (x < x)", "¬ (∀ x : ℝ, ¬ (x < x))"]

PLAN = r'''
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import generate as G
out = Path(sys.argv[2])
p = G.plan()
(out / "key.json").write_bytes(G.dump(G.key_of(p)))
(out / "briefs.json").write_text(json.dumps({b: {a: p["briefs"][b][a].decode() for a in G.ARMS} for b in p["bundles"]}))
(out / "texts.json").write_text(json.dumps({i["item_id"]: i["statement"] for i in p["items"]}))
G.stage(p, out / "stage")
refusals = {}
for name in ("plant", "fillers", "neg-forms", str(G.ROOT / "scratch")):
    try:
        G.stage(p, out / name)
        refusals[name] = None
    except G.Stop as e:
        refusals[name] = str(e)
hand = {}
for t in json.loads(sys.argv[3]):
    plant, site, why = G.n_plant(t)
    hand[t] = [plant.planted if plant else None, why]
(out / "misc.json").write_text(json.dumps({"refusals": refusals, "hand": hand,
                                           "spawn": [G.spawn_line(*r) for r in G.runs(p["bundles"])]}))
'''


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", "-B",str(BC / script), *args], capture_output=True, text=True, cwd=ROOT)


@pytest.fixture(scope="module")
def plan(tmp_path_factory) -> dict:
    out = tmp_path_factory.mktemp("bc")
    p = subprocess.run([sys.executable, "-I", "-B","-c", PLAN, str(BC), str(out), json.dumps(HAND)], capture_output=True,
                       text=True, cwd=ROOT)
    assert p.returncode == 0, p.stderr
    rd = lambda n: json.loads((out / n).read_text(encoding="utf-8"))  # noqa: E731
    return {"dir": out, "key": rd("key.json"), "briefs": rd("briefs.json"), "texts": rd("texts.json"),
            **rd("misc.json")}


@pytest.fixture(scope="module")
def dry() -> str:
    a, b = run("generate.py", "--dry"), run("generate.py", "--dry")
    assert a.returncode == 0 and b.returncode == 0, a.stderr + b.stderr
    assert a.stdout == b.stdout
    return a.stdout


# ---------------------------------------------------------------- generate.py

def test_dry_is_deterministic_and_is_population_dry_md(dry):
    assert dry == (BC / "POPULATION_DRY.md").read_text(encoding="utf-8")


def test_dry_counts_every_exclusion(dry):
    n = int(re.search(r"^(\d+) bases \(mutant scheme, refuted claim\)", dry, re.M).group(1))
    block = dry.split("| exclusion | bases |\n|---|---:|\n")[1].split("\n\n")[0].split("\n")
    rows = [re.fullmatch(r"\| (.+) \| (\d+) \|", ln) for ln in block]
    assert all(rows) and rows[-1].group(1) == "**kept**"
    assert sum(int(r.group(2)) for r in rows[:-1]) + int(rows[-1].group(2)) == n
    assert {r.group(1) for r in rows[:-1]} >= {"kind not covered"}


def test_certify_is_commit_2():
    p = run("generate.py", "--certify")
    assert p.returncode != 0 and "NotImplementedError" in p.stderr and "commit 2" in p.stderr


def test_briefs_differ_only_by_the_paragraph(plan):
    key = plan["key"]
    assert key["brief_sha256"] == {"seeded_prompt": SR_PROMPT_SHA256, "v2_prompt": V2_SHA256}
    assert set(plan["briefs"]) == {b["id"] for b in key["bundles"]}
    for b in key["bundles"]:
        cur, v2 = plan["briefs"][b["id"]]["current"], plan["briefs"][b["id"]]["v2"]
        assert b["brief_sha256"] == {"current": sha(cur.encode()), "v2": sha(v2.encode())}
        assert cur.count(END) == 1 and PARA not in cur and v2.count(PARA) == 1
        assert v2.index(PARA) == cur.index(END) + len(END)
        assert v2.replace(PARA + "\n\n", "", 1) == cur
        ops = [o for o in difflib.SequenceMatcher(None, cur, v2, autojunk=False).get_opcodes() if o[0] != "equal"]
        assert [o[0] for o in ops] == ["insert"] and len(v2) - len(cur) == len(PARA) + 2


def test_n_rule_drops_only_the_leading_negation(plan):
    texts = plan["texts"]
    ns = [i for i in plan["key"]["items"] if i["stratum"] == "N"]
    assert ns
    for it in ns:
        assert it["rule"] == "N-drop-neg" and it["leading_neg"] is False
        n, f = texts[it["item_id"]], texts["F/" + it["base"]]
        assert f.startswith("¬ (") and f.endswith(")")
        assert n == f[len("¬ ("):-1]
        assert f.count("¬") - n.count("¬") == 1
        sm = difflib.SequenceMatcher(None, f, n, autojunk=False)
        gone = "".join(f[i1:i2] for op, i1, i2, _, _ in sm.get_opcodes() if op != "equal")
        assert set(gone) <= set("¬() ") and not any(op in ("insert", "replace") for op, *_ in sm.get_opcodes())
    assert plan["hand"] == {HAND[0]: [HAND[0][3:-1], None], HAND[1]: [None, "no N-drop-neg plant"],
                            HAND[2]: [HAND[2][3:-1], None]}


def test_two_forms_of_a_base_never_share_a_bundle(plan):
    key = plan["key"]
    items = key["items"]
    by_base = {}
    for it in items:
        if it["base"]:
            by_base.setdefault(it["base"], {})[it["stratum"]] = it["bundle"]
    assert by_base and all(set(v) == {"N", "faithful-neg"} for v in by_base.values())
    assert all(v["N"] != v["faithful-neg"] for v in by_base.values())
    for b in key["bundles"]:
        its = [i for i in items if i["bundle"] == b["id"]]
        assert len({i["scheme"] for i in its}) == len(its) == b["n"]
    assert sum(i["stratum"] == "filler" for i in items) == 3 * len(by_base)
    assert len(plan["spawn"]) == len(key["bundles"]) * 2 * 3


def test_staged_paths_name_no_role(plan):
    stage = plan["dir"] / "stage"
    files = [f.relative_to(stage).as_posix() for f in stage.rglob("*") if f.is_file()]
    assert files
    leaks = [f for f in files if ROLE.search(f)]
    assert not leaks, leaks
    ids = {i["item_id"].split("/", 1)[1] for i in plan["key"]["items"]}
    assert not [f for f in files for i in ids if i in f]
    assert {f.split("/", 1)[0] for f in files} == {b["id"] for b in plan["key"]["bundles"]}
    r = plan["refusals"]
    assert all(r[k] and "names a bundle id or a role" in r[k] for k in ("plant", "fillers", "neg-forms"))
    assert "inside the repository" in r[str(ROOT / "scratch")]


def test_spawn_block_in_population_dry(plan, dry):
    block = dry.split("## Run order (sha256 rank) and spawn block")[1].split("```")[1].strip().split("\n")
    assert block == plan["spawn"]
    for ln in block:
        assert ln.startswith("office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high "
                             "--title 'Lean statement review' --output review.json ")
        assert not ROLE.search(ln.split("--task-file")[1])


# ---------------------------------------------------------------- analyze.py on synthetic runs

def synth(plan, tmp: Path, *args: str) -> Path:
    p = run("synthetic.py", "--key", str(plan["dir"] / "key.json"), "--out", str(tmp / "runs"), *args)
    assert p.returncode == 0, p.stderr
    return tmp / "runs"


def analyse(plan, tmp: Path, runs: Path, *extra: str, key: Path | None = None) -> subprocess.CompletedProcess:
    return run("analyze.py", "--key", str(key or plan["dir"] / "key.json"), "--runs", str(runs), "--out",
               str(tmp / "out"), *extra)


ZERO = "N_current=0,N_v2=0,neg_current=0,neg_v2=0,filler_current=0,filler_v2=0"


@pytest.mark.parametrize("rates, outcome", [
    ("N_v2=1", "both"),
    ("N_v2=1,neg_v2=1", "p1-only"),
    ("", "p2-only"),
    ("neg_v2=1", "neither"),
])
def test_p1_p2_on_hand_made_rates(plan, tmp_path, rates, outcome):
    """All-or-nothing rates make every number exact: v2 catches every N plant (or none, like the current brief) and
    flags every faithful negated item (or none)."""
    runs = synth(plan, tmp_path, "--rates", ",".join(filter(None, [ZERO, rates])))
    p = analyse(plan, tmp_path, runs, "--allow-synthetic")
    assert p.returncode == 0, p.stderr
    res = json.loads((tmp_path / "out" / "result.json").read_text(encoding="utf-8"))
    md = (tmp_path / "out" / "result.md").read_text(encoding="utf-8")
    b = len(plan["key"]["bundles"])
    n_neg = sum(i["stratum"] == "faithful-neg" for i in plan["key"]["items"])
    assert res["outcome"] == outcome and "SYNTHETIC" in md and res["sentence"] in md
    if "N_v2=1" in rates:
        assert (res["p1"]["pos"], res["p1"]["n"], res["p1"]["ties"]) == (b, b, 0)
        assert res["p1"]["p"] == pytest.approx(0.5 ** b) and all(r["d1"] == 1 for r in res["bundles"])
    else:
        assert (res["p1"]["pos"], res["p1"]["n"], res["p1"]["ties"], res["p1"]["p"]) == (0, 0, b, 1.0)
    assert res["p2"]["method"] == plan["key"]["p2_method"] == "cp-runs"
    if "neg_v2=1" in rates:
        assert res["p2"]["upper_bound"] == 1.0 and res["p2"]["v2_items_flagged_in_any_run"] == n_neg
    else:
        assert res["p2"]["upper_bound"] == pytest.approx(1 - 0.025 ** (1 / (3 * n_neg)), abs=1e-9)
    assert res["sentence"].startswith({"both": "BOTH:", "p1-only": "P1 ONLY:", "p2-only": "P2 ONLY:",
                                       "neither": "NEITHER:"}[outcome])


def test_endpoint_functions_on_a_tiny_case():
    code = ("import sys, json; sys.path.insert(0, sys.argv[1]); import analyze as A; print(json.dumps(["
            "A.sign_test([0.5, 0, -0.1, 0.2]), A.sign_test([0.1] * 6), A.p2_bound('t', [0.0, 0.1, 0.2], 0, 0, 0, 0), "
            "A.p2_bound('cp-runs', [], 0, 66, 0, 0), A.p2_bound('cp-any', [], 0, 0, 1, 10)]))")
    p = subprocess.run([sys.executable, "-I", "-B","-c", code, str(BC)], capture_output=True, text=True, cwd=ROOT)
    assert p.returncode == 0, p.stderr
    s1, s2, t, cpr, cpa = json.loads(p.stdout)
    assert s1 == {"pos": 2, "neg": 1, "n": 3, "ties": 1, "p": 0.5}
    assert s2["p"] == 1 / 64 and s2["p"] <= 0.025
    assert t == pytest.approx(0.1 + 4.302653 * 0.1 / 3 ** 0.5, abs=1e-5)
    assert cpr == pytest.approx(1 - 0.025 ** (1 / 66), abs=1e-9)
    assert cpa == pytest.approx(0.44502, abs=1e-4)


@pytest.mark.parametrize("args, why", [(("--drop", "{b}/v2/2"), "missing"), (("--break", "{b}/current/1"), "effort")])
def test_missing_or_invalid_run_refused(plan, tmp_path, args, why):
    b = plan["key"]["bundles"][0]["id"]
    p = analyse(plan, tmp_path, synth(plan, tmp_path, args[0], args[1].format(b=b)), "--allow-synthetic")
    assert p.returncode == 2 and why in p.stderr
    assert not (tmp_path / "out" / "result.json").exists()


def test_synthetic_manifest_refused_outside_test_mode(plan, tmp_path):
    runs = synth(plan, tmp_path)
    k = tmp_path / "k"
    k.mkdir()
    raw = (plan["dir"] / "key.json").read_bytes()
    (k / "key.json").write_bytes(raw)
    p = analyse(plan, tmp_path, runs, key=k / "key.json")
    assert p.returncode == 2 and "SHA256SUMS" in p.stderr
    (k / "SHA256SUMS").write_text(f"{sha(raw)}  key.json\n")
    p = analyse(plan, tmp_path, runs, key=k / "key.json")
    assert p.returncode == 2 and "the manifest is synthetic" in p.stderr
    assert not (tmp_path / "out" / "result.json").exists()


def test_missing_key_refused(tmp_path):
    p = run("analyze.py", "--key", str(tmp_path / "key.json"), "--runs", str(tmp_path), "--out", str(tmp_path / "o"))
    assert p.returncode == 2 and "missing" in p.stderr


def test_synthetic_never_written_in_the_repo(plan):
    p = run("synthetic.py", "--key", str(plan["dir"] / "key.json"), "--out", str(BC / "runs"))
    assert p.returncode != 0 and "never written inside the repository" in p.stderr
    assert not (BC / "runs").exists()


# ---------------------------------------------------------------- PREREG.md

def test_prereg_first_line_and_verdict_sentences():
    text = (BC / "PREREG.md").read_text(encoding="utf-8")
    first = next(ln for ln in text.split("\n")[1:] if ln.strip())
    assert "v2 asks the referee to judge truth" in first and "says nothing about SR's results" in first
    flat = " ".join(text.split())
    code = "import sys, json; sys.path.insert(0, sys.argv[1]); import analyze as A; print(json.dumps(A.VERDICTS))"
    p = subprocess.run([sys.executable, "-I", "-B","-c", code, str(BC)], capture_output=True, text=True, cwd=ROOT)
    assert p.returncode == 0, p.stderr
    verdicts = json.loads(p.stdout)
    assert set(verdicts) == {"both", "p1-only", "p2-only", "neither"}
    for s in verdicts.values():
        assert s in flat, s[:40]
