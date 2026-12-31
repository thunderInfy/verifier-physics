"""What the comparison of our reading with the C does to the verdicts of the judge: the two-build rule in the hunts of H13 and
V3, skipped inputs, a blocked audit, and paths of the estimator that only states with vacuum reach.

A misreading is made by changing the C file on disk after the mapping (and with it our reading) was loaded.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -q research/code-audit/hllc/test_judge_gate.py
"""
import json
import math
import os
import sys

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import empties  # noqa: E402
import gate  # noqa: E402
import hunts as H  # noqa: E402
import judge  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import proofs  # noqa: E402
import reading  # noqa: E402
import scan  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

NAN, INF = math.nan, math.inf


# the two-build rule in the hunts of H13 and V3, with stubbed outputs ----------------------------------------------------
PLANTS = {  # an undefined operation in our reading: (text of the estimator, changes in face.c)
    "H13": (own.c_file("min/max", ("/ (ml - mr)", "/ (ml + mr)")), ()),
    "V3": (own.c_file("min/max"), [("un = at + a;", "un = at + a / at;"), ("un = at - a;", "un = at - a / at;")]),
}
HUNT = {"H13": H.h13, "V3": H.v3}


def lab(folder, rule):
    m = mapping.load(str(own.solver(folder, PLANTS[rule][0], PLANTS[rule][1], cflags=["-ffinite-math-only", "-fno-signed-zeros"])))
    S = reading.read(m, 0)
    build = os.path.join(folder, "build")
    os.makedirs(build)
    return S, H.lab(S, build)


@pytest.fixture(params=["H13", "V3"])
def stubbed(request, tmp_path, monkeypatch):
    """hunt(audited, IEEE): the witnesses of the rule and the gate, if both builds gave these numbers at every state where our
    reading meets inf or NaN. "right": what the correct solver gives there."""
    rule = request.param
    monkeypatch.setattr(H, "SIZE", dict.fromkeys(H.SIZE, 30))
    m = mapping.load(str(own.solver(tmp_path / "right", own.c_file("min/max"))))
    right = H.lab(reading.read(m, 0), str(tmp_path))["gate"]
    run, compare = gate.Gate.run, gate.Gate.compare

    def hunt(audited, other):
        S, L = lab(tmp_path / "wrong", rule)
        mine = L["gate"]

        def stub(self, which, env):
            if self is not mine or gate.ieee.carry(self.table, self.paths, env).finite:
                return run(self, which, env)
            x = {"audited": audited, "IEEE": other}[which]
            return (run(right, which, env)[0] if x == "right" else [x] * len(self.order)), {"DIVBYZERO"}

        def agrees(self, env, outputs):
            got, answer = compare(self, env, outputs)
            if self is mine and not got.finite:
                answer = gate.ieee.Answer(gate.ieee.AGREES, "stubbed", None, outputs)
            return got, answer
        monkeypatch.setattr(gate.Gate, "run", stub)
        monkeypatch.setattr(gate.Gate, "compare", agrees)
        found = list(HUNT[rule](S, L))
        assert mine.met
        return [(k, detail) for k, detail in found if detail.get("undefined")], mine      # a finite wrong flux is not meant here
    return hunt


def test_both_builds_show_it(stubbed):
    found, _ = stubbed(NAN, INF)
    assert found


@pytest.mark.parametrize("audited,other", [(NAN, 1e30), (NAN, "right"), (1e30, NAN), ("right", NAN)],
                         ids=["audited only, other off", "audited only", "IEEE only, audited off", "IEEE only"])
def test_one_build_shows_it(stubbed, audited, other):
    found, G = stubbed(audited, other)
    assert not found and G.undecided
    said = next(x for x in G.undecided if "only, so it is not evidence" in x["reason"])
    assert "audited" in said and "IEEE" in said


def test_neither_build_shows_it_and_the_value_is_off(stubbed):
    assert stubbed(1e30, 1e30)[0]


def test_neither_build_shows_it_and_the_value_is_right(stubbed):
    found, G = stubbed("right", "right")
    assert not found and "neither build shows it" in G.undecided[0]["reason"]


# skipped inputs ---------------------------------------------------------------------------------------------------------
def test_a_path_with_skipped_inputs_only_is_not_hit(tmp_path, monkeypatch):
    """Every state of this path meets NaN in our reading, so no state of it was compared: the audit is blocked."""
    monkeypatch.setattr(scan, "QUIET", 2)
    text = own.c_file("min/max", ("/* before S* */", "  if (pl > 2.0f * pr) right = right + (pl - pr - pl + pr) / (ul - ul);"))
    m = mapping.load(str(own.solver(tmp_path, text)))
    J, S = w.reading_of(m, 0, str(tmp_path)), reading.read(m, 0)
    given = jj.states_for(J, 60)
    out = w.as_joined(J, given, S, True)
    assert sum(env_l[3] > 2 * env_r[3] for _, env_l, env_r in given) and out["skipped"]
    assert out["verdict"] == "UNKNOWN" and out["open"] and out["not hit"]
    assert "not hit" in jj.blocked({"(ii-a)": out})[0] and jj.kinds({"(ii-a)": out}) == ["not hit"]
    assert [k for k, _ in judge.reasons({"(ii-a)": out}, {"differ": 0}, [])] == ["not hit"]


INF_IN_C = ("    sample(ql, qr, dim, at, sl, sm, sr, out);\n", "    sample(ql, qr, dim, at, sl, sm, sr, out);\n"
            "    if (ql->p == qr->p) out->f[0] = 1.0f / (ql->p - qr->p);\n")


