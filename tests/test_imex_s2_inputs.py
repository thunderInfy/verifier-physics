"""benchmark/imex_s2/make_inputs.py on hand-written HARVEST-shaped fragments (no stage 2 reader is run), and the
committed out/INPUTS.json against a rebuild."""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    """benchmark/claims_r7/writer_rhs/ has a make_inputs.py too: load ours under its own module name."""
    import importlib.util
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


mi = _load("imex_s2_make_inputs", ROOT / "benchmark" / "imex_s2" / "make_inputs.py")


def R(expr, sym=None, fd=None, origin="literal"):
    sym = sym if sym is not None else expr.replace(" ", "")
    return {"class": "R", "expr": expr, "sympy": sym, "julia_float_division": ("/" in expr) if fd is None else fd,
            "origin": origin, "line": 1}


def D(expr, origin="literal"):
    return {"class": "D", "expr": expr, "decimals": [], "origin": origin, "line": 1}


def S(expr, sym):
    return {"class": "S", "expr": expr, "sympy": sym, "julia_float_division": "/" in expr, "origin": "literal",
            "line": 1}


def tables(AE, bE, AI, bI):
    return {"A_E": {"entries": AE}, "b_E": {"entries": bE}, "A_I": {"entries": AI}, "b_I": {"entries": bI}}


def default_row(row):
    return [{**e, "origin": "default"} for e in row]


# ---------------------------------------------------------------- the literal-variable form

def sdirk_fragment():
    """A 2-stage pair with a named literal, a derived binding, unnamed literals and a default b_I."""
    last = [D("0.5"), D("γ")]
    t = tables(AE=[[R("0"), R("0")], [D("2γ"), R("0")]],
               bE=[D("0.5"), D("0.5")],
               AI=[[D("γ"), R("0")], last],
               bI=default_row(last))
    bindings = [{"name": "γ", "expr": "0.2928932188134524"}, {"name": "δ", "expr": "1 - 1 / 2γ"}]
    return t, bindings


def test_named_once_tied_and_unnamed_untied():
    t, b = sdirk_fragment()
    lit = mi.literal_tables(t, b)
    names = [v["name"] for v in lit["variables"]]
    # γ is one variable wherever used; the three "0.5" occurrences in b_E[1], b_E[2], A_I[2][1] are three variables
    assert names.count("γ") == 1
    assert names == ["γ", "b_E_1", "b_E_2", "A_I_2_1"]
    assert lit["literals"] == {"γ": "0.2928932188134524", "b_E_1": "0.5", "b_E_2": "0.5", "A_I_2_1": "0.5"}
    assert [v["named"] for v in lit["variables"]] == [True, False, False, False]


def test_default_b_reuses_the_last_row_occurrences():
    t, b = sdirk_fragment()
    lit = mi.literal_tables(t, b)
    assert lit["b_I"] == lit["A_I"][1] == ["A_I_2_1", "γ"]


def test_juxtaposition_is_a_tight_product():
    t, b = sdirk_fragment()
    lit = mi.literal_tables(t, b)
    assert lit["A_E"][1][0] == "(2*γ)"
    toks = mi.juxtapose(mi.tokens("1 / 2γ^2 + 3(γ - 1)"))
    assert mi.render(toks) == "1/(2*γ^2)+(3*(γ-1))"


def test_derived_bindings_inlined_and_listed():
    last = [D("b1"), D("γ")]
    t = tables(AE=[[R("0"), R("0")], [D("a21"), R("0")]], bE=[D("b1"), D("γ")],
               AI=[[D("γ"), R("0")], last], bI=default_row(last))
    b = [{"name": "γ", "expr": "0.4358665215084590"}, {"name": "a21", "expr": "a2x"},
         {"name": "a2x", "expr": "2 * γ"}, {"name": "b1", "expr": "1 - γ"}]
    lit = mi.literal_tables(t, b)
    assert lit["A_E"][1][0] == "((2*γ))"
    assert lit["b_E"] == ["(1-γ)", "γ"]
    assert [x["name"] for x in lit["inlined"]] == ["a21", "a2x", "b1"]
    assert list(lit["literals"]) == ["γ"]


def test_unnamed_literal_inside_a_binding_is_one_occurrence():
    t = tables(AE=[[R("0"), R("0")], [D("h"), R("0")]], bE=[D("h"), D("h")],
               AI=[[R("0"), R("0")], [R("0"), R("1")]], bI=[R("0"), R("1")])
    lit = mi.literal_tables(t, [{"name": "h", "expr": "0.25 * 2"}])
    assert lit["literals"] == {"h__1": "0.25"}
    assert lit["b_E"] == ["(h__1*2)", "(h__1*2)"]


