"""benchmark/artifact_harvest/loader_v2.py (round-2 schema-v2 loader) on synthetic sources, the committed round-1
records of the three round-1 typed artifacts (no new fields used) and a hand-written v2 version of the round-1 pyGIMLi
record (tests/fixtures/round2_loader/). No round-2 record is read. Tests that need a clone under /tmp/harvest/clones
are skipped without it; each has a synthetic twin that always runs."""

from __future__ import annotations

import copy
import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "benchmark" / "artifact_harvest"))

import loader as LO                                       # noqa: E402
import loader_v2 as L2                                    # noqa: E402
from physverify import rk_round2 as RR                    # noqa: E402
from physverify.schemes.checks import VERIFIED            # noqa: E402

FIX = ROOT / "tests" / "fixtures" / "round2_loader"
EXTRACTED = ROOT / "benchmark" / "artifact_harvest" / "extracted"
CLONES = Path("/tmp/harvest/clones")
LABEL = "name_" + "in_code"


# ---------------------------------------------------------------- builders

def E(pos, text, line, file="m.py", **kw):
    e = {"pos": pos, "text": text, "file": file, "line": line, "via_name": None, "computed": False,
         "outside": False, "divisor": None, "implicit_unit": None, "scope": None}
    e.update(kw)
    return e


def ART(entries, lines, form="butcher", stages=2, file="m.py", **kw):
    a = {"artifact_id": "R2.1", "form": form, "type_T": True, "step_code": False, "inactive": False,
         LABEL: None, "file": file, "lines": lines, "stages": stages, "embedded_pair": False,
         "entries": entries, "implicit_zeros": None, "attached_text": [], "remarks": "",
         "found_by_adjudicator": False, "ambiguous": False, "note": None, "doc_code_mismatch": None}
    a.update(kw)
    return a


def SO(entries, lines, stages, calls=None, file="m.py", **kw):
    a = ART(entries, lines, form="shu_osher", stages=stages, file=file, step_code=True, **kw)
    if calls is not None:
        a["rhs_calls"] = calls
    return a


def D(text, line, file="m.py"):
    return {"text": text, "file": file, "line": line}


def U(op, line, file="m.py"):
    return {"operand": op, "file": file, "line": line}


def FS(src, line, text, nth=0, file="m.py"):
    """factor_source item for the nth occurrence of `text` on `line` of `src`."""
    s = src.splitlines()[line - 1]
    i = -1
    for _ in range(nth + 1):
        i = s.index(text, i + 1)
    return {"file": file, "line": line, "col_start": i + 1, "col_end": i + len(text)}


def CALL(k, line, text, file="m.py"):
    return {"k": k, "file": file, "line": line,
            "time_arg": "absent" if text is None else {"text": text, "file": file, "line": line}}


def ev(files, art):
    return L2.evaluate_artifact(art, files.get, meta={"repository": "syn/repo", "chunk": "c1"})


def vals(entries):
    return [str(e.value) for e in entries]


# ---------------------------------------------------------------- the pyGIMLi shape (synthetic, every term written)

SSP3 = """def step(u, dt, t):
    u1 = u + dt*L(u, t)
    u2 = (3*u + 1*u1 + 0*dt*L(u, t) + 1*dt*L(u1, t))/4
    u3 = (1*u + 0*u1 + 2*u2 + 0*dt*L(u, t) + 0*dt*L(u1, t) + 2*dt*L(u2, t))/3
    return u3
"""


def ssp3(time_args=("t", "t", "t", "t"), src=SSP3):
    f = {"m.py": src}

    def fac(line, lit, nth=0):
        x = FS(src, line, lit + "*", nth)
        x["col_end"] = x["col_start"] + len(lit) - 1
        return [lit], [x]

    ents = [E("alpha[1][0]", "1", 2, implicit_unit=U("u", 2)),
            E("beta[1][0]", "1", 2, factors=["1"], factor_source=[None], implicit_unit=U("dt*L(u, t)", 2))]
    for pos, lit, nth in (("alpha[2][0]", "3", 0), ("alpha[2][1]", "1", 0)):
        ents.append(E(pos, lit, 3, divisor=D("4", 3)))
    for pos, lit, nth in (("beta[2][0]", "0", 0), ("beta[2][1]", "1", 1)):
        fa, fs = fac(3, lit, nth)
        ents.append(E(pos, lit, 3, factors=fa, factor_source=fs, divisor=D("4", 3)))
    for pos, lit in (("alpha[3][0]", "1"), ("alpha[3][1]", "0"), ("alpha[3][2]", "2")):
        ents.append(E(pos, lit, 4, divisor=D("3", 4)))
    for pos, lit, nth in (("beta[3][0]", "0", 1), ("beta[3][1]", "0", 2), ("beta[3][2]", "2", 1)):
        fa, fs = fac(4, lit, nth)
        ents.append(E(pos, lit, 4, factors=fa, factor_source=fs, divisor=D("3", 4)))
    calls = [CALL(0, 2, time_args[0]), CALL(0, 3, time_args[1]), CALL(1, 3, time_args[2]), CALL(2, 4, time_args[3])]
    return f, SO(ents, [2, 4], 3, calls)


