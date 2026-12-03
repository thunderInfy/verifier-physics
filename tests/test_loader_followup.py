"""benchmark/artifact_harvest/loader.py, round-1 follow-up (items A, B, B2, C = requirement 15 / G13, D = requirement 18,
H = the invariance under a perturbed label field, I = out-of-shape positions, J = cause tags), on synthetic sources
and the committed w0551 record. No harvested record other than the committed fixture is loaded."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "benchmark" / "artifact_harvest"))

import loader as LO                                       # noqa: E402

FIX = ROOT / "tests" / "fixtures" / "round1_loader"
LABEL = "name_" + "in_code"          # the prose label field the loader must not read (spelled apart on purpose)


def E(pos, text, line, file="m.py", **kw):
    return {"pos": pos, "text": text, "file": file, "line": line, "via_name": None, "computed": False,
            "outside": False, **kw}


def ART(entries, lines, form="butcher", stages=2, file="m.py", **kw):
    a = {"artifact_id": "R1.1", "form": form, "type_T": True, "step_code": False, "inactive": False,
         LABEL: None, "file": file, "lines": lines, "stages": stages, "embedded_pair": False,
         "entries": entries, "implicit_zeros": None, "attached_text": [], "remarks": "",
         "found_by_adjudicator": False, "ambiguous": False, "note": "", "doc_code_mismatch": None}
    a.update(kw)
    return a


def SO(entries, lines, stages, file="m.py", **kw):
    return ART(entries, lines, form="shu_osher", stages=stages, file=file, step_code=True, **kw)


def ev(files, art, S=6):
    return LO.evaluate_artifact(art, files.get, S, meta={"repository": "syn/repo", "chunk": "c1"})


# ---------------------------------------------------------------- A: ';' as the literal's other side in step code

def test_a_semicolon_is_an_allowed_other_side_in_step_code():
    src = "void step(double *u, double *x) {\n  u1 = x*0.5;\n}\n"
    r = ev({"m.c": src}, SO([E("alpha[1][0]", "0.5", 2, "m.c")], [2, 2], 1, file="m.c"))
    assert r["guards"]["G10"]["pass"], r["guards"]["G10"]
    # the plain (table) case already allowed ';'
    r = ev({"m.c": "double a21 = 0.5;\n"}, ART([E("A[2][1]", "0.5", 1, "m.c")], [1, 1], file="m.c"))
    assert r["guards"]["G10"]["pass"]


# ---------------------------------------------------------------- B: '*'-chains

def _stage1(line, factors, alpha=None):
    ents = [E("beta[1][0]", factors[0], 2, factors=list(factors))]
    if alpha:
        ents.append(E("alpha[1][0]", alpha, 2))
    return SO(ents, [2, 2], 1)


@pytest.mark.parametrize("line", ["    u1 = u0 + 0.5*dt*L(u0)", "    u1 = u0 + dt*0.5*f(u0)",
                                  "    u1 = u0 + 0.5*dt*(L(u0))", "    u1 = u0 + dt*L(u0)*0.5"])
def test_b_chain_accepted(line):
    src = "def step(u0, dt):\n" + line + "\n"
    r = ev({"m.py": src}, _stage1(line, ["0.5", "1"]))
    assert r["guards"]["G10"]["pass"], r["guards"]["G10"]
    assert r["guards"]["hidden_factor"]["pass"]


def test_b_chain_literal_unconsumed_refused():
    src = "def step(u0, dt):\n    u1 = u0 + 0.5*dt*2*L(u0)\n"
    r = ev({"m.py": src}, _stage1(None, ["0.5", "1"]))
    assert not r["guards"]["G10"]["pass"]
    assert any("chain literal 2" in p and "consumed by no other" in p for p in r["guards"]["G10"]["problems"])
    assert LO.causes_of("maximal_literal_refusal", r["guards"]) == ["G10 other"]


def test_b_chain_literal_recorded_as_a_factor_is_consumed():
    src = "def step(u0, dt):\n    u1 = 1.0*u0 + 0.5*2*dt*L(u0)\n"
    r = ev({"m.py": src}, _stage1(None, ["0.5", "2", "1"], alpha="1.0"))
    assert r["guards"]["G10"]["pass"], r["guards"]["G10"]
    assert r["row"] == "typed", r["guards"]
    assert r["mapping"]["readings"]["beta[1][0]"] == "1/1"


@pytest.mark.parametrize("line", ["    u1 = u0 + 0.5*dt/L", "    u1 = u0 + 0.5*(dt/2)*L(u0)",
                                  "    u1 = u0 + 0.5/dt*L(u0)"])
def test_b_slash_in_or_after_the_chain_refused(line):
    src = "def step(u0, dt):\n" + line + "\n"
    r = ev({"m.py": src}, _stage1(None, ["0.5", "1"]))
    assert not r["guards"]["G10"]["pass"]
    assert LO.causes_of("maximal_literal_refusal", r["guards"]) == ["G10 '/'"], r["guards"]["G10"]


def test_g10_every_occurrence_of_the_text_on_its_line_must_be_maximal():
    # two claimants "0.5" and the line `b = [0.5, 0.5*x]`: G11 and R18 are satisfied (two tokens, two occurrences),
    # but the second occurrence is not maximal; before this rule b[2] was typed as 0.5
    src = "b = [0.5, 0.5*x]\nA21 = 1\n"
    a = ART([E("A[2][1]", "1", 2), E("b[1]", "0.5", 1), E("b[2]", "0.5", 1)], [1, 2])
    r = ev({"m.py": src}, a)
    assert r["row"] == "maximal_literal_refusal", r["guards"]
    assert any("not maximal" in p for p in r["guards"]["G10"]["problems"])
    # an occurrence inside a longer recorded text of another claimant is skipped
    src = "b = [1.0/6.0, 6.0]\nA21 = 1\n"
    a = ART([E("A[2][1]", "1", 2), E("b[1]", "1.0/6.0", 1), E("b[2]", "6.0", 1)], [1, 2])
    r = ev({"m.py": src}, a)
    assert r["guards"]["G10"]["pass"], r["guards"]["G10"]


# ---------------------------------------------------------------- B2: a factor hidden in a name

def test_b2_factor_hidden_in_name_refused():
    src = "def step(u0, h):\n    h2 = 0.5*h\n    u = 1.0*u0 + 0.5*h2*L(u0)\n"
    a = SO([E("alpha[1][0]", "1.0", 3), E("beta[1][0]", "0.5", 3, factors=["0.5", "1"])], [3, 3], 1)
    r = ev({"m.py": src}, a)
    assert r["guards"]["G10"]["pass"] and not r["guards"]["hidden_factor"]["pass"]
    assert r["row"] == "outside_input_form" and r["cause"] == "factor hidden in name", r["guards"]
    assert "h2" in r["guards"]["hidden_factor"]["problems"][0]


def test_b2_unbound_argument_accepted():
    src = "def step(u0, dt):\n    u = 1.0*u0 + 0.5*dt*L(u0)\n"
    a = SO([E("alpha[1][0]", "1.0", 2), E("beta[1][0]", "0.5", 2, factors=["0.5", "1"])], [2, 2], 1)
    r = ev({"m.py": src}, a)
    assert r["row"] == "typed", r["guards"]
    assert r["guards"]["hidden_factor"]["names_checked"] == 2           # u0 and dt: neither bound in the file


def test_b2_name_bound_to_another_bound_name_refused():
    src = "def step(u0, h):\n    half = h\n    h2 = half\n    u = 1.0*u0 + 0.5*h2*L(u0)\n"
    a = SO([E("alpha[1][0]", "1.0", 4), E("beta[1][0]", "0.5", 4, factors=["0.5", "1"])], [4, 4], 1)
    r = ev({"m.py": src}, a)
    assert r["cause"] == "factor hidden in name"


SSP2 = ("def step(u0, dt):\n"
        "    u1 = 1.0*u0 + dt*L(u0)\n"
        "    u2 = 0.75*u0 + 0.25*u1 + 0.25*dt*L(u1)\n")


def _ssp2(src=SSP2, line2=3):
    return SO([E("alpha[1][0]", "1.0", 2), E("beta[1][0]", "dt*L(u0)", 2, factors=["1"]),
               E("alpha[2][0]", "0.75", line2), E("alpha[2][1]", "0.25", line2),
               E("beta[2][1]", "0.25", line2, factors=["0.25", "1"])], [2, line2], 2)


def test_b2_stage_vectors_exempt():
    # u1 is bound on a stage line (to an expression with a literal), u0 is the step input: neither is a hidden factor
    r = ev({"m.py": SSP2}, _ssp2())
    hf = r["guards"]["hidden_factor"]
    assert hf["pass"], hf
    assert set(hf["stage_vectors"]["m.py"]) >= {"u0", "u1", "u2"} and hf["exempt_checked"] >= 3
    assert r["guards"]["G10"]["pass"] and r["guards"]["call"]["pass"] and r["guards"]["sign"]["pass"]
    assert r["row"] == "incomplete"                                   # beta[2][0] is written nowhere (G8)
    # the same shape with every position written: typed
    src = ("def step(u0, dt):\n"
           "    u1 = 1.0*u0 + 1.0*dt*L(u0)\n"
           "    u2 = 0.5*u0 + 0.5*u1 + 0.0*dt*L(u0) + 0.5*dt*L(u1)\n")
    a = SO([E("alpha[1][0]", "1.0", 2), E("beta[1][0]", "1.0", 2, factors=["1.0"]),
            E("alpha[2][0]", "0.5", 3), E("alpha[2][1]", "0.5", 3), E("beta[2][0]", "0.0", 3, factors=["0.0"]),
            E("beta[2][1]", "0.5", 3, factors=["0.5"])], [2, 3], 2)
    r = ev({"m.py": src}, a)
    assert r["row"] == "typed", (r["row"], r["all_causes"])


def test_b2_step_input_from_the_first_term():
    # no alpha recorded for stage 1: the step input is the bare first term of the first stage (un), bound off the
    # stage lines to a name the file does not bind
    src = ("def step(u, dt):\n"
           "    un = u\n"
           "    u1 = un + dt*L(un)\n"
           "    u2 = 0.5*un + 0.5*u1 + 0.5*dt*L(u1)\n")
    a = SO([E("beta[1][0]", "dt*L(un)", 3, factors=["1"]), E("alpha[2][0]", "0.5", 4), E("alpha[2][1]", "0.5", 4),
            E("beta[2][1]", "0.5", 4, factors=["0.5", "1"])], [3, 4], 2)
    r = ev({"m.py": src}, a)
    assert "un" in r["guards"]["hidden_factor"]["stage_vectors"]["m.py"]
    assert r["guards"]["hidden_factor"]["pass"], r["guards"]["hidden_factor"]


def test_b2_third_stage_with_quotients_not_refused_by_b2():
    src = SSP2 + "    u3 = u0/3 + 2/3*u2 + 2/3*dt*L(u2)\n"
    a = _ssp2(src)
    a["entries"] += [E("alpha[3][0]", "3", 4), E("alpha[3][2]", "2/3", 4),
                     E("beta[3][2]", "2/3", 4, factors=["2/3", "1"])]
    a["stages"], a["lines"] = 3, [2, 4]
    r = ev({"m.py": src}, a)
    assert r["guards"]["hidden_factor"]["pass"], r["guards"]["hidden_factor"]
    assert r["row"] != "typed"
    assert not any("factor hidden" in c for c in r["all_causes"]), r["all_causes"]


def test_b2_helper_name_off_the_stage_lines_refused_on_the_alpha_side():
    src = ("def step(u0, dt):\n"
           "    u1 = 1.0*u0 + dt*L(u0)\n"
           "    w = 0.5*u1\n"
           "    u2 = 0.5*u0 + 0.5*w + 0.5*dt*L(w)\n")
    a = SO([E("alpha[1][0]", "1.0", 2), E("beta[1][0]", "dt*L(u0)", 2, factors=["1"]),
            E("alpha[2][0]", "0.5", 4), E("alpha[2][1]", "0.5", 4),
            E("beta[2][1]", "0.5", 4, factors=["0.5", "1"])], [4, 4], 2)
    r = ev({"m.py": src}, a)
    hf = r["guards"]["hidden_factor"]
    assert not hf["pass"] and "w" not in hf["stage_vectors"]["m.py"]
    assert any(p.startswith("alpha[2][1]") and "alpha side" in p and "w is bound" in p for p in hf["problems"]), hf
    assert set(hf["kinds"]) == {"hidden"}                  # every "0.5" claimant of the line reads w's chain
    assert "factor hidden in name" in r["all_causes"]


def test_b2_stage_vector_rescaled_off_its_stage_line_refused():
    # a stage vector's own bindings off the stage lines are still read: the "stage" bucket (none expected)
    src = ("def step(u0, dt):\n"
           "    u1 = 1.0*u0 + dt*L(u0)\n"
           "    u1 = 0.5*u1\n"
           "    u2 = 0.5*u0 + 0.5*u1 + 0.5*dt*L(u1)\n")
    a = SO([E("alpha[1][0]", "1.0", 2), E("beta[1][0]", "dt*L(u0)", 2, factors=["1"]),
            E("alpha[2][0]", "0.5", 4), E("alpha[2][1]", "0.5", 4),
            E("beta[2][1]", "0.5", 4, factors=["0.5", "1"])], [4, 4], 2)
    r = ev({"m.py": src}, a)
    hf = r["guards"]["hidden_factor"]
    assert not hf["pass"] and set(hf["kinds"]) == {"stage"}, hf
    assert "factor hidden in name: stage vector" in r["all_causes"]


# ---------------------------------------------------------------- 4a: a literal inside a call

def _table(a21_line, a21_text, path="m.py", b_line="b = [0.25, 0.75]"):
    src = a21_line + "\n" + b_line + "\n"
    ents = [E("A[2][1]", a21_text, 1, path), E("b[1]", "0.25", 2, path), E("b[2]", "0.75", 2, path)]
    return ev({path: src}, ART(ents, [1, 2], file=path))


@pytest.mark.parametrize("line,text", [("A21 = sqrt(2.0)", "2.0"), ("A21 = exp(0.5)", "0.5"),
                                       ("A21 = sqrt((2.0))", "2.0"), ("A21 = foo(0.5, x)", "0.5"),
                                       ("A21 = foo(x, 0.5)", "0.5"), ("A21 = np.float64(0.5)", "0.5"),
                                       ("A21 = sqrt(2.0)", "sqrt(2.0)")])
def test_4a_literal_inside_a_call_refused(line, text):
    r = _table(line, text)
    assert not r["guards"]["call"]["pass"], r["guards"]["call"]
    assert r["row"] == "maximal_literal_refusal" and r["cause"] == "literal inside call", (r["row"], r["all_causes"])


@pytest.mark.parametrize("path,line,narrow", [("m.jl", "A21 = Float64(0.5)", False),
                                              ("m.jl", "A21 = Float32(0.5)", True),
                                              ("m.jl", "A21 = T(0.5)", False),
                                              ("m.py", "A21 = float(0.5)", False),
                                              ("m.c", "A21 = (double)0.5;", False),
                                              ("m.c", "A21 = (float)0.5;", True),
                                              ("m.f90", "A21 = real(0.5, 4)", True),
                                              ("m.f90", "A21 = REAL(0.5, kind=dp)", False)])
def test_4a_identity_conversion_accepted_and_listed(path, line, narrow):
    b = "b = [0.25, 0.75]" if path != "m.f90" else "b = (/ 0.25, 0.75 /)"
    if path == "m.c":
        b = "double b[] = {0.25, 0.75};"
    r = _table(line, "0.5", path, b)
    assert r["guards"]["call"]["pass"], r["guards"]["call"]
    assert r["row"] == "typed", (r["row"], r["all_causes"])
    assert [(w["pos"], w["narrowing"]) for w in r["wrappers"]] == [("A[2][1]", narrow)], r["wrappers"]


def test_4a_cast_outside_the_list_refused():
    r = _table("A21 = (int)0.5;", "0.5", "m.c", "double b[] = {0.25, 0.75};")
    assert r["cause"] == "literal inside call" and "(int)" in r["guards"]["call"]["problems"][0]


def test_4a_array_brackets_and_tuples_are_not_calls():
    r = _table("A21 = 0.5", "0.5", b_line="b = np.array([0.25, 0.75])")
    assert r["guards"]["call"]["pass"] and r["row"] == "typed", r["all_causes"]
    r = _table("A21 = 0.5", "0.5", b_line="b = np.array((0.25, 0.75))")
    assert r["guards"]["call"]["pass"] and r["row"] == "typed", r["all_causes"]


def test_4a_step_code_literal_among_the_arguments_of_the_one_step_call():
    src = "def step(u0, dt):\n    u1 = 1.0*u0 + axpy(0.5, dt, u0)\n"
    a = SO([E("alpha[1][0]", "1.0", 2), E("beta[1][0]", "0.5", 2, factors=["0.5"])], [2, 2], 1)
    r = ev({"m.py": src}, a)
    assert r["guards"]["call"]["pass"] and r["guards"]["call"]["step_ops"] == ["axpy"], r["guards"]["call"]
    # two calls on the line: not the step-operator rule any more
    src = "def step(u0, dt):\n    u1 = 1.0*u0 + axpy(0.5, dt, g(u0))\n"
    r = ev({"m.py": src}, a)
    assert not r["guards"]["call"]["pass"] and r["cause"] == "literal inside call"


# ---------------------------------------------------------------- 4b: sign lost

def test_4b_binary_minus_before_the_factor_refused():
    src = "def step(u0, dt):\n    u1 = 1.0*u0 - 0.5*dt*L(u0)\n"
    a = SO([E("alpha[1][0]", "1.0", 2), E("beta[1][0]", "0.5", 2, factors=["0.5", "1"])], [2, 2], 1)
    r = ev({"m.py": src}, a)
    assert r["guards"]["G10"]["pass"] and not r["guards"]["sign"]["pass"]
    assert r["row"] == "maximal_literal_refusal" and r["cause"] == "sign lost", r["all_causes"]


def test_4b_minus_before_the_chain_or_inside_the_multiplied_group_refused():
    src = "def step(u0, dt):\n    u1 = 1.0*u0 - dt*0.5*L(u0)\n"
    a = SO([E("alpha[1][0]", "1.0", 2), E("beta[1][0]", "0.5", 2, factors=["0.5", "1"])], [2, 2], 1)
    r = ev({"m.py": src}, a)
    assert any("its *-chain" in p for p in r["guards"]["sign"]["problems"]), r["guards"]["sign"]
    src = "def step(u0, dt):\n    u1 = 0.5*(u0 - dt*L(u0))\n"
    a = SO([E("alpha[1][0]", "0.5", 2), E("beta[1][0]", "0.5", 2, factors=["0.5", "1"])], [2, 2], 1)
    r = ev({"m.py": src}, a)
    assert any("group with a top-level '-'" in p for p in r["guards"]["sign"]["problems"]), r["guards"]["sign"]
    assert r["cause"] == "sign lost"


def test_4b_recorded_negative_literal_accepted():
    src = "A21 = 1.0\nb = [-0.5, 1.5]\n"
    ents = [E("A[2][1]", "1.0", 1), E("b[1]", "-0.5", 2), E("b[2]", "1.5", 2)]
    r = ev({"m.py": src}, ART(ents, [1, 2]))
    assert r["guards"]["sign"]["pass"] and r["row"] == "typed", r["all_causes"]
    assert r["mapping"]["readings"]["b[1]"] == "-0.5"


def test_4b_spaced_unary_minus():
    # '-0.5' recorded for `[- 0.5, 1.5]` is not verbatim (G2: the text is checked as written, the space included);
    # '0.5' recorded there is a lost sign (and G10 refuses the '-' next to it as well)
    src = "A21 = 1.0\nb = [- 0.5, 1.5]\n"
    ents = [E("A[2][1]", "1.0", 1), E("b[1]", "-0.5", 2), E("b[2]", "1.5", 2)]
    r = ev({"m.py": src}, ART(ents, [1, 2]))
    assert r["row"] == "verbatim_refusal", r["all_causes"]
    ents[1] = E("b[1]", "0.5", 2)
    r = ev({"m.py": src}, ART(ents, [1, 2]))
    assert r["row"] == "maximal_literal_refusal" and r["cause"] == "sign lost", r["all_causes"]
    assert "G10 other" in r["causes"]


# ---------------------------------------------------------------- C: G13 bound once (requirement 15)

F90_TWO = ("module m\n"
           "contains\n"
           "subroutine s1(y, bb)\n"
           "  real(wp), parameter :: a21 = 0.5_wp\n"
           "  y = a21\n"
           "  bb = (/ 0.0_wp, 1.0_wp /)\n"
           "end subroutine\n"
           "subroutine s2(y, bb)\n"
           "  real(wp), parameter :: {name} = 0.5_wp\n"
           "  y = {name}\n"
           "  bb = (/ 0.0_wp, 1.0_wp /)\n"
           "end subroutine\n"
           "end module\n")


def _f90_art(first, aid, name="a21"):
    b = first + 1
    return ART([E("A[2][1]", "0.5_wp", first - 1, "m.f90", via_name={"name": name, "line": first}),
                E("b[1]", "0.0_wp", b, "m.f90"), E("b[2]", "1.0_wp", b, "m.f90")], [first, b], file="m.f90",
               artifact_id=aid)


@pytest.mark.parametrize("name", ["a21", "A21"])
def test_c_two_subroutines_each_binding_a21_both_refused(name):
    src = F90_TWO.format(name=name)
    for first, aid, nm in ((5, "T1.1", "a21"), (10, "T1.2", name)):
        r = ev({"m.f90": src}, _f90_art(first, aid, nm))
        assert not r["guards"]["G13"]["pass"], r["guards"]["G13"]
        assert r["row"] == "outside_input_form" and r["cause"] == "G13 name bound more than once", r["guards"]


def test_c_single_binding_resolved():
    src = F90_TWO.format(name="a31")
    r = ev({"m.f90": src}, _f90_art(5, "T1.1"))
    assert r["guards"]["G13"]["pass"] and r["row"] == "typed", r["guards"]
    assert r["items"][0]["raw"]["A"][1][0] == "0.5"


@pytest.mark.parametrize("decl,ok", [
    ("  parameter (a21 = 0.5d0, a31 = 0.25d0)", True),
    ("  parameter (a21 = 0.5d0)\n  a21 = 0.25d0", False),
    ("  real(8) :: x, a21 = 0.5d0", True),
    ("  real(8) :: a21 = 0.5d0, a31 = a21", True),
])
def test_c_fortran_binding_forms(decl, ok):
    lines = decl.split("\n")
    src = "\n".join(lines) + "\n  y = a21\n"
    use = len(lines) + 1
    vn = E("A[2][1]", "0.5d0", 1, "m.f90", via_name={"name": "a21", "line": use})
    r = ev({"m.f90": src}, ART([vn], [use, use], file="m.f90"))
    assert r["guards"]["G13"]["pass"] is ok, r["guards"]["G13"]


@pytest.mark.parametrize("src,ok", [
    ("const double a21 = 0.5, a31 = 0.25;\ny = a21;\n", True),
    ("static const double a21 = 0.5;\nvoid f() {\n  double a21 = 0.5;\n}\ny = a21;\n", False),
])
def test_c_c_declarators(src, ok):
    use = src.count("\n")
    r = ev({"m.c": src}, ART([E("A[2][1]", "0.5", 1, "m.c", via_name={"name": "a21", "line": use})],
                             [use, use], file="m.c"))
    assert r["guards"]["G13"]["pass"] is ok, r["guards"]["G13"]


@pytest.mark.parametrize("src,ok", [
    ("a21, a31 = 0.5, 0.25\ny = a21\n", True),
    ("a21 = 0.5\n# a21 = 0.25 (an older value, commented out)\ny = a21\n", True),
    ("a21 = 0.5\ns = 'a21 = 0.25'\ny = a21\n", True),
    ("a21 = 0.5\nif x: a21 = 0.25\ny = a21\n", False),
    ("a21: float = 0.5\ny = a21\n", True),
    ("a21 = b = 0.5\ny = a21\n", True),
    ("a21 = 0.5\na21 += 0.25\ny = a21\n", False),
    ("a21 = 0.5\nf(a21=0.25)\ny = a21\n", True),
    ("a21 = 0.5\nx[a21] = 0.25\ny = a21\n", True),
])
def test_c_python_binding_forms(src, ok):
    use = src.count("\n")
    r = ev({"m.py": src}, ART([E("A[2][1]", "0.5", 1, via_name={"name": "a21", "line": use})], [use, use]))
    assert r["guards"]["G13"]["pass"] is ok, r["guards"]["G13"]


def test_c_julia_const_binding():
    src = "const a21 = 1//2\na21 = 0.5\ny = a21\n"
    r = ev({"m.jl": src}, ART([E("A[2][1]", "1//2", 1, "m.jl", via_name={"name": "a21", "line": 3})], [3, 3],
                              file="m.jl"))
    assert r["guards"]["G13"]["kinds"] == ["twice"]


def test_c_bound_value_not_a_literal():
    src = "def f(h):\n    half = 0.5\n    h2 = half*h\n    y = h2\n"
    r = ev({"m.py": src}, ART([E("A[2][1]", "half*h", 3, via_name={"name": "h2", "line": 4})], [4, 4]))
    assert r["guards"]["G13"]["kinds"] == ["not_literal"]
    assert "G13 bound value not a literal" in r["all_causes"]


DOC_TWICE = ('def f():\n'
             '    """\n'
             '    a21 = 0.5\n'
             '    a21 = 0.25\n'
             '    A = [[0, 0], [a21, 0]]\n'
             '    b = [0, 1]\n'
             '    """\n')


