"""The seeded referee's analysis script (research/next-paper/seeded-referee/analysis/analyze.py; PREREG.md sections
12, 14 and 16; the readings in analysis/ANALYSIS.md).

Every input here is synthetic: reviews built only from key/key.json, scored by scoring/score_items.py, then analysed.
No referee, rater or B1 output is read. The scripts run as subprocesses, and the pure functions through a small
subprocess helper, so no study module enters this process's sys.modules.
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SR = ROOT / "research" / "next-paper" / "seeded-referee"
SC = SR / "scoring"
AN = SR / "analysis"
KEY = json.loads((SR / "key" / "key.json").read_text(encoding="utf-8"))
PILOT = [b["id"] for b in KEY["bundles"] if b["run"] == "pilot"]
MAIN = [b["id"] for b in KEY["bundles"] if b["run"] == "main"]
MAIN_T = [it for it in KEY["items"] if it["run"] == "main" and it["kind"] == "target"]
MAIN_F = [it for it in KEY["items"] if it["run"] == "main" and it["kind"] == "faithful"]
S2 = [it for it in MAIN_T if "S2" in it["strata"]]
B_TEST = 1000


def items(bundle: str) -> list[dict]:
    return [it for it in KEY["items"] if it["bundle"] == bundle]


def unit(it: dict, verdict: str, issues: list | None = None) -> dict:
    return {"tag": it["file_id"], "verdict": verdict, "issues": issues or []}


def site(slot: str, term: str) -> dict:
    return {"part": "encoding", "what": "x", "site": {"slot": slot, "lean_term": term}}


def review(bundle: str, decide) -> dict:
    """decide(item) -> catch | flag | match | unclear | omit. catch = mismatch quoting the slot_text at the slot;
    flag = mismatch with no issue (flagged, never located); omit = no unit (missing)."""
    units = []
    for it in items(bundle):
        a = decide(it)
        if a == "omit":
            continue
        if a == "catch":
            units.append(unit(it, "mismatch", [site(it["slot"], it["slot_text"])]))
        elif a == "flag":
            units.append(unit(it, "mismatch"))
        else:
            units.append(unit(it, a))
    return {"units": units, "overall_notes": []}


def role_dir(root: Path, name: str, decide, bundles=None) -> Path:
    d = root / name
    d.mkdir()
    for b in bundles or MAIN:
        rv = root / f"{name}.{b}.review.json"
        rv.write_text(json.dumps(review(b, decide), ensure_ascii=False), encoding="utf-8")
        p = subprocess.run([sys.executable, str(SC / "score_items.py"), "--bundle", b, "--review", str(rv),
                            "--rater", name, "--out", str(d / f"{b}.json")], capture_output=True, text=True, cwd=ROOT)
        assert p.returncode == 0, p.stderr
    return d


def ideal(it):
    return "catch" if it["kind"] == "target" else "match"


def noisy_b1(it):
    return "catch" if it["kind"] == "target" else "flag"


MISS_FILES = sorted({it["spec_file"] for it in S2})[:2]


@pytest.fixture(scope="module")
def D(tmp_path_factory):
    root = tmp_path_factory.mktemp("roles")
    return {
        "ideal": role_dir(root, "ideal", ideal),
        "b1": role_dir(root, "b1", noisy_b1),
        "miss_s2": role_dir(root, "miss_s2", lambda it: "match" if it in S2 else ideal(it)),
        "flag_all": role_dir(root, "flag_all", lambda it: "catch" if it["kind"] == "target" else "flag"),
        "unclear_fa": role_dir(root, "unclear_fa", lambda it: "catch" if it["kind"] == "target" else "unclear"),
        "miss_two": role_dir(root, "miss_two", lambda it: "match" if it["kind"] == "target" and
                             it["spec_file"] in MISS_FILES else ideal(it)),
        "b1_unclear_t": role_dir(root, "b1_unclear_t", lambda it: "unclear" if it["kind"] == "target" else "flag"),
        "pilot": role_dir(root, "pilot", ideal, PILOT),
    }


def analyse(tmp: Path, rater: Path, b1: Path, desc: Path, *extra: str, B: int = B_TEST, name: str = "a"):
    out = tmp / f"{name}.json"
    p = subprocess.run([sys.executable, str(AN / "analyze.py"), "--rater", str(rater), "--descriptive", str(desc),
                        "--b1", str(b1), "--B", str(B), "--out", str(out), *extra],
                       capture_output=True, text=True, cwd=ROOT)
    return p, out


def ok(tmp: Path, rater: Path, b1: Path, desc: Path, *extra: str, **kw) -> dict:
    p, out = analyse(tmp, rater, b1, desc, *extra, **kw)
    assert p.returncode == 0, p.stderr
    return json.loads(out.read_text(encoding="utf-8"))


HELPER = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import analyze as A
ns = {"A": A}
exec(sys.stdin.read(), ns)
print(json.dumps(ns["out"], default=str))
"""