def test_pygimli_shape_types_and_rows_2_3_are_inconsistent():
    f, art = ssp3()
    r = ev(f, art)
    assert r["row"] == "typed", (r["row"], r["all_causes"])
    it = r["items"][0]
    assert [vals(row) for row in it["A"]] == [["0", "0", "0"], ["1", "0", "0"], ["1/4", "1/4", "0"]]
    assert vals(it["b"]) == ["1/6", "1/6", "2/3"]
    assert vals(it["c"]) == ["0", "0", "0"] and it["c_status"]["status"] == "observed"
    assert it["table_kind"] == RR.INTENDED
    v = RR.verdicts(it["A"], it["b"], it["c"], orders=[3])
    assert [x["label"] for x in v["stage_times"]] == [RR.CONSISTENT, RR.INCONSISTENT, RR.INCONSISTENT]
    assert v["orders"][3]["autonomous"]["label"] == VERIFIED
    non = v["orders"][3]["nonautonomous"]
    assert non["label"] == RR.NOT_CERTIFIED
    assert "order 3 certified for autonomous problems only" in non["text"] and "rows [2, 3]" in non["text"]
    # relaxations used, and nothing else: R1 (the divisors 4 and 3), R2 (alpha[1][0]), R4 (beta[1][0] text "1")
    ids = {x["id"]: x for x in r["relaxed"]}
    assert set(ids) == {"R1", "R2", "R4"}
    assert ids["R1"]["pass_unblanked"]["G11"] is False and all(ids["R1"]["pass"].values())
    assert ids["R2"]["positions"] == ["alpha[1][0]"]


def test_pygimli_shape_with_the_ssprk3_stage_times_is_consistent():
    src = SSP3.replace("L(u1, t))/4", "L(u1, t + dt))/4").replace("L(u2, t))/3", "L(u2, t + dt/2))/3")
    f, art = ssp3(time_args=("t", "t", "t + dt", "t + dt/2"), src=src)
    r = ev(f, art)
    assert r["row"] == "typed"
    it = r["items"][0]
    assert vals(it["c"]) == ["0", "1", "1/2"]
    v = RR.verdicts(it["A"], it["b"], it["c"], orders=[3])
    assert v["orders"][3]["nonautonomous"]["label"] == VERIFIED


def test_real_pygimli_v2_record_refused_by_round1_guards_with_stage_times_read():
    """The hand-written v2 version of the round-1 pyGIMLi record (fixture): T0002.2 (order 3) is still refused by
    round-1 guards that no v2 field touches: G3 (no call on the bare-unit lines), G8 (terms absent from the code),
    B2 (k1, k2, k3 rebound; self.dt bound to dt). Its time arguments are read all the same."""
    rec = json.loads((FIX / "pygimli_v2_adjudicated.json").read_text())
    clone = CLONES / "gimli-org__pyGIMLi"
    if not clone.is_dir():
        pytest.skip("no pyGIMLi clone")
    src = LO.GitSource(clone, rec["commit"])
    if not src.has_commit():
        pytest.skip("commit not in the clone")
    res = {r["artifact_id"]: r for r in L2.load_record(rec, src, "gimli-org__pyGIMLi__c1of1")}
    r2 = res["T0002.2"]
    assert r2["row"] == "verbatim_refusal" and r2["cause"] == "G3 bare unit"
    assert {"G8 incomplete", "factor hidden in name"} <= set(r2["all_causes"])
    assert not any(r2["v2_guards"][k]["problems"] for k in r2["v2_guards"])
    assert r2["c"]["status"] == "observed" and r2["c"]["values"] == ["0", "0", "0"] and r2["c"]["t"] == "self.time"
    r3 = res["T0002.3"]
    assert r3["c"]["values"] == ["0", "1/2", "1/2", "1"] and r3["c"]["h"] == "self.dt"
    assert r3["c"]["kinds"] == [RR.INTENDED] * 4
    assert r3["row"] != "typed"
    assert res["T0002.1"]["passover_notes"] == 1


# ---------------------------------------------------------------- divisor

F90 = """subroutine tab(a, b)
  real(8) :: a(3,3), b(3)
  a(2,1) = 0.5d0
  a(3,1) = -1
  a(3,2) = 2
  b = (/ 1, 4, 1 /) / 6
end subroutine
"""


def kutta3(src=F90, div="6", dline=6, file="m.f90"):
    ents = [E("A[2][1]", "0.5d0", 3, file=file), E("A[3][1]", "-1", 4, file=file), E("A[3][2]", "2", 5, file=file)]
    ents += [E(f"b[{i}]", t, 6, file=file, divisor=None if div is None else D(div, dline, file))
             for i, t in ((1, "1"), (2, "4"), (3, "1"))]
    return {file: src}, ART(ents, [3, 6], stages=3, file=file)


