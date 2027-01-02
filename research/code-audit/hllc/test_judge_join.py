"""Judge part B on our own C: accepted estimates, planted swaps, wiring swaps, H13, the build flags and the page MAPPING.md.

Slow ones: "accepted and adaptive", "swap and branch" and "many_paths" take minutes, so run them apart (`-k`).
"""
import json
import math
import os
import re
import shutil
import sys
from fractions import Fraction as Q
from pathlib import Path

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import gate  # noqa: E402
import judge  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import speeds as sp  # noqa: E402
import symbolic  # noqa: E402
import textbook  # noqa: E402
import wiring as w  # noqa: E402
import witness  # noqa: E402
sys.path[:] = before

ONE, TWO, EST, H13, PLANTS = jj.SPEED_CHECKS
GOOD = {"VERIFIED", "TESTED"}
AUDITED = ["-g", "-O0", "-pedantic", "-std=c11", "-fsignaling-nans", "-ffinite-math-only", "-fno-signed-zeros"]
READ = ["-fsignaling-nans", "-ffinite-math-only", "-fno-signed-zeros"]


def read(folder, name, changes=(), d=0, face=(), **more):
    m = mapping.load(str(own.solver(folder, own.c_file(name, *changes), face=face, **more)))
    return w.reading_of(m, d, str(folder)), reading.read(m, d)


def speeds_of(folder, name, changes=(), seconds=60):
    J, S = read(folder, name, changes)
    out = jj.judge_speeds(J, S, jj.states_for(J, 60), seconds)[0]
    for c, v in out.items():
        print(c, v["verdict"], v["reason"])
    return out


def verdicts(out):
    return {c: v["verdict"] for c, v in out.items()}


def all_plants_seen(v):
    assert v["verdict"] == "TESTED", v["reason"]
    assert any(x["changes the flux"] for x in v["plants"].values())
    assert all(x["seen by"] for x in v["plants"].values() if x["changes the flux"] and not x.get("undoes"))


# the speeds -----------------------------------------------------------------------------------------------------------
NO_PROOF_OF_H8 = {"Roe average", "Einfeldt"}      # alone they do not promise SL < uL and SR > uR
OWN_GAP = "ordinary", "has a value at this state: the code does not follow it there"
# Our Roe formula is written for equal transverse velocities, and the states with unequal ones come first
SAME_GAP = {"Roe average": ("not compared", "not compared with the textbook"),
            "Einfeldt": ("textbook gap", "the estimate itself has this gap")}


def exact_zero(v, gap):
    """H13 at the speeds is a FAULT with a state at which S* = 0/0, and says whose gap it is, in the class and in words."""
    return (v["verdict"] == "FAULT" and "divides by an exact zero" in v["reason"] and v["class"] == gap[0] and gap[1] in v["reason"]
            and bool(v["witness"]))


@pytest.mark.parametrize("name", list(own.C))
def test_accepted_estimate(tmp_path, name):
    out = speeds_of(tmp_path, name)
    gap = name in NO_PROOF_OF_H8                                     # at some states SL = uL and SR = uR exactly: `zeros.py`
    assert verdicts(out) == {ONE: "VERIFIED", TWO: "FACT" if gap else "VERIFIED", EST: "VERIFIED",
                             H13: "FAULT" if gap else "TESTED", PLANTS: "TESTED"}
    assert not gap or exact_zero(out[H13], SAME_GAP[name])
    assert f'"{name}"' in out[EST]["reason"]
    all_plants_seen(out[PLANTS])


@pytest.mark.parametrize("where,said", [(own.AFTER, "before the clip"), (own.BEFORE, "SL and SR outputs")],
                         ids=["star before the clip", "star after the clip"])
def test_correct_clip(tmp_path, where, said):
    J, S = read(tmp_path, "pressure, linearised", [(where, own.CLIP)])
    out = jj.judge_speeds(J, S, jj.states_for(J, 60))[0]
    assert "FAULT" not in verdicts(out).values() and "BLOCKED" not in verdicts(out).values()
    assert out[ONE]["verdict"] == out[TWO]["verdict"] == "VERIFIED"
    assert out[EST]["verdict"] == "FACT" and "variant: clipped at zero" in out[EST]["reason"]
    good, how = jj.sstar_status(S)
    assert good is True and said in how