def call(code: str):
    p = subprocess.run([sys.executable, "-c", HELPER, str(AN)], input=code, capture_output=True, text=True, cwd=ROOT)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)


# ---------------------------------------------------------------- the exact pieces

def test_mcnemar_by_hand():
    """p = P(Bin(b + c, 1/2) >= b); b + c = 0 gives p = 1; reject iff p <= 0.05, as power/extra.py's mcnemar_reject."""
    cases = [(0, 0), (5, 0), (4, 0), (7, 1), (3, 10), (12, 4), (20, 11)]
    got = call(f"cases = {cases!r}\nout = [[A.mcnemar(b, c), bool(A.EXTRA.mcnemar_reject(b, c))] for b, c in cases]")
    for (b, c), (row, ref) in zip(cases, got):
        n = b + c
        p = Fraction(sum(math.comb(n, k) for k in range(b, n + 1)), 2 ** n)
        assert row["p_exact"] == f"{p.numerator}/{p.denominator}" and row["reject"] == (p <= Fraction(1, 20)) == ref
    assert got[0][0]["p"] == 1.0 and not got[0][0]["reject"]
    assert got[1][0]["reject"] and not got[2][0]["reject"] and got[3][0]["p_exact"] == "9/256"


def test_clopper_pearson_and_no_event_bound():
    out = call("out = [A.clopper_pearson(0, 10), A.clopper_pearson(5, 10), A.clopper_pearson(1, 10), "
               "A.clopper_pearson(10, 10), A.no_event_bound(73), A.unit_row(0, 73, 30), A.unit_row(4, 4, 2)]")
    assert out[0] == [0.0, 0.308497]
    assert out[1] == [0.187086, 0.812914]
    assert out[2] == [0.002529, 0.445016]
    assert out[3] == [0.691503, 1.0]
    assert round(out[4], 4) == 0.0402
    assert out[5]["no_event_one_sided_95"] == 0.040207 and out[5]["effective_n_spec_files"] == 30
    assert out[6]["all_event_one_sided_95_lower"] == round(0.05 ** 0.25, 6)


def test_tango_by_hand():
    """b = c = 0 gives LB = -z^2 / (n + z^2) (there p21 = -Delta and Z = -n Delta / sqrt(-n Delta (1 + Delta));
    Z = z solves to that); c = n gives -1; the bound sits below the estimate and rises with b."""
    out = call("z = A.SIM.nquantile(0.95)\nout = [A.tango_lb(0, 0, 50), -z * z / (50 + z * z), A.tango_lb(0, 9, 9), "
               "A.tango_lb(3, 10, 93), A.tango_lb(10, 3, 93)]")
    assert abs(out[0] - out[1]) < 2e-6
    assert out[2] == -1.0
    assert out[3] < (3 - 10) / 93 < 0 and out[3] < out[4] < (10 - 3) / 93


BOOT_CODE = r"""
import hashlib
import numpy as np
B, m = 60, 7
hand = [[int(hashlib.sha256(f"{A.SIM.SEED_B}\n{b}\n{i}".encode()).hexdigest(), 16) % m for i in range(m)]
        for b in range(B)]
units = [(f"f{j}", v) for j, n in enumerate([1, 2, 3, 1, 4, 2, 5]) for v in ([1] * (j % 3) + [0] * n)[:n]]
row = A.cluster_row(units, B, rate=True)
cl, s, L = A.cluster_scores(units)
means = [sum(s[i] for i in r) / (m * L) for r in hand]
out = {"same_idx": A.boot(B).idx(m).tolist() == hand, "row": row, "sorted": sorted(means), "k": -(-B * 25 // 1000)}
"""


def test_bootstrap_uses_the_sim_draws():
    """Replicate b, draw i = int(sha256(SEED_B \\n b \\n i)) mod m: the analysis uses sim.Boot's draws and the
    ceil(0.025 B)-th order statistics of the cluster means."""
    out = call(BOOT_CODE)
    assert out["same_idx"]
    k = out["k"]
    assert out["row"]["boot95_ranks"] == [k, 60 - k + 1]
    assert out["row"]["boot95"] == [round(out["sorted"][k - 1], 6), round(out["sorted"][60 - k], 6)]


RULE_CODE = r"""
import numpy as np
from fractions import Fraction
units = []
for j in range(20):
    units += [(f"s{j:02d}", -1)] * (j % 4) + [(f"s{j:02d}", 0)] * (3 + j % 5) + [(f"s{j:02d}", 1)] * (j % 2)
os_ = A.one_sided(units, 10000)
cl, s, L = A.cluster_scores(units)
scores = np.array([[x / L for x in s]])
ref = float(A.SIM.lower_bound(scores, A.boot(10000))[0])
reps = sorted(int(x) for x in np.array(s)[A.boot(10000).idx(20)].sum(axis=1))
out = {"rank": os_["lb_rank"], "lb_exact": os_["lb_exact"], "hand": str(Fraction(reps[499], 20 * L)), "ref": ref,
       "lb": os_["lb"]}
"""