def test_divisor_fortran_array_constructor():
    f, art = kutta3()
    r = ev(f, art)
    assert r["row"] == "typed", r["all_causes"]
    it = r["items"][0]
    assert vals(it["b"]) == ["1/6", "2/3", "1/6"]
    assert [e.kind for e in it["b"]] == [RR.INTENDED] * 3
    assert it["A"][1][0].kind == RR.WRITTEN and it["A"][1][0].value == Fraction(1, 2)
    assert it["A"][1][0].text == "0.5"                       # 0.5d0: same value and radius as "0.5"
    assert it["table_kind"] == RR.WRITTEN
    v = RR.verdicts(it["A"], it["b"], None, orders=[3])
    assert v["orders"][3]["autonomous"]["label"] == VERIFIED
    assert any(x["id"] == "R1" and not x["pass_unblanked"]["G11"] and x["pass"]["G11"] for x in r["relaxed"])


def test_without_the_divisor_field_round1_coverage_refuses_the_6():
    f, art = kutta3(div=None)
    r = ev(f, art)
    assert r["row"] == "coverage_refusal"
    assert any("'6'" in u for u in r["guards"]["G11"]["uncovered"])


def test_divisor_decimal_makes_the_entries_written_decimal():
    f, art = kutta3(src=F90.replace("/ 6", "/ 6.0"), div="6.0")
    r = ev(f, art)
    assert r["row"] == "typed"
    b = r["items"][0]["b"]
    assert [e.kind for e in b] == [RR.WRITTEN] * 3 and vals(b) == ["1/6", "2/3", "1/6"]


@pytest.mark.parametrize("src,div,why", [
    (F90.replace("/ 6", "/ 0"), "0", "divisor 0"),
    (F90, "7", "not found"),
    (F90.replace("/ 6", "/ 6*2"), "6", "not found"),           # something multiplies it
    (F90.replace("(/ 1, 4, 1 /) / 6", "(/ 1, 4, 1 /) // 6"), "6", "not found"),
])
def test_divisor_refusals(src, div, why):
    f, art = kutta3(src=src, div=div)
    r = ev(f, art)
    assert r["row"] == "v2_field_refusal" and r["cause"] == "divisor_refused"
    assert any(why in x for x in r["v2_guards"]["divisor"]["problems"])


def test_divisor_group_must_span_the_entry():
    src = "a = [0.5]\nb = [0.25, 0.75] + [1, 1]/2\n"
    ents = [E("A[2][1]", "0.5", 1), E("b[1]", "0.25", 2, divisor=D("2", 2)), E("b[2]", "0.75", 2)]
    r = ev({"m.py": src}, ART(ents, [1, 2]))
    assert r["cause"] == "divisor_refused"
    src = "a = [0.5]\nb = [1, 3]/4\nc = [0, 1]/2\n"
    ents = [E("A[2][1]", "0.5", 1), E("b[1]", "1", 2, divisor=D("2", 3)), E("b[2]", "3", 2, divisor=D("4", 2))]
    r = ev({"m.py": src}, ART(ents, [1, 2]))
    assert r["cause"] == "divisor_refused"
    assert any("does not span" in x for x in r["v2_guards"]["divisor"]["problems"])


def test_divisor_python_array_and_value():
    src = "import numpy as np\na = np.array([[0, 0], [1, 0]])\nb = np.array([1, 1]) / 2\n"
    ents = [E("A[2][1]", "1", 2), E("b[1]", "1", 3, divisor=D("2", 3)), E("b[2]", "1", 3, divisor=D("2", 3))]
    ents += [E("A[1][1]", "0", 2), E("A[1][2]", "0", 2), E("A[2][2]", "0", 2)]
    r = ev({"m.py": src}, ART(ents, [2, 3]))
    assert r["row"] == "typed", r["all_causes"]
    assert vals(r["items"][0]["b"]) == ["1/2", "1/2"]


# ---------------------------------------------------------------- factor_source

def _heun_step(fs_shift=0, fs=True, unit=True):
    src = "def step(u, dt, t):\n    u1 = u + dt*L(u, t)\n    u2 = (u + u1 + 0*dt*L(u, t) + 1*dt*L(u1, t + 1.0*dt))/2\n"
    f = {"m.py": src}
    b0 = FS(src, 3, "0*dt")
    b0["col_end"] = b0["col_start"]
    b1 = FS(src, 3, "1*dt")
    b1["col_end"] = b1["col_start"]
    for x in (b0, b1):
        x["col_start"] += fs_shift
        x["col_end"] += fs_shift
    ents = [E("alpha[1][0]", "1", 2, implicit_unit=U("u", 2)),
            E("beta[1][0]", "1", 2, factors=["1"], factor_source=[None],
              implicit_unit=U("dt*L(u, t)", 2) if unit else None),
            E("alpha[2][0]", "1", 3, implicit_unit=U("u", 3), divisor=D("2", 3)),
            E("alpha[2][1]", "1", 3, implicit_unit=U("u1", 3), divisor=D("2", 3)),
            E("beta[2][0]", "0", 3, factors=["0"], factor_source=[b0] if fs else None, divisor=D("2", 3)),
            E("beta[2][1]", "1", 3, factors=["1"], factor_source=[b1] if fs else None, divisor=D("2", 3))]
    calls = [CALL(0, 2, "t"), CALL(0, 3, "t"), CALL(1, 3, "t + 1.0*dt")]
    return f, SO(ents, [2, 3], 2, calls)


