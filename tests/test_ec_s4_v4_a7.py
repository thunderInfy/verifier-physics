"""EC s4 reader v4, amendment A7: refuse by default (A7a dispatch, A7b annotations, A7c package closure). Entries
benchmark/prereg/20261212T035122Z-ec-s4-v4-a7-refuse-by-default.md, 20261212T035915Z-...-main-record.md and the
RECORD of the results; module benchmark/ec_s4/v4/a7_allowlist.py (wired in svector_ctor.py); toys
benchmark/ec_s4/v4/toys/a7; records in benchmark/ec_s4/v4/out/a7. Julia only in the live check (skipped without Julia
and StaticArrays)."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
PREREG = ROOT / "benchmark" / "prereg"
OUT = V4 / "out" / "a7"
ENTRY = "20261212T035122Z-ec-s4-v4-a7-refuse-by-default.md"
ENTRY_SHA = "c9da19cc3e9010096f60c3633de616711d6f4657ae7b7bfc1d739a37fcbaf5e1"
MAIN_RECORD = "20261212T035915Z-ec-s4-v4-a7-main-record.md"
RESULT = sorted(PREREG.glob("*-ec-s4-v4-a7-result-record.md"))
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "muladd_prepass", "svector_ctor", "index_allowlist",
         "a7_allowlist", "run_toys_a2", "evalpoly_sum", "dispatch_unique", "overload_a4", "run_toys_a7",
         "run_toys_f5", "julia_f5", "julia_a6", "make_toys_a7", "make_toys_f5", "make_toys_a6", "make_toys_a3",
         "make_toys_a2")
FALSE_MAIN_S6 = ["D4", "D5", "D10", "D13", "D16", "D17", "N4", "N5", "P6", "P7", "P9", "P12"]
FALSE_MAIN_S4 = ["D5", "D6", "D8", "D10", "D13", "D17", "N4", "N5", "P6", "P7", "P9", "P12"]
F5_FALSE = ["F11", "F12", "F17", "F19", "F22", "F30", "F34", "F35", "F36", "F38", "F39", "F47", "F48", "F49", "F50",
            "F52", "F53"]
KW = dict(name="flux_toy", direction="orientation")


@pytest.fixture(scope="module")
def a7():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import svector_ctor as A
        import a7_allowlist as A7
        import dispatch_unique as A6
        import run_toys_a2 as RT
        assert Path(A.C.__file__).resolve().parent == V4 / "reader" and A.A7 is A7
        yield SimpleNamespace(A=A, A7=A7, A6=A6, RT=RT, J=A.J, P=A.P, R=A7.R)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


def manifest():
    return json.loads((V4 / "toys" / "a7" / "MANIFEST.json").read_text())["toys"]


def toy(a7, t_id, base="a7"):
    return a7.RT.load(V4 / "toys" / base / t_id)


def run(script, *args):
    return subprocess.run([sys.executable, "-I", str(V4 / script), *map(str, args)], capture_output=True, text=True,
                          cwd=ROOT)


# ------------------------------------------------------------------------------------------------ entries, toys

def test_entries():
    e = (PREREG / ENTRY).read_bytes()
    assert hashlib.sha256(e).hexdigest() == ENTRY_SHA
    assert e.decode().splitlines()[0].startswith("- 2026-12-12 main wrong on a new toy: predicted yes")
    r = (PREREG / MAIN_RECORD).read_text()
    assert r.splitlines()[0].startswith("- 2026-12-12 main wrong on a new toy: yes") and ENTRY_SHA in r
    for name in ("julia_a7.json", "JULIA_A7.md", "main/toys_a7_main.json", "main/TOYS_A7_MAIN.md"):
        assert hashlib.sha256((OUT / name).read_bytes()).hexdigest() in r, name
    assert len(RESULT) == 1
    res = RESULT[0].read_text()
    assert res.startswith("- 2026-12-12 RECORD") and ENTRY_SHA in res
    for name in ("toys_a7.json", "f5/toys_f5_a7.json", "a7_mutation.json", "STEP2_A7.md"):
        assert hashlib.sha256((OUT / name).read_bytes()).hexdigest() in res, name


def test_toy_tree_is_what_make_toys_a7_writes(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import make_toys_a7 as MT
        n = MT.MF.M6.M3.write_set(tmp_path / "a7", MT.TOYS)
    finally:
        sys.path.remove(str(V4))
        for m in ("make_toys_a7", "make_toys_f5", "make_toys_a6", "make_toys_a3", "make_toys_a2"):
            sys.modules.pop(m, None)
    assert n == 35
    have = {str(p.relative_to(V4 / "toys" / "a7")): p.read_bytes() for p in (V4 / "toys" / "a7").rglob("*")
            if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a7")): p.read_bytes() for p in (tmp_path / "a7").rglob("*") if p.is_file()}
    assert have == want


# ------------------------------------------------------------------------------------------------ records

def test_julia_record():
    j = json.loads((OUT / "julia_a7.json").read_text())
    assert j["julia"].startswith("1.10.14 StaticArrays 1.9.26")
    assert len(j["rows"]) == 35 and all(x["as_expected"] for x in j["rows"])


def test_main_record():
    rows = json.loads((OUT / "main" / "toys_a7_main.json").read_text())
    assert sorted(x["entry"] for x in rows if x["s6"]["false"]) == sorted(FALSE_MAIN_S6)
    assert sorted(x["entry"] for x in rows if x["s4"]["false"]) == sorted(FALSE_MAIN_S4)
    assert not any(x[k].get("crash") for x in rows for k in ("s6", "s4", "frozen"))


def test_new_records_have_no_false_verdict():
    rows = json.loads((OUT / "toys_a7.json").read_text())
    assert not any(x[k]["false"] or x[k].get("crash") for x in rows for k in ("s6", "s4"))
    # the misses: main already refuses there (RECORD on main, part 3); A7 never turns an UNKNOWN into a yes
    assert sorted(x["entry"] for x in rows if not x["s6"]["as_expected"]) == ["D14", "D7"]
    assert sorted(x["entry"] for x in rows if not x["s4"]["as_expected"]) == ["D14", "D16", "D4"]
    f5 = json.loads((OUT / "f5" / "toys_f5_a7.json").read_text())
    assert len(f5) == 53 and all(x[k]["as_expected"] and not x[k]["false"] for x in f5 for k in ("s6", "s4"))
    main = {x["id"]: x for x in json.loads((V4 / "out" / "f5" / "main" / "toys_f5.json").read_text())}
    assert sorted({x["entry"] for x in f5 if main[x["id"]]["s6"]["false"] or main[x["id"]]["s4"]["false"]}) \
        == sorted(F5_FALSE + ["F2"])
    for x in f5:
        if x["entry"] in F5_FALSE:
            assert x["s6"]["counted"] == x["s4"]["counted"] == "UNKNOWN", x["entry"]


def test_mutation_round():
    m = json.loads((OUT / "a7_mutation.json").read_text())
    assert len(m["mutants"]) == 26 and m["crashes"] == [] and m["equivalent"] == {}
    # one open survivor, not equivalent: the toy sets have no `const X = eval(...)` (test_package_closure_cases has)
    assert m["open_survivors"] == ["eval_tokens_off"] and set(m["gaps"]) == {"eval_tokens_off"}
    assert all(x["killed"] for x in m["mutants"] if x["id"] != "eval_tokens_off")


def test_step2():
    t = json.loads((OUT / "step2_toys.json").read_text())
    for k, s in t.items():
        assert s["crash"] == 0 and not s["tags_only"], k
        for c in s["changed"]:
            assert _refusal(c), (k, c)
    c = json.loads((OUT / "step2_c3.json").read_text())
    for stack, s in c.items():
        assert s["crash"] == 0 and not s["tags_only"] and all(_refusal(x) for x in s["changed"]), stack
        assert s["false"]["false_VERIFIED_counted"] == 0 and s["false"]["false_REFUTED_counted"] == 0, stack
    f = json.loads((OUT / "step2_frozen_toys.json").read_text())
    assert f["crash"] == 0 and not f["tags_only"]
    r = json.loads((OUT / "step2_r2.json").read_text())
    assert sorted(r) == ["A", "B", "C"]
    for b, x in r.items():
        assert all(x["outcomes"].get(k, 0) == 0 for k in ("false_verified", "false_refuted", "crash")), b
    text = (OUT / "STEP2_A7.md").read_text()
    assert ("Changes by kind: {'over-refusal': 3, 'reader only': 12, 'false refused': 61, 'by design': 15}."
            in text) and "UNEXPLAINED" not in text
    assert ("3: [a6/a3prime] lnmean_promote_forward; [C3 a6] lm_ok_11; [C3 a4] lm_ok_11." in text)


def _refusal(c):
    """A change A7 may make: a decided counted verdict to UNKNOWN, or (counted unchanged, the tripwire's UNKNOWN) a
    decided reader verdict to UNKNOWN."""
    dec = ("VERIFIED", "VERIFIED-UNDER", "REFUTED")
    if c["main"][0] in dec and c["new"][0] == "UNKNOWN":
        return True
    return c["main"][:2] == c["new"][:2] and c["main"][2] in dec and c["new"][2] == "UNKNOWN"


# ------------------------------------------------------------------------------------------------ the rules

def test_clean_result_unchanged(a7):
    """No failure: the result is the one main's code gives (no record, same hash)."""
    for tid in ("helper_real_typed", "pkg_allowlisted_extra", "callee_abstractvector_state"):
        src, ext = toy(a7, tid)
        rec = a7.A7.install()
        try:
            r = a7.A._check_key_a2(src, "src/flux.jl", "euler1d", ext=ext, **KW)
        finally:
            a7.A7.uninstall(rec)
        out = a7.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
        assert out["verdict"] == "VERIFIED" and "a7" not in out["certificate"] and out["sha256"] == r["sha256"], tid


def test_hooks_restored(a7):
    before = (a7.R.Evaluator.call_function, a7.R.Evaluator.builtin, a7.R.KeyReader.evaluate)
    src, ext = toy(a7, "ln_mean_float32", "f5")
    r = a7.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert (a7.R.Evaluator.call_function, a7.R.Evaluator.builtin, a7.R.KeyReader.evaluate) == before
    assert r["verdict"] == "UNKNOWN" and r["certificate"]["reason_code"] == "external call"
    assert r["certificate"]["a7"]["failures"][0]["rule"] == "A7a" and "no method shown" in r["reason"]
    assert r["sha256"] == a7.A.C.sha256(r["certificate"])


@pytest.mark.parametrize("d,text,want", [
    (("Float64",), None, "yes"), (("Float64",), "Real", "yes"), (("Float64",), "AbstractFloat", "yes"),
    (("Float64",), "Float32", "no"), (("Float64",), "Integer", "no"), (("Float64",), "Union{Float64, Int}", "unknown"),
    (("const",), "Real", "yes"), (("const",), "Float64", "unknown"), (("Int",), "Integer", "yes"),
    (("Int",), "Int32", "no"), (("vec",), "AbstractVector", "unknown"), (("vec",), "Any", "yes"),
    (("state", 3), "AbstractVector", "yes"), (("state", 3), "SVector{3, Float64}", "yes"),
    (("state", 3), "SVector{3, Int}", "no"), (("state", 3), "SVector{2, Float64}", "no"),
])
def test_judge_cases(a7, d, text, want):
    src = a7.R.Source({"src/a.jl": "x = 1\n"})
    assert a7.A7.judge(src, d, text, {}, {})[0] == want


@pytest.mark.parametrize("extra,ok", [
    ("const SCALE = 2.0\nexport flux_toy\nabstract type A end\nstruct B <: A\n    x::Float64\nend\n", True),
    ("unused(x) = 2 * x\nfunction unused2 end\n", True),
    ("eval(:(f(x) = x))\n", False), ("@eval g(x) = x\n", False), ('include("x.inc")\n', False),
    ("Base.show(io::IO, x::Int) = nothing\n", False), ("import Base: zero\nzero(x::Int) = 1\n", False),
    ("+(a::Int, b::Int) = 0\n", False), ("const cons2prim = 1\n", False), ("k = 0\n", False),
    ("macro m(x)\n    x\nend\n", False), ("(::typeof(cons2prim))(u) = u\n", False),
    ('const X = eval(Meta.parse("f(x) = x"))\n', False),     # the input separating mutant m16 (no toy has it)
])
def test_package_closure_cases(a7, extra, ok):
    files = {"src/flux.jl": "cons2prim(u, e) = u\n", "src/extra.jl": extra}
    assert (a7.A7.a7c(files, {}) == []) == ok, a7.A7.a7c(files, {})


# ------------------------------------------------------------------------------------------------ live reruns

def test_toys_live_match_the_record(tmp_path):
    cp = run("run_toys_a7.py", "--set", "a7", "--label", "new", "--out", tmp_path)
    assert cp.returncode == 0, cp.stdout[-2000:] + cp.stderr[-2000:]
    now = {x["id"]: x for x in json.loads((tmp_path / "toys_a7.json").read_text())}
    rec = {x["id"]: x for x in json.loads((OUT / "toys_a7.json").read_text())}
    assert now.keys() == rec.keys()
    for k in now:
        for s in ("s6", "s4"):
            for f in ("counted", "counted_reason_code", "counted_reason", "reader", "reader_reason", "a7_rule"):
                assert now[k][s][f] == rec[k][s][f], (k, s, f)
        assert now[k]["frozen"]["reader"] == rec[k]["frozen"]["reader"], k


def _julia_ready():
    sys.path.insert(0, str(V4))
    try:
        import julia_a6 as JA
        jl = JA.julia_bin()
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("julia_a6", None)
    if not jl:
        return None
    cp = subprocess.run([jl, "--startup-file=no", "-e", "using StaticArrays"], capture_output=True, text=True,
                        timeout=600)
    return jl if cp.returncode == 0 else None


def test_julia_live_on_a7_toys(tmp_path):
    jl = _julia_ready()
    if not jl:
        pytest.skip("no Julia, or StaticArrays not loadable in its environment")
    sys.path.insert(0, str(V4))
    try:
        import julia_f5 as JF
        want = {"helper_integer_only": "error", "pkg_getproperty_piracy": "not EC", "helper_forward_pair": "EC"}
        for tid, lab in want.items():
            assert JF.run_toy(jl, V4 / "toys" / "a7" / tid, "float64", tmp_path)["label"] == lab, tid
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("julia_f5", None)