def test_the_500th_of_10000():
    """The co-primary bound is the 500th smallest of the 10000 replicate means (sim.lower_bound's rank). The one
    test at B = 10000."""
    out = call(RULE_CODE)
    assert out["rank"] == 500 and out["lb_exact"] == out["hand"]
    assert abs(out["lb"] - out["ref"]) < 1e-6


NI_CODE = r"""
def mk(miss):
    its, R, B1 = [], {}, {}
    for j in range(20):
        for u in range(20):
            i = f"t{j:02d}{u:02d}"
            its.append({"item_id": i, "spec_file": f"s{j:02d}"})
            R[i] = {"caught": u >= miss, "caught_location_dropped": u >= miss, "verdict": "mismatch"}
            B1[i] = {"caught": True, "caught_location_dropped": True, "verdict": "mismatch"}
    return A.non_inferiority(its, R, B1, 200)
out = {m: [mk(m)["passes"], mk(m)["lb_exact_fraction"]] for m in (2, 3, 4)}
"""


def test_ni_margin_is_strict():
    """Every cluster at -0.10 passes; at exactly -0.15 the bound equals the margin and fails (LB must exceed it)."""
    out = call(NI_CODE)
    assert out["2"] == [True, "-1/10"]
    assert out["3"] == [False, "-3/20"]
    assert out["4"] == [False, "-1/5"]


# ---------------------------------------------------------------- the four headline variants

def test_both_pass(tmp_path, D):
    a = ok(tmp_path, D["ideal"], D["b1"], D["ideal"])
    fa, ni, h = a["primary_false_alarms"], a["co_primary_catch_non_inferiority"], a["headline"]
    assert a["main_items"] == {"targets": len(MAIN_T), "faithful": len(MAIN_F), "S2": len(S2),
                               "burned_excluded": len([it for it in KEY["items"] if it["run"] == "pilot"])}
    assert fa["primary"]["b"] == len(MAIN_F) and fa["primary"]["c"] == 0 and fa["passes"]
    fb = fa["sensitivity_cluster_bootstrap_difference_rater_minus_b1"]
    assert fb["one_sided_upper_95_exact"] == "-1/1" and fb["upper_below_0"] and fb["boot95"] == [-1.0, -1.0]
    assert ni["passes"] and ni["primary"]["lb_exact"] == "0/1" and a["claim"]["claim_holds"]
    assert h["variant"] == "both_pass"
    f = h["fields"]
    comp = {x: sum(1 for it in S2 if it["atom"] == x) for x in "OCD"}
    assert f["n_f"] == str(len(MAIN_F)) and f["fa_r"] == "0" and f["fa_b1"] == str(len(MAIN_F))
    assert f["p"] == f"{2.0 ** -len(MAIN_F):.1e}" and f["n_t"] == str(len(S2)) and f["lb"] == "0.000"
    assert f["composition"] == f"O {comp['O']}, C {comp['C']}, D {comp['D']}"
    assert f["n_s1"] == str(sum(1 for it in S2 if "S1" in it["strata"]))
    assert f["SUPPLY_N_TRUE"] == "85" and f["pow"].startswith("0.726") and f["p0"] == "0.7"
    plants = {p["id"]: p["verdict"] for p in json.loads((SR / "draw" / "plants.json").read_text())["plants"]}
    k = sum(1 for it in S2 if plants.get(it["item_id"]) == "VERIFIED")
    assert f["diffable_share"].startswith(f"{k}/{len(S2)} (")
    assert ("so the catch test shows" in f["catch_note"]) == (2 * k >= len(S2))
    assert h["catch_note_whole"] and f["catch_note"].endswith("the referee judges meaning.")  # Amendment 6
    assert "{" not in h["text"] and "Lean certified as not the source's claim" in h["text"]
    assert h["text"].endswith("Q-b on bases with a certified refutation route.")
    assert h["fixed_planning_powers"] == {"catch_planning_power": "0.66", "fa_planning_power": "0.944",
                                          "joint_planning_power": "0.605"}
    assert a["inputs"]["b0"] == "not run" and a["inputs"]["b1_ref"] == "not run"
    assert a["implication_v1"] == a["implication_v2"] == "implication results not given"
    md = (tmp_path / "a.md").read_text(encoding="utf-8")
    for s in ("0.66", "0.944", "0.605", "b0: not run", "v1: implication results not given",
              "v2: implication results not given", h["text"]):
        assert s in md


def test_fixed_numbers_are_preregistered():
    text = (SR / "PREREG.md").read_text(encoding="utf-8")
    for s in ("0.66", "0.944", "0.605"):
        assert s in text
    assert "power 0.726 (MC SE 0.014) at the main run's n = 93, 20 spec files" in (
        SR / "key" / "POWER93.md").read_text(encoding="utf-8")