def test_heun_step_code_types_with_observed_written_decimal_c():
    f, art = _heun_step()
    r = ev(f, art)
    assert r["row"] == "typed", (r["all_causes"], r["guards"]["G11"])
    it = r["items"][0]
    assert [vals(x) for x in it["A"]] == [["0", "0"], ["1", "0"]] and vals(it["b"]) == ["1/2", "1/2"]
    assert vals(it["c"]) == ["0", "1"] and [e.kind for e in it["c"]] == [RR.INTENDED, RR.WRITTEN]
    assert it["c"][1].text == "1.0"
    v = RR.verdicts(it["A"], it["b"], it["c"], orders=[2])
    assert v["orders"][2]["nonautonomous"]["label"] == VERIFIED
    assert v["orders"][2]["nonautonomous"]["table_kind"] == RR.WRITTEN


def test_time_argument_literal_refused_by_round1_guards_without_rhs_calls():
    f, art = _heun_step()
    del art["rhs_calls"]
    r = ev(f, art)
    assert r["row"] == "maximal_literal_refusal"           # G10: the '*'-chain of the factor 1 holds the 1.0
    assert "G11 other" in r["all_causes"]
    assert any("'1.0'" in u for u in r["guards"]["G11"]["uncovered"])
    (r1,) = [x for x in r["relaxed"] if x["id"] == "R1"]
    assert r1["blanked"] == {"m.py": 1}                     # only the divisor "/2"; no time argument blanked


@pytest.mark.parametrize("shift", [1, -1])
def test_factor_source_column_off_by_one_refused(shift):
    f, art = _heun_step(fs_shift=shift)
    r = ev(f, art)
    assert r["row"] == "v2_field_refusal" and r["cause"] == "factor_source_refused"


def test_factor_source_missing_or_wrong_length_or_null_for_a_literal_refused():
    f, art = _heun_step(fs=False)
    assert ev(f, art)["cause"] == "factor_source_refused"
    f, art = _heun_step()
    art["entries"][4]["factor_source"] = []
    assert ev(f, art)["cause"] == "factor_source_refused"
    f, art = _heun_step()
    art["entries"][4]["factor_source"] = [None]
    r = ev(f, art)
    assert r["cause"] == "factor_source_refused"
    assert any("only a 1 that no literal writes" in x for x in r["v2_guards"]["factor_source"]["problems"])


def test_factor_source_on_a_table_entry_refused():
    f, art = kutta3()
    art["entries"][0]["factor_source"] = [None]
    assert ev(f, art)["cause"] == "factor_source_refused"


# ---------------------------------------------------------------- implicit_unit

def test_implicit_unit_required_for_a_bare_factor_and_checked():
    f, art = _heun_step(unit=False)
    assert ev(f, art)["cause"] == "implicit_unit_refused"


@pytest.mark.parametrize("op,why", [("v", "not in the code"), ("u1", "not bare")])
def test_implicit_unit_operand_absent_or_not_bare_refused(op, why):
    f, art = _heun_step()
    art["entries"][0]["implicit_unit"] = U(op, 2)
    if op == "u1":
        art["entries"][0]["implicit_unit"] = U("u", 2)
        f = {"m.py": f["m.py"].replace("u1 = u + dt", "u1 = 2*u + dt")}
    r = ev(f, art)
    assert r["cause"] == "implicit_unit_refused"
    assert any(why in x for x in r["v2_guards"]["implicit_unit"]["problems"]), r["v2_guards"]["implicit_unit"]


def test_implicit_unit_on_an_alpha_with_a_literal_text_refused():
    f, art = _heun_step()
    art["entries"][0]["text"] = "0.5"
    assert ev(f, art)["cause"] == "implicit_unit_refused"


def test_implicit_unit_inside_a_multiplied_group_refused():
    src = "def step(u, dt, t):\n    u1 = 0.5*(u + dt*L(u, t))\n"
    ents = [E("alpha[1][0]", "1", 2, implicit_unit=U("u", 2)),
            E("beta[1][0]", "1", 2, factors=["1"], factor_source=[None], implicit_unit=U("dt*L(u, t)", 2))]
    r = ev({"m.py": src}, SO(ents, [2, 2], 1, [CALL(0, 2, "t")]))
    assert r["cause"] == "implicit_unit_refused"


