"""EC s4 run 14 (benchmark/ec_s4/run/run14.py) on our own toy keys and on the committed part (a) output.

Batch D itself is never used here: the D part runs only on toys14.json (benchmark/ec_s4/run/toys14/, built by
make_toys14.py with each key's expected result written before run14.py first ran on it). Tests that need the truth
step need Julia at ~/office-persist/julia/bin/julia and skip cleanly where it is absent (CI); the guard, sha, reader
and isolation tests and the report tests run everywhere.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EC = ROOT / "benchmark" / "ec_s4"
RUN = EC / "run"
SCRIPT = RUN / "run14.py"
TOYS = RUN / "toys14" / "toys14.json"
OUT13 = RUN / "out14_13"
POSTHOC13 = EC / "a3prime" / "out" / "posthoc13" / "SUMMARY.json"


def _load(name, path):
    """Load a module by path; sys.path is restored after (run14.py puts the reader directory on it)."""
    before = list(sys.path)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path[:] = before
    return mod


R = _load("run14_under_test", SCRIPT)
JULIA = Path.home() / "office-persist" / "julia" / "bin" / "julia"
needs_julia = pytest.mark.skipif(not JULIA.exists(), reason="no Julia binary (CI has none); the truth step needs it")


def run14(*args, script=SCRIPT, timeout=900):
    return subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True,
                          timeout=timeout, cwd=ROOT)


def toys() -> dict:
    return json.loads(TOYS.read_text())


def write_toys(path: Path, pkgs: list[str]) -> Path:
    d = toys()
    path.write_text(json.dumps({"packages": {p: d["packages"][p] for p in pkgs},
                                "keys": [k for k in d["keys"] if k["pkg"] in pkgs]}))
    return path


# ------------------------------------------------------------------------------------------------ fixed values

def test_toys_file_is_current():
    assert subprocess.run([sys.executable, str(RUN / "toys14" / "make_toys14.py"), "--check"]).returncode == 0


def test_timeout_and_pins_as_fixed():
    run13 = (RUN / "run13.py").read_text()
    assert re.search(r"^TIMEOUT_S = 20 \* 60 ", run13, re.M)
    assert R.TIMEOUT_S == 20 * 60
    assert R.D_SHA256 == "afb007252a6ab7e2b852d081ccf495b8c6dd511196c667d130b0a8f9c54fb836"
    sha_pin = (ROOT / "benchmark" / "prereg" / "20261210T180026Z-ec-s4-batch-d-sha-pin.md").read_text()
    assert R.D_SHA256 in sha_pin
    truth_pin = (ROOT / "benchmark" / "prereg" / "20261210T192817Z-ec-s4-batch-d-truth-script-pin-a-d4b.md").read_text()
    for rel, sha in R.TRUTH_SHA256.items():
        assert f"`{rel}` sha256 {sha}" in truth_pin
    for rel, sha in R.CODE_SHA256.items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == sha


# ------------------------------------------------------------------------------------------------ guard

def _copy_tree(dst: Path) -> Path:
    """The files run14.py reads, copied (no git) so a test can change one without touching the repo."""
    for rel in ("benchmark/ec_s4/reader", "benchmark/ec_s4/a3prime/reader", "benchmark/prereg"):
        shutil.copytree(ROOT / rel, dst / rel, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for rel in ("benchmark/ec_s4/run/run14.py", "benchmark/ec_s4/run/tripwire.py",
                "benchmark/ec_s4/a3prime/tripwire_a3.py", "benchmark/ec_s4/batch_d/truth_d.py",
                "benchmark/ec_s4/batch_d/truth_d.jl", "benchmark/ec_s4/review_r2/r2_truth.py",
                "benchmark/ec_s4/review_r2/r2_tree.py", "benchmark/ec_s4/keys/KEYS.json"):
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dst / rel)
    for p in EC.glob("ADDENDUM_READER*.md"):
        shutil.copy2(p, dst / "benchmark" / "ec_s4" / p.name)
    return dst / "benchmark" / "ec_s4" / "run" / "run14.py"


def _no_key_read(cp, out: Path, only: str):
    assert sorted(p.name for p in out.iterdir()) == [only], list(out.iterdir())
    assert "[D " not in cp.stdout and "PRIMARY]" not in cp.stdout


@pytest.mark.parametrize("target", ["benchmark/ec_s4/reader/ec_check.py",
                                    "benchmark/ec_s4/a3prime/reader/ec_pm.py",
                                    "benchmark/ec_s4/a3prime/tripwire_a3.py"])
def test_modified_reader_or_tripwire_refuses_before_any_key(tmp_path, target):
    script = _copy_tree(tmp_path / "repo")
    out = tmp_path / "out"
    # control: the unmodified copy passes the guard and stops at the next step (toy file, no --toy: D void)
    cp = run14("--batch-d", TOYS, "--out", out, script=script)
    assert cp.returncode == 4, cp.stdout + cp.stderr
    _no_key_read(cp, out, "D_VOID.txt")
    shutil.rmtree(out)
    with open(tmp_path / "repo" / target, "a") as f:
        f.write("\n# changed\n")
    cp = run14("--batch-d", TOYS, "--toy", "--out", out, script=script)
    assert cp.returncode == 2, cp.stdout + cp.stderr
    _no_key_read(cp, out, "GUARD_FAILED.txt")
    assert "TOY" in (out / "GUARD_FAILED.txt").read_text()


# ------------------------------------------------------------------------------------------------ sha pin

def test_wrong_sha_without_toy_refuses(tmp_path):
    assert hashlib.sha256(TOYS.read_bytes()).hexdigest() != R.D_SHA256
    out = tmp_path / "out"
    cp = run14("--batch-d", TOYS, "--out", out)
    assert cp.returncode == 4, cp.stdout + cp.stderr
    _no_key_read(cp, out, "D_VOID.txt")
    assert "D is void" in (out / "D_VOID.txt").read_text()


def test_toy_may_not_write_to_the_real_out_dir_or_mix_with_known():
    assert run14("--batch-d", TOYS, "--toy", "--out", R.OUT_D).returncode == 5
    assert run14("--batch-d", TOYS, "--toy", "--known").returncode == 5
    assert run14("--batch-d", TOYS, "--reader-only").returncode == 5


def test_load_batch_d_rejects_bad_shapes(tmp_path):
    bad = [{"packages": {"../x": {"src/a.jl": ""}}, "keys": [{}]},
           {"packages": {"P": {"/etc/a.jl": ""}}, "keys": [{}]},
           {"packages": {"P": {"src/../../a.jl": ""}}, "keys": [{}]},
           {"packages": {"P": {"src/a.jl": ""}}, "keys": [{"pkg": "P"}]},
           {"packages": {"P": {"src/a.jl": ""}}, "keys": []}]
    for i, d in enumerate(bad):
        p = tmp_path / f"{i}.json"
        p.write_text(json.dumps(d))
        with pytest.raises(R.Refused):
            R.load_batch_d(p, toy=True)
    with pytest.raises(R.DVoid):
        R.load_batch_d(TOYS, toy=False)
    data, sha = R.load_batch_d(TOYS, toy=True)
    assert sha == hashlib.sha256(TOYS.read_bytes()).hexdigest() and len(data["keys"]) == 8


# ------------------------------------------------------------------------------------------------ reader + tripwire

def _reader_only(path: Path, out: Path) -> dict:
    cp = run14("--batch-d", path, "--toy", "--reader-only", "--out", out)
    assert cp.returncode == 0, cp.stdout + cp.stderr
    rep = json.loads((out / "READER_ONLY.json").read_text())
    return {r["key"]: r for r in rep["rows"]}


def test_reader_verdicts_on_the_toys_as_expected(tmp_path):
    rows = _reader_only(TOYS, tmp_path / "out")
    for k in toys()["keys"]:
        r = rows[f"{k['pkg']}:{k['name']}"]
        for rd in ("PRIMARY", "S"):
            assert r["readings"][rd]["verdict"] == k["expect"][rd], (k["pkg"], rd, r["readings"][rd])
            assert r["readings"][rd]["reason_code"] == k["expect"][f"{rd}_code"], (k["pkg"], rd)
    assert "macro:muladd" in rows["T14BurgersMuladd:flux_ec"]["readings"]["S"]["tags"]
    # the per-package tripwire caught F's overload; no other package fired
    tw = json.loads((tmp_path / "out" / "tripwire_a3.json").read_text())["packages"]
    assert [p for p, t in tw.items() if t["fired"]] == ["T14EulerLogOverload"]
    assert tw["T14EulerLogOverload"]["remaining"][0]["name"] == "log"
    assert all("TOY" in p.read_text() for p in (tmp_path / "out").iterdir())


def test_isolation_overload_in_one_package_does_not_touch_another(tmp_path):
    alone = _reader_only(write_toys(tmp_path / "e.json", ["T14EulerChandra"]), tmp_path / "o1")
    both = _reader_only(write_toys(tmp_path / "ef.json", ["T14EulerChandra", "T14EulerLogOverload"]), tmp_path / "o2")
    e = "T14EulerChandra:flux_chandrashekar"
    for rd in ("PRIMARY", "S"):
        assert alone[e]["readings"][rd]["verdict"] == both[e]["readings"][rd]["verdict"] == "VERIFIED"
        assert both["T14EulerLogOverload:flux_chandrashekar"]["readings"][rd]["reason_code"] == \
            "package-level overload"
    # control: the same overload file inside E's own package does make E UNKNOWN
    d = toys()
    pkg = dict(d["packages"]["T14EulerChandra"])
    pkg["src/auxiliary/math.jl"] = d["packages"]["T14EulerLogOverload"]["src/auxiliary/math.jl"]
    p = tmp_path / "shared.json"
    p.write_text(json.dumps({"packages": {"T14EulerChandra": pkg},
                             "keys": [k for k in d["keys"] if k["pkg"] == "T14EulerChandra"]}))
    shared = _reader_only(p, tmp_path / "o3")
    for rd in ("PRIMARY", "S"):
        assert shared[e]["readings"][rd]["reason_code"] == "package-level overload"


# ------------------------------------------------------------------------------------------------ full toy run

@pytest.fixture(scope="module")
def toy_run(tmp_path_factory):
    if not JULIA.exists():
        pytest.skip("no Julia binary (CI has none); the truth step needs it")
    out = tmp_path_factory.mktemp("run14toy") / "out"
    cp = run14("--batch-d", TOYS, "--toy", "--out", out, timeout=1800)
    assert cp.returncode == 0, cp.stdout + cp.stderr
    return out, json.loads((out / "SUMMARY.json").read_text())


@needs_julia
def test_toy_d_expected_vs_got(toy_run):
    _, rep = toy_run
    rows = {r["key"]: r for r in rep["rows"]}
    assert len(rows) == 8
    for k in toys()["keys"]:
        r, e = rows[f"{k['pkg']}:{k['name']}"], k["expect"]
        assert (r["truth"], r["reasons"]) == (e["truth"], e["reasons"]), k["pkg"]
        for rd in ("PRIMARY", "S"):
            assert (r[rd]["verdict"], r[rd]["reason_code"]) == (e[rd], e[f"{rd}_code"]), (k["pkg"], rd)
    assert rep["power"]["all keys"]["underpowered"] and rep["power"]["own_idiom keys"]["underpowered"]
    assert rep["misses"]["PRIMARY"]["false_VERIFIED"] == rep["misses"]["S"]["false_VERIFIED"] == []
    assert rep["disagreements"]["keys"] == ["T14BurgersMislabel:flux_ec"]


@needs_julia
def test_toy_every_output_labelled_toy(toy_run):
    out, rep = toy_run
    assert rep["toy"] is True and rep["sha_pin_checked"] is False
    files = list(out.iterdir())
    assert len(files) == 8 * 2 + 4          # per key per reading, tripwire_a3, TRUTH, SUMMARY.json, SUMMARY.md
    for p in files:
        assert "TOY" in p.read_text(), p.name
    md = (out / "SUMMARY.md").read_text()
    assert all(h.startswith("# TOY") or h.startswith("## TOY") for h in md.splitlines() if h.startswith("#"))


# ------------------------------------------------------------------------------------------------ report (pure)

def _fake(n_ec: int, n_not: int, n_excl: int, own: int = 0):
    """Synthetic truth rows and reader records: n_ec counted EC (VERIFIED), n_not counted not EC (REFUTED), n_excl
    excluded (Float64 mismatch), the first `own` keys own_idiom."""
    T = R.load_truth()
    rows, recs = [], []
    kinds = [("EC", "EC", [])] * n_ec + [("not EC", "not EC", [])] * n_not + \
            [("EC", "excluded", [T.R_F64])] * n_excl
    for i, (intended, truth, reasons) in enumerate(kinds, 1):
        key = f"P{i}:f"
        rows.append({"key": key, "intended": intended, "check": intended, "truth": truth, "reasons": reasons,
                     "own_idiom": i <= own, "usable": 24, "skipped": 0, "undefined": 0,
                     "old_reading": {"truth": truth, "reasons": reasons}})
        v = "VERIFIED" if intended == "EC" else "REFUTED"
        recs.append({"n": i, "key": key, "system": "burgers", "direction": "orientation", "intended": intended,
                     "own_idiom": i <= own, "idioms": [],
                     "readings": {rd: {"verdict": v, "reason": None, "reason_code": None, "tags": []}
                                  for rd in ("PRIMARY", "S")}})
    tr = {"rows": rows, "summary": T.summary(rows), "summary_old_reading": T.summary(rows), "rule": "D4",
          "julia_version": ["1.10.14"]}
    meta = {"worktree_head": "x", "run14_sha256": "r", "reader_tree": "t", "guard_pin": "g", "batch_d_sha256": "s"}
    rep = R.d_report(recs, tr, False, meta)
    return rep, R.d_markdown(rep)


SCORE = re.compile(r"(accuracy|brier|log score)[^.\n]*?[:=]\s*[0-9]", re.I)


@pytest.mark.parametrize("shape,under", [((5, 8, 0), True), ((8, 5, 0), True), ((6, 6, 0), False),
                                         ((7, 7, 8), True), ((7, 7, 7), False)])
def test_power_bar(shape, under):
    rep, md = _fake(*shape)
    pw = rep["power"]["all keys"]
    assert pw["underpowered"] is under and pw["headline_scores_allowed"] is (not under)
    line = next(ln for ln in md.splitlines() if ln.startswith("- all keys:"))
    assert (R.UNDERPOWERED_TEXT in line) is under
    counts_all = md.split("Counts, truth (A-D4) x counted verdict, all keys")[1].split("\n## ")[0]
    assert (R.UNDERPOWERED_TEXT in counts_all) is under
    assert not SCORE.search(md) and not SCORE.search(json.dumps(rep))


def test_own_idiom_row_has_its_own_power_bar():
    rep, md = _fake(6, 6, 0, own=7)        # own_idiom: 6 EC, 1 not EC
    assert not rep["power"]["all keys"]["underpowered"]
    assert rep["power"]["own_idiom keys"]["underpowered"]
    own = md.split("Counts, truth (A-D4) x counted verdict, own_idiom keys")[1].split("\n## ")[0]
    assert R.UNDERPOWERED_TEXT in own


def test_every_d_count_carries_the_d5_label_and_the_gap():
    rep, md = _fake(6, 6, 2, own=3)
    assert "near-diagonal formula-switch bugs" in R.D_CAPTION and R.D5 in R.D_CAPTION
    sections = md.split("\n## ")[1:]
    assert sections
    for s in sections:
        assert s.splitlines()[2] == f"_{R.D_CAPTION}_", s.splitlines()[0]
    count_lines = [ln for ln in md.splitlines()
                   if re.match(r"- (PRIMARY|S): false VERIFIED|- Label/check|- (all|own_idiom) keys:|Distinct excluded"
                               r"|(PRIMARY|S) \[", ln)]
    assert len(count_lines) == 2 + 1 + 2 + 2 + 3 * 2
    for ln in count_lines:
        assert ln.endswith(R.D_TAG) or ln.endswith(R.D_TAG + "."), ln
    for v in [rep["misses"], rep["disagreements"], rep["exclusions"], *rep["counts"].values(),
              rep["counts_old_reading"], *rep["power"].values()]:
        assert v["label"] == R.D_CAPTION
    # the false VERIFIED / REFUTED lines come before every other count
    assert md.index("False VERIFIED and false REFUTED") < min(md.index("## Power bar"), md.index("## Counts"))


# ------------------------------------------------------------------------------------------------ part (a), committed

def test_known_13_output_matches_a3prime_posthoc():
    s = json.loads((OUT13 / "SUMMARY.json").read_text())
    ph = json.loads(POSTHOC13.read_text())
    assert s["label"] == "post hoc on known keys" and s["reader_tree"] == "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"
    assert s["counts"]["PRIMARY"] == {"VERIFIED": 0, "REFUTED": 0, "UNKNOWN": 13}
    assert s["counts"]["S"] == {"VERIFIED": 13, "REFUTED": 0, "UNKNOWN": 0}
    got = [(r["key_id"], r["reading"], r["verdict"], r["reason_code"], r["tags"]) for r in s["runs"]]
    want = [(r["key_id"], r["reading"], r["verdict"], r["reason_code"], r["tags"]) for r in ph["runs"]]
    assert got == want
    assert [r["verdict_text"] for r in s["runs"]] == [r["verdict_text"] for r in ph["runs"]]
    assert s["tripwire_a3"]["fired"] is False
    # the committed output is from this run14.py (pinned in its prereg entry)
    assert s["run14_sha256"] == hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
    md = (OUT13 / "SUMMARY.md").read_text()
    for ln in md.splitlines():
        if ln.startswith("|") and not ln.startswith("|---"):
            assert "post hoc on known keys" in ln or ln.startswith("| reading") or ln.startswith("| # ") or \
                ln.startswith("| file"), ln
        if ln.startswith("#") or ln.startswith("- "):
            assert "post hoc" in ln.lower(), ln
    for p in OUT13.glob("*.json"):
        assert "post hoc on known keys" in p.read_text(), p.name