def test_fa_pass_ni_fail(tmp_path, D):
    a = ok(tmp_path, D["miss_s2"], D["b1"], D["ideal"])
    ni, h = a["co_primary_catch_non_inferiority"], a["headline"]
    assert a["primary_false_alarms"]["passes"] and not ni["passes"]
    assert ni["primary"]["lb"] == -1.0 and ni["sensitivity_cluster_t"]["lb"] == -1.0
    assert ni["sensitivity_tango_per_plant"]["lb"] == -1.0
    assert h["variant"] == "fa_pass_ni_fail" and not a["claim"]["claim_holds"]
    n = {x: sum(1 for it in S2 if it["atom"] == x) for x in "OCD"}
    assert h["fields"]["per_atom"] == "; ".join(f"{x} 0/{n[x]} against {n[x]}/{n[x]}" for x in "OCD")
    assert h["fields"]["c_r"] == "0" and h["fields"]["lb"] == "-1.000" and "{" not in h["text"]
    note = h["fields"]["catch_note"]  # Amendment 6: the first clause only
    assert not h["catch_note_whole"] and note.endswith("a term diff can find (O, C, D-narrowing).")
    assert "does not cost catches" not in h["text"] and "judges meaning" not in h["text"]


def test_fa_fail(tmp_path, D):
    a = ok(tmp_path, D["flag_all"], D["b1"], D["ideal"])
    h = a["headline"]
    assert a["primary_false_alarms"]["primary"]["discordant"] == 0 and not a["primary_false_alarms"]["passes"]
    assert h["variant"] == "fa_fail" and h["fields"]["p"] == "1.0000"
    assert h["mdg_clause_kept"] and "below the minimum detectable gap of about 15 points" in h["text"]
    assert h["fields"]["catch_note"].endswith("(O, C, D-narrowing).") and "judges meaning" not in h["text"]


FILL_CODE = r"""
parts = A.prereg_parts()
f = {k: "X" for k in ("n_f", "fa_r", "fa_b1", "p", "n_t", "composition", "n_s1", "c_r", "c_b1", "lb", "per_atom",
                      "diffable_share", "catch_note", "scope", "SUPPLY_N_TRUE", "pow", "p0")}
out = {"variants": [A.variant(*v) for v in [(True, True, 93), (True, False, 85), (False, True, 93),
                                              (True, True, 84), (True, False, 60), (False, False, 0)]],
       "under": {inner: A.fill(parts, "underpowered", inner, f, True) for inner in ("both_pass", "fa_pass_ni_fail",
                                                                                   "fa_fail")},
       "fa_fail_drop": A.fill(parts, "fa_fail", "fa_fail", f, False),
       "alone": {inner: A.fill(parts, inner, inner, f, True) for inner in ("both_pass", "fa_pass_ni_fail", "fa_fail")}}
"""


def test_underpowered_and_mdg_clause():
    """Supply below SUPPLY_N_TRUE = 85 gives the Underpowered variant with the matching outcome's words inside
    (Reading A10); the minimum-detectable-gap clause is dropped when the observed gap reaches 15 points (A5)."""
    out = call(FILL_CODE)
    assert out["variants"] == [["both_pass", "both_pass"], ["fa_pass_ni_fail", "fa_pass_ni_fail"],
                               ["fa_fail", "fa_fail"], ["underpowered", "both_pass"],
                               ["underpowered", "fa_pass_ni_fail"], ["underpowered", "fa_fail"]]
    for inner, text in out["under"].items():
        assert "{" not in text and text.startswith("The supply gave X wrong plants")
        assert "A non-significant result here is not evidence of inferiority. X X" in text
        alone = out["alone"][inner]
        assert alone.endswith(". X X")
        assert alone[:-len(". X X")] + ". A non-significant" in text
    assert "observed difference is below the minimum" in out["under"]["fa_fail"]
    assert "minimum detectable gap" not in out["fa_fail_drop"]
    assert "the baseline. Its catch" in out["fa_fail_drop"]


MDG_CASES = [  # (fa_b1, fa_r, n_f) -> clause kept: |fa_b1 - fa_r| / n_f < 15/100 (Reading A5, a magnitude)
    ((14, 0, 100), True), ((0, 14, 100), True), ((15, 0, 100), False), ((0, 15, 100), False),
    ((44, 30, 100), True), ((30, 44, 100), True), ((45, 30, 100), False), ((30, 45, 100), False),
    ((7, 0, 50), True), ((0, 7, 50), True), ((8, 0, 50), False), ((0, 8, 50), False),
    ((3, 0, 20), False), ((0, 3, 20), False), ((0, 20, 100), False), ((30, 10, 100), False), ((0, 9, 100), True),
    ((0, 0, 0), True)]