def _doc_art(src, inactive=True):
    ents = [E("A[1][1]", "0", 5), E("A[1][2]", "0", 5), E("A[2][1]", "0.5", 3, via_name={"name": "a21", "line": 5}),
            E("A[2][2]", "0", 5), E("b[1]", "0", 6), E("b[2]", "1", 6)]
    return ev({"m.py": src}, ART(ents, [5, 6], inactive=inactive))


def test_c_inactive_block_counts_its_own_bindings():
    r = _doc_art(DOC_TWICE)
    assert r["guards"]["G13"]["kinds"] == ["twice"] and r["cause"] == "G13 name bound more than once", r["guards"]
    one = DOC_TWICE.replace("    a21 = 0.25\n", "    # (removed)\n")
    r = _doc_art(one)
    assert r["guards"]["G13"]["pass"], r["guards"]["G13"]


def test_c_active_artifact_ignores_a_binding_in_a_comment_block():
    src = ("a21 = 0.5\n"
           "# a21 = 0.25\n"
           "# a21 = 0.125\n"
           "A = [[0, 0], [a21, 0]]\n"
           "b = [0, 1]\n")
    ents = [E("A[1][1]", "0", 4), E("A[1][2]", "0", 4), E("A[2][1]", "0.5", 1, via_name={"name": "a21", "line": 4}),
            E("A[2][2]", "0", 4), E("b[1]", "0", 5), E("b[2]", "1", 5)]
    r = ev({"m.py": src}, ART(ents, [4, 5]))
    assert r["guards"]["G13"]["pass"] and r["row"] == "typed", r["guards"]