# row of own.SWAPS -> (1), (2), a word of the reason of (ii-d). (1) alone cannot see what changes SL and SR before S* is formed
SWAPS = {
    "outputs: SL and SR, after S* is computed": ("FAULT", "FAULT", "SL and SR"),
    "outputs: SL and SR, before S* is computed": ("VERIFIED", "FAULT", "SL and SR"),
    "outputs: S* and SR": ("FAULT", "UNKNOWN", "S* and SR"),         # SR = S* = uR at equal states: the margin is exactly 0
    "outputs: S* and SL": ("FAULT", "UNKNOWN", "S* and SL"),
    "outputs: SL and SR, before S*, only on paths with a shock": ("VERIFIED", "FACT", "SL and SR"),
    "inputs: left and right state": ("FAULT", "FACT", "left and right state"),
    "speeds: qL and qR": ("VERIFIED", "VERIFIED", "qL and qR"),
    "speeds: uL and uR in the pressure": ("VERIFIED", "VERIFIED", "uL and uR in the pressure"),
    "speeds: aL and aR in SL, SR": ("VERIFIED", "VERIFIED", "aL and aR in SL, SR"),
    "speeds: left and right state in SL, SR": ("VERIFIED", "FACT", "left and right state in SL, SR"),
    "speeds: uL and uR in SL, SR": ("VERIFIED", "FACT", "uL and uR in SL, SR"),
    "speeds: pL and pR in the test of q only": ("VERIFIED", "VERIFIED", "pL and pR"),
    "two rarefactions: uL and uR in the pressure": ("VERIFIED", "VERIFIED", "uL and uR in the pressure"),
    "two rarefactions: pL and pR in the pressure": ("VERIFIED", "VERIFIED", "in the pressure"),
    "two shocks: rhoL and rhoR in the weights": ("VERIFIED", "VERIFIED", "rhoL and rhoR"),
    "two shocks: pL and pR in the weights": ("VERIFIED", "UNKNOWN", "pL and pR"),       # (2) holds at the samples, no proof
    "adaptive: rarefaction and shock branch": ("VERIFIED", "VERIFIED", "the rarefaction branch and the shock branch"),
    "clip: bounds exchanged, S* before the clip": ("VERIFIED", "FAULT", "bounds"),
    "clip: bounds exchanged, S* after the clip": ("VERIFIED", "FAULT", "bounds"),
}


def test_every_swap_has_a_row():
    assert list(SWAPS) == list(own.SWAPS)


@pytest.mark.parametrize("row", list(SWAPS))
def test_swap(tmp_path, row):
    one, two, word = SWAPS[row]
    name, changes = own.SWAPS[row]
    out = speeds_of(tmp_path, name, changes)
    assert (out[ONE]["verdict"], out[TWO]["verdict"], out[EST]["verdict"]) == (one, two, "FAULT")
    assert word in out[EST]["reason"] and out[EST]["witness"]
    all_plants_seen(out[PLANTS])                                     # also those that take the code's own swap away
    if row.startswith("adaptive"):                                   # a negative p* under a root: both builds raise INVALID
        assert out[H13]["verdict"] == "FAULT" and "root of a negative number" in out[H13]["reason"]
        assert all("INVALID" in x for x in out[H13]["witness"]["flags"].values())
    elif row in ("speeds: left and right state in SL, SR", "speeds: uL and uR in SL, SR"):    # the swap lets SL = uL and SR = uR
        assert exact_zero(out[H13], OWN_GAP)
    else:
        assert out[H13]["verdict"] in ("TESTED", "UNKNOWN")


@pytest.mark.parametrize("row", list(own.HARMLESS))
def test_exchange_that_changes_nothing(tmp_path, row):
    out = speeds_of(tmp_path, *own.HARMLESS[row])
    assert out[EST]["verdict"] == out[ONE]["verdict"] == "VERIFIED"
    if own.HARMLESS[row][0] in NO_PROOF_OF_H8:                       # the gap of the estimate itself, with or without the exchange
        assert exact_zero(out.pop(H13), SAME_GAP[own.HARMLESS[row][0]])
    assert not {"FAULT", "BLOCKED"} & set(verdicts(out).values())


