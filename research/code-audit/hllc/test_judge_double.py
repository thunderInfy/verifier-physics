"""The third build, in double, through the whole judge: what it does to the verdicts (rule 5, point 3 of PROPERTIES.md), and
the check of our reading behind every difference that (ii-b) finds.

A misreading is made by changing the C file on disk after the mapping (and with it our reading) was loaded. One direction.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -q research/code-audit/hllc/test_judge_double.py
"""
import os
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import gate  # noqa: E402
import hunts  # noqa: E402
import judge  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

SAMPLE = "    sample(ql, qr, dim, at, sl, sm, sr, out);\n"
SWAP = SAMPLE, "    sample(ql, qr, dim, at, sr, sm, sl, out);\n"
P0 = 3.0313720703125                                                             # no other state of the judge has this pressure: the draws are multiples of 1/64 or coarser
STATE = {"left": (Q(1), Q(1, 4), Q(1, 2), Q(P0)), "right": (Q(1, 2), Q(-1, 2), Q(1, 4), Q(1))}   # rho, normal and transverse velocity, p
ZERO_IN_DOUBLE = "((0.1f + 1e-30f) + 0.6f) - 0.7f"                         # 6e-8 in float, 1e-30 exactly


def change(folder, name, *changes):
    path = os.path.join(folder, name)
    with open(path) as f:
        text = f.read()
    with open(path, "w") as f:
        f.write(own.changed(text, *changes))


def audit(folder, monkeypatch, face=(), misread=(), estimate=(), more=False, right=STATE["right"]):
    """(the record of direction 0, its summary, J of the joining). misread: changes in face.c that our reading does not see;
    estimate: the same in estimate.c. more: (ii-b) also gets one state that (ii-a) and rule 5 do not have."""
    path, kept = str(own.solver(folder, own.c_file("min/max"), face=face)), {}
    load, intended = mapping.load, w.as_intended

    def loaded(p):
        m = load(p)
        m["directions"] = m["directions"][:1]
        change(folder, "face.c", *misread)
        change(folder, "estimate.c", *estimate)
        return m

    def with_one_more(J, given, found):
        kept["J"] = J
        if more:
            extra = w.inputs_for(J, [(STATE["left"], right)])
            assert extra and not any(e["ql.p"] == P0 for e, _, _ in given)
            given = [*given, *extra]
        return intended(J, given, found)
    monkeypatch.setattr(hunts, "SIZE", dict.fromkeys(hunts.SIZE, 40))              # the hunts are not what these tests are about
    monkeypatch.setattr(mapping, "load", loaded)
    monkeypatch.setattr(w, "as_intended", with_one_more)
    record = judge.judge(path)
    r = record["directions"][0]
    for n, v in r["verdicts"].items():
        print(n, v["verdict"], v["reason"][:250])
    print(r["blocked"])
    return r, judge.summary(record), kept["J"]


def joining(r):
    return {c: v for c, v in r["joining"].items()}


def mismatches(r):
    """What blocks the audit, without the paths that no input hit (rule 5 lists them too; a swapped call leaves some)."""
    return [x for x in r["blocked"] if "not hit" not in x]


def rest_agrees(r):
    """(ii-a) and rule 5, float and double, have seen no misreading."""
    assert joining(r)["(ii-a)"]["verdict"] != "BLOCKED"
    assert all(g["rule 5 in double"]["status"] == "agrees" for g in r["joining_facts"]["gates"])
    assert not any("rule 5" in x or "(ii-a):" in x for x in mismatches(r))


# (ii-b) ---------------------------------------------------------------------------------------------------------------------
def test_a_misreading_that_only_the_state_of_ii_b_shows(tmp_path, monkeypatch):
    bad = SAMPLE, SAMPLE + "    if (ql->p == 3.0313720703125f) out->f[0] = 2.0f * out->f[0];\n"
    r, text, _ = audit(tmp_path, monkeypatch, misread=[bad], more=True)
    rest_agrees(r)
    v = joining(r)["(ii-b)"]
    assert v["verdict"] == "BLOCKED" and v["witness"]["inputs"]["ql.p"] == P0 and v["witness"]["build"] == "reading"
    assert "FAULT" not in {x["verdict"] for x in (*joining(r).values(), *r["verdicts"].values())}
    assert r["blocked"] and "THE AUDIT IS BLOCKED (misread): (ii-b): " in text and str(P0) in text
    assert len(r["blocked_kinds"]) == len(r["blocked"]) and "misread" in r["kinds"] and "double stopped" not in r["kinds"]