# ---------------------------------------------------------------- D: occurrence reuse (requirement 18)

def test_d_group_multiplier_feeds_alpha_and_beta_of_its_group():
    src = "def step(u0, u1, dt):\n    u2 = 0.75*u0 + 0.25*(u1 + dt*L(u1))\n"
    a = SO([E("alpha[2][0]", "0.75", 2), E("alpha[2][1]", "0.25", 2),
            E("beta[2][1]", "0.25", 2, factors=["0.25", "1"])], [2, 2], 2)
    r = ev({"m.py": src}, a)
    assert r["guards"]["reuse"]["pass"] and r["guards"]["reuse"]["shared_group_occurrences"] == 1, r["guards"]


def test_d_invalid_pos_sharing_a_group_literal_does_not_crash():
    src = "def step(u0, u1, dt):\n    u2 = 0.75*u0 + 0.25*(u1 + dt*L(u1))\n"
    a = SO([E("alpha[2][0]", "0.75", 2), E("alpha[2][x]", "0.25", 2),
            E("beta[2][1]", "0.25", 2, factors=["0.25", "1"])], [2, 2], 2)
    r = ev({"m.py": src}, a)
    assert r["row"] == "schema_refusal" and not r["guards"]["reuse"]["pass"]


def test_d_group_with_three_terms():
    src = "def step(u0, u2, dt):\n    u3 = 0.5*(u0 + u2 + dt*L(u2))\n"
    a = SO([E("alpha[3][0]", "0.5", 2), E("alpha[3][2]", "0.5", 2),
            E("beta[3][2]", "0.5", 2, factors=["0.5", "1"])], [2, 2], 3)
    assert ev({"m.py": src}, a)["guards"]["reuse"]["pass"]
    # the same three claimants on a two-term group: one more claimant than terms
    src2 = "def step(u0, u2, dt):\n    u3 = 0.5*(u2 + dt*L(u2))\n"
    r = ev({"m.py": src2}, a)
    assert not r["guards"]["reuse"]["pass"]