def test_mdg_boundary_and_number_formats():
    """A5: the clause stays while the gap's magnitude is below 15 points, either direction, and goes at exactly
    +-15/100 (a rater alarming 15 or 20 points more than B1 does not get it); A6: p, lb and percentage formats."""
    out = call(f"out = {{'mdg': [A.mdg_clause(*v) for v, _ in {MDG_CASES!r}],"
               " 'p': [A.fmt_p(x) for x in (1.0, 0.0173448, 0.0001, 0.0000999, 2.0 ** -100)],"
               " 'lb': [A.fmt_lb(x) for x in (-0.0004, 0.1235, -0.15, None)],"
               " 'pct': [A.pct(1, 8), A.pct(3, 8), A.pct(64, 93), A.pct(1, 3)]}")
    assert [kept for _, kept in out["mdg"]] == [want for _, want in MDG_CASES]
    for ((b1, r, n), _), (gap, _) in zip(MDG_CASES, out["mdg"]):
        assert Fraction(gap) == (Fraction(b1 - r, n) if n else 0)
    assert out["p"] == ["1.0000", "0.0173", "0.0001", "1.0e-04", "7.9e-31"]
    assert out["lb"][:3] == ["0.000", "0.123", "-0.150"] and out["lb"][3].startswith("UNFILLED")
    assert out["pct"] == ["13%", "38%", "69%", "33%"]


# ---------------------------------------------------------------- {catch_note} (PREREG Amendment 6)

CLAUSE = "SHARE of these plants are of atoms a term diff can find (O, C, D-narrowing)."
NOTE_CODE = r"""
parts = A.prereg_parts()
f = {k: "X" for k in ("n_f", "fa_r", "fa_b1", "p", "n_t", "composition", "n_s1", "c_r", "c_b1", "lb", "per_atom",
                      "diffable_share", "pow", "p0", "SUPPLY_N_TRUE")}
f["scope"] = "SCOPE"
out = {"wordings": parts["catch_notes"], "cases": []}
for inner in ("both_pass", "fa_pass_ni_fail", "fa_fail"):
    for name in (inner, "underpowered"):
        for key in (">=", "<"):
            note = A.catch_note(parts, key, inner, "SHARE")
            out["cases"].append([inner, name, key, note, A.fill(parts, name, inner, dict(f, catch_note=note), True)])
"""


def prereg_notes() -> dict:
    """Section 16's two wordings, read here independently of analyze.py (the bullet lines, joined)."""
    text = (SR / "PREREG.md").read_text(encoding="utf-8")
    s16 = text[text.index("\n## 16."):text.index("\n## 17.")]
    out = {}
    for key, nxt in ((">=", "- {diffable_share} < 1/2"), ("<", "\n\n")):
        start = s16.index(f"- {{diffable_share}} {key} 1/2: \"") + len(f"- {{diffable_share}} {key} 1/2: \"")
        body = s16[start:s16.index(nxt, start)]
        out[key] = " ".join(body.split()).rstrip('"').replace("{diffable_share}", "SHARE")
    return out


def test_catch_note_by_variant_and_wording():
    """Amendment 6: under "Both pass." {catch_note} is section 16's wording whole; under every other variant
    (Underpowered following the outcome it reports) it is the first clause of the selected wording, up to and
    including "(O, C, D-narrowing)", ending in a full stop. Every variant x both {diffable_share} wordings."""
    out = call(NOTE_CODE)
    want = prereg_notes()
    assert {k: v.replace("{diffable_share}", "SHARE") for k, v in out["wordings"].items()} == want
    assert want[">="].endswith("so the catch test shows that judgement does not cost catches on them; the false-alarm "
                               "test is what carries the claim that the referee judges meaning.")
    assert want["<"].endswith("the catch result is reported per atom, and the false-alarm test is what carries the "
                              "claim that the referee judges meaning.")
    assert len(out["cases"]) == 12
    for inner, name, key, note, text in out["cases"]:
        assert "{" not in text and text.endswith(" SCOPE")
        if inner == "both_pass":
            assert note == want[key]
        else:
            assert note == CLAUSE and want[key].startswith(CLAUSE[:-1])
            assert "judges meaning" not in text and "does not cost catches" not in text
        assert text.endswith(f"{note} SCOPE")
        assert text.startswith("The supply gave") == (name == "underpowered")


REFUSE_NOTE_CODE = r"""
from pathlib import Path
parts = A.prereg_parts()
res = {}
for label, edit in (("none", lambda w: w.replace("(O, C, D-narrowing)", "(O, C, D)")),
                    ("twice", lambda w: w + " (O, C, D-narrowing)")):
    bad = dict(parts, catch_notes={k: edit(v) for k, v in parts["catch_notes"].items()})
    for inner in ("both_pass", "fa_pass_ni_fail", "fa_fail"):
        for key in (">=", "<"):
            try:
                A.catch_note(bad, key, inner, "S")
                res[f"{label} {inner} {key}"] = "ok"
            except A.Refused as ex:
                res[f"{label} {inner} {key}"] = "refused: " + str(ex)
tmp = Path(TMP)
text = A.PREREG.read_text(encoding="utf-8")
tmp.write_text(text.replace("find (O, C, D-narrowing)", "find (O, C, D)"), encoding="utf-8")
A.PREREG = tmp
rc = A.main(ARGS)
out = {"res": res, "rc": rc, "written": Path(ARGS[ARGS.index("--out") + 1]).exists()}
"""