def test_several_literals_in_one_entry_are_numbered():
    t = tables(AE=[[R("0"), R("0")], [D("0.1 + 0.1"), R("0")]], bE=[D("0.5"), D("0.5")],
               AI=[[R("0"), R("0")], [R("0"), R("1")]], bI=[R("0"), R("1")])
    lit = mi.literal_tables(t, [])
    assert lit["A_E"][1][0] == "A_E_2_1__1+A_E_2_1__2"
    assert lit["literals"]["A_E_2_1__1"] == lit["literals"]["A_E_2_1__2"] == "0.1"


def test_negative_literal_keeps_the_sign_as_an_operator():
    t = tables(AE=[[R("0"), R("0")], [D("-0.94"), R("0")]], bE=[D("0.5"), D("0.5")],
               AI=[[R("0"), R("0")], [R("0"), R("1")]], bI=[R("0"), R("1")])
    lit = mi.literal_tables(t, [])
    assert lit["A_E"][1][0] == "-A_E_2_1" and lit["literals"]["A_E_2_1"] == "0.94"


def test_decimal_zero_on_the_diagonal_stays_printed():
    """impl notes (4): structural zeros are read exactly by both readers; they are not literal variables."""
    t = tables(AE=[[D("0.0"), R("0")], [D("0.5"), D("0.000")]], bE=[D("0.5"), D("0.5")],
               AI=[[D("0.0"), R("0")], [R("0"), D("0.25")]], bI=[R("0"), R("1")])
    lit = mi.literal_tables(t, [])
    assert lit["A_E"] == [["0.0", "0"], ["A_E_2_1", "0.000"]]
    assert lit["A_I"] == [["0.0", "0"], ["0", "A_I_2_2"]]
    assert list(lit["literals"]) == ["A_E_2_1", "b_E_1", "b_E_2", "A_I_2_2"]


def test_sqrt_in_a_decimal_table_is_refused():
    t = tables(AE=[[R("0"), R("0")], [D("0.5*√2"), R("0")]], bE=[D("0.5"), D("0.5")],
               AI=[[R("0"), R("0")], [R("0"), R("1")]], bI=[R("0"), R("1")])
    with pytest.raises(mi.InputError):
        mi.literal_tables(t, [])


def test_counts_short_zero_and_rational_function():
    t = tables(AE=[[R("0"), R("0")], [D("1 / γ"), R("0")]], bE=[D("0.50"), D("0.0")],
               AI=[[R("0"), R("0")], [R("0"), R("1")]], bI=[R("0"), R("1")])
    lit = mi.literal_tables(t, [{"name": "γ", "expr": "0.2928932188134524"}])
    c = mi.literal_counts(lit)
    assert c["short_literals"] == ["b_E_1", "b_E_2"]
    assert c["zero_literals"] == ["b_E_2"]
    assert c["rational_function_entries"] == ["A_E[2][1]"]
    assert (c["named"], c["unnamed"]) == (1, 2)


# ---------------------------------------------------------------- exact R and S entries

def test_r_division_is_exact_and_counted():
    t = tables(AE=[[R("0"), R("0")], [R("1 / 3", "(1/3)"), R("0")]], bE=[R("1 // 4", "(1/4)", fd=False),
                                                                        R("3 / 4", "(3/4)")],
               AI=[[R("0"), R("0")], [R("0"), R("1")]], bI=default_row([R("0"), R("1")]))
    ex = mi.exact_tables(t, None)
    assert ex["A_E"][1][0] == "1/3" and ex["b_E"] == ["1/4", "3/4"]
    assert mi.float_division(t, written_only=False) == 2


def test_division_counted_by_written_slash_and_by_entry():
    """A tuple element of a builder used by A_E and A_I (IMKGTableau beta) and a binding used by two entries
    (ARK2GKC's a32) are one written `/` each, two table entries each; `//` is not Float64 division."""
    beta = {**R("1 / 3", "(1/3)"), "origin": "IMKGTableau beta[2]", "line": 7}
    a32 = {**R("a32", "(1/2)"), "julia_float_division": True, "resolved": "(1 / 2)"}
    one_minus = {**R("(1-a32)", "(1-(1/2))"), "julia_float_division": True, "resolved": "(1-(1 / 2))"}
    t = tables(AE=[[R("0"), R("0"), R("0")], [beta, R("0"), R("0")], [one_minus, a32, R("0")]],
               bE=[R("1 / 4", "(1/4)"), R("1 // 4", "(1/4)", fd=False), R("1 / 2", "(1/2)")],
               AI=[[R("0"), R("0"), R("0")], [dict(beta), R("1"), R("0")], [R("0"), R("0"), R("1")]],
               bI=default_row([R("0"), R("0"), R("1")]))
    sites = mi.float_division_sites(t, {"a32": "1 / 2"})
    assert sites == ["IMKGTableau beta[2]@7#1", "b_E[1]#1", "b_E[3]#1", "binding a32#1"]
    assert mi.float_division(t, written_only=True) == 6     # beta twice, a32 twice, b_E[1], b_E[3]
    with pytest.raises(mi.InputError):                       # flagged, but no `/` anywhere: refused
        mi.float_division_sites(tables(AE=[[{**R("x"), "julia_float_division": True}]], bE=[], AI=[[R("0")]],
                                       bI=[]), {})