def test_implicit_unit_inside_the_argument_of_a_cited_rhs_call():
    src = "def step(u, dt, t):\n    k1 = L(u, t)\n    k2 = L(u + dt*k1, t + dt)\n"
    ents = [E("alpha[1][0]", "1", 3, implicit_unit=U("u", 3))]
    art = SO(ents, [2, 3], 1, [CALL(0, 2, "t"), CALL(1, 3, "t + dt")])
    r = ev({"m.py": src}, art)
    assert not r["v2_guards"]["implicit_unit"]["problems"]
    art["rhs_calls"] = [CALL(0, 2, "t")]                    # the call on line 3 not cited: refused
    r = ev({"m.py": src}, art)
    assert r["v2_guards"]["implicit_unit"]["problems"]


# ---------------------------------------------------------------- time arguments

BETA = ["    u1 = u + dt*L(u, t)"]


@pytest.mark.parametrize("text,value,kind", [
    ("t", "0", RR.INTENDED),
    ("t + 0.5*dt", "1/2", RR.WRITTEN),
    ("t + dt/2", "1/2", RR.INTENDED),
    ("t + 2*dt/3", "2/3", RR.INTENDED),
    ("0.5*dt + t", "1/2", RR.WRITTEN),
    ("t + (dt/3)*2", "2/3", RR.INTENDED),
    ("t + dt", "1", RR.INTENDED),
])
def test_time_arg_parsed(text, value, kind):
    out, (t, h) = L2.parse_time_args({0: "t", 1: text}, BETA, lambda n: "python")
    v, why = out[1]
    assert why is None and str(v.value) == value and v.kind == kind and t == "t"


@pytest.mark.parametrize("text", ["t + dt*dt", "t + a*dt", "t - 0.5*dt", "t + dt + dt", "t + f(dt)",
                                  "t + dt//2", "t + 0.5", "t + 1/dt", "s + dt"])
def test_time_arg_unparsed(text):
    out, _ = L2.parse_time_args({0: "t", 1: text}, BETA, lambda n: "python")
    assert out[1][0] is None and out[1][1]


def test_time_arg_names_come_from_the_record():
    out, (t, h) = L2.parse_time_args({0: "time", 1: "time + h/2"}, ["    u1 = u + h*L(u, time)"],
                                     lambda n: None)
    assert (t, h) == ("time", "h") and out[1][0].value == Fraction(1, 2)
    out, (t, h) = L2.parse_time_args({0: "t + dt"}, BETA, lambda n: None)        # t or dt? not decidable
    assert t is None and out[0][0] is None
    out, (t, h) = L2.parse_time_args({0: "t + dt/2"}, BETA, lambda n: None)      # the bare term is the time
    assert (t, h) == ("t", "dt") and out[0][0].value == Fraction(1, 2)
    out, _ = L2.parse_time_args({0: "t", 1: "t + h/2"}, BETA, lambda n: None)    # h not on a beta line
    assert out[1][0] is None


@pytest.mark.parametrize("lang,value", [("fortran", Fraction(1)), ("python", Fraction(108, 100)), (None, None)])
def test_time_arg_lang_dispatch(lang, value):
    out, _ = L2.parse_time_args({0: "t", 1: "t + 1.0_8*dt"}, BETA, lambda n: lang)
    assert (out[1][0].value if out[1][0] else None) == value
    if value is None:
        assert "ambiguous_underscore" in out[1][1]


@pytest.mark.parametrize("args,status,cause", [
    (("t", "t", "absent", "t"), "not observed", "absent"),
    (("t", "t", "t + a*dt", "t"), "not observed", "time_arg_unparsed"),
    (("t", "t + dt", "t", "t"), "not observed", "time_arg_conflict"),
])
def test_c_not_observed_never_guessed(args, status, cause):
    src = SSP3
    if "a*dt" in args[2]:
        src = src.replace("L(u1, t))/4", "L(u1, t + a*dt))/4")
    if args[1] == "t + dt":
        src = src.replace("0*dt*L(u, t) + 1", "0*dt*L(u, t + dt) + 1")
    f, art = ssp3(time_args=tuple(None if x == "absent" else x for x in args), src=src)
    r = ev(f, art)
    assert r["row"] == "typed", r["all_causes"]
    assert r["items"][0]["c"] is None
    assert (r["c"]["status"], r["c"]["cause"]) == (status, cause)


def test_rhs_calls_missing_stage_and_not_verbatim():
    f, art = ssp3()
    art["rhs_calls"] = art["rhs_calls"][:2]
    r = ev(f, art)
    assert r["c"]["cause"] == "rhs_calls_missing_stage" and r["items"][0]["c"] is None
    f, art = ssp3()
    art["rhs_calls"][0]["time_arg"]["text"] = "tt"
    r = ev(f, art)
    assert r["row"] == "v2_field_refusal" and r["cause"] == "time_arg_refused"