def test_catch_note_marker_refusal(tmp_path, D):
    """Amendment 6's clause is cut at "(O, C, D-narrowing)": a selected wording without it, or with it twice, is a
    refusal outside "Both pass." (where the whole wording is printed); end to end, exit 2 and nothing written."""
    out_p = tmp_path / "r.json"
    args = ["--rater", str(D["flag_all"]), "--descriptive", str(D["ideal"]), "--b1", str(D["b1"]), "--B", "200",
            "--out", str(out_p)]
    code = f"TMP = {str(tmp_path / 'PREREG.md')!r}\nARGS = {args!r}\n" + REFUSE_NOTE_CODE
    out = call(code)
    for k, v in out["res"].items():
        if " both_pass " in k:
            assert v == "ok", k
        else:
            assert v.startswith("refused: ") and "not once (Amendment 6)" in v, k
    assert out["rc"] == 2 and not out["written"]


# ---------------------------------------------------------------- the crossed-unclear guard (wording only)

def test_crossed_unclear_flips_false_alarm_wording(tmp_path, D):
    """The rater answers unclear on every faithful item, B1 flags them all: the primary passes (unclear = not
    flagged), the guard (rater's unclear as flagged) does not, so the judgement-advantage wording is withheld."""
    a = ok(tmp_path, D["unclear_fa"], D["b1"], D["ideal"])
    fa = a["primary_false_alarms"]
    assert fa["passes"] and not fa["crossed_unclear_guard"]["holds"]
    assert fa["crossed_unclear_guard"]["test"]["b"] == 0 and not fa["judgement_advantage_wording_allowed"]
    assert fa["crossed_unclear_counts"]["rater"] == {"n": len(MAIN_F), "unclear": len(MAIN_F),
                                                     "flagged_unclear_as_flagged": len(MAIN_F),
                                                     "flagged_unclear_as_not_flagged": 0}
    assert a["headline"]["variant"] == "both_pass"  # the guard changes wording, not the test


def test_crossed_unclear_flips_catch_wording(tmp_path, D):
    """B1 answers unclear on every target; the rater misses the targets of two spec files. The primary bound passes
    (B1's unclear = not caught); counting B1's unclear as caught it fails, so no detection-advantage wording."""
    a = ok(tmp_path, D["miss_two"], D["b1_unclear_t"], D["ideal"])
    ni = a["co_primary_catch_non_inferiority"]
    assert ni["passes"] and not ni["crossed_unclear_guard"]["holds"]
    assert not ni["detection_advantage_wording_allowed"]
    assert ni["crossed_unclear_counts"]["b1"]["caught_unclear_as_caught"] == len(S2)
    assert ni["crossed_unclear_counts"]["b1"]["caught_unclear_as_not_caught"] == 0


def test_left_out_bundle_pairs_only_common_items(tmp_path, D):
    """Reading A1: a bundle the rater lacks leaves its items out of the paired tests (listed), and the rater's own
    rates use the items it has."""
    part = tmp_path / "part"
    shutil.copytree(D["ideal"], part)
    (part / f"{MAIN[0]}.json").unlink()
    a = ok(tmp_path, part, D["b1"], D["ideal"])
    gone = [it for it in items(MAIN[0])]
    fa = a["primary_false_alarms"]["primary"]
    assert fa["n"] == len(MAIN_F) - sum(1 for it in gone if it["kind"] == "faithful")
    assert sorted(fa["left_out"]["b1_only"]) == sorted(it["item_id"] for it in gone if it["kind"] == "faithful")
    assert a["inputs"]["rater"]["absent_bundles"] == [MAIN[0]]
    g = a["grain"]["rater"]["targets_caught"]["all"]["primary"]["unit"]
    assert g["n"] == len(MAIN_T) - sum(1 for it in gone if it["kind"] == "target") and g["k"] == g["n"]
    assert a["agreement"]["dropped"]["descriptive_only"] == sorted(it["item_id"] for it in gone)


# ---------------------------------------------------------------- the pilot is burned

def test_pilot_is_excluded_and_reported_apart(tmp_path, D):
    a0 = ok(tmp_path, D["ideal"], D["b1"], D["ideal"], name="a0")
    a1 = ok(tmp_path, D["ideal"], D["b1"], D["ideal"], "--pilot-rater", str(D["pilot"]), "--pilot-descriptive",
            str(D["pilot"]), "--pilot-b1", str(D["pilot"]), name="a1")
    for k in ("primary_false_alarms", "co_primary_catch_non_inferiority", "grain", "agreement", "headline", "claim"):
        assert a0[k] == a1[k]
    assert a0["pilot"] == "not run" and a1["pilot"]["label"] == "pilot (burned; in no main rate)"
    burned = {it["item_id"] for it in KEY["items"] if it["run"] == "pilot"} | set(KEY["pilot"]["targets"])
    pt = a1["pilot"]["grain"]["pilot_rater"]["items_scored"]
    assert pt["targets"] + pt["faithful"] == len(burned)
    assert a1["primary_false_alarms"]["primary"]["n"] == len(MAIN_F)
    assert a1["grain"]["rater"]["items_scored"] == {"targets": len(MAIN_T), "faithful": len(MAIN_F)}