def test_committed_division_counts():
    """INPUTS.md used to call the 146 table entries "written in the source"; the written `/` are 141 (IMKG342a and
    IMKG343a: the beta tuple's 1 / 3 and 1 / 4 each fill A_E and A_I; ARK2GKC: a32 = 1 / 2 fills two A_E entries)."""
    doc = json.loads((ROOT / "benchmark/imex_s2/out/INPUTS.json").read_text(encoding="utf-8"))
    c = doc["counts"]
    assert (c["r_float_division_entries_written"], c["r_float_division_source_slashes"]) == (146, 141)
    by = {k["scheme"]: k["counts"] for k in doc["keys"] if k["counts"]}
    gap = {s: by[s]["r_float_division_written"] - by[s]["r_float_division_source_slashes"] for s in by}
    assert {s: d for s, d in gap.items() if d} == {"IMKG342a": 2, "IMKG343a": 2, "ARK2GKC": 1}
    md = (ROOT / "benchmark/imex_s2/out/INPUTS.md").read_text(encoding="utf-8")
    assert "141 `/` operators written in the source" in md and "146 table entries" in md


def test_committed_source_provenance():
    doc = json.loads((ROOT / "benchmark/imex_s2/out/INPUTS.json").read_text(encoding="utf-8"))
    harvest = json.loads((ROOT / "benchmark/imex_s2/out/HARVEST.json").read_text(encoding="utf-8"))
    want = sorted((r, m["record_commit"], p, f["git_blob"], f["sha256"])
                  for r, m in harvest["repos"].items() for p, f in m["files"].items())
    got = sorted((f["repo"], f["record_commit"], f["path"], f["git_blob"], f["sha256"]) for f in doc["source_files"])
    assert got == want and len(got) == 3
    files = {(f["repo"], f["path"]) for f in doc["source_files"]}
    for k in doc["keys"]:
        assert k["source_files"] and all((k["repo"], p) in files for p in k["source_files"]), k["key"]