def test_d_literal_reused_outside_a_group_refused():
    src = "def step(u0, u1, dt):\n    u2 = 0.5*u0 + dt*L(u1)\n"
    a = SO([E("alpha[2][0]", "0.5", 2), E("alpha[2][1]", "0.5", 2)], [2, 2], 2)
    r = ev({"m.py": src}, a)
    assert not r["guards"]["reuse"]["pass"] and "occurrence reused" in r["all_causes"]


def test_d_butcher_reuse_is_absolute():
    src = "a = 0.5\nA21 = a\nb1 = a\n"
    ents = [E("A[2][1]", "0.5", 1, via_name={"name": "a", "line": 2}),
            E("b[1]", "0.5", 1, via_name={"name": "a", "line": 3}), E("b[2]", "0.5", 1, via_name={"name": "a", "line": 3})]
    r = ev({"m.py": src}, ART(ents, [2, 3]))
    assert r["row"] == "outside_input_form" and r["cause"] == "occurrence reused", r["guards"]


def test_d_18a_loader_filled_zeros_have_no_occurrence():
    src = "A21 = 0.5\nb = [0.5, 0.5]\n"
    r = ev({"m.py": src}, ART([E("A[2][1]", "0.5", 1), E("b[1]", "0.5", 2), E("b[2]", "0.5", 2)], [1, 2]))
    assert r["row"] == "typed" and r["guards"]["G8"]["structural_zeros_filled"] == 3, r["guards"]
    assert r["guards"]["reuse"]["pass"]