def test_a_misreading_that_only_double_shows_beside_a_real_swap(tmp_path, monkeypatch):
    bad = ("    sample(ql, qr, dim, at, sr, sm, sl, out);\n", "    sample(ql, qr, dim, at, sr, sm, sl, out);\n"
           "    if (ql->p == 3.0313720703125f) out->f[0] = out->f[0] + 1e12f * ((1.0f + 1e-12f) - 1.0f);\n")
    r, _, _ = audit(tmp_path, monkeypatch, face=[SWAP], misread=[bad], more=True)
    rest_agrees(r)
    v = joining(r)["(ii-b)"]
    assert v["verdict"] == "BLOCKED" and v["witness"]["build"] == "double" and v["witness"]["inputs"]["ql.p"] == P0
    assert joining(r)["(i)"]["verdict"] == "UNKNOWN" and "BLOCKED" in joining(r)["(i)"]["reason"] and mismatches(r)


def test_a_real_swap(tmp_path, monkeypatch):
    r, _, _ = audit(tmp_path, monkeypatch, face=[SWAP], more=True)
    rest_agrees(r)
    v = joining(r)["(ii-b)"]
    assert v["verdict"] == "FAULT" and v["witness"]["inputs"] and joining(r)["(i)"]["verdict"] == "FAULT" and not mismatches(r)


def test_a_real_swap_and_no_copy_in_double(tmp_path, monkeypatch):
    """Then nothing is VERIFIED about the C and no witness counts, with the name of the function."""
    other = "static int empties(", "float unused(float x);\nfloat unused(float x)\n{\n  return j0f(x);\n}\n\nstatic int empties("
    r, text, _ = audit(tmp_path, monkeypatch, face=[SWAP, other])
    out = {**joining(r), **r["verdicts"]}
    assert joining(r)["(ii-b)"]["verdict"] == joining(r)["(i)"]["verdict"] == "UNKNOWN" and "j0f" in joining(r)["(ii-b)"]["reason"]
    assert not {"FAULT", "BLOCKED", "VERIFIED"} & {v["verdict"] for v in out.values()} and not mismatches(r)
    assert any(v.get("without_the_block") == "VERIFIED" and "j0f" in v["reason"] for v in out.values()) and "j0f" in text


@pytest.mark.parametrize("zero", ["float", "double"])
def test_a_difference_only_where_our_reading_meets_inf(tmp_path, monkeypatch, zero):
    """One path of the entry function passes something else than SR. It is inf there: in both types, or in double only.
    The sum hides the pressure from `wiring.thresholds`: with ql->p == P0 the judge finds the state itself, before (ii-b)."""
    by = {"float": "ql->p - 3.0313720703125f", "double": ZERO_IN_DOUBLE}[zero]
    wrong = SAMPLE, ("    if (ql->p + ql->p == 6.062744140625f) {\n      sample(ql, qr, dim, at, sl, sm, 1.0f / (%s), out);\n    } else {\n  %s    }\n"
                     % (by, SAMPLE))
    r, _, J = audit(tmp_path, monkeypatch, face=[wrong], more=True, right=(Q(1), Q(-3, 2), Q(1, 4), Q(1)))
    v = joining(r)["(ii-b)"]
    assert v["verdict"] == "UNKNOWN" and f"our reading meets inf or NaN there in {zero}" in v["reason"] and str(P0) in v["reason"]
    assert joining(r)["(i)"]["verdict"] == "UNKNOWN" and not mismatches(r)


def test_all_correct(tmp_path, monkeypatch):
    r, text, _ = audit(tmp_path, monkeypatch, more=True)
    rest_agrees(r)
    assert joining(r)["(ii-b)"]["verdict"] == "TESTED" and joining(r)["(i)"]["verdict"] == "VERIFIED"
    assert not {"FAULT", "BLOCKED"} & {v["verdict"] for v in (*joining(r).values(), *r["verdicts"].values())}
    assert not r["blocked"] and r["verdicts"]["H3"]["verdict"] == "VERIFIED" and "in double, face: agrees" in text


def test_a_block_goes_before_a_fault(monkeypatch):
    """The answers of (ii-a), in any order: one misreading blocks, a FAULT stands beside a state that says nothing."""
    J = {"m": {}, "uncut": {}, "test": None, "gate": type("G", (), {"see": lambda *_: type("S", (), {"counts": True})})()}
    monkeypatch.setattr(w, "joined", lambda J, env, *_: {"out": [1.0], "route": "hllc", "est": None})
    monkeypatch.setattr(w, "call", lambda J, name, env: [2.0])
    monkeypatch.setattr(w, "same", lambda J, x, y: x == y)
    monkeypatch.setattr(w, "flux_sizes", lambda *_: [1])
    monkeypatch.setattr(w, "read_right", lambda J, env: (env["is"], "why", {}))
    for answers, verdict in ((["agrees", "blocked"], "BLOCKED"), (["blocked", "agrees", "inf or NaN"], "BLOCKED"),
                             (["inf or NaN", "agrees"], "FAULT"), (["no copy", "inf or NaN"], "UNKNOWN"), (["agrees"], "FAULT")):
        assert w.as_intended(J, [({"is": x}, None, None) for x in answers], [])["verdict"] == verdict