@pytest.mark.parametrize("row,one,est,said", [
    ("speeds not on the list", "VERIFIED", "FACT", ("other speeds", "NOT covered")),
    ("S* of the linearised problem", "FACT", "VERIFIED", ()),
    ("S* with one density exchanged", "FAULT", "VERIFIED", ()),
    ("mean of rho a", "VERIFIED", "FACT", ("variant",)),
    ("adaptive with limit 3", "VERIFIED", "FACT", ("variant",)),
], ids=lambda x: x if isinstance(x, str) and len(x) > 9 else "")
def test_other_estimate(tmp_path, row, one, est, said):
    out = speeds_of(tmp_path, *own.OTHERS[row])
    assert (out[ONE]["verdict"], out[EST]["verdict"]) == (one, est)
    assert all(x in out[EST]["reason"] for x in said)
    assert out[PLANTS]["verdict"] == "TESTED"
    if row == "speeds not on the list":
        assert "NOT covered" in out[PLANTS]["reason"]


def test_floor_gives_both_verdicts(tmp_path):
    out = speeds_of(tmp_path, *own.OTHERS["floor of p*"])
    assert out[EST]["verdict"] == "REFUTED" and "only where" in out[EST]["reason"] and "VERIFIED" in out[EST]["reason"]
    assert witness.OVERLOOKED in out[EST]["reason"]
    assert not {"FAULT", "BLOCKED"} & set(verdicts(out).values())


@pytest.mark.parametrize("name,changes,good,word", [
    ("one-sided", (), True, "textbook"),
    (*own.OTHERS["S* of the linearised problem"], False, "other S*"),
], ids=["textbook", "other"])
def test_sstar_status(tmp_path, name, changes, good, word):
    got, how = jj.sstar_status(read(tmp_path, name, changes)[1])
    assert got is good and word in how


def test_time_limit_gives_unknown_and_the_other_checks_go_on(tmp_path):
    J, S = read(tmp_path, "one-sided")
    assert jj.sstar_status(S, 1e-5)[0] is None
    out = jj.judge_speeds(J, S, jj.states_for(J, 20), 1e-5)[0]
    assert out[EST]["verdict"] == "UNKNOWN" and out[H13]["verdict"] == "TESTED"


def test_exception_stops_one_check_only(tmp_path, monkeypatch):
    def broken(*_):
        raise RuntimeError("on purpose")
    monkeypatch.setattr(sp, "judge_outside", broken)
    out = speeds_of(tmp_path, "one-sided")
    assert out[TWO]["verdict"] == "UNKNOWN" and "on purpose" in out[TWO]["reason"]
    assert out[ONE]["verdict"] == out[EST]["verdict"] == "VERIFIED"


def test_transverse_velocity_in_the_roe_average():
    x = [Q(1), Q(1, 2), Q(1), Q(5, 4), Q(4), Q(-1, 3), Q(2), Q(3, 4), Q(7, 5)]
    plain = textbook._roe(*x)
    with symbolic.across(0):
        assert [float(v) for v in textbook._roe(*x)] == pytest.approx([float(v) for v in plain], rel=1e-14)
    with symbolic.across(Q(2)):
        assert float(textbook._roe(*x)[1]) > float(plain[1])
    assert textbook._roe(*x) == plain


def test_many_paths(tmp_path):
    """The example with 128 paths of the estimator, in one direction."""
    m = mapping.load(os.path.join(HERE, "examples", "adaptive", "map.json"))
    J, S = w.reading_of(m, m["directions"][0], str(tmp_path)), reading.read(m, m["directions"][0])
    assert len(sp.paths_of(S)) > 100
    out = jj.judge_speeds(J, S, jj.states_for(J, 60))[0]
    assert out[ONE]["verdict"] == out[TWO]["verdict"] == "VERIFIED"
    assert out[EST]["verdict"] == "FACT" and "NOT covered" in out[EST]["reason"]


