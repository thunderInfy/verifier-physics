"""benchmark/artifact_harvest/loader.py: every guard (G1-G11), the s3.3 mapping, rows and tags, on synthetic sources
(no clones, no network) and the committed w0551 record (tests/fixtures/round1_loader)."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "benchmark" / "artifact_harvest"))

import loader as LO                                       # noqa: E402

FIX = ROOT / "tests" / "fixtures" / "round1_loader"


# ---------------------------------------------------------------- helpers

def E(pos, text, line, file="m.py", **kw):
    return {"pos": pos, "text": text, "file": file, "line": line, "via_name": None, "computed": False,
            "outside": False, **kw}


def ART(entries, lines, form="butcher", stages=2, file="m.py", **kw):
    a = {"artifact_id": "R1.1", "form": form, "type_T": True, "step_code": False, "inactive": False,
         "name_in_code": None, "file": file, "lines": lines, "stages": stages, "embedded_pair": False,
         "entries": entries, "implicit_zeros": None, "attached_text": [], "remarks": "",
         "found_by_adjudicator": False, "ambiguous": False, "note": "", "doc_code_mismatch": None}
    a.update(kw)
    return a


def ev(files, art, S=6):
    return LO.evaluate_artifact(art, files.get, S, meta={"repository": "syn/repo", "chunk": "c1"})


MIDPOINT_PY = "# midpoint\nimport numpy as np\n\nA = [[0, 0],\n     [1/2, 0]]\nb = [0, 1]\n"
MIDPOINT_ENTRIES = [E("A[1][1]", "0", 4), E("A[1][2]", "0", 4), E("A[2][1]", "1/2", 5), E("A[2][2]", "0", 5),
                    E("b[1]", "0", 6), E("b[2]", "1", 6)]


def midpoint(**kw):
    return ART([dict(e) for e in MIDPOINT_ENTRIES], [4, 6], **kw)


def test_typed_midpoint_all_guards_pass():
    r = ev({"m.py": MIDPOINT_PY}, midpoint())
    assert r["row"] == "typed", r["guards"]
    assert all(g["pass"] for g in r["guards"].values())
    (it,) = r["items"]
    assert it["form"] == "butcher" and it["raw"] == {"A": [["0", "0"], ["1/2", "0"]], "b": ["0", "1"]}
    assert it["variant"] == "original" and it["known_order"] is None
    assert r["seen"] is True                       # the midpoint rule is on the SEEN list
    assert r["repository"] == "syn/repo" and r["chunk"] == "c1" and r["step_code"] is False


def test_item_is_the_crosscheck_item_form():
    import importlib.util
    spec = importlib.util.spec_from_file_location("ccrun_t", ROOT / "benchmark" / "crosscheck_rk" / "run.py")
    run = importlib.util.module_from_spec(spec)
    sys.modules["ccrun_t"] = run
    spec.loader.exec_module(run)
    r = ev({"m.py": MIDPOINT_PY}, midpoint())
    typed, halfs, *_ = run.typed_input(r["items"][0], 6)
    assert typed == {"A": [["0/1", "0/1"], ["1/2", "0/1"]], "b": ["0/1", "1/1"]} and halfs == []


def test_not_type_T_is_counted_not_loaded():
    a = midpoint(type_T=False, form="low_storage")
    r = ev({"m.py": MIDPOINT_PY}, a)
    assert r["row"] == "not_type_T" and r["guards"] == {}


# ---------------------------------------------------------------- G1

def test_w0551_record_divisors_land_in_schema_refusal():
    rec = json.loads((FIX / "w0551_adjudicated.json").read_text())
    out = LO.load_record(rec, lambda p: None, "anuga_c2")
    by = {r["artifact_id"]: r for r in out}
    with_div = {a["artifact_id"] for reg in rec["regions"] for a in reg["artifacts"]
                if any("divisors" in e for e in a["entries"])}
    assert with_div == {"T0054.1", "T0056.1", "T0090.2", "T0093.2"}
    for aid in with_div:
        assert by[aid]["row"] == "schema_refusal"
        assert any("unknown field 'divisors'" in p for p in by[aid]["guards"]["G1"]["problems"])
        assert by[aid]["ambiguous"] is False             # the live case is not marked ambiguous
    # every artifact is in exactly one row
    assert all(r["row"] in LO.ROWS for r in out) and len(out) == 9


@pytest.mark.parametrize("where", ["record", "region", "artifact", "entry", "via_name"])
def test_unknown_field_at_every_level(where):
    a = midpoint()
    rec = {"repository": "syn/repo", "commit": "x", "regions": [{"id": "R1", "outcome": "artifacts", "reason": None,
                                                                  "note": "", "artifacts": [a]}]}
    if where == "record":
        rec["implicit_unit"] = True
    elif where == "region":
        rec["regions"][0]["divisor"] = "3.0"
    elif where == "artifact":
        a["implicit_unit"] = "alpha[1][0]"
    elif where == "entry":
        a["entries"][2]["divisors"] = ["3.0"]
    else:
        a["entries"][2]["via_name"] = {"name": "a21", "line": 9, "file": "m.py"}
    (r,) = LO.load_record(rec, {"m.py": MIDPOINT_PY}.get)
    assert r["row"] == "schema_refusal"
    assert any("unknown field" in p for p in r["guards"]["G1"]["problems"])
    # the other guards were still evaluated (the via_name points nowhere, so G2 fails there too)
    assert r["guards"]["G2"]["pass"] is (where != "via_name") and r["guards"]["G11"]["pass"]


@pytest.mark.parametrize("mut,msg", [
    (lambda a: a["entries"][2].update(pos="A[2][x]"), "not of the schema's forms"),
    (lambda a: a["entries"][2].update(pos="A[0][1]"), "out of range"),     # beyond s: out of shape (item I)
    (lambda a: a["entries"][3].update(pos="A[2][1]"), "recorded twice"),
    (lambda a: a["entries"][4].update(factors=["0", "1"]), "outside a step-code beta"),
    (lambda a: a["entries"][4].update(pos="b_hat[1]"), "b_hat without embedded_pair"),
    (lambda a: a["entries"][4].update(pos="alpha[1][0]"), "alpha in a Butcher"),
    (lambda a: a["entries"][4].pop("text"), "required field 'text'"),
    (lambda a: a.pop("stages"), "required field 'stages'"),
])
def test_schema_values(mut, msg):
    a = midpoint()
    mut(a)
    r = ev({"m.py": MIDPOINT_PY}, a)
    assert r["row"] == "schema_refusal", r["guards"]["G1"]
    assert any(msg in p for p in r["guards"]["G1"]["problems"]), r["guards"]["G1"]["problems"]


def test_whitelist_is_exactly_the_briefs():
    brief_e = (ROOT / "benchmark/artifact_harvest/briefs/extractor_T.md").read_text()
    brief_a = (ROOT / "benchmark/artifact_harvest/briefs/adjudicator_T.md").read_text()
    for f in LO.ARTIFACT_FIELDS | LO.ENTRY_FIELDS | LO.REGION_FIELDS | LO.RECORD_FIELDS | LO.COUNT_FIELDS:
        assert f'"{f}"' in brief_e + brief_a or f"`{f}`" in brief_e + brief_a, f


# ---------------------------------------------------------------- G2

def test_text_not_on_cited_line_is_verbatim_refusal():
    a = midpoint()
    a["entries"][2]["line"] = 4                        # 1/2 is on line 5
    r = ev({"m.py": MIDPOINT_PY}, a)
    assert r["row"] == "verbatim_refusal"
    assert any("not verbatim" in p for p in r["guards"]["G2"]["problems"])


def test_normalised_text_is_verbatim_refusal():
    a = midpoint()
    a["entries"][2]["text"] = "0.5"
    r = ev({"m.py": MIDPOINT_PY}, a)
    assert r["row"] == "verbatim_refusal"


def test_one_inside_a_longer_literal_is_not_an_occurrence():
    src = "b = [1.0, 0.0]\n"
    a = ART([E("b[1]", "1", 1), E("b[2]", "0.0", 1)], [1, 1], stages=2)
    r = ev({"m.py": src}, a)
    assert not r["guards"]["G2"]["pass"]


def test_multiline_literal_starts_on_its_line():
    src = "A = [[0, 0], [(1.0\n       / 2.0), 0]]\nb = [0, 1]\n"
    a = ART([E("A[2][1]", "(1.0\n       / 2.0)", 1), E("b[1]", "0", 3), E("b[2]", "1", 3)], [1, 3])
    r = ev({"m.py": src}, a)
    assert r["guards"]["G2"]["pass"], r["guards"]["G2"]
    a["entries"][0]["line"] = 2
    assert not ev({"m.py": src}, a)["guards"]["G2"]["pass"]


def test_via_name():
    src = "a21 = 0.5\nA21 = a21\nb = [0, 1]\n"
    a = ART([E("A[2][1]", "0.5", 1, via_name={"name": "a21", "line": 2}), E("b[1]", "0", 3), E("b[2]", "1", 3)],
            [2, 3])
    r = ev({"m.py": src}, a)
    assert r["guards"]["G2"]["pass"] and r["guards"]["G11"]["pass"], r["guards"]
    assert r["row"] == "typed" and r["items"][0]["raw"]["A"][1][0] == "0.5"
    a["entries"][0]["via_name"] = {"name": "a22", "line": 2}
    assert not ev({"m.py": src}, a)["guards"]["G2"]["pass"]


# ---------------------------------------------------------------- G3

@pytest.mark.parametrize("line,lang,ok", [
    ("gpu_update_conserved_quantities(GD, timestep);", "c", True),
    ("if (as_c) core_forcing_and_update_on(&GD->D, timestep, apply_forcing, 1, 0.5, 0.5, as_c, as_nc);", "c", True),
    ("self.update_conserved_quantities()", "python", True),
    ("u1 = 0.5*rhs(u)", "python", False),
    ("u1 = rhs(u)*0.5", "python", False),
    ("u1 = 0.5 * self.rhs(u)", "python", False),
    ("u1 = rhs(u) + flux(u)", "python", False),
    ("x = 1", "python", False),
])
def test_g3_line(line, lang, ok):
    assert LO.g3_line(line, lang)["ok"] is ok


def test_g3_op_is_the_named_call():
    assert LO.g3_line("if (as_c) core_forcing_and_update_on(&GD->D, dt);", "c")["op"] == "core_forcing_and_update_on"
    assert LO.g3_line("self.update_conserved_quantities()", "python")["op"] == "update_conserved_quantities"


STEP_PY = ("def step(u0, dt):\n"
           "    u1 = u0 + dt*L(u0)\n"
           "    u2 = 0.75*u0 + 0.25*(u1 + dt*L(u1))\n"
           "    u3 = 0.5*u0 + 0.5*(u2 + dt*{op}(u2))\n")


def _step(op="L", factors3=("0.5", "1")):
    src = STEP_PY.format(op=op)
    a = ART([E("alpha[2][0]", "0.75", 3), E("alpha[2][1]", "0.25", 3),
             E("beta[2][1]", "0.25", 3, factors=["0.25", "1"]),
             E("alpha[3][0]", "0.5", 4), E("alpha[3][2]", "0.5", 4),
             E("beta[3][2]", "0.5", 4, factors=list(factors3))],
            [1, 4], form="shu_osher", stages=3, step_code=True)
    return {"m.py": src}, a


def test_g3_bare_units_same_operator_accepted():
    files, a = _step()
    r = ev(files, a)
    assert r["guards"]["G3"]["pass"] and r["guards"]["G3"]["bare_units"] == 2 and r["guards"]["G3"]["ops"] == ["L"]
    assert r["guards"]["G10"]["pass"], r["guards"]["G10"]


def test_g3_different_operator_across_stages_refused():
    files, a = _step(op="M")
    r = ev(files, a)
    assert not r["guards"]["G3"]["pass"] and r["row"] == "verbatim_refusal"
    assert any("different operators" in p for p in r["guards"]["G3"]["problems"])


def test_g3_bare_unit_outside_a_step_code_beta_refused():
    src = "A = [[0, 0], [u1, 0]]\nb = [0, f(x)]\n"
    a = ART([E("A[2][1]", "1", 1), E("b[1]", "0", 2), E("b[2]", "1", 2)], [1, 2])
    r = ev({"m.py": src}, a)
    assert r["row"] == "verbatim_refusal"           # "1" as an entry text: never a bare unit


def test_g3_bare_unit_on_a_line_with_two_calls_refused():
    src = ("def step(u0, dt):\n"
           "    u2 = 0.75*u0 + 0.25*(u1 + dt*L(limit(u1)))\n")
    a = ART([E("alpha[2][0]", "0.75", 2), E("alpha[2][1]", "0.25", 2),
             E("beta[2][1]", "0.25", 2, factors=["0.25", "1"])], [1, 2], form="shu_osher", stages=2,
            step_code=True)
    r = ev({"m.py": src}, a)
    assert not r["guards"]["G3"]["pass"]


# ---------------------------------------------------------------- G4 / G8

def test_implicit_unit_alpha_not_recorded_is_incomplete():
    files, a = _step()
    r = ev(files, a)
    assert r["row"] == "incomplete"
    assert {"alpha[1][0]", "beta[1][0]", "alpha[3][1]", "beta[3][0]", "beta[3][1]"} <= set(r["guards"]["G8"]["missing"])


def test_implicit_unit_alpha_recorded_non_verbatim_is_refused():
    files, a = _step()
    a["entries"].append(E("alpha[1][0]", "1", 2))
    r = ev(files, a)
    assert not r["guards"]["G2"]["pass"] and r["row"] == "verbatim_refusal"


def test_structural_zeros_filled_and_counted_nothing_else():
    src = "A = [[0, 0], [2/3, 0]]\nb = [1/4, 3/4]\n"
    a = ART([E("A[2][1]", "2/3", 1), E("b[1]", "1/4", 2), E("b[2]", "3/4", 2)], [1, 2])
    r = ev({"m.py": src}, a)
    assert r["guards"]["G11"]["pass"] is False          # the written zeros of line 1 are not recorded
    a["entries"] += [E("A[1][1]", "0", 1), E("A[1][2]", "0", 1), E("A[2][2]", "0", 1)]
    r = ev({"m.py": src}, a)
    assert r["row"] == "typed" and r["guards"]["G8"]["structural_zeros_filled"] == 0
    src2 = "A21 = 2/3\nb = [1/4, 3/4]\n"
    a2 = ART([E("A[2][1]", "2/3", 1), E("b[1]", "1/4", 2), E("b[2]", "3/4", 2)], [1, 2])
    r2 = ev({"m.py": src2}, a2)
    assert r2["row"] == "typed" and r2["guards"]["G8"]["structural_zeros_filled"] == 3
    assert r2["items"][0]["raw"]["A"] == [["0", "0"], ["2/3", "0"]]


@pytest.mark.parametrize("drop", ["A[2][1]", "b[2]"])
def test_missing_butcher_positions_incomplete(drop):
    src2 = "A21 = 2/3\nb = [1/4, 3/4]\n"
    ents = [e for e in [E("A[2][1]", "2/3", 1), E("b[1]", "1/4", 2), E("b[2]", "3/4", 2)] if e["pos"] != drop]
    r = ev({"m.py": src2}, ART(ents, [1, 1] if drop == "b[2]" else [2, 2]))
    assert r["guards"]["G8"]["missing"] == [drop]


def test_embedded_pair_two_items_and_missing_bhat_incomplete():
    src = "A21 = 1\nb = [1/2, 1/2]\nbh = [1, 0]\n"
    ents = [E("A[2][1]", "1", 1), E("b[1]", "1/2", 2), E("b[2]", "1/2", 2), E("b_hat[1]", "1", 3),
            E("b_hat[2]", "0", 3)]
    r = ev({"m.py": src}, ART(ents, [1, 3], embedded_pair=True))
    assert r["row"] == "typed", r["guards"]
    assert [it["id"] for it in r["items"]] == ["R1.1.b", "R1.1.bhat"]
    assert r["items"][1]["raw"]["b"] == ["1", "0"] and r["items"][0]["raw"]["b"] == ["1/2", "1/2"]
    r = ev({"m.py": src}, ART(ents[:4], [1, 2], embedded_pair=True))
    assert "b_hat[2]" in r["guards"]["G8"]["missing"]


# ---------------------------------------------------------------- G10

def _one_line_step(line, entries, lines=(1, 1)):
    a = ART(entries, list(lines), form="shu_osher", stages=2, step_code=True)
    return ev({"m.py": line + "\n"}, a)


def test_g10_step_code_exception_accepts_bracketed_group():
    r = _one_line_step("u2 = 0.75*u0 + 0.25*(u1 + dt*L(u1))",
                       [E("alpha[2][0]", "0.75", 1), E("alpha[2][1]", "0.25", 1),
                        E("beta[2][1]", "0.25", 1, factors=["0.25", "1"])])
    assert r["guards"]["G10"]["pass"], r["guards"]["G10"]


@pytest.mark.parametrize("line,path", [
    ("u2 = u0*0.75 + (u1 + dt*L(u1))*0.25", "m.py"),
    ("u2 = self.q[0]*0.75 + 0.25*(u1 + dt*L(u1))", "m.py"),
    ("q2 = GD->q0*0.75 + 0.25*(q1 + dt*L(q1));", "m.c"),
])
def test_g10_step_code_exception_left_operand(line, path):
    ents = [E("alpha[2][0]", "0.75", 1, path), E("alpha[2][1]", "0.25", 1, path),
            E("beta[2][1]", "0.25", 1, path, factors=["0.25", "1"])]
    a = ART(ents, [1, 1], form="shu_osher", stages=2, step_code=True, file=path)
    r = ev({path: line + "\n"}, a)
    assert r["guards"]["G10"]["pass"], r["guards"]["G10"]


def test_g10_quotient_after_operand_refused():
    r = _one_line_step("u2 = 0.5*x/3", [E("alpha[2][1]", "0.5", 1), E("alpha[2][0]", "3", 1)])
    assert not r["guards"]["G10"]["pass"]
    assert any("single operand" in p or "'/'" in p for p in r["guards"]["G10"]["problems"])


def test_g10_literal_over_name_refused():
    r = _one_line_step("u2 = 0.5/denom", [E("alpha[2][1]", "0.5", 1)])
    assert not r["guards"]["G10"]["pass"]


def test_g10_operand_chain_accepted():
    # follow-up item B: the operand may be a '*'-chain of names, calls and groups (refused before)
    r = _one_line_step("u1 = u0 + 0.5*dt*L(u0)", [E("beta[1][0]", "0.5", 1, factors=["0.5", "1"])])
    assert r["guards"]["G10"]["pass"], r["guards"]["G10"]


@pytest.mark.parametrize("recorded", ["1", None])
def test_g10_u1_over_3_refused(recorded):
    ents = [E("alpha[2][1]", recorded, 1)] if recorded else []
    r = _one_line_step("u2 = u1/3.0", ents)
    assert r["row"] != "typed"
    if recorded:
        assert not r["guards"]["G2"]["pass"]
    else:
        assert not r["guards"]["G11"]["pass"]


def test_g10_tables_have_no_exception():
    src = "A21 = 0.5*x\n"
    a = ART([E("A[2][1]", "0.5", 1)], [1, 1])
    r = ev({"m.py": src}, a)
    assert not r["guards"]["G10"]["pass"]


def test_g10_part_of_a_quotient_refused_whole_quotient_accepted():
    src = "b = [1.0/6.0, 5.0/6.0]\n"
    a = ART([E("b[1]", "1.0", 1), E("b[2]", "5.0/6.0", 1)], [1, 1], stages=2)
    assert not ev({"m.py": src}, a)["guards"]["G10"]["pass"]
    a["entries"][0]["text"] = "1.0/6.0"
    assert ev({"m.py": src}, a)["guards"]["G10"]["pass"]


def test_g10_dropped_sign_refused():
    src = "b = [-0.5, 1.5]\n"
    a = ART([E("b[1]", "0.5", 1), E("b[2]", "1.5", 1)], [1, 1])
    assert not ev({"m.py": src}, a)["guards"]["G10"]["pass"]
    a["entries"][0]["text"] = "-0.5"
    assert ev({"m.py": src}, a)["guards"]["G10"]["pass"]


def test_g10_julia_matrix_whitespace_and_fortran_constructor():
    jl = "A = [0 0; 1//2 0]\n"
    a = ART([E("A[1][1]", "0", 1, "m.jl"), E("A[1][2]", "0", 1, "m.jl"), E("A[2][1]", "1//2", 1, "m.jl"),
             E("A[2][2]", "0", 1, "m.jl")], [1, 1], file="m.jl")
    r = ev({"m.jl": jl}, a)
    assert r["guards"]["G10"]["pass"] and r["guards"]["G11"]["pass"], r["guards"]
    f90 = "  b = (/ 0.5d0, 0.5d0 /)\n  data c /0.25d0, 0.75d0/\n"
    a = ART([E("b[1]", "0.5d0", 1, "m.f90"), E("b[2]", "0.5d0", 1, "m.f90"), E("c[1]", "0.25d0", 2, "m.f90"),
             E("c[2]", "0.75d0", 2, "m.f90")], [1, 2], file="m.f90")
    r = ev({"m.f90": f90}, a)
    assert r["guards"]["G10"]["pass"], r["guards"]["G10"]


# ---------------------------------------------------------------- G11: tokenizer

@pytest.mark.parametrize("lang,src,toks", [
    ("fortran", "x = 0.5d0 + 1.5d-3 + 1.0_dp + 1.0_rk + 0.5_wp", ["0.5d0", "1.5d-3", "1.0_dp", "1.0_rk", "0.5_wp"]),
    ("c", "x = 1.0f + 2.0L + 3u;", ["1.0f", "2.0L", "3u"]),
    ("julia", "x = 1//2 + 2.0f0 + 1e-3 + 0x1p-3", ["1//2", "2.0f0", "1e-3", "0x1p-3"]),
    ("python", "x = 1e-3 + 1_000.0", ["1e-3", "1_000.0"]),
    ("python", "y = x**2 + dt**2 + pow(x,2)", ["2", "2", "2"]),
    ("julia", "y = x^2", ["2"]),
    ("python", "u1 = rk4(x2)", []),
])
def test_tokenizer(lang, src, toks):
    assert [t.text for t in LO.tokens(src, lang)] == toks


def test_exponents_in_code_must_be_consumed():
    src = "A21 = 0.5\nb = [0.5, 0.5]\nerr = dt**2\n"
    a = ART([E("A[2][1]", "0.5", 1), E("b[1]", "0.5", 2), E("b[2]", "0.5", 2)], [1, 3])
    r = ev({"m.py": src}, a)
    assert not r["guards"]["G11"]["pass"] and any("'2'" in u for u in r["guards"]["G11"]["uncovered"])


# ---------------------------------------------------------------- G11: (i) comments, (d) strings, no_code

TABLE_LINE = {"python": "b = [0.5, 0.5]", "julia": "b = [0.5, 0.5]", "c": "double b[] = {0.5, 0.5};",
              "fortran": "  b = (/ 0.5, 0.5 /)", "fortran_fixed": "      b = (/ 0.5, 0.5 /)"}
EXT = {"python": "py", "julia": "jl", "c": "c", "fortran": "f90", "fortran_fixed": "f"}


@pytest.mark.parametrize("lang,before,after,kind", [
    ("c", "// stage 3 of 4", "", "i"),
    ("c", "/* 1/6 and 2/3\n   and 7 */", "", "i"),
    ("fortran", "! weights 1/6, 2/3", "", "i"),
    ("fortran_fixed", "c     weights 1/6, 2/3", "", "i"),
    ("fortran_fixed", "*     weights 1/6", "", "i"),
    ("python", "# weights 1/6, 2/3", "", "i"),
    ("julia", "# weights 1/6", "", "i"),
    ("julia", "#= outer 1 #= inner 2 =# still 3 =#", "", "i"),
    ("python", "s = 'stage 3'", "", "d"),
    ("python", 's = "stage 3"', "", "d"),
    ("python", 's = r"(\\d+) 4"', "", "d"),
    ("python", 's = f"{x} 5"', "", "d"),
    ("python", 's = b"6"', "", "d"),
    ("python", "def f():\n    '''order 3, 4 stages'''", "", "d"),
    ("julia", 's = "stage 3"', "", "d"),
    ("julia", 's = """\n  order 3\n"""', "", "d"),
    ("julia", "c = '3'", "", "d"),
    ("c", 'printf("stage %d of 4");', "", "d"),
    ("c", "char c = '4';", "", "d"),
    ("fortran", "print *, 'stage 3 of 4'", "", "d"),
])
def test_comment_and_string_exclusions(lang, before, after, kind):
    path = f"m.{EXT[lang]}"
    src = before + "\n" + TABLE_LINE[lang] + "\n" + after
    ln = before.count("\n") + 2
    a = ART([E("b[1]", "0.5", ln, path), E("b[2]", "0.5", ln, path), E("A[2][1]", "0.5", ln, path)],
            [1, ln], file=path)
    a["entries"] = a["entries"][:2]
    r = ev({path: src}, a)
    g = r["guards"]["G11"]
    assert g["pass"], (g, r["guards"]["G10"])
    assert g["hits"][kind] >= 1 and g["hits"]["i" if kind == "d" else "d"] == 0


def test_julia_transpose_is_not_a_char_literal():
    src = "y = x' * 2\nb = [0.5, 0.5]\n"
    a = ART([E("b[1]", "0.5", 2, "m.jl"), E("b[2]", "0.5", 2, "m.jl")], [1, 2], file="m.jl")
    r = ev({"m.jl": src}, a)
    assert not r["guards"]["G11"]["pass"]                 # the 2 is code, not inside a char literal


def test_no_code_range_is_a_refusal_never_a_pass():
    src = 'def f():\n    """\n    A = [[0, 0], [2/3, 0]]\n    b = [1/4, 3/4]\n    """\n'
    ents = [E("A[1][1]", "0", 3), E("A[1][2]", "0", 3), E("A[2][1]", "2/3", 3), E("A[2][2]", "0", 3),
            E("b[1]", "1/4", 4), E("b[2]", "3/4", 4)]
    r = ev({"m.py": src}, ART(ents, [3, 4]))
    # the entries have no occurrence in code either, so G10 (earlier in the precedence) takes the row
    assert r["guards"]["G11"]["no_code"] and not r["guards"]["G11"]["pass"] and r["row"] != "typed"
    assert any(p.startswith("no_code") for p in r["guards"]["G11"]["problems"])


def test_inactive_docstring_table_tokenised_as_code():
    src = 'def f():\n    """\n    A = [[0, 0], [2/3, 0]]\n    b = [1/4, 3/4]\n    """\n'
    ents = [E("A[1][1]", "0", 3), E("A[1][2]", "0", 3), E("A[2][1]", "2/3", 3), E("A[2][2]", "0", 3),
            E("b[1]", "1/4", 4), E("b[2]", "3/4", 4)]
    r = ev({"m.py": src}, ART(ents, [3, 4], inactive=True))
    assert r["guards"]["G11"]["mode"] == "inactive" and r["row"] == "typed", r["guards"]
    r = ev({"m.py": src}, ART(ents[:-1], [3, 4], inactive=True))
    assert not r["guards"]["G11"]["pass"]                 # 3/4 in the docstring is code in this mode


@pytest.mark.parametrize("lang,src", [
    ("python", "# A = [[0, 0],\n#      [1/2, 0]]\n# b = [0, 1]  # midpoint, order 2\n"),
    ("c", "// A = {{0, 0},\n//      {1/2, 0}};\n// b = {0, 1};  // order 2\n"),
    ("c", "/*\n * A = {{0, 0},\n *      {1/2, 0}};\n * b = {0, 1};\n */\n"),
    ("fortran_fixed", "c     A = [[0, 0],\nc          [1/2, 0]]\nc     b = [0, 1]  ! order 2\n"),
])
def test_inactive_commented_out_code(lang, src):
    path = f"m.{EXT[lang]}"
    off = 1 if src.startswith("/*") else 0
    ents = [E("A[1][1]", "0", 1 + off, path), E("A[1][2]", "0", 1 + off, path), E("A[2][1]", "1/2", 2 + off, path),
            E("A[2][2]", "0", 2 + off, path), E("b[1]", "0", 3 + off, path), E("b[2]", "1", 3 + off, path)]
    r = ev({path: src}, ART(ents, [1 + off, 3 + off], file=path, inactive=True))
    assert r["row"] == "typed", r["guards"]
    assert r["guards"]["G11"]["mode"] == "inactive"
    r = ev({path: src}, ART(ents, [1 + off, 3 + off], file=path))
    assert r["guards"]["G11"]["no_code"]                  # the same text read as an active artifact


# ---------------------------------------------------------------- G11: (ii) LHS subscripts, RHS subscripts, base

def test_fortran_lhs_subscripts_excluded():
    src = "  a(2,1) = 0.5d0\n  b(1) = 0.0d0\n  b(2) = 1.0d0\n"
    ents = [E("A[2][1]", "0.5d0", 1, "m.f90"), E("b[1]", "0.0d0", 2, "m.f90"), E("b[2]", "1.0d0", 3, "m.f90")]
    r = ev({"m.f90": src}, ART(ents, [1, 3], file="m.f90"))
    assert r["row"] == "typed", r["guards"]
    assert r["guards"]["G11"]["hits"]["ii"] == 4
    assert r["items"][0]["raw"] == {"A": [["0", "0"], ["0.5", "0"]], "b": ["0.0", "1.0"]}
    assert sum(n["kind"] == "suffix" for n in r["mapping"]["notes"]) == 3


@pytest.mark.parametrize("recorded,ok", [("x/6.0", True), ("x", False)])
def test_fortran_indexed_quotient_needs_its_literal_consumed(recorded, ok):
    src = "  a(2,1) = x/6.0\n"
    a = ART([E("A[2][1]", recorded, 1, "m.f90", computed=True)], [1, 1], file="m.f90")
    r = ev({"m.f90": src}, a)
    assert r["guards"]["G11"]["pass"] is ok
    if ok:
        assert r["guards"]["G11"]["hits"]["ii"] == 2


def test_keyword_argument_is_not_an_assignment():
    src = "b = f(x[1], k=2)\n"
    a = ART([], [1, 1])
    r = ev({"m.py": src}, a)
    assert r["guards"]["G11"]["hits"]["ii"] == 0 and not r["guards"]["G11"]["pass"]


def _so_lines(lines, ents):
    a = ART(ents, [1, len(lines)], form="shu_osher", stages=3, step_code=True)
    return ev({"m.py": "\n".join(lines) + "\n"}, a)


def test_rhs_subscripts_consistent_base_pass():
    r = _so_lines(["v2 = 0.75*u[0] + 0.25*(u[1] + dt*L(u[1]))",
                   "v3 = 0.5*u[0] + 0.5*(u[2] + dt*L(u[2]))"],
                  [E("alpha[2][0]", "0.75", 1), E("alpha[2][1]", "0.25", 1),
                   E("beta[2][1]", "0.25", 1, factors=["0.25", "1"]),
                   E("alpha[3][0]", "0.5", 2), E("alpha[3][2]", "0.5", 2),
                   E("beta[3][2]", "0.5", 2, factors=["0.5", "1"])])
    g = r["guards"]["G11"]
    assert g["pass"] and g["base"] == 0, g


def test_base_fixed_once_per_artifact():
    # stage 2 matches only 1-based (u[3]), stage 3 only 0-based (u[0]): refusal, never a per-line choice
    r = _so_lines(["v2 = 0.75*u[1] + 0.25*(u[2] + dt*L(u[2], u[3]))",
                   "v3 = 0.5*u[0] + 0.5*(u[2] + dt*L(u[2]))"],
                  [E("alpha[2][0]", "0.75", 1), E("alpha[2][1]", "0.25", 1),
                   E("beta[2][1]", "0.25", 1, factors=["0.25", "1"]),
                   E("alpha[3][0]", "0.5", 2), E("alpha[3][2]", "0.5", 2),
                   E("beta[3][2]", "0.5", 2, factors=["0.5", "1"])])
    g = r["guards"]["G11"]
    assert not g["pass"] and g["base"] == 1
    assert any(p.startswith("base_conflict") for p in g["problems"]), g["problems"]


def test_step_code_stage_index_disagreeing_with_k_refused():
    r = _so_lines(["v2 = 0.75*u[0] + 0.25*(u[1] + dt*L(u[1]))",
                   "v3 = 0.5*u[0] + 0.5*(u[5] + dt*L(u[5]))"],
                  [E("alpha[2][0]", "0.75", 1), E("alpha[2][1]", "0.25", 1),
                   E("beta[2][1]", "0.25", 1, factors=["0.25", "1"]),
                   E("alpha[3][0]", "0.5", 2), E("alpha[3][2]", "0.5", 2),
                   E("beta[3][2]", "0.5", 2, factors=["0.5", "1"])])
    g = r["guards"]["G11"]
    assert not g["pass"] and any(p.startswith("rhs_subscript_mismatch") for p in g["problems"])


def test_rhs_subscript_on_a_line_without_entries_refused():
    src = "x = u[0]\nb = [0.5, 0.5]\n"
    a = ART([E("b[1]", "0.5", 2), E("b[2]", "0.5", 2)], [1, 2])
    assert not ev({"m.py": src}, a)["guards"]["G11"]["pass"]


# ---------------------------------------------------------------- G11: (iii) shape/type parameters

def test_julia_type_parameters_excluded_values_kept():
    src = "A = SMatrix{2,2,Float64}(0, 1//2, 0, 0)\nb = SVector{2}(0, 1)\n"
    ents = [E("A[1][1]", "0", 1, "m.jl"), E("A[2][1]", "1//2", 1, "m.jl"), E("A[1][2]", "0", 1, "m.jl"),
            E("A[2][2]", "0", 1, "m.jl"), E("b[1]", "0", 2, "m.jl"), E("b[2]", "1", 2, "m.jl")]
    r = ev({"m.jl": src}, ART(ents, [1, 2], file="m.jl"))
    assert r["guards"]["G11"]["pass"] and r["guards"]["G11"]["hits"]["iii"] == 3, r["guards"]["G11"]
    r = ev({"m.jl": src}, ART(ents[1:], [1, 2], file="m.jl"))
    assert not r["guards"]["G11"]["pass"]                 # values inside SMatrix{..}(...) stay on the range


@pytest.mark.parametrize("decl,n", [
    ("  real(8), dimension(2) :: b", 2),
    ("  real(kind=8) :: b(2)", 2),
    ("  real*8 b(2)", 2),
    ("  character(len=8) :: name", 1),
    ("  double precision, dimension(2,2) :: a", 2),
])
def test_fortran_declarations_excluded(decl, n):
    src = decl + "\n  b = (/ 0.5d0, 0.5d0 /)\n"
    a = ART([E("b[1]", "0.5d0", 2, "m.f90"), E("b[2]", "0.5d0", 2, "m.f90")], [1, 2], file="m.f90")
    r = ev({"m.f90": src}, a)
    assert r["guards"]["G11"]["pass"] and r["guards"]["G11"]["hits"]["iii"] == n, r["guards"]["G11"]


def test_c_declarator_sizes_excluded():
    src = "static const double a[2][2] = {{0.0, 0.0}, {0.5, 0.0}};\ndouble b[2] = {0.0, 1.0};\n"
    ents = [E("A[1][1]", "0.0", 1, "m.c"), E("A[1][2]", "0.0", 1, "m.c"), E("A[2][1]", "0.5", 1, "m.c"),
            E("A[2][2]", "0.0", 1, "m.c"), E("b[1]", "0.0", 2, "m.c"), E("b[2]", "1.0", 2, "m.c")]
    r = ev({"m.c": src}, ART(ents, [1, 2], file="m.c"))
    assert r["row"] == "typed" and r["guards"]["G11"]["hits"]["iii"] == 3, r["guards"]


# ---------------------------------------------------------------- G11: named fixtures

def test_saxpy3_with_unrecorded_literal_refused():
    src = "void step(GD) {\n  gpu_saxpy3_conserved_quantities(GD, 2.0, 1.0, 3.0);\n}\n"
    a = ART([E("alpha[3][2]", "2.0", 2, "m.c"), E("alpha[3][0]", "1.0", 2, "m.c")], [1, 3], file="m.c",
            form="shu_osher", stages=3, step_code=True)
    r = ev({"m.c": src}, a)
    assert not r["guards"]["G11"]["pass"] and any("'3.0'" in u for u in r["guards"]["G11"]["uncovered"])


def test_broadcast_divisor_unconsumed_refused():
    src = "A = [0 0; 1 0]\nb = [1,2,1]./4\n"
    ents = [E("A[1][1]", "0", 1, "m.jl"), E("A[1][2]", "0", 1, "m.jl"), E("A[2][1]", "1", 1, "m.jl"),
            E("A[2][2]", "0", 1, "m.jl"), E("b[1]", "1", 2, "m.jl"), E("b[2]", "2", 2, "m.jl"),
            E("b[3]", "1", 2, "m.jl")]
    r = ev({"m.jl": src}, ART(ents, [1, 2], file="m.jl", stages=3))
    assert not r["guards"]["G11"]["pass"] and r["row"] != "typed"


# ---------------------------------------------------------------- rows and independence of guards

def test_every_guard_outcome_stored_after_first_refusal():
    a = midpoint()
    a["entries"][2]["text"] = "0.5"                       # G2 fails
    a["entries"] = a["entries"][:5]                        # b[2] missing: G8, and its 1 unconsumed: G11
    a["entries"][0]["divisors"] = ["2"]                    # G1
    r = ev({"m.py": MIDPOINT_PY}, a)
    assert r["row"] == "schema_refusal"
    assert not r["guards"]["G2"]["pass"] and not r["guards"]["G11"]["pass"] and not r["guards"]["G8"]["pass"]


def test_precedence_verbatim_before_coverage():
    a = midpoint()
    a["entries"][2]["line"] = 4
    a["entries"] = a["entries"][:5]
    r = ev({"m.py": MIDPOINT_PY}, a)
    assert r["row"] == "verbatim_refusal" and not r["guards"]["G11"]["pass"]


def test_ambiguous_flag_absent_recorded():
    a = midpoint()
    del a["ambiguous"]
    r = ev({"m.py": MIDPOINT_PY}, a)
    assert r["ambiguous_field"] == "absent" and r["ambiguous"] is False


# ---------------------------------------------------------------- mapping (s3.3)

@pytest.mark.parametrize("text,lang,reading,kinds", [
    ("0.25", "python", "0.25", []),
    ("1.0/6.0", "c", "1/6", []),
    ("(1.0)/(6.0)", "python", "1/6", []),
    ("1//6", "julia", "1/6", []),
    ("1.5e-3", "python", "0.0015", ["rewrite"]),
    ("1.5d-3", "fortran", "0.0015", ["rewrite"]),
    ("2.0f0", "julia", "2.0", ["rewrite"]),
    ("1.5e3", "python", "1500", ["rewrite"]),
    ("0.5d0", "fortran", "0.5", ["suffix"]),
    ("1.0_dp", "fortran", "1.0", ["suffix"]),
    ("1.0f", "c", "1.0", ["suffix"]),
    ("2.0L", "c", "2.0", ["suffix"]),
    ("3u", "c", "3", ["suffix"]),
    ("1/6", "c", "1/6", ["integer_quotient"]),
    ("1/6", "fortran", "1/6", ["integer_quotient"]),
    ("1_8/6_8", "fortran", "1/6", ["suffix", "suffix", "integer_quotient"]),
    ("1/6", "python", "1/6", []),
    ("1/6", "julia", "1/6", []),
    ("1.d0/6.d0", "fortran", None, None),
    ("1.", "c", None, None),
    ("0x1p-3", "julia", None, None),
    ("1_000.0", "python", None, None),
    ("0.1234567891/3.0", "python", None, None),
    ("1.0 - 0.25", "python", None, None),
    ("sqrt(2.0)", "c", None, None),
    ("1//6", "python", None, None),
    ("1.0/-6.0", "c", None, None),
    ("1.23456789e10", "python", None, None),
])
def test_map_text(text, lang, reading, kinds):
    notes = []
    if reading is None:
        with pytest.raises(LO.Outside):
            LO.map_text(text, lang, 6, notes)
        return
    r, t = LO.map_text(text, lang, 6, notes)
    assert r == reading and [k for k, _ in notes] == kinds


def test_exponent_rewrite_keeps_box():
    r, t = LO.map_text("1.23456789e-1", "python", 6, [])
    assert r == "0.123456789" and t[0] == "box" and t[2] - t[1] == Fraction(1, 10 ** 9)


@pytest.mark.parametrize("factors,reading", [
    (["0.25", "1"], "0.25"),
    (["1/2", "1/2"], "1/4"),
    (["0.333333333", "1"], "0.333333333"),
    (["0.333333333", "2"], None),
    (["0.333333333", "0.333333333"], None),
])
def test_step_beta_product(factors, reading):
    # the mapping alone (guards pass on a synthetic line holding exactly the factors)
    src = "x = " + " * ".join(f"({f})" for f in factors if f != "1") + "\n"
    ent = E("beta[1][0]", factors[0], 1, factors=factors)
    a = ART([E("alpha[1][0]", "1", 1), ent], [1, 1], form="shu_osher", stages=1, step_code=True)
    r = ev({"m.py": src}, a)
    mp = r["guards"]["mapping"]
    if reading is None:
        assert not mp["pass"] and any("product" in p for p in mp["problems"])
    else:
        assert mp["pass"], mp
        assert r["mapping"]["readings"]["beta[1][0]"] == reading


def test_computed_and_outside_entries_are_outside_input_form():
    src = "A21 = sqrt(2.0)/2.0\nb = [0, 1]\n"
    ents = [E("A[2][1]", "sqrt(2.0)/2.0", 1, computed=True), E("b[1]", "0", 2), E("b[2]", "1", 2)]
    r = ev({"m.py": src}, ART(ents, [1, 2]))
    assert r["row"] == "outside_input_form", r["guards"]
    ents[0] = E("A[2][1]", "0.5", 1, outside=True)
    r = ev({"m.py": "A21 = 0.5\nb = [0, 1]\n"}, ART(ents, [1, 2]))
    assert r["row"] == "outside_input_form"


def test_integer_quotient_c_table_listed():
    src = "double b[2] = {1/2, 1/2};\ndouble a21 = 1;\n"
    ents = [E("A[2][1]", "1", 2, "m.c"), E("b[1]", "1/2", 1, "m.c"), E("b[2]", "1/2", 1, "m.c")]
    r = ev({"m.c": src}, ART(ents, [1, 2], file="m.c"))
    assert r["row"] == "typed", r["guards"]
    assert [n["kind"] for n in r["mapping"]["notes"]] == ["integer_quotient", "integer_quotient"]
    assert r["items"][0]["raw"]["b"] == ["1/2", "1/2"]                 # the rational reading


def test_not_seen_tableau():
    src = "A21 = 1/3\nb = [0, 1]\n"
    ents = [E("A[2][1]", "1/3", 1), E("b[1]", "0", 2), E("b[2]", "1", 2)]
    r = ev({"m.py": src}, ART(ents, [1, 2]))
    assert r["row"] == "typed" and r["seen"] is False


def test_git_source_reads_only_the_commit(tmp_path):
    import subprocess
    repo = tmp_path / "r"
    repo.mkdir()
    git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
           "-c", "core.hooksPath=/dev/null"]
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / "m.py").write_text("x = 1\n")
    subprocess.run(git + ["add", "m.py"], check=True)
    subprocess.run(git + ["commit", "-qm", "c"], check=True)
    sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    (repo / "m.py").write_text("x = 2\n")                 # the working tree differs
    src = LO.GitSource(repo, sha)
    assert src.has_commit() and src("m.py") == "x = 1\n" and src("nope.py") is None
    assert not LO.GitSource(repo, "0" * 40).has_commit()