def change(folder, name, old, new):
    path = os.path.join(folder, name)
    with open(path) as f:
        text = f.read()
    with open(path, "w") as f:
        f.write(own.changed(text, (old, new)))


def test_inf_in_the_c_only_is_a_mismatch(tmp_path):
    m = mapping.load(str(own.solver(tmp_path, own.c_file("min/max"))))
    change(tmp_path, "face.c", *INF_IN_C)
    J, S = w.reading_of(m, 0, str(tmp_path)), reading.read(m, 0)
    out = w.as_joined(J, jj.states_for(J, 20), S, True)
    assert out["verdict"] == "BLOCKED"
    assert not all(map(math.isfinite, out["witness"]["C"])) and all(map(math.isfinite, out["witness"]["read"]))


# the whole judge ----------------------------------------------------------------------------------------------------------
def test_a_misreading_blocks_the_whole_audit(tmp_path, monkeypatch):
    """The build and the notes of the mapping are in the report; the block is printed before every verdict."""
    path = str(own.solver(tmp_path, own.c_file("min/max"), build=["-O1", "-std=c11"], notes=["a note of ours"]))
    load = mapping.load

    def misread(p):
        m = load(p)
        m["directions"] = m["directions"][:1]               # one direction is enough here
        change(tmp_path, "face.c", *INF_IN_C)
        return m
    monkeypatch.setattr(mapping, "load", misread)
    record = judge.judge(path)
    r = record["directions"][0]
    assert r["blocked"] and "VERIFIED" not in {x["verdict"] for x in r["verdicts"].values()}
    assert r["verdicts"]["H3"]["without_the_block"] == "VERIFIED" and "blocked" in r["verdicts"]["H3"]["reason"]
    assert "FAULT" not in {x["verdict"] for x in r["verdicts"].values()}       # no witness at a state that is not our reading
    assert any(g.get("function") == "face" for g in r["gates"])
    text = judge.summary(record)
    assert "-O1 -std=c11" in text and "a note of ours" in text and "gcc" in text
    assert text.index("THE AUDIT IS BLOCKED") < text.index("(i) ") and text.index("THE AUDIT IS BLOCKED") < text.index("  H1 ")
    assert all("skipped_inputs" in x for x in r["verdicts"].values())


# paths of the estimator that only states with vacuum reach ----------------------------------------------------------------
ONLY_VACUUM = ("/* before S* */", "  if (ur - ul >= 2.0f * (al + ar) / (GAMMA - 1.0f)) right = right + al;")
ROUTE = """  if (empties(ql, qr, dim)) {
    vacuum(ql, qr, dim, at, out);
  } else {
    estimate(ql, qr, dim, &sl, &sm, &sr);
    sample(ql, qr, dim, at, sl, sm, sr, out);
  }
"""
NONE = """  estimate(ql, qr, dim, &sl, &sm, &sr);
  sample(ql, qr, dim, at, sl, sm, sr, out);
"""
EARLY = """  estimate(ql, qr, dim, &sl, &sm, &sr);
  if (empties(ql, qr, dim)) {
    vacuum(ql, qr, dim, at, out);
  } else {
    sample(ql, qr, dim, at, sl, sm, sr, out);
  }
"""


@pytest.mark.parametrize("face", [ROUTE, NONE, EARLY], ids=["vacuum route first", "no vacuum route", "estimator first"])
def test_a_path_that_only_vacuum_reaches(tmp_path, monkeypatch, face):
    monkeypatch.setattr(scan, "QUIET", 2)
    path = own.solver(tmp_path, own.c_file("min/max", ONLY_VACUUM), [(ROUTE, face)] if face != ROUTE else ())
    if face == NONE:
        without_vacuum(path)
    m = mapping.load(str(path))
    J, S = w.reading_of(m, 0, str(tmp_path)), reading.read(m, 0)
    e, s = S["est"][0], proofs.setting(S)
    paths = S["pieces"]["estimator"]
    k, = [k for k in range(len(paths)) if empties.no_state(S, e, k)]
    assert empties.no_state(S, e, k, "vac") == (face == ROUTE)      # with the route first, no vacuum gets to the estimator
    raw = w._at(J, "estimator", J["axis"])
    said = w._empty(J, S, "estimator", tuple(raw["fixed"].items()), k, raw["paths"][k], True)
    assert w.no_vacuum(J, S, s) == (face == ROUTE)
    if face == ROUTE:
        assert said is True
        # the entry function has made the same comparison before the call: a contradiction by order alone, NaN included
        out = w.as_joined(J, jj.states_for(J, 60), S, True)
        assert out["verdict"] == "TESTED" and f"estimator paths [{k}] are shown empty for every float" in out["reason"]
        monkeypatch.setattr(w, "_by_order", lambda *a: None)        # and by the proof over the reals, when that one is not asked
        J = w.reading_of(m, 0, str(tmp_path))
        out = w.as_joined(J, jj.states_for(J, 60), S, True)
        assert out["verdict"] == "TESTED" and "no state without vacuum" in out["reason"]
    else:
        assert "states with vacuum reach the estimator" in said


def without_vacuum(path):
    with open(path) as f:
        m = json.load(f)
    m["pieces"]["vacuum_test"] = m["pieces"]["vacuum_solution"] = "none"
    with open(path, "w") as f:
        json.dump(m, f)