# the wiring -----------------------------------------------------------------------------------------------------------
E = "estimate(ql, qr, dim, &sl, &sm, &sr);"
S_ = "sample(ql, qr, dim, at, sl, sm, sr, out);"
V = "vacuum(ql, qr, dim, at, out);"
T = "if (empties(ql, qr, dim)) {"
WIRING = {                                                             # (old, new, a word of the reason of (i))
    "SL and SR": (S_, "sample(ql, qr, dim, at, sr, sm, sl, out);", "SL"),
    "S* and SR": (S_, "sample(ql, qr, dim, at, sl, sr, sm, out);", "S*"),
    "S* and SL": (S_, "sample(ql, qr, dim, at, sm, sl, sr, out);", "S*"),
    "estimator outputs": (E, "estimate(ql, qr, dim, &sr, &sm, &sl);", "SL"),
    "states, sampler": (S_, "sample(qr, ql, dim, at, sl, sm, sr, out);", "sampler"),
    "states, estimator": (E, "estimate(qr, ql, dim, &sl, &sm, &sr);", "estimator"),
    "states, vacuum": (V, "vacuum(qr, ql, dim, at, out);", "vacuum"),
    "direction, estimator": (E, "estimate(ql, qr, (dim + 1) % 2, &sl, &sm, &sr);", "direction"),
    "direction, sampler": (S_, "sample(ql, qr, (dim + 1) % 2, at, sl, sm, sr, out);", "direction"),
    "position, sampler": (S_, "sample(ql, qr, dim, 0.0f, sl, sm, sr, out);", "position"),
    "position, vacuum": (V, "vacuum(ql, qr, dim, 0.0f, out);", "position"),
    "position sign": (S_, "sample(ql, qr, dim, -at, sl, sm, sr, out);", "position"),
    "states, test": (T, "if (empties(qr, ql, dim)) {", None),          # None: (i) does not read the vacuum test's arguments
    "direction, test": (T, "if (empties(ql, qr, (dim + 1) % 2)) {", None),
    "test turned": (T, "if (!empties(ql, qr, dim)) {", None),
}


@pytest.mark.parametrize("d", [0, 1])
@pytest.mark.parametrize("row", list(WIRING))
def test_wiring_swap(tmp_path, row, d):
    old, new, word = WIRING[row]
    J, S = read(tmp_path, "min/max", d=d, face=[(old, new)])
    given = jj.states_for(J, 30)
    out = jj.judge_wiring(J, S, given, True)
    for c, v in out.items():
        print(c, v["verdict"], v["reason"])
    assert out["(ii-b)"]["verdict"] == "FAULT" and out["(ii-b)"]["witness"]
    assert out["(ii-a)"]["verdict"] in ("TESTED", "UNKNOWN")           # joined as the file joins them: never a mismatch
    if word is None:
        assert out["(i)"]["verdict"] == "UNKNOWN" and "vacuum test are not read" in out["(i)"]["reason"]
    else:
        assert out["(i)"]["verdict"] == "FAULT" and word in out["(i)"]["reason"]
    all_plants_seen(out["(iii) wiring"])
    if row == "states, estimator":
        assert jj.judge_speeds(J, S, given)[0][ONE]["verdict"] == "FAULT"


def test_right_wiring_with_the_audited_flags(tmp_path):
    m = mapping.load(str(own.solver(tmp_path, own.c_file("min/max"), build=AUDITED, cflags=READ)))
    out = jj.judge(m, 30, 30)
    assert set(out["directions"]) == {0, 1} and out["gcc"]
    for x in out["directions"].values():
        assert set(verdicts(x["verdicts"]).values()) <= GOOD, verdicts(x["verdicts"])
        assert all(isinstance(v["skipped inputs"], int) for v in x["verdicts"].values())
        assert any(all(f in str(c) for f in AUDITED) for c in (x["commands"].values() if isinstance(x["commands"], dict) else x["commands"]))
    jj.show(out)


def copied(folder, source, file, *changes):
    """The mapping of a copy of one of our solvers, with the changes made in one file of it."""
    shutil.copytree(os.path.join(HERE, source), folder)
    (folder / file).write_text(own.changed((folder / file).read_text(), *changes))
    return mapping.load(str(folder / "map.json"))


PLAIN = {"(i)": "VERIFIED", "(ii-a)": "TESTED", "(ii-b)": "TESTED", ONE: "VERIFIED", TWO: "VERIFIED", EST: "VERIFIED", H13: "TESTED",
         "(iii) wiring": "TESTED", PLANTS: "TESTED"}


def test_plain_pointers_without_a_length_are_read_and_joined(tmp_path):
    """examples/plain hands its outputs on as `float *`, and the body of the piece says how many elements that is."""
    m = mapping.load(os.path.join(HERE, "examples", "plain", "map.json"))
    assert not m["directions"]
    out = jj.direction(m, None, str(tmp_path), states=30)[0]
    assert verdicts(out) == PLAIN
    assert "all 29 arguments are what their roles say" in out["(i)"]["reason"]
    all_plants_seen(out["(iii) wiring"])
    all_plants_seen(out[PLANTS])


