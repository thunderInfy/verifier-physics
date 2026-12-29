"""gate.py on small C functions: what the comparison of our reading with the C, the two builds and the exception flags do to
a witness.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -q research/code-audit/hllc/test_gate.py
"""
import math
import pathlib
import random
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
try:
    import double
    import gate
    import ieee
    from creader import CFile
finally:
    del sys.path[:2]

AUDITED = ["-ffinite-math-only", "-fno-signed-zeros"]
CLIP = "fminf(fmaxf({}, -3.0f), 5.0f)"
NAN, INF = math.nan, math.inf


def source(tmp, args, body, name):
    decl, given = ", ".join(f"float {a}" for a in args.split()), ", ".join(args.split())
    path = tmp / f"{name}.c"
    path.write_text(f"#include <math.h>\nfloat f({decl}) {{ {body if 'return' in body else f'return {body};'} }}\n"
                    f"void entry({decl}, float *out) {{ out[0] = f({given}); }}\n")
    return str(path)


@pytest.fixture
def lab(tmp_path):
    """The gate of the C function `body`, with `read` (the same C, or a misreading of it) as our reading."""
    def make(args, body, read=None, cflags=AUDITED):
        c = CFile(source(tmp_path, args, body, "c"), cflags=cflags)
        mine = c if read is None else CFile(source(tmp_path, args, read, "read"), cflags=cflags)
        r = mine.extract_paths("entry")
        return gate.Gate({"cfile": c, "build": None}, {"function": "entry"}, r, str(tmp_path), mine.table, r["paths"])
    return make


def at(G, right=None, size=1, **env):
    seen = G.see(env)
    return seen, *G.undefined(seen, None if right is None else [Q(right)], [Q(size)])


# our reading against the C -------------------------------------------------------------------------------------------
def test_not_finite_in_both_is_a_witness_that_counts(lab):
    G = lab("x d", "x/d")
    seen, verdict, reason = at(G, x=1.0, d=0.0)
    assert seen.counts and seen.met and verdict == "FAULT" and "DIVBYZERO" in reason
    assert G.met == 1 and not G.blocked and not G.doubtful


def test_reading_finite_and_the_c_inf_blocks(lab):
    G = lab("x d", "x/d", "x/(d + 1.0f)")
    seen, verdict, _ = at(G, x=1.0, d=0.0)
    assert seen.status == ieee.BLOCKED and verdict == "UNKNOWN"
    assert G.number_blocked == 1 and G.blocked[0]["inputs"] == {"x": 1.0, "d": 0.0} and G.blocked[0]["audited"] == [INF] and G.blocked[0]["kind"] == "misread"


def test_both_finite_with_other_bits_blocks(lab):
    G = lab("x d", "x + d", "x - d")
    assert G.see({"x": 1.0, "d": 2.0**-20}).status == ieee.BLOCKED and G.blocked
    assert G.see({"x": 1.0, "d": 0.0}).counts


def test_reading_inf_and_the_c_finite_blocks(lab):
    G = lab("x d", "x/(d + 1.0f)", "x/d")
    assert at(G, x=1.0, d=0.0)[0].status == ieee.BLOCKED and G.blocked


def test_the_zero_of_fmax_is_unknown(lab):
    G = lab("x d", "1.0f/fmaxf(x, d)")
    seen, verdict, _ = at(G, x=0.0, d=-0.0)
    assert seen.status == ieee.UNKNOWN and verdict == "UNKNOWN" and not G.blocked and len(G.doubtful) == 1


def test_a_blocked_line_names_pow(lab):
    G = lab("x d", "powf(x, 2.0f) + d", "powf(x, 2.0f) - d")
    assert "powf" in G.see({"x": 1.0, "d": 1.0}).reason and "-fno-builtin-pow" in G.blocked[0]["reason"]


def stub(monkeypatch, audited, other, on=("DIVBYZERO",), more=None):
    monkeypatch.setattr(gate.Gate, "run", lambda self, which, env: (
        ([audited], set(on)) if which == "audited" else ([other], set(on if more is None else more))))