def test_d_18b_shared_keyword_default_is_not_reuse():
    src = "def tableau(c=0.5):\n    A21 = c\n    b1 = 1 - c\n    b2 = c\n"
    ents = [E("A[2][1]", "c", 2, computed=True), E("b[1]", "1 - c", 3, computed=True), E("b[2]", "c", 4, computed=True)]
    r = ev({"m.py": src}, ART(ents, [2, 4]))
    assert r["row"] == "outside_input_form", r["guards"]
    assert r["cause"] == "computed via shared default" and "occurrence reused" not in r["causes"]
    assert r["guards"]["reuse"]["pass"]
    # recorded instead as the default's literal (not computed): counted as a shared default, not as reuse
    ents2 = [E("A[2][1]", "0.5", 1), E("b[2]", "0.5", 1)]
    r = ev({"m.py": src}, ART(ents2, [1, 1]))
    assert r["guards"]["reuse"]["shared_default"] and not r["guards"]["reuse"]["problems"]


def test_d_18c_two_equal_literals_on_one_line_stay_distinct():
    src = "b = [0.5, 0.5]\nA21 = 1\n"
    r = ev({"m.py": src}, ART([E("A[2][1]", "1", 2), E("b[1]", "0.5", 1), E("b[2]", "0.5", 1)], [1, 2]))
    assert r["guards"]["reuse"]["pass"] and r["row"] == "typed", r["guards"]
    src2 = "b = [0.5, x]\nA21 = 1\n"
    r = ev({"m.py": src2}, ART([E("A[2][1]", "1", 2), E("b[1]", "0.5", 1), E("b[2]", "0.5", 1)], [1, 2]))
    assert not r["guards"]["reuse"]["pass"]