def test_plain_with_two_arguments_of_the_sampler_swapped(tmp_path):
    """The transverse velocities change places in the call of `choose`. Only the two checks of the arguments may object."""
    m = copied(tmp_path / "s", "examples/plain", "flux.c",
               ("    choose(rl, ul, vl, pl, rr, ur, vr, pr,", "    choose(rl, ul, vr, pl, rr, ur, vl, pr,"))
    out = jj.direction(m, None, str(tmp_path), states=30)[0]
    assert verdicts(out) == {**PLAIN, "(i)": "FAULT", "(ii-b)": "FAULT"}
    for c in ("(i)", "(ii-b)"):
        assert "vl has the role left.u1, but it gets vr" in out[c]["reason"] and out[c]["witness"]


def test_piece_that_cannot_be_read_apart(tmp_path):
    """The sampler declares `ql[5]` and is given the `ql[4]` of the entry function. That is C, and no element past the fourth is used,
    but the two lengths disagree, so the call is not cut there. The pieces, each read alone, keep their verdicts."""
    m = copied(tmp_path / "s", "scratch_arguments", "solver.c",
               ("static void sample(const float ql[4],", "static void sample(const float ql[5],"))
    out = jj.direction(m, 0, str(tmp_path), states=30)[0]
    assert verdicts(out) == {**PLAIN, "(i)": "UNKNOWN", "(ii-b)": "UNKNOWN"}
    for c in ("(i)", "(ii-b)"):
        assert "how many elements ql has for the opaque sample is not known" in out[c]["reason"]
    assert "sampler: its arguments could not be read apart" in out["(i)"]["reason"]
    assert "agrees, but an argument is not settled: sampler all arguments (not read)" in out["(ii-b)"]["reason"]
    (tmp_path / "alone").mkdir()
    r = judge.judge_direction(m, 0, str(tmp_path / "alone"))
    assert r["refused"] == {} and r["blocked"] == [] and r["join_check"]["differ"] == 0
    [said] = r["roles_not_checked"]
    assert said.startswith("sampler: that its arguments have the roles in the mapping was not checked") and "elements ql has" in said
    assert {n: v for n, v in verdicts(r["verdicts"]).items() if v != "VERIFIED"} == {
        "H5 estimate jumps": "UNKNOWN", "H8 (ii)": "FACT", "H9 pressure": "FACT", "V1 rho = 0": "FACT", "V4": "FACT"}


# H13 ------------------------------------------------------------------------------------------------------------------
def test_zero_over_zero_after_a_clip(tmp_path):
    """Clipped at zero, S* after it, and the outer speeds are not tested: 0/0 at a valid gas state, in both builds."""
    m = mapping.load(str(own.solver(tmp_path, own.c_file("one-sided", (own.BEFORE, own.CLIP)), face=own.SIGN_ONLY,
                                    build=AUDITED, cflags=READ)))
    for x in jj.judge(m, 30, 30)["directions"].values():
        v = x["verdicts"][H13]
        assert v["verdict"] == "FAULT" and "divides by an exact zero" in v["reason"]
        assert all(any(not math.isfinite(y) for y in v["witness"][k]) for k in ("audited", "IEEE"))
        assert x["verdicts"][EST]["verdict"] == "FACT"
        assert "BLOCKED" not in verdicts(x["verdicts"]).values()


@pytest.mark.parametrize("shows", ["audited", "IEEE"])
def test_inf_in_one_build_only_is_no_evidence(tmp_path, monkeypatch, shows):
    J, S = read(tmp_path, "one-sided", ((own.BEFORE, own.CLIP),), face=own.SIGN_ONLY, build=AUDITED, cflags=READ)
    given = jj.states_for(J, 30)
    rs, zero = sp.readings(J, S, given)
    monkeypatch.setattr(gate.Gate, "run", lambda self, which, env: ([math.nan if which == shows else 1.0] * 4, {"INVALID"}))
    monkeypatch.setattr(gate.ieee, "compare", lambda reading, one, two: gate.ieee.Answer(gate.ieee.AGREES, "stubbed"))
    v = sp.judge_division(J, S, rs, zero, {})
    assert v["verdict"] == "UNKNOWN" and "only, so it is not evidence" in v["reason"]


