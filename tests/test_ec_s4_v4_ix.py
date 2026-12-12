"""EC s4 reader v4, the reader-wide index allowlist IX (follow-up to the A2 rebound-index fault). Entries
benchmark/prereg/20261212T012511Z-ec-s4-v4-index-allowlist.md, 20261212T013322Z-...-main-record.md and
20261212T013601Z-...-correction.md; modules benchmark/ec_s4/v4/index_allowlist.py and svector_ctor.py; toys
benchmark/ec_s4/v4/toys/ix; records in benchmark/ec_s4/v4/out/ix. Julia only in the live check (skipped without Julia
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
OUTX = V4 / "out" / "ix"
ENTRY = "20261212T012511Z-ec-s4-v4-index-allowlist.md"
ENTRY_SHA = "b58831a9523c25a01af40b3d1bd244fe8df2474b6e1f2c242ebfe023fb0eaded"
RECORD = "20261212T013322Z-ec-s4-v4-index-allowlist-main-record.md"
CORRECTION = "20261212T013601Z-ec-s4-v4-index-allowlist-correction.md"
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4", "muladd_prepass",
         "svector_ctor", "index_allowlist", "run_toys_a2", "run_toys_a3", "run_toys_a2x", "run_toys_ix",
         "make_toys_ix", "evalpoly_sum", "dispatch_unique", "julia_a2x", "julia_ix")
FALSE_ON_MAIN = ["R1", "R1i", "R2", "R3", "R4", "R5", "R6", "R9", "R10", "R11", "R13", "R14", "R15", "R16", "R17"]
KW = dict(name="flux_toy", direction="orientation")


@pytest.fixture(scope="module")
def ix():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import tripwire_v4 as TW
        import svector_ctor as A
        import index_allowlist as IX
        import run_toys_ix as RI
        assert Path(A.C.__file__).resolve().parent == V4 / "reader"
        yield SimpleNamespace(TW=TW, A=A, IX=IX, RI=RI, J=A.J, P=A.P)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


def manifest():
    return json.loads((V4 / "toys" / "ix" / "MANIFEST.json").read_text())["toys"]


def toy(t_id, base="ix"):
    d = V4 / "toys" / base / t_id
    return {str(p.relative_to(d)): p.read_text() for p in sorted(d.rglob("*.jl"))}


# ------------------------------------------------------------------------------------------------ entries, toys

def test_entries():
    e = (PREREG / ENTRY).read_bytes()
    assert hashlib.sha256(e).hexdigest() == ENTRY_SHA
    first = e.decode().splitlines()[0]
    assert first.startswith("- 2026-12-12 main wrong on a new toy: predicted yes")
    r = (PREREG / RECORD).read_text()
    assert r.splitlines()[0].startswith("- 2026-12-12 main wrong on a new toy: yes") and ENTRY_SHA in r
    c = (PREREG / CORRECTION).read_text()
    assert c.startswith("- 2026-12-12 CORRECTION") and ENTRY_SHA in c and "F2" in c and "F8" in c


def test_committed_toys_regenerate(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import make_toys_ix as MT
        n = MT.write(tmp_path)
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("make_toys_ix", None)
    assert n == 40
    have = {str(p.relative_to(V4 / "toys" / "ix")): p.read_bytes() for p in (V4 / "toys" / "ix").rglob("*")
            if p.is_file()}
    want = {str(p.relative_to(tmp_path / "ix")): p.read_bytes() for p in (tmp_path / "ix").rglob("*") if p.is_file()}
    assert have == want
    assert all("SVector" not in text for t in manifest() for text in toy(t["id"]).values())


# ------------------------------------------------------------------------------------------------ the rule on the toys

def test_toys_as_expected_except_the_corrected_two(ix):
    bad = {}
    for t in manifest():
        g = ix.RI.run_one(ix.TW, ix.A.check_key, V4 / "toys" / "ix", t)
        c = ix.RI.checks(t, g, "new", "a2")
        if not all(c.values()):
            bad[t["entry"]] = sorted(k for k, v in c.items() if not v)
    # correction 20261212T013601Z: A2 refuses an unparseable read function with (vii); the rule records nothing
    assert bad == {"F2": ["a2", "ix"], "F8": ["a2", "ix"]}


def test_no_decided_verdict_where_julia_does_not_compute_the_flux(ix):
    jl = {r["id"]: r for r in json.loads((OUTX / "julia_ix.json").read_text())["toys"]}
    assert len(jl) == 40
    for t in manifest():
        r = ix.A.check_key(toy(t["id"]), "src/flux.jl", "euler1d", **KW)
        gots = [jl[t["id"]][k]["got"] for k in ("svector", "vector")]
        if any(g.startswith("throws") or g.startswith("load error") for g in gots):
            assert r["verdict"] == "UNKNOWN", t["id"]
        elif "differs from the reference" in gots:
            assert r["verdict"] != "VERIFIED", t["id"]


def test_reader_wide_refusal_is_recorded_and_named(ix):
    r = ix.A.check_key(toy("ix_rebound_float"), "src/flux.jl", "euler1d", **KW)
    assert r["verdict"] == "UNKNOWN" and r["certificate"]["reason_code"] == "unparsed"
    assert r["a2"] == {"state": "inactive"}
    f = r["certificate"]["ix"]["failures"]
    assert [x["cls"] for x in f] == ["binding"] and "index name i rebound in the body" in r["reason"]
    assert r["sha256"] == ix.A.C.sha256(r["certificate"])
    r = ix.A.check_key(toy("ix_rebound_wrong"), "src/flux.jl", "euler1d", **KW)
    assert r["verdict"] == "UNKNOWN"          # main: a false REFUTED


def test_clean_result_unchanged(ix):
    """A2 inactive and no failure: the v4 result as main gives it (no record, same hash)."""
    for tid in ("ix_base", "ix_passed_on", "ix_inbounds_read", "ix_key_input_index"):
        files = toy(tid)
        s = ix.P.check_key(files, "src/flux.jl", "euler1d", **KW)
        r = ix.A.check_key(files, "src/flux.jl", "euler1d", **KW)
        assert r["verdict"] == "VERIFIED" and "ix" not in r["certificate"] and r["sha256"] == s["sha256"], tid


def test_a2_active_uses_the_same_rule(ix):
    r = ix.A.check_key(toy("g4_rebound_let", "a2x"), "src/flux.jl", "euler1d", **KW)
    f = r["certificate"]["a2"]["failures"]
    assert [x["cond"] for x in f] == ["viii"] and f[0]["cls"] == "scope" and "ix" not in r["certificate"]


FN = "function pick(v, i::Integer, w)\n{}\nend\n"


@pytest.mark.parametrize("body,cls", [
    ("    return v[i]", None),
    ("    k = i + 1\n    return v[i] * k", None),
    ("    @inbounds x = v[i]\n    return x", None),
    ("    return i == 1 ? v[i] : v[1]", None),
    ("    x = pick2(v, i)\n    return v[i]", None),
    ("    return v[w[i]]", None),
    ("    i = 1\n    return v[i]", "binding"),
    ("    i += 0\n    return v[i]", "binding"),
    ("    (a, (i, b)) = (1, (2, 3))\n    return v[i]", "binding"),
    ("    local i\n    return v[i]", "binding"),
    ("    let k = 1\n        return v[i]\n    end", "scope"),
    ("    for k in 1:2\n        x = v[i]\n    end\n    return x", "scope"),
    ("    f = j -> v[i]\n    return f(1)", "scope"),
    ("    return sum(v[i] for k in 1:1)", "scope"),
    ("    @fastmath x = v[i]\n    return x", "macro"),
    ("    return v[i] + 0 * float.(i)", "unmodelled"),
    ("    return v[i] + f(v; k = i)", "unmodelled"),
    ("    return v[i] + 0 * w.i", "token"),
    ("    function g(k)\n        return k\n    end\n    return v[i]", "token"),
    ("    try\n        x = 1\n    catch\n    end\n    return v[i]", "token"),
])
def test_rule_cases(ix, body, cls):
    fd = ix.J.index_file("src/t.jl", FN.format(body)).functions[0]
    f = ix.IX.failures(ix.J, fd)
    assert (f[0]["cls"] if f else None) == cls, f


def test_unparseable_body_is_refused_by_the_module(ix):
    fd = ix.J.index_file("src/t.jl", FN.format("    w = map(v) do k\n        k\n    end\n    return v[i]")).functions[0]
    assert [x["cls"] for x in ix.IX.failures(ix.J, fd)] == ["parse"]


# ------------------------------------------------------------------------------------------------ records

def test_main_record_shows_the_false_verdicts():
    m = json.loads((OUTX / "toys_ix_main.json").read_text())
    assert sorted(x.split(" ")[0] for x in m["false"]) == sorted(FALSE_ON_MAIN)
    assert all(x["pass"] for x in m["rows"]["ix"])            # every main prediction held
    new = json.loads((OUTX / "toys_ix.json").read_text())
    assert new["false"] == []
    by = {x["entry"]: x for x in new["rows"]["ix"]}
    assert all(by[e]["a2"]["counted"] == "UNKNOWN" and by[e]["a6"]["counted"] == "UNKNOWN" for e in FALSE_ON_MAIN)
    assert sorted(e for e, x in by.items() if not x["pass"]) == ["F2", "F8"]


def test_julia_record():
    j = json.loads((OUTX / "julia_ix.json").read_text())
    assert j["version"].startswith("1.10.14")
    assert sorted(r["entry"] for r in j["toys"] if not r["as_expected"]) == ["F12"]


def test_mutation_round():
    m = json.loads((OUTX / "ix_mutation.json").read_text())
    assert len(m["mutants"]) == 20 and m["crashes"] == [] and m["open_survivors"] == []
    surv = [x["id"] for x in m["mutants"] if not x["killed"]]
    assert surv == ["parse_admitted"] and set(m["equivalent"]) == {"parse_admitted"}


def test_step2_changes_only_where_explained():
    t = json.loads((OUTX / "step2_toys.json").read_text())
    for k, s in t.items():
        assert s["crash"] == 0 and not s["tags_only"], k
        if k.endswith("/ix"):
            assert len(s["changed"]) == 19, k       # 15 false verdicts on main + R7, R8, T1, U1 by design
        elif k.endswith("/a2x"):
            assert len(s["changed"]) == 13, k       # reason text only
            assert all(c["main"][0] == c["new"][0] == "UNKNOWN"
                       and c["main"][1].split(":")[0] == c["new"][1].split(":")[0] for c in s["changed"]), k
        else:
            assert not s["changed"], k
    c = json.loads((OUTX / "step2_c3.json").read_text())
    assert all(not s["changed"] and not s["tags_only"] and s["crash"] == 0 for s in c.values())
    f = json.loads((OUTX / "step2_frozen_toys.json").read_text())
    assert f["cases"] == 58 and not f["changed"] and not f["tags_only"]
    r = json.loads((OUTX / "step2_r2.json").read_text())
    assert sorted(r) == ["A", "B", "C"]
    for b, x in r.items():
        assert not x["changed_vs_main"] and x["tag_counts_equal_main"] and x["viii_reasons"] == 0, b
        assert all(x["outcomes"].get(k, 0) == 0 for k in ("false_verified", "false_refuted", "crash")), b
    assert "0 change(s) without an explanation." in (OUTX / "STEP2_IX.md").read_text()


# ------------------------------------------------------------------------------------------------ Julia (live)

def test_julia_live_rebound_index_throws():
    sys.path.insert(0, str(V4))
    try:
        import julia_ix as JI
    finally:
        sys.path.remove(str(V4))
    try:
        jl = JI.JA.julia_bin()
        ok = jl is not None and subprocess.run([jl, "--startup-file=no", "-e", "using StaticArrays"],
                                               capture_output=True, timeout=1200).returncode == 0
        if not ok:
            pytest.skip("no Julia binary or no StaticArrays in its environment")
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            got = {(tid, k): JI.run_toy(jl, V4 / "toys" / "ix" / tid, k, Path(td))[0]
                   for tid in ("ix_rebound_float", "ix_base") for k in ("svector", "vector")}
    finally:
        sys.modules.pop("julia_ix", None)
        sys.modules.pop("julia_a2x", None)
    assert got == {("ix_rebound_float", "svector"): "throws ArgumentError",
                   ("ix_rebound_float", "vector"): "throws ArgumentError",
                   ("ix_base", "svector"): "reference", ("ix_base", "vector"): "reference"}