def test_d_one_factor_recorded_twice_from_one_occurrence_refused():
    src = "def step(u0, dt):\n    u1 = 1.0*u0 + 0.5*dt*L(u0)\n"
    a = SO([E("alpha[1][0]", "1.0", 2), E("beta[1][0]", "0.5", 2, factors=["0.5", "0.5", "1"])], [2, 2], 1)
    r = ev({"m.py": src}, a)
    assert not r["guards"]["reuse"]["pass"] and r["row"] != "typed"


# ---------------------------------------------------------------- I: out-of-shape positions (padding)

def test_i_padding_zeros_counted_and_dropped():
    src = "A = [[0, 0, 0],\n     [0.5, 0, 0],\n     [0, 0, 0]]\nb = [0, 1, 0]\n"
    ents = [E(f"A[{i}][{j}]", "0.5" if (i, j) == (2, 1) else "0", i) for i in (1, 2, 3) for j in (1, 2, 3)]
    ents += [E("b[1]", "0", 4), E("b[2]", "1", 4), E("b[3]", "0", 4)]
    r = ev({"m.py": src}, ART(ents, [1, 4], stages=2))
    assert r["row"] == "typed", r["guards"]
    assert r["guards"]["shape"]["padding_zeros"] == 9          # A: 3 on/above the diagonal, 5 beyond s = 2; b[3]
    assert r["items"][0]["raw"] == {"A": [["0", "0"], ["0.5", "0"]], "b": ["0", "1"]}
    assert r["guards"]["G1"]["pass"]