# rule 5 in double -----------------------------------------------------------------------------------------------------------
def test_a_term_lost_in_float_blocks(tmp_path, monkeypatch):
    """The C has a term in the flux that is 0 in float for every rho below 59.6046, and at least 0.119 above (where a large
    rho * ul can still absorb it). In double it is there for ordinary rho, and our reading differs: a mismatch of rule 5."""
    bad = "  float fl0 = ql->rho * ul;", "  float fl0 = ql->rho * ul + 1e6f * ((1.0f + 1e-9f * ql->rho) - 1.0f);"
    r, text, _ = audit(tmp_path, monkeypatch, misread=[bad])
    v = joining(r)["(ii-a)"]
    assert v["verdict"] == "BLOCKED" and "they differ in double" in v["reason"] and mismatches(r)
    assert not {"FAULT", "VERIFIED"} & {v["verdict"] for v in r["verdicts"].values()}
    assert r["verdicts"]["H3"]["without_the_block"] == "VERIFIED" and "in double, face: blocked" in text


def test_an_entry_function_too_large_to_be_read_whole(tmp_path, monkeypatch):
    """Its pieces are compared one by one, and the report says that the whole was not."""
    monkeypatch.setattr(gate, "MOST", 2)
    m = mapping.load(str(own.solver(tmp_path, own.c_file("min/max"))))
    x, facts, _ = jj.direction(m, 0, str(tmp_path / "b"), states=30)
    done = {g["function"]: g.get("rule 5 in double", {}) for g in facts["gates"]}
    assert done["face"]["status"] == "UNKNOWN" and "not compared whole in double" in done["face"]["reason"]
    assert {done[f]["status"] for f in ("sample", "estimate", "vacuum")} == {"agrees"} and not jj.blocked(x)
    assert any("not compared whole in double" in line for line in jj.shown_double(facts))


@pytest.mark.parametrize("name", ["map.json", "map12.json"])
def test_states_that_are_arrays(tmp_path, name):
    """An element of an array goes in or comes out: those our reading uses are drawn, and nothing stops the check."""
    m = mapping.load(os.path.join(HERE, "examples", "indices", name))
    x, facts, _ = jj.direction(m, m["directions"][0], str(tmp_path), states=30)
    done = [g["rule 5 in double"] for g in facts["gates"]]
    assert len(done) == 2 and {c["status"] for c in done} == {"agrees"} and min(c["inputs"] for c in done) > jj.DOUBLE_SAMPLES
    assert facts["not checked in double"] is None and x["(i)"]["verdict"] == "VERIFIED" and not jj.blocked(x)


@pytest.mark.parametrize("where", ["the check", "the build"])
def test_a_piece_that_stops_does_not_lose_a_mismatch_of_another(tmp_path, monkeypatch, where):
    """The double check of one piece raises after another piece was found misread: blocked, and nothing is VERIFIED."""
    monkeypatch.setattr(gate, "MOST", 2)
    m = mapping.load(str(own.solver(tmp_path, own.c_file("min/max"))))
    check, build, done = gate.Gate.in_double, gate.Gate.__init__, []

    def in_double(self, *a):
        c = check(self, *a)
        if self.function == "sample":
            self.blocked.append({"function": "sample", "reason": "a planted mismatch", "inputs": None})
            self.number_blocked += 1
            done.append("sample")
        if self.function == "vacuum" and where == "the check":
            raise ValueError("planted stop")
        return c

    def init(self, m, F, r, folder, *a, **k):
        if folder.endswith("vacuum_solution_gate") and where == "the build":
            raise ValueError("planted stop")
        build(self, m, F, r, folder, *a, **k)
    monkeypatch.setattr(gate.Gate, "in_double", in_double)
    monkeypatch.setattr(gate.Gate, "__init__", init)
    x, facts, _ = jj.direction(m, 0, str(tmp_path / "b"), states=30)
    assert done and x["(ii-a)"]["verdict"] == "BLOCKED" and "a planted mismatch" in x["(ii-a)"]["reason"]
    assert "vacuum: the check in double stopped: ValueError: planted stop" in facts["not checked in double"]
    assert any("a planted mismatch" in line for line in jj.blocked(x)) and "VERIFIED" not in {v["verdict"] for v in x.values()}


# a check that stops keeps what it found ---------------------------------------------------------------------------------------
LOST = "  float fl0 = ql->rho * ul;", "  float fl0 = ql->rho * ul + 1e12f * ((1.0f + 1e-12f) - 1.0f);"              # 0 in float, 1 in double