def test_two_builds_that_are_finite_and_different(lab, monkeypatch):
    G = lab("x d", CLIP.format("x/d"))
    stub(monkeypatch, 5.0, 4.0)                        # our reading met inf and gives 5: the IEEE build is not our reading
    assert not at(G, x=1.0, d=0.0)[0].counts
    stub(monkeypatch, 4.0, 5.0)                        # it agrees with the IEEE build, but the audited one differs
    seen, verdict, _ = at(G, x=2.0, d=0.0)
    assert seen.status == ieee.UNKNOWN and verdict == "UNKNOWN" and seen.said()["audited"] == [4.0] and seen.said()["IEEE"] == [5.0]
    stub(monkeypatch, 0.5, 0.25)                       # our reading is finite and is the audited build: a note
    seen = G.see({"x": 1.0, "d": 2.0})
    assert seen.counts and seen.note and G.notes == 1
    stub(monkeypatch, 0.5, NAN)                        # the IEEE build has NaN where our reading is finite
    assert G.see({"x": 1.5, "d": 3.0}).status == ieee.UNKNOWN


def test_a_reading_of_the_whole_that_is_missing(lab):
    G = lab("x d", "x/d")
    G.paths, G.why = None, "not joined"
    seen, verdict, reason = at(G, x=1.0, d=0.0)
    assert seen.status == ieee.UNKNOWN and verdict == "UNKNOWN" and "not joined" in reason
    assert G.report()["not checked"] == "not joined"


# the two-build rule --------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("audited, other, right, want", [
    (INF, NAN, None, "FAULT"), (INF, 1.0, 1, "UNKNOWN"), (1.0, INF, 1, "UNKNOWN"), (1.0, INF, 3, "UNKNOWN"), (INF, 1.0, 3, "UNKNOWN"),
    (1.0, 1.0, 3, "FAULT"), (1.0, 3.0, 1, "UNKNOWN"), (1.0, 1.0, 1, "UNKNOWN"), (1.0, 1.0, None, "UNKNOWN")])
def test_the_rule(audited, other, right, want):
    verdict, reason = gate.division_by_zero([audited], [other], None if right is None else [Q(right)], [Q(3)])
    assert verdict == want
    if math.isfinite(audited) != math.isfinite(other):
        assert "only" in reason and str(audited) in reason and str(other) in reason


def test_zero_over_zero_in_both_builds(lab):
    G = lab("x d", "x/d")
    seen, verdict, reason = at(G, x=0.0, d=0.0)
    assert not G.one and verdict == "FAULT" and "INVALID" in reason
    assert all(not math.isfinite(seen.outputs[b][0]) for b in ("audited", "IEEE"))


def test_one_build_is_enough_without_the_flags(lab):
    G = lab("x d", "x/d", cflags=[])
    assert G.one and G.code["audited"] is G.code["IEEE"] and at(G, x=1.0, d=0.0)[1] == "FAULT"
    assert not any(gate.one_build(["-O2", f]) for f in gate.NOT_IEEE)


# the exception flags -------------------------------------------------------------------------------------------------
def without_double(monkeypatch, G):
    """The flags alone: the check in double also stops what they stop."""
    monkeypatch.setattr(G, "further", lambda seen: None)
    return G


def test_an_overflow_read_as_a_division_by_zero(lab, monkeypatch):
    G = without_double(monkeypatch, lab("x d", "x/(d + 2e-38f)", "x/d"))
    seen, verdict, reason = at(G, x=10.0, d=0.0)
    assert seen.counts and verdict == "UNKNOWN" and "OVERFLOW" in reason and len(G.undecided) == 1
    seen, verdict, reason = at(lab("x d", "x/(d + 2e-38f)", "x/d"), x=10.0, d=0.0)
    assert not seen.counts and verdict == "UNKNOWN" and "differ in double" in reason