def test_rhs_calls_on_a_table_refused():
    f, art = kutta3()
    art["rhs_calls"] = [CALL(0, 3, None, file="m.f90")]
    assert ev(f, art)["cause"] == "time_arg_refused"


# ---------------------------------------------------------------- scope

def _via(scope):
    src = "def tab():\n    h = 0.5\n    a = [h]\n    b = [0.25, 0.75]\n"
    ents = [E("A[2][1]", "0.5", 2, via_name={"name": "h", "line": 3}, scope=scope),
            E("b[1]", "0.25", 4), E("b[2]", "0.75", 4)]
    return {"m.py": src}, ART(ents, [2, 4])


def test_scope_with_via_name():
    f, art = _via({"kind": "function", "name": "tab", "line_start": 1, "line_end": 4})
    r = ev(f, art)
    assert r["row"] == "typed", r["all_causes"]
    assert vals(r["items"][0]["A"][1]) == ["1/2", "0"]


@pytest.mark.parametrize("scope", [None,
                                   {"kind": "function", "name": "tab", "line_start": 1, "line_end": 2},
                                   {"kind": "function", "name": "other", "line_start": 1, "line_end": 4},
                                   {"kind": "file", "name": None, "line_start": 2, "line_end": 4},
                                   {"kind": "module", "name": None, "line_start": 1, "line_end": 4}])
def test_scope_refused(scope):
    f, art = _via(scope)
    assert ev(f, art)["cause"] == "scope_refused"


def test_scope_without_via_name_refused():
    f, art = kutta3()
    art["entries"][0]["scope"] = {"kind": "file", "name": None, "line_start": 1, "line_end": 7}
    assert ev(f, art)["cause"] == "scope_refused"


# ---------------------------------------------------------------- schema

def test_unknown_fields_refused_at_every_level():
    f, art = kutta3()
    art["entries"][0]["divisors"] = None
    r = ev(f, art)
    assert r["row"] == "schema_refusal" and r["cause"] == L2.SCHEMA_UNKNOWN
    f, art = kutta3()
    art["entries"][3]["divisor"]["value"] = 6
    assert ev(f, art)["cause"] == L2.SCHEMA_UNKNOWN
    f, art = kutta3()
    art["divisor"] = None                                   # an entry field at artifact level
    assert ev(f, art)["cause"] == L2.SCHEMA_UNKNOWN
    f, art = _heun_step()
    art["rhs_calls"][0]["callee"] = "L"
    assert ev(f, art)["cause"] == L2.SCHEMA_UNKNOWN


def test_an_artifact_that_is_not_an_object_is_a_schema_refusal():
    r = L2.evaluate_artifact("T1.1", {}.get)
    assert r["row"] == "schema_refusal" and r["cause"] == "G1 schema other"


def test_passover_notes_counted_and_checked():
    f, art = kutta3()
    rec = {"repository": "syn/repo", "commit": "x", "regions": [{"id": "T1", "outcome": "artifacts", "reason": None,
                                                                 "note": None, "artifacts": [art]}],
           "passover_notes": [{"artifact_id": "R2.1", "note": "n"}, {"region_id": "T1", "note": "m"}]}
    (r,) = L2.load_record(rec, f.get)
    assert r["row"] == "typed" and r["passover_notes"] == 2
    rec["passover_notes"][0]["values"] = [1]
    (r,) = L2.load_record(rec, f.get)
    assert r["cause"] == L2.SCHEMA_UNKNOWN


# ---------------------------------------------------------------- lang dispatch and typing

def test_lang_dispatch():
    assert [L2.file_lang(p) for p in ("a.py", "a.jl", "a.f", "a.F", "a.f90", "a.F90", "a.f95", "a.F95", "a.f03",
                                      "a.c", "a.h", "a.cc", "a.cpp", "a.hpp", "a.cxx", "a.cu", "a.pyx", "a.F03")] == \
        ["python", "julia"] + ["fortran"] * 7 + ["c"] * 6 + [None, None, None]
    assert L2.parser_lang("a.cpp") is None                 # typed_entry_v2 has no "c"


@pytest.mark.parametrize("path,src,value", [
    ("m.f90", "real(8), parameter :: b(1) = (/ 1.0_8 /)\n", Fraction(1)),
    ("m.py", "b = [1.0_8]\n", Fraction(108, 100)),
])
def test_ambiguous_underscore_decided_by_the_file(path, src, value):
    r = ev({path: src}, ART([E("b[1]", "1.0_8", 1, file=path)], [1, 1], stages=1, file=path))
    assert r["row"] == "typed", r["all_causes"]
    assert r["items"][0]["b"][0].value == value