def test_provenance_refuses_bytes_that_differ(tmp_path):
    """A clone whose file at the record commit differs from HARVEST.json stops the build."""
    import subprocess
    clone = tmp_path / "o__r.jl"
    clone.mkdir()
    (clone / "f.jl").write_text("x = 1 / 2\n", encoding="utf-8")
    git = ["git", "-C", str(clone), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    subprocess.run(["git", "init", "-q", str(clone)], check=True)
    subprocess.run(git + ["add", "f.jl"], check=True)
    subprocess.run(git + ["commit", "-q", "-m", "c"], check=True)
    head = subprocess.run(git + ["rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    data = b"x = 1 / 2\n"
    import hashlib
    rec = {"git_blob": mi._git_blob(data), "sha256": hashlib.sha256(data).hexdigest()}
    h = {"repos": {"o/r.jl": {"record_commit": head, "files": {"f.jl": rec}}}}
    assert mi.provenance(h, str(tmp_path))[0] == {"repo": "o/r.jl", "record_commit": head, "path": "f.jl", **rec}
    # the working tree is never read: a later edit there changes nothing
    (clone / "f.jl").write_text("x = 0.5\n", encoding="utf-8")
    assert mi.provenance(h, str(tmp_path))[0]["sha256"] == rec["sha256"]
    bad = {"repos": {"o/r.jl": {"record_commit": head, "files": {"f.jl": {**rec, "sha256": "0" * 64}}}}}
    with pytest.raises(mi.InputError):
        mi.provenance(bad, str(tmp_path))


@pytest.mark.skipif(not Path(mi.DEFAULT_CLONES).is_dir(),
                    reason="no clones of the stage 2 repositories (CI); run make_inputs.py --check where they exist")
def test_committed_inputs_rebuilt_from_the_clones_at_the_record_commit():
    js, md = mi.make(clones=mi.DEFAULT_CLONES)
    assert (ROOT / "benchmark/imex_s2/out/INPUTS.json").read_text(encoding="utf-8") == js
    assert (ROOT / "benchmark/imex_s2/out/INPUTS.md").read_text(encoding="utf-8") == md


def test_surd_coordinates_exact():
    # ARS222's delta = 1 - 1/(2 gamma), gamma = 1 - sqrt(2)/2: 2 gamma = 2 - sqrt 2, so delta = -sqrt(2)/2
    a, b = mi._surd("((1 - (1/(2*((1 - (sqrt(2)/2)))))))", 2)
    assert (a, b) == (Fraction(0), Fraction(-1, 2))
    assert mi._surd("(sqrt(2)/4)", 2) == (0, Fraction(1, 4))
    assert mi._surd("(1/6)", 2) == (Fraction(1, 6), 0)
    with pytest.raises(mi.InputError):
        mi._surd("sqrt(2)*sqrt(3)", 2)


def test_s_table_to_field_coordinates():
    t = tables(AE=[[R("0"), R("0")], [R("1"), R("0")]], bE=[R("1 / 2", "(1/2)"), R("1 / 2", "(1/2)")],
               AI=[[S("γ", "(1-sqrt(2)/2)"), R("0")], [S("1-2γ", "(1-2*(1-sqrt(2)/2))"), S("γ", "(1-sqrt(2)/2)")]],
               bI=[R("1 / 2", "(1/2)"), R("1 / 2", "(1/2)")])
    assert mi.surd_of(t) == 2
    ex = mi.exact_tables(t, 2)
    assert ex["A_I"] == [[["1", "-1/2"], "0"], [["-1", "1"], ["1", "-1/2"]]]


# ---------------------------------------------------------------- the committed file

def test_committed_inputs_are_a_rebuild():
    js, md = mi.make()
    assert (ROOT / "benchmark/imex_s2/out/INPUTS.json").read_text(encoding="utf-8") == js
    assert (ROOT / "benchmark/imex_s2/out/INPUTS.md").read_text(encoding="utf-8") == md


def test_committed_inputs_parse_alike_in_both_parsers():
    """PARSE ONLY (no value, condition, search or identification): every literal-form entry of INPUTS.json is
    accepted by reader (a)'s parser and reader (b)'s parser, holds no inline decimal literal (every literal is listed,
    so the two parsers' different names for inline literals never arise), and both see the same names."""
    from physverify import identify, imex_box
    doc = json.loads((ROOT / "benchmark/imex_s2/out/INPUTS.json").read_text(encoding="utf-8"))
    checked = 0
    for k in doc["keys"]:
        lit = k["literal"]
        if lit is None:
            continue
        used = set()
        pb = identify._Parser(lit["literals"])
        for t in ("A_E", "b_E", "A_I", "b_I"):
            rows = lit[t] if isinstance(lit[t][0], list) else [lit[t]]
            for i, r in enumerate(rows):
                for j, x in enumerate(r):
                    ta = imex_box._Parser(x, lit["literals"], f"{t}[{i}][{j}]").parse()
                    tb = pb.parse(x, f"{t}[{i}][{j}]", t.startswith("A") and j >= i)
                    assert imex_box._lits_in(ta) == [], (k["key"], t, x)
                    assert set(imex_box._names_in(ta)) == set(identify._names(tb)), (k["key"], t, x)
                    used |= set(imex_box._names_in(ta))
                    checked += 1
        assert pb.inline == {}
        assert used == set(lit["literals"]), k["key"]
    assert checked > 0


def test_committed_inputs_shape():
    doc = json.loads((ROOT / "benchmark/imex_s2/out/INPUTS.json").read_text(encoding="utf-8"))
    assert doc["counts"]["graded_keys"] == 59
    assert doc["counts"]["keys_by_class"] == {"D": 6, "R": 20, "S": 32, "X": 1}
    assert len(doc["limit"]) == 4 and len(doc["out"]) == 11
    by = {k["key"]: k for k in doc["keys"]}
    for k in ("CliMA/ClimaTimeSteppers.jl#18", "CliMA/ClimaTimeSteppers.jl#73"):
        assert by[k]["class"] == "S" and "paper_version = false" in by[k]["notes"][0]
    assert by["mberto79/XCALibre.jl#0"]["class"] == "X" and by["mberto79/XCALibre.jl#0"]["runs"] == []
    for k in doc["keys"]:
        assert k["runs"] == {"R": ["exact", "a"], "S": ["exact"], "D": ["a", "b"], "X": []}[k["class"]]