def test_an_overflow_read_as_a_division_by_zero_and_clipped(lab):
    G = lab("x d", CLIP.format("x/(d + 2e-38f)"), CLIP.format("x/d"))
    seen, verdict, reason = at(G, right=1, x=10.0, d=0.0)
    assert seen.counts and seen.C == [5.0] and verdict == "UNKNOWN" and "OVERFLOW" in reason


def test_a_term_that_rounds_away_passes_the_flags_and_not_double(lab, monkeypatch):
    args = "x a b", "x/((a + 1e-12f) - b)", "x/(a - b)"
    seen, verdict, _ = at(without_double(monkeypatch, lab(*args)), x=1.0, a=1.0, b=1.0)
    assert verdict == "FAULT" and seen.said()["flags"] == {"audited": ["DIVBYZERO", "INEXACT"], "IEEE": ["DIVBYZERO", "INEXACT"]}
    seen, verdict, reason = at(lab(*args), x=1.0, a=1.0, b=1.0)
    assert seen.status == ieee.UNKNOWN and verdict == "UNKNOWN" and "differ in double" in reason


def test_a_constant_that_is_zero_once_compiled(lab, monkeypatch):
    G = without_double(monkeypatch, lab("x a b", "x/((a - b) + 1e-60f)", "x/(a - b)"))
    _, verdict, reason = at(G, x=1.0, a=1.0, b=1.0)
    assert verdict == "UNKNOWN" and "1e-60f" in reason and "1e-60f" in str(G.report()["constants lost in compilation"])
    assert at(lab("x a b", "x/((a - b) + 1e-60f)", "x/(a - b)"), x=1.0, a=1.0, b=1.0)[1] == "UNKNOWN"


# our reading in double -----------------------------------------------------------------------------------------------
def ints(G, names, most=3):
    """Small whole numbers: at these a float sum loses a term of 1e-12, and a - b is often 0."""
    rng = random.Random(1)
    return [{n: float(rng.randint(-most, most)) for n in names.split()} for _ in range(60)]


def test_a_constant_rounded_away_without_a_flag(lab):
    args = "x d", "x/(d + (1.0f + 1e-12f))", "x/(d + 1.0f)"
    G = lab(*args)
    seen, verdict, reason = at(G, x=1.0, d=-1.0)
    assert seen.status == ieee.UNKNOWN and verdict == "UNKNOWN" and "differ in double" in reason and not G.blocked
    assert not math.isfinite(seen.C[0]) and seen.raised["audited"] == {"DIVBYZERO"}     # nothing else shows it


def test_rule_5_in_double_blocks(lab):
    G = lab("u a", "(u - a) + 1e12f*((1.0f + 1e-12f*a) - 1.0f)", "u - a")
    envs = ints(G, "u a")
    assert all(ieee.compare(ieee.carry(G.table, G.paths, e), G.run("audited", e)[0], G.run("IEEE", e)[0]).status == ieee.AGREES for e in envs)
    assert not G.blocked
    c = G.in_double(envs, {}, 50)
    assert c.status == ieee.BLOCKED and G.blocked[0]["kind"] == "misread" and "differ in double" in G.blocked[0]["reason"] and G.number_blocked == len(c.mismatches) > 0
    assert G.report()["rule 5 in double"]["status"] == ieee.BLOCKED


def test_a_term_that_double_loses_too_is_still_open(lab):
    """Documents the gap: 1.0f + 1e-20f read as 1 passes everything."""
    G = lab("x d", "x/(d + (1.0f + 1e-20f))", "x/(d + 1.0f)")
    assert G.in_double(ints(G, "x d"), {}, 200).status == ieee.AGREES
    assert at(G, x=1.0, d=-1.0)[1] == "FAULT"