def test_ambiguous_underscore_with_no_language_refused_by_typed_entry_v2():
    refusals = []
    assert L2._typed("1.0_8", "m.cpp", refusals, "b[1]") is None
    assert refusals[0]["reason"] == "ambiguous_underscore"


def test_typed_entry_v2_refusal_is_a_typing_refusal_with_its_reason():
    r = ev({"m.py": "b = [1e500]\n"}, ART([E("b[1]", "1e500", 1)], [1, 1], stages=1))
    assert r["row"] == "typing_refusal" and r["cause"] == "typed_entry_v2: exponent_out_of_range"


def test_round1_literal_forms_typed_by_v2():
    src = "a(2,1) = 1.\nb(1) = 0.5d0\nb(2) = 5.0d-1\n"
    ents = [E("A[2][1]", "1.", 1, file="m.f90"), E("b[1]", "0.5d0", 2, file="m.f90"),
            E("b[2]", "5.0d-1", 3, file="m.f90")]
    art = ART(ents, [1, 3], file="m.f90")
    r = ev({"m.f90": src}, art)
    assert r["v1_row"] == "outside_input_form"              # round 1: typed_entry refused 1. and the d exponents
    assert r["row"] == "typed"
    it = r["items"][0]
    assert [e.text for e in it["b"]] == ["0.5", "0.50"]      # same value and radius as these plain decimals
    assert it["A"][1][0].text is None and it["A"][1][0].radius == Fraction(1, 2)   # "1.": no d.ddd text
    v = RR.verdicts(it["A"], it["b"], None, orders=[2])
    assert v["orders"][2]["autonomous"]["label"] == VERIFIED
    assert any(x["id"] == "R3" for x in r["relaxed"])
    with pytest.raises(L2.RB.Unsupported):                  # exact pass fails at p = 3; "1." has no box text
        RR.verdicts(it["A"], it["b"], None, orders=[3])


def test_kept_round1_mapping_refusal_computed():
    src = "a = [sqrt(0.5)]\nb = [0.5, 0.5]\n"
    ents = [E("A[2][1]", "sqrt(0.5)", 1, computed=True), E("b[1]", "0.5", 2), E("b[2]", "0.5", 2)]
    r = ev({"m.py": src}, ART(ents, [1, 2]))
    assert r["row"] in ("maximal_literal_refusal", "outside_input_form")
    assert "computed" in r["all_causes"]


def test_shu_osher_alpha_sum_not_one_refused():
    src = "def step(u, dt, t):\n    u1 = 0.5*u + 1*dt*L(u, t)\n"
    b = FS(src, 2, "1*dt")
    b["col_end"] = b["col_start"]
    ents = [E("alpha[1][0]", "0.5", 2), E("beta[1][0]", "1", 2, factors=["1"], factor_source=[b])]
    r = ev({"m.py": src}, SO(ents, [2, 2], 1, [CALL(0, 2, "t")]))
    assert r["row"] == "conversion_refusal" and r["cause"] == "shu_osher_alpha_sum"


SSP2W = "def step(u, dt, t):\n    u1 = u + dt*L(u, t)\n    u2 = 0.5*u + 0.5*u1 + 0*dt*L(u, t) + 0.5*dt*L(u1, t)\n"


def _ssp2w(src=SSP2W, with_zero=True):
    def fac(lit, nth):
        x = FS(src, 3, lit + "*dt", nth)
        x["col_end"] = x["col_start"] + len(lit) - 1
        return [lit], [x]
    ents = [E("alpha[1][0]", "1", 2, implicit_unit=U("u", 2)),
            E("beta[1][0]", "1", 2, factors=["1"], factor_source=[None], implicit_unit=U("dt*L(u, t)", 2)),
            E("alpha[2][0]", "0.5", 3), E("alpha[2][1]", "0.5", 3)]
    fa, fs = fac("0.5", 0)
    ents.append(E("beta[2][1]", "0.5", 3, factors=fa, factor_source=fs))
    if with_zero:
        fa, fs = fac("0", 0)
        ents.append(E("beta[2][0]", "0", 3, factors=fa, factor_source=fs))
    return {"m.py": src}, SO(ents, [2, 3], 2, [CALL(0, 2, "t"), CALL(0, 3, "t"), CALL(1, 3, "t")])


def test_written_shu_osher_converted_entries_have_no_box_text():
    f, art = _ssp2w()
    r = ev(f, art)
    assert r["row"] == "typed", r["all_causes"]
    it = r["items"][0]
    assert vals(it["b"]) == ["1/2", "1/2"] and [e.kind for e in it["b"]] == [RR.WRITTEN] * 2
    assert [e.text for e in it["b"]] == [None, None]        # the image of the alpha/beta box is not a Butcher box
    assert it["A"][1][0].kind == RR.INTENDED                 # A[2][1] = beta[1][0] = 1 only
    v = RR.verdicts(it["A"], it["b"], it["c"], orders=[2])
    assert v["orders"][2]["autonomous"]["label"] == VERIFIED
    with pytest.raises(L2.RB.Unsupported):                  # exact pass fails at p = 3; no written-precision box
        RR.verdicts(it["A"], it["b"], None, orders=[3])