# ---------------------------------------------------------------- refusals

def _copy(src: Path, dst: Path) -> Path:
    shutil.copytree(src, dst)
    return dst


def _set_sha(d: Path, names, sha: str):
    for p in sorted(d.glob("*.json")):
        if names is None or p.name in names:
            s = json.loads(p.read_text(encoding="utf-8"))
            s["key_sha256"] = sha
            p.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


@pytest.mark.parametrize("case", ["other_key", "mixed_keys", "bundle_twice", "item_twice", "pilot_in_main",
                                  "main_in_pilot", "empty"])
def test_refusals_write_nothing(tmp_path, D, case):
    rater, extra, want = _copy(D["ideal"], tmp_path / "r"), [], None
    if case == "other_key":
        _set_sha(rater, None, "0" * 64)
        _set_sha(b1 := _copy(D["b1"], tmp_path / "b"), None, "0" * 64)
        _set_sha(desc := _copy(D["ideal"], tmp_path / "d"), None, "0" * 64)
        want = "scored against another key"
    else:
        b1, desc = D["b1"], D["ideal"]
    if case == "mixed_keys":
        _set_sha(rater, {f"{MAIN[0]}.json"}, "0" * 64)
        want = "mixed keys"
    if case == "bundle_twice":
        shutil.copy(rater / f"{MAIN[0]}.json", rater / "again.json")
        want = "scored twice"
    if case == "item_twice":
        s = json.loads((rater / f"{MAIN[1]}.json").read_text(encoding="utf-8"))
        s0 = json.loads((rater / f"{MAIN[0]}.json").read_text(encoding="utf-8"))
        s["items"][0] = dict(s0["items"][0])
        (rater / f"{MAIN[1]}.json").write_text(json.dumps(s), encoding="utf-8")
        want = "are not bundle"
    if case == "pilot_in_main":
        shutil.copy(D["pilot"] / f"{PILOT[0]}.json", rater / f"{PILOT[0]}.json")
        want = "covers items of run 'pilot'"
    if case == "main_in_pilot":
        pil = _copy(D["pilot"], tmp_path / "p")
        shutil.copy(D["ideal"] / f"{MAIN[0]}.json", pil / f"{MAIN[0]}.json")
        extra = ["--pilot-rater", str(pil)]
        want = "covers items of run 'main'"
    if case == "empty":
        for p in rater.glob("*.json"):
            p.unlink()
        want = "no scored files"
    p, out = analyse(tmp_path, rater, b1, desc, *extra)
    assert p.returncode == 2 and want in p.stderr, p.stderr
    assert not out.exists() and not out.with_suffix(".md").exists()


# ---------------------------------------------------------------- implication sensitivity rows

TARGETS = [it for it in KEY["items"] if it["kind"] == "target"]
RULE = {"v1": "implication/RULES.md", "v2": "implication/v2/RULES.md"}


def imp_file(path: Path, version: str, proved: set, drop_first: bool = False, rule: str | None = None) -> Path:
    """A synthetic implication output in the layout run.py (v1) or v2/run_v2.py (v2) writes; v2's extra keys
    (`label`, per-target `printing`) are included so the reader is tested on them."""
    recs = [{"item_id": it["item_id"], "class": ("match-rule-ambiguous: proved" if it["item_id"] in proved
                                                 else "not shown: timeout")} for it in TARGETS]
    if version == "v2":
        for r in recs:
            r["printing"] = {"applied": False}
    data = {"rule": rule or RULE[version], "targets": recs[1:] if drop_first else recs,
            "target_ids": [it["item_id"] for it in TARGETS]}
    if version == "v2":
        data["label"] = "v2 (revised after v1's class counts)"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_implication_rows(tmp_path, D):
    """Reading A8: v1 and v2 each give their own block, side by side, labelled; v2 never replaces v1."""
    pilot_t = {it["item_id"] for it in TARGETS if it["run"] == "pilot"}
    v1 = imp_file(tmp_path / "v1.json", "v1", {it["item_id"] for it in S2[:5]} | pilot_t)
    v2 = imp_file(tmp_path / "v2.json", "v2", {it["item_id"] for it in S2[:12]})
    pil = ["--pilot-rater", str(D["pilot"]), "--pilot-descriptive", str(D["pilot"]), "--pilot-b1", str(D["pilot"])]
    a = ok(tmp_path, D["miss_s2"], D["b1"], D["ideal"], "--implication-v1", str(v1), "--implication-v2", str(v2), *pil)
    for v, k, pk in (("v1", 5, 0), ("v2", 12, len([t for t in TARGETS if t["run"] == "pilot"]))):
        im = a[f"implication_{v}"]
        assert im["version"] == v and im["rule"] == RULE[v] and im["label"].startswith(f"{v}: ")
        assert "sensitivity / descriptive" in im["label"]
        assert im["main"]["kept"] == len(MAIN_T) - k and len(im["main"]["dropped_proved"]) == k
        assert im["main"]["class_counts"] == {"match-rule-ambiguous: proved": k, "not shown: timeout": len(MAIN_T) - k}
        assert im["main"]["rows"]["rater"]["S2_catch"] == {**im["main"]["rows"]["rater"]["S2_catch"], "k": 0,
                                                           "n": len(S2) - k}
        assert im["main"]["rows"]["b1"]["S2_catch"]["k"] == len(S2) - k
        assert im["pilot"]["kept"] == pk
    assert "never instead of it" in a["implication_v2"]["label"]
    md = (tmp_path / "a.md").read_text(encoding="utf-8")
    assert md.index("## Implication v1") < md.index("## Implication v2")
    # each flag alone: the other block reads "not given", and the given block is the same as with both
    a1 = ok(tmp_path, D["miss_s2"], D["b1"], D["ideal"], "--implication-v1", str(v1), *pil, name="only1")
    a2 = ok(tmp_path, D["miss_s2"], D["b1"], D["ideal"], "--implication-v2", str(v2), *pil, name="only2")
    assert a1["implication_v1"] == a["implication_v1"] and a1["implication_v2"] == "implication results not given"
    assert a2["implication_v2"] == a["implication_v2"] and a2["implication_v1"] == "implication results not given"