@pytest.mark.parametrize("pos,line", [("A[3][1]", 3), ("A[1][2]", 1), ("b[3]", 4)])
def test_i_out_of_shape_nonzero_refused(pos, line):
    src = "A = [[0, 0.25, 0],\n     [0.5, 0, 0],\n     [0.25, 0, 0]]\nb = [0, 1, 0.25]\n"
    ents = [E("A[2][1]", "0.5", 2), E("b[1]", "0", 4), E("b[2]", "1", 4), E(pos, "0.25", line)]
    r = ev({"m.py": src}, ART(ents, [2, 2], stages=2))
    assert not r["guards"]["shape"]["pass"] and "out-of-shape nonzero" in r["all_causes"], r["guards"]["shape"]


def test_i_shu_osher_padding():
    src = "alpha = [[1, 0], [0.5, 0.5]]\nbeta = [[1, 0], [0, 0.5]]\n"
    ents = [E("alpha[1][0]", "1", 1), E("alpha[1][1]", "0", 1), E("alpha[2][0]", "0.5", 1),
            E("alpha[2][1]", "0.5", 1), E("beta[1][0]", "1", 2), E("beta[1][1]", "0", 2), E("beta[2][0]", "0", 2),
            E("beta[2][1]", "0.5", 2)]
    r = ev({"m.py": src}, ART(ents, [1, 2], form="shu_osher", stages=2))
    assert r["row"] == "typed" and r["guards"]["shape"]["padding_zeros"] == 2, r["guards"]


# ---------------------------------------------------------------- J: cause tags

@pytest.mark.parametrize("text,path,form", [
    ("1.d0", "m.f90", "Fortran 1.d0-style"),
    ("1.", "m.c", "trailing dot"),
    ("1_000.0", "m.py", "digit separators"),
    ("1'000.0", "m.c", "digit separators"),
    ("0x1p-3", "m.jl", "hex"),
])
def test_j_literal_form_sub_buckets(text, path, form):
    lang = LO.lang_of(path)
    with pytest.raises(LO.Outside) as x:
        LO.map_text(text, lang, 6, [])
    assert x.value.kind == "literal_form" and x.value.form == form


def test_j_literal_form_cause_on_an_artifact():
    src = "  b = (/ 1.d0, 0.d0 /)\n  a21 = 1.d0\n"
    ents = [E("b[1]", "1.d0", 1, "m.f90"), E("b[2]", "0.d0", 1, "m.f90"), E("A[2][1]", "1.d0", 2, "m.f90")]
    r = ev({"m.f90": src}, ART(ents, [1, 2], file="m.f90"))
    assert r["row"] == "outside_input_form" and r["cause"] == "typed_entry refused the literal form: Fortran 1.d0-style"


@pytest.mark.parametrize("path,src,line,cause", [
    ("m.f", "      b = (/ 0.5, 0.5 /)\n  100 continue\n", 1, "G11 Fortran fixed-form label (cols 1-5)"),
    ("m.f", "      b = (/ 0.5,\n     1  0.5 /)\n", 1, "G11 Fortran fixed-form continuation (col 6)"),
    ("m.f", "      b = (/ 0.5, 0.5 /)" + " " * 50 + "00012345\n", 1, "G11 Fortran fixed-form past col 72"),
    ("m.cpp", "std::array<double, 2> b = {0.5, 0.5};\n", 1, "G11 C++ template argument"),
    ("m.pyx", "cdef double c[2]\nb = [0.5, 0.5]\n", 2, "G11 Cython declarator"),
    ("m.py", "x = 3\nb = [0.5, 0.5]\n", 2, "G11 other"),
])
def test_j_g11_form_buckets(path, src, line, cause):
    second = 2 if "\n     1" in src else line
    ents = [E("b[1]", "0.5", line, path), E("b[2]", "0.5", second, path)]
    r = ev({path: src}, ART(ents, [1, src.count("\n")], file=path, stages=2))
    assert not r["guards"]["G11"]["pass"], r["guards"]["G11"]
    assert cause in LO.causes_of("coverage_refusal", r["guards"]), (r["guards"]["G11"], r["cause"])