def stop_after(f, calls):
    left = [calls]

    def g(*a, **k):
        left[0] -= 1
        if left[0] < 0:
            raise ValueError("planted stop")
        return f(*a, **k)
    return g


@pytest.mark.parametrize("misread, calls", [([LOST], 3), ([LOST], 0), ([], 3)])
def test_the_check_in_double_stops(tmp_path, monkeypatch, misread, calls):
    """After a mismatch: blocked in both halves. With none before it: nothing is VERIFIED, and nothing is blocked."""
    check = gate.double.check_reading

    def stops(table, paths, code, *a):
        monkeypatch.setattr(code, "call", stop_after(code.call, calls), raising=False)
        return check(table, paths, code, *a)
    monkeypatch.setattr(gate.double, "check_reading", stops)
    r, text, _ = audit(tmp_path, monkeypatch, misread=misread)
    v, found = joining(r)["(ii-a)"], bool(misread and calls)
    assert "stopped: ValueError: planted stop" in r["joining_facts"]["not checked in double"] and "planted stop" in text
    assert not {"FAULT", "VERIFIED"} & {x["verdict"] for x in (*joining(r).values(), *r["verdicts"].values())}
    assert r["verdicts"]["H3"]["without_the_block"] == "VERIFIED"
    assert v["verdict"] == ("BLOCKED" if found else "TESTED") and bool(mismatches(r)) == found
    assert ("misread" in r["kinds"]) == ("misread" in jj.kinds(joining(r))) == found and "double stopped" in r["kinds"]
    assert all(k == "misread" for k, x in zip(r["blocked_kinds"], r["blocked"]) if x in mismatches(r))
    assert "nothing is VERIFIED about the C (double stopped): " in text and ("THE AUDIT IS BLOCKED (misread): " in text) == found
    if found:
        assert "they differ in double" in v["reason"] and "stopped: ValueError: planted stop" in v["reason"]


@pytest.mark.parametrize("check", ["(ii-a)", "(ii-b)"])
@pytest.mark.parametrize("first", ["a mismatch", "nothing"])
def test_the_float_check_stops(monkeypatch, check, first):
    """The same for the comparisons of the joined pieces in float: a state that was misread blocks, whatever stops later."""
    def joined(J, env, *_, **__):
        if env["is"] == "stop":
            raise ValueError("planted stop")
        return {"out": [1.0], "route": "hllc", "est": None, "path": 0, "hits": []}
    monkeypatch.setattr(w, "joined", joined)
    monkeypatch.setattr(w, "_scanned", lambda *_: [])
    monkeypatch.setattr(w, "arguments", lambda *_: [])
    monkeypatch.setattr(w, "call", lambda J, name, env: [2.0 if env["is"] == "a mismatch" else 1.0])
    monkeypatch.setattr(w, "same", lambda J, x, y: x == y)
    monkeypatch.setattr(w, "read_right", lambda J, env: ("blocked", "misread there", {}))
    J = {"m": {}, "uncut": {}, "test": None}
    v = jj.judge_wiring(J, {}, [({"is": x}, None, None) for x in (first, "stop")], False)[check]
    assert "the check stopped: ValueError: planted stop" in v["reason"]
    assert v["verdict"] == ("BLOCKED" if first == "a mismatch" else "UNKNOWN")
    assert first == "nothing" or v["witness"]["inputs"] == {"is": first}
    assert jj.kinds({check: v}) == ["misread"] * (first == "a mismatch") and bool(jj.blocked({check: v})) == (first == "a mismatch")


@pytest.mark.parametrize("planted", [True, False])
def test_the_comparison_of_the_estimator_and_the_rest_stops(tmp_path, monkeypatch, planted):
    """The outputs of the C are changed in the states that are kept: a C that the reading misses gives no states at all."""
    m = mapping.load(str(own.solver(tmp_path, own.c_file("min/max"))))
    S = reading.read(m, m["directions"][0])
    L = hunts.lab(S, str(tmp_path / "b"))
    whole = judge.join_check({"S": S, "L": L})                                     # draws the states
    assert whole["compared"] > 1000 and whole["differ"] == 0 and "message" not in whole
    for r in [r for x in L["pools"].values() for r in x["out"]] if planted else []:
        r["C"] = [x + 1.0 for x in r["C"]]
    monkeypatch.setattr(hunts, "numbers", stop_after(hunts.numbers, 200))
    r = judge.join_check({"S": S, "L": L})
    said = judge.why_blocked({}, r, [])
    assert "planted stop" in r["message"] and bool(r["differ"]) == bool(said) == planted
    assert r["differ"] < whole["compared"] and "planted stop" in said[0] if planted else r["compared"] == 0