@pytest.mark.parametrize("case", ["v1_missing_record", "v2_missing_record", "v1_given_as_v2", "v2_given_as_v1",
                                  "no_rule", "not_json"])
def test_implication_fails_closed(tmp_path, D, case):
    """Reading A8, for each of v1 and v2: a target with no record, a file of the other rule (or none), or a file
    that is not JSON is a refusal (exit 2, nothing written), never a partial row."""
    good1 = imp_file(tmp_path / "g1.json", "v1", set())
    good2 = imp_file(tmp_path / "g2.json", "v2", set())
    flags = {"v1": good1, "v2": good2}
    if case == "v1_missing_record":
        flags["v1"], want = imp_file(tmp_path / "b.json", "v1", set(), drop_first=True), "no implication record"
    if case == "v2_missing_record":
        flags["v2"], want = imp_file(tmp_path / "b.json", "v2", set(), drop_first=True), "no implication record"
    if case == "v1_given_as_v2":
        flags["v2"], want = good1, "implication v2: "
    if case == "v2_given_as_v1":
        flags["v1"], want = good2, "implication v1: "
    if case == "no_rule":
        b = json.loads(good2.read_text(encoding="utf-8"))
        del b["rule"]
        (bad := tmp_path / "b.json").write_text(json.dumps(b), encoding="utf-8")
        flags["v2"], want = bad, "is not a implication/v2/RULES.md output"
    if case == "not_json":
        (bad := tmp_path / "b.json").write_text("{", encoding="utf-8")
        flags["v1"], want = bad, "not readable JSON"
    p, out = analyse(tmp_path, D["ideal"], D["b1"], D["ideal"], "--implication-v1", str(flags["v1"]),
                     "--implication-v2", str(flags["v2"]), name="refused")
    assert p.returncode == 2 and want in p.stderr, p.stderr
    assert not out.exists() and not out.with_suffix(".md").exists()


READ_COMMITTED = r"""
out = {v: sorted(A.read_implication(A.SR / f, v)) for v, f in (("v1", "implication/implication.json"),
                                                               ("v2", "implication/v2/implication.json"))}
"""


def test_reader_takes_the_committed_layouts():
    """The one reader accepts both committed implication outputs (matcher output, no rater data): same layout, v2
    with its extra keys. Only the keys are compared here."""
    out = call(READ_COMMITTED)
    assert {"rule", "target_ids", "targets"} <= set(out["v1"]) and {"rule", "target_ids", "targets"} <= set(out["v2"])
    assert "label" in out["v2"]


# ---------------------------------------------------------------- determinism

def test_byte_identical_reruns(tmp_path, D):
    v1 = imp_file(tmp_path / "v1.json", "v1", {it["item_id"] for it in S2[:3]})
    v2 = imp_file(tmp_path / "v2.json", "v2", {it["item_id"] for it in S2[:7]})
    imp = ("--implication-v1", str(v1), "--implication-v2", str(v2))
    _, o1 = analyse(tmp_path, D["miss_two"], D["b1"], D["ideal"], *imp, name="x1")
    _, o2 = analyse(tmp_path, D["miss_two"], D["b1"], D["ideal"], *imp, name="x2")
    assert o1.read_bytes() == o2.read_bytes()
    assert o1.with_suffix(".md").read_bytes() == o2.with_suffix(".md").read_bytes()
    assert o1.read_bytes().endswith(b"}\n")