def test_absent_step_code_term_still_incomplete():
    f, art = _ssp2w(src=SSP2W.replace(" + 0*dt*L(u, t)", ""), with_zero=False)
    art["rhs_calls"] = [CALL(0, 2, "t"), CALL(1, 3, "t")]
    r = ev(f, art)
    assert r["row"] == "incomplete" and r["guards"]["G8"]["missing"] == ["beta[2][0]"]


def test_canonical_text():
    assert L2.canonical_text(Fraction(1, 2), Fraction(1, 20)) == "0.5"
    assert L2.canonical_text(Fraction(3, 2000), Fraction(1, 20000)) == "0.0015"
    assert L2.canonical_text(Fraction(1), Fraction(1, 2)) is None
    assert L2.canonical_text(Fraction(1, 3), Fraction(1, 20)) is None


# ---------------------------------------------------------------- round-1 invariance

def _round1_artifact(aid):
    rec = json.loads((EXTRACTED / "SciML__RootedTrees.jl__c1of1" / "adjudicated.json").read_text())
    for reg in rec["regions"]:
        for a in reg["artifacts"]:
            if a["artifact_id"] == aid:
                return rec, a
    raise KeyError(aid)


def _as_v2(a):
    a = copy.deepcopy(a)
    for e in a["entries"]:
        e.update({"divisor": None, "implicit_unit": None, "scope": None})
    return a


# the cited lines of the three round-1 typed artifacts, at their line numbers (the rest of each file is not needed by
# any guard for these artifacts: no via_name, no step code)
SYN = {
    "src/precompile.jl": ["# docs"] * 57 + ["# ```julia"] + ["#"] * 11 +
                         ["#     A = [0 0 0 0; 1//2 0 0 0; 0 1//2 0 0; 0 0 1 0]", "#     b = [1//6, 1//3, 1//3, 1//6]",
                          "#     rk = RungeKuttaMethod(A, b)", "# ```", ""],
    "src/time_integration_methods.jl": ["", "", '"""'] + [""] * 22 +
                                       ["julia> rk = RungeKuttaMethod([0.0 0.0; 1.0 0.0], [0.5, 0.5]);", "", '"""',
                                        "struct X end"],
    "test/order_conditions_tests.jl": ["using Test", "", "", "", "# SSPRK33", '@testset "x" begin',
                                       "    A = [0 0 0; 1 0 0; 1 / 4 1 / 4 0]", "    b = [1 / 6, 1 / 6, 2 / 3]",
                                       "end"],
}


@pytest.mark.parametrize("aid", ["T0013.2", "T0015.1", "T0019.1"])
def test_round1_typed_items_same_values_synthetic(aid):
    rec, a = _round1_artifact(aid)
    files = {k: "\n".join(v) + "\n" for k, v in SYN.items()}
    v1 = LO.evaluate_artifact(a, files.get, 6)
    v2 = L2.evaluate_artifact(_as_v2(a), files.get)
    assert v1["row"] == "typed" and v2["row"] == "typed", (v1["all_causes"], v2["all_causes"])
    _same_values(v1, v2)


def _same_values(v1, v2):
    raw = v1["items"][0]["raw"]
    it = v2["items"][0]
    assert [[Fraction(x) for x in r] for r in raw["A"]] == [[e.value for e in r] for r in it["A"]]
    assert [Fraction(x) for x in raw["b"]] == [e.value for e in it["b"]]


@pytest.mark.parametrize("aid", ["T0013.2", "T0015.1", "T0019.1"])
def test_round1_typed_items_same_values_on_the_clone(aid):
    rec, a = _round1_artifact(aid)
    clone = CLONES / "SciML__RootedTrees.jl"
    if not clone.is_dir():
        pytest.skip("no RootedTrees.jl clone")
    src = LO.GitSource(clone, rec["commit"])
    if not src.has_commit():
        pytest.skip("commit not in the clone")
    v1 = LO.evaluate_artifact(a, src, 6)
    v2 = L2.evaluate_artifact(_as_v2(a), src)
    assert v1["row"] == v2["row"] == "typed"
    _same_values(v1, v2)
    rows = [json.loads(x) for x in (ROOT / "benchmark/artifact_harvest/round1/loader_S6.jsonl").read_text().splitlines()]
    (r1,) = [r for r in rows if r["chunk"] == "SciML__RootedTrees.jl__c1of1" and r["artifact_id"] == aid]
    assert r1["items"][0]["raw"] == v1["items"][0]["raw"]


def test_label_field_not_read():
    f, art = kutta3()
    a = ev(f, art)
    art[LABEL] = "something else entirely"
    b = ev(f, art)
    assert L2.result_json(a)["items"] == L2.result_json(b)["items"] and a["row"] == b["row"]