def test_no_copy_in_double(lab, monkeypatch):
    def stop(*_):
        raise double.Stopped("j0f has no known double")
    monkeypatch.setattr(double, "doubled", stop)
    G = lab("x d", "x/d")
    seen, verdict, reason = at(G, x=1.0, d=0.0)
    assert seen.status == ieee.UNKNOWN and verdict == "UNKNOWN" and "j0f" in reason
    c = G.in_double(ints(G, "x d"), {}, 50)
    assert c.status == ieee.UNKNOWN and "j0f" in c.reason and not G.blocked and "j0f" in str(G.report()["commands"])


def test_a_path_that_only_float_takes_does_not_block(lab):
    G = lab("x", "{ if (x + 1e-12f == x) return 2.0f*x; return x; }")
    c = G.in_double([{"x": 1.0}, {"x": 2.0}], {"x": "pos"}, 0)
    assert c.status != ieee.BLOCKED and not G.blocked and G.report()["rule 5 in double"].get("paths not checked in double", []) == c.not_checked
    assert c.not_checked


def test_a_correct_reading_has_no_mismatch_in_double(lab):
    G = lab("x d", CLIP.format("sqrtf(fabsf(x))/d + 0.1f*x"))
    assert G.in_double(ints(G, "x d"), {}, 200).status == ieee.AGREES and not G.blocked
    assert all(G.see(e).counts for e in ints(G, "x d")[:20] if e["d"])


@pytest.mark.parametrize("body, x", [("x/d", 1.0), ("x/d", 0.0), ("sqrtf(x) + d", -1.0), ("powf(x, 1.5f) + d", -0.5)])
def test_real_faults_count(lab, body, x):
    assert at(lab("x d", body), x=x, d=0.0)[1] == "FAULT"


def test_a_clipped_fault_counts_if_its_value_is_off(lab):
    G = lab("x d", CLIP.format("x/d"))
    _, verdict, reason = at(G, right=1, x=1.0, d=0.0)
    assert verdict == "FAULT" and "rests on our reading" in reason
    assert at(G, right=5, x=1.0, d=0.0)[1] == "UNKNOWN"
    assert at(G, x=1.0, d=0.0)[1] == "UNKNOWN"         # no textbook value: only inf or NaN would show it


def test_a_real_fault_beside_an_overflow(lab):
    G = lab("x d y", "x/d + y*y")
    assert at(G, x=1.0, d=0.0, y=1.0)[1] == "FAULT" and at(G, x=1.0, d=0.0, y=2.0**100)[1] == "UNKNOWN"


def test_flags_in_one_build_only(lab, monkeypatch):
    G = lab("x d", "x/d")
    stub(monkeypatch, INF, INF, ("DIVBYZERO",), ())
    assert at(G, x=1.0, d=0.0)[1] == "UNKNOWN"
    stub(monkeypatch, INF, INF, (), ("DIVBYZERO",))
    assert at(G, x=2.0, d=0.0)[1] == "UNKNOWN"


def test_flags_from_before_the_call_do_not_stay(lab):
    G = lab("x d", "x/d")
    assert G.see({"x": 1.0, "d": 0.0}).raised["audited"] == {"DIVBYZERO"}
    assert G.see({"x": 1.0, "d": 2.0}).raised == {"audited": set(), "IEEE": set()}


def test_the_undefined_operation_must_be_in_our_reading(lab):
    G = lab("x d", "x/d")
    assert at(G, right=9, x=1.0, d=2.0)[1] == "UNKNOWN"


# the hook ------------------------------------------------------------------------------------------------------------
def test_a_further_check_can_stop_a_state(lab, monkeypatch):
    def further(self, seen):
        seen.status, seen.reason = ieee.BLOCKED, "stopped by the further check"
    G = lab("x d", "x/d")
    monkeypatch.setattr(gate.Gate, "further", further)
    seen, verdict, _ = at(G, x=1.0, d=0.0)
    assert not seen.counts and verdict == "UNKNOWN" and "further check" in G.blocked[0]["reason"] and G.blocked[0]["kind"] == "other"
    assert G.see(seen.env) is seen and G.states == 1
