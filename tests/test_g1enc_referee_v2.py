"""The v2 G1-enc referee bundles (research/next-paper/g1enc-referee): blinding scan, bundle design, scoring.

No Lean and no sympy here: mutate.py --check (which re-derives the mutants) needs sympy and is run by hand.
"""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research" / "next-paper" / "g1enc-referee"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def key():
    return json.loads((HERE / "mutants" / "key.json").read_text())


def test_build_v2_check_passes():
    r = subprocess.run([sys.executable, str(HERE / "build_v2.py"), "--check"], capture_output=True, text=True,
                       cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "0 forbidden hits" in r.stdout


def test_design(key):
    rows = key["rows"]
    bundles = key["design"]["bundles"]
    assert bundles == ["b0", "b1", "b2", "b3", "b4"]
    tags = sorted(r["tag"] for r in rows if r["bundle"] == "b0")
    assert len(tags) == 24
    for b in bundles:
        assert sorted(r["tag"] for r in rows if r["bundle"] == b) == tags
    assert not any(r["mutated"] for r in rows if r["bundle"] == "b0")
    m = key["mutants"]
    assert len(m) == 28
    for b in bundles[1:]:
        assert sum(1 for x in m if x["bundle"] == b) == 7
    for cl in ("hyp", "claim"):
        assert sum(1 for x in m if x["class"] == cl) >= 10
    for op in "abcdefghi":
        assert sum(1 for x in m if x["operator"] == op) >= 2, op
    per_unit = {}
    for x in m:
        per_unit[x["tag"]] = per_unit.get(x["tag"], 0) + 1
    assert max(per_unit.values()) <= 2
    hyp_ops = {(x["operator"], x["variant"]) for x in m if x["class"] == "hyp"}
    assert hyp_ops <= {("h", "narrow"), ("i", "add")}


def test_files_txt_blind(key):
    for b in key["design"]["bundles"]:
        lines = (HERE / "v2" / "bundles" / b / "files.txt").read_text().split()
        assert len(lines) == len(set(lines))
        assert all(l.startswith("research/next-paper/g1enc-referee/v2/common/")
                   or l.startswith(f"research/next-paper/g1enc-referee/v2/bundles/{b}/statements/") for l in lines)
        assert sum(1 for l in lines if "/statements/" in l) == 24
        assert not any("mutants" in l or "key" in l.rsplit("/", 1)[-1] for l in lines)
        for l in lines:
            assert (ROOT / l).is_file(), l


def test_strip_keeps_lines_and_definitions():
    B = _load("g1enc_build_v2_t", HERE / "build_v2.py")
    src = ("/-! doc\n with lines -/\n-- c\ndef f (x : ℕ) : ℕ := x + 1 -- tail\n\n"
           "/-- doc -/\ntheorem t (h' : 1 = 1) : f 0 = 1 := by\n  simp [f]\n\n"
           "theorem u : ∀ n : ℕ, f n = n + 1\n  | 0 => rfl\n  | n + 1 => rfl\n\ndef s := \"-- not a comment\"\n")
    a = B.strip_comments(src)
    assert a.count("\n") == src.count("\n")
    assert "doc" not in a and "-- c" not in a and "\"-- not a comment\"" in a
    b, k = B.strip_proofs(a)
    assert k == 2 and b.count("\n") == a.count("\n")
    assert "def f (x : ℕ) : ℕ := x + 1" in b
    assert "theorem t (h' : 1 = 1) : f 0 = 1 := by sorry" in b
    assert "theorem u : ∀ n : ℕ, f n = n + 1 := by sorry" in b and "| 0 => rfl" not in b


def test_redact_spec():
    B = _load("g1enc_build_v2_t2", HERE / "build_v2.py")
    raw = b'{"kind": "k", "claims": [{"claim": "c", "true": false, "expect": "X", "why": "y", "p": 1}], "z": 2}'
    out = json.loads(B.redact_spec(raw))
    assert out == {"kind": "k", "claims": [{"claim": "c", "p": 1}], "z": 2}
    assert list(out) == ["kind", "claims", "z"]


def _review(verdicts):
    return {"units": [{"tag": t, "verdict": v} for t, v in verdicts.items()], "overall_notes": []}


def test_score_synthetic(key, tmp_path):
    S = _load("g1enc_score_t", HERE / "score.py")
    rows = key["rows"]
    d = tmp_path / "codex"
    d.mkdir()
    b0_tags = [r["tag"] for r in rows if r["bundle"] == "b0"]
    alarms = set(b0_tags[:2])
    want = {"mm": 0, "mu": 0}
    for b in ["b0", "b1", "b2", "b3"]:                  # b4 has no review: a failed run
        v = {}
        first_hyp = True
        for r in rows:
            if r["bundle"] != b:
                continue
            if not r["mutated"]:
                v[r["tag"]] = "mismatch" if (b == "b0" and r["tag"] in alarms) else "match"
            elif r["class"] == "claim":
                v[r["tag"]] = "mismatch"
                want["mm"] += 1
            elif first_hyp:
                v[r["tag"]] = "unclear"
                want["mu"] += 1
                first_hyp = False
            else:
                v[r["tag"]] = "match"
        if b == "b3":                                   # one unmutated unit missing from one review
            v.pop(next(r["tag"] for r in rows if r["bundle"] == "b3" and not r["mutated"]))
        (d / f"{b}.json").write_text(json.dumps(_review(v)))
    got = S.load_reviews(d, key["design"]["bundles"])
    assert got["b4"] is None
    s = S.score(key, got, second=got)
    pm, po = s["pooled"]["mutants"], s["pooled"]["originals"]
    n_mut = sum(1 for r in rows if r["mutated"] and r["bundle"] != "b4")
    assert pm["n"] == n_mut == 21
    assert pm["mismatch"] == want["mm"] and pm["unclear"] == want["mu"] == 3
    k, lo, hi = pm["catch_unclear_as_miss"]
    assert k == pytest.approx(want["mm"] / 21) and lo < k < hi
    assert pm["catch_unclear_as_catch"][0] == pytest.approx((want["mm"] + 3) / 21)
    assert po["n"] == 24 + 3 * 17 and po["mismatch"] == 2
    assert po["missing"] == 1 and po["match"] == po["n"] - 3
    assert s["originals_b0"]["false_alarm_unclear_as_no_alarm"][0] == pytest.approx(2 / 24)
    assert s["kappa"]["three_way"]["kappa"] == pytest.approx(1.0)
    p, lo, hi = S.wilson(20, 28)
    assert (round(lo, 3), round(hi, 3)) == (0.529, 0.847)
    assert "pooled mutants" in S.report(s)