def test_j_g3_different_operators_across_lines_refused_as_bare_units():
    # the shape of three stage lines that call different right-hand-side routines (no rule change: (iii) refuses
    # bare units of one artifact whose calls differ, the rule working as written)
    src = ("void step(GD) {\n"
           "  gpu_compute_fluxes(GD);\n"
           "  gpu_update_conserved_quantities(GD, timestep);\n"
           "  gpu_saxpy_conserved_quantities(GD, timestep);\n"
           "}\n")
    a = SO([E("beta[1][0]", "1", 2, "m.c", factors=["1"]), E("beta[2][1]", "1", 3, "m.c", factors=["1"]),
            E("beta[3][2]", "1", 4, "m.c", factors=["1"])], [1, 5], 3, file="m.c")
    r = ev({"m.c": src}, a)
    assert not r["guards"]["G3"]["pass"] and len(r["guards"]["G3"]["ops"]) == 3
    assert r["row"] == "verbatim_refusal" and r["cause"] == "G3 bare unit"


def test_j_every_refusal_has_a_cause_typed_has_none():
    rec = json.loads((FIX / "w0551_adjudicated.json").read_text())
    out = LO.load_record(rec, lambda p: None, "anuga_c2")
    for r in out:
        if r["row"] in ("typed", "not_type_T"):
            assert r["cause"] is None
        else:
            assert r["cause"], r
    div = {"T0054.1", "T0056.1", "T0090.2", "T0093.2"}
    assert {r["cause"] for r in out if r["artifact_id"] in div} == {"G1 invented off-schema field"}


# ---------------------------------------------------------------- H: the label field is not read

def _perturb(obj, value):
    if isinstance(obj, dict):
        return {k: (value if k == LABEL else _perturb(v, value)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_perturb(x, value) for x in obj]
    return copy.deepcopy(obj)


SYN_SRC = {"m.py": "A = [[0, 0],\n     [1/2, 0]]\nb = [0, 1]\n",
           "s.py": "def step(u0, u1, dt):\n    u2 = 0.75*u0 + 0.25*(u1 + dt*L(u1))\n"}


def _synthetic_record():
    t = ART([E("A[1][1]", "0", 1), E("A[1][2]", "0", 1), E("A[2][1]", "1/2", 2), E("A[2][2]", "0", 2),
             E("b[1]", "0", 3), E("b[2]", "1", 3)], [1, 3], artifact_id="T0001.1", **{LABEL: "midpoint_tableau"})
    s = SO([E("alpha[2][0]", "0.75", 2, "s.py"), E("alpha[2][1]", "0.25", 2, "s.py"),
            E("beta[2][1]", "0.25", 2, "s.py", factors=["0.25", "1"])], [2, 2], 2, file="s.py",
           artifact_id="T0002.1", **{LABEL: "step / stage2"})
    return {"repository": "syn/repo", "commit": "x", "regions": [
        {"id": "T0001", "outcome": "artifacts", "reason": None, "note": "", "artifacts": [t]},
        {"id": "T0002", "outcome": "artifacts", "reason": None, "note": "", "artifacts": [s]}]}


def _loader_output(rec, src):
    return json.dumps(LO.load_record(rec, src, "c1"), sort_keys=True, default=str)


def label_invariant(rec, src) -> bool:
    """The loader's output (rows, guards, typed objects) is byte-identical when every label is replaced."""
    base = _loader_output(rec, src)
    return all(_loader_output(_perturb(rec, v), src) == base for v in ("zzz", None, "a / b", ""))


@pytest.mark.parametrize("which", ["synthetic", "w0551"])
def test_h_loader_output_ignores_the_label(which):
    if which == "synthetic":
        rec, src = _synthetic_record(), SYN_SRC.get
        assert {r["row"] for r in LO.load_record(rec, src)} >= {"typed"}
    else:
        rec, src = json.loads((FIX / "w0551_adjudicated.json").read_text()), (lambda p: None)
        assert sum(1 for reg in rec["regions"] for a in reg["artifacts"] if a.get(LABEL)) >= 1
    assert label_invariant(rec, src)


def test_h_mutation_a_loader_that_reads_the_label_is_caught(monkeypatch):
    # mutation check: make build_items copy the label into the typed object; the invariance test must fail
    real = LO.build_items

    def reading(art, readings):
        return [{**it, "label": art.get(LABEL)} for it in real(art, readings)]
    monkeypatch.setattr(LO, "build_items", reading)
    assert not label_invariant(_synthetic_record(), SYN_SRC.get)
    # and a loader whose row depends on the label (refusing when it holds ' / ')
    monkeypatch.setattr(LO, "build_items", real)
    real_eval = LO.evaluate_artifact

    def refusing(art, *a, **k):
        out = real_eval(art, *a, **k)
        if isinstance(art, dict) and " / " in str(art.get(LABEL) or ""):
            out["row"] = "schema_refusal"
        return out
    monkeypatch.setattr(LO, "evaluate_artifact", refusing)
    assert not label_invariant(_synthetic_record(), SYN_SRC.get)


def test_h_loader_names_the_label_only_in_the_whitelist():
    text = (ROOT / "benchmark" / "artifact_harvest" / "loader.py").read_text()
    lines = [ln for ln in text.splitlines() if LABEL in ln]
    assert len(lines) == 2, lines
    assert lines[0].lstrip().startswith("artifact: artifact_id, form, type_T")      # the G1 text of the docstring
    assert lines[1].startswith("ARTIFACT_FIELDS = {")                              # the G1 whitelist itself