def test_division_by_zero_rule():
    nan, inf = math.nan, math.inf
    right, size = [Q(1), Q(2)], [Q(1), Q(2)]
    assert jj.division_by_zero([nan, 1.0], [inf, 1.0])[0] == "FAULT"
    assert jj.division_by_zero([nan, 1.0], [1.0, 1.0])[0] == "UNKNOWN"
    assert jj.division_by_zero([1.0, 1.0], [nan, 1.0])[0] == "UNKNOWN"
    assert jj.division_by_zero([nan, 3.0], [1.0, 3.0], right, size)[0] == "UNKNOWN"    # one build only, though a value is off
    assert jj.division_by_zero([1.0, 3.0], [1.0, nan], right, size)[0] == "UNKNOWN"
    assert jj.division_by_zero([1.0, 2.0], [1.0, 2.0], right, size)[0] == "UNKNOWN"
    assert jj.division_by_zero([1.0, 3.0], [1.0, 3.0], right, size)[0] == "FAULT"      # finite, and off the textbook
    assert jj.division_by_zero([1.0, 3.0], [1.0, 3.0])[0] == "UNKNOWN"                 # the textbook has no value either


# the mapping: build, notes, the page ------------------------------------------------------------------------------------
@pytest.mark.parametrize("flags", [AUDITED, [], ["-O3", "-Wall", "-ffp-contract=off", "-fno-builtin"]])
def test_build_flags_accepted(flags):
    assert mapping.built(flags, READ) == flags


@pytest.mark.parametrize("flag", ["-ffast-math", "-march=native", "-mfma", "-ffp-contract=fast", "-Ofast", "-funsafe-math-optimizations",
                                  "-fassociative-math", "-mavx2"])
def test_build_flags_refused(flag):
    with pytest.raises((mapping.BadMapping, mapping.Refused), match="is not accepted"):
        mapping.built(["-O2", flag], READ)


@pytest.mark.parametrize("flag", READ)
def test_build_flag_that_changes_the_reading_must_be_read_with(flag):
    with pytest.raises((mapping.BadMapping, mapping.Refused), match='must be in "cflags" too'):
        mapping.built([flag], [])


@pytest.mark.parametrize("notes,kept", [("one", ["one"]), (["one", "two"], ["one", "two"])], ids=["text", "list"])
def test_notes(tmp_path, notes, kept):
    assert list(mapping.load(str(own.solver(tmp_path, own.c_file("one-sided"), notes=notes)))["notes"]) == kept


@pytest.mark.parametrize("notes", [3, ["one", 2], {"a": "b"}], ids=["number", "mixed", "object"])
def test_notes_of_another_type(tmp_path, notes):
    with pytest.raises((mapping.BadMapping, mapping.Refused), match="notes"):
        mapping.load(str(own.solver(tmp_path, own.c_file("one-sided"), notes=notes)))


def test_the_example_of_the_page(tmp_path):
    page = Path(HERE, "MAPPING.md").read_text()
    (code,), (text,) = (re.findall(rf"^```{x}\n(.*?)^```$", page, re.S | re.M) for x in ("c", "json"))
    (tmp_path / "flux.c").write_text(code)
    (tmp_path / "map.json").write_text(text)
    json.loads(text)
    out = jj.judge(mapping.load(str(tmp_path / "map.json")), 30, 30)
    assert len(out["directions"]) == 2
    for x in out["directions"].values():
        assert not {"FAULT", "BLOCKED", "UNKNOWN"} & set(verdicts(x["verdicts"]).values()), verdicts(x["verdicts"])
    assert not re.search(r"fault|verdict|mistake", page, re.I)


@pytest.mark.parametrize("verdict,says", [("REFUTED", True), ("FAULT", True), ("FACT", False), ("VERIFIED", False), ("UNKNOWN", False)])
def test_what_double_can_miss_is_said(verdict, says):
    row = jj.not_excluded({"verdict": verdict, "reason": "x" * 400})
    assert (witness.OVERLOOKED in row["reason"]) == says and jj.not_excluded(row) == row
    line = judge.cut(row["reason"], 150)                                           # the short line of the report keeps it
    assert (witness.OVERLOOKED in line) == says and line.startswith("x" * 150) and "x" * 151 not in line
