"""EC s4 reader v4, A2 amendment: the orientation index across a call or a parameter (G3/G4) and condition (viii), a
rebound index name. Entries benchmark/prereg/20261211T212426Z-ec-s4-v4-a2-cross-function-index.md,
20261211T212939Z-...-correction.md and 20261211T213146Z-...-more-toys.md; module benchmark/ec_s4/v4/svector_ctor.py;
toys benchmark/ec_s4/v4/toys/a2x; records in benchmark/ec_s4/v4/out/a2x. Toys only; Julia only in the live check
(skipped without Julia and StaticArrays)."""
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
OUTX = V4 / "out" / "a2x"
ENTRIES = {
    "20261211T212426Z-ec-s4-v4-a2-cross-function-index.md":
        "287dd4d630da93cd3db30b3c0f4c6b13a1d20b57b1bcde4fcec59daf58f35a00",
}
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4", "muladd_prepass",
         "svector_ctor", "run_toys_a2", "run_toys_a3", "run_toys_a2x", "make_toys_a2x", "evalpoly_sum",
         "dispatch_unique", "julia_a2x")
TOY_ENTRIES = ([f"X{i}" for i in range(1, 6)] + ["W1", "W2", "W3", "W4", "W5", "W5b", "W6", "W7"]
               + [f"B{i}" for i in range(1, 16)] + ["U1", "U2"])
KW = dict(name="flux_toy", direction="orientation")


@pytest.fixture(scope="module")
def ax():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import tripwire_v4 as TW
        import svector_ctor as A
        import run_toys_a2x as RX
        import run_toys_a3 as R3
        assert Path(A.C.__file__).resolve().parent == V4 / "reader"
        yield SimpleNamespace(TW=TW, A=A, RX=RX, R3=R3)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


def manifest():
    return json.loads((V4 / "toys" / "a2x" / "MANIFEST.json").read_text())["toys"]


def toy(t_id, base="a2x"):
    d = V4 / "toys" / base / t_id
    return {str(p.relative_to(d)): p.read_text() for p in sorted(d.rglob("*.jl"))}


# ------------------------------------------------------------------------------------------------ entries, toys

def test_entries():
    for name, sha in ENTRIES.items():
        assert hashlib.sha256((PREREG / name).read_bytes()).hexdigest() == sha
    e = (PREREG / "20261211T212426Z-ec-s4-v4-a2-cross-function-index.md").read_text()
    assert e.startswith("- 2026-12-11 AMEND EC S4 READER V4 A2 [ctor:SVector]")
    for tid in ("X1", "W1", "W6", "B1", "B10", "U2"):
        assert f"  {tid} " in e
    c = (PREREG / "20261211T212939Z-ec-s4-v4-a2-cross-function-index-correction.md").read_text()
    assert c.startswith("- 2026-12-11 CORRECTION") and "W5b" in c
    m = (PREREG / "20261211T213146Z-ec-s4-v4-a2-cross-function-index-more-toys.md").read_text()
    assert m.startswith("- 2026-12-11 AMEND") and all(f"  {t} " in m for t in ("B11", "B12", "B13", "B14", "B15"))


def test_committed_toys_regenerate(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import make_toys_a2x as MT
        MT.OUT = tmp_path / "a2x"
        n = MT.write()
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("make_toys_a2x", None)
    assert n == 30
    have = {str(p.relative_to(V4 / "toys" / "a2x")): p.read_bytes() for p in (V4 / "toys" / "a2x").rglob("*")
            if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a2x")): p.read_bytes() for p in (tmp_path / "a2x").rglob("*")
            if p.is_file()}
    assert have == want
    assert [t["entry"] for t in manifest()] == TOY_ENTRIES


# ------------------------------------------------------------------------------------------------ the rule

def test_a2x_toys_as_expected_except_the_reported_miss(ax):
    bad = {}
    for t in manifest():
        g = ax.R3.run_one(ax.TW, ax.A.check_key, V4 / "toys" / "a2x", t, True)
        c = ax.RX.checks(t, g, "new", "a2")
        if not all(c.values()):
            bad[t["entry"]] = (g["counted"], g["counted_reason_code"])
    # W5 was expected REFUTED; the reader cannot read ln_mean of the velocity (correction 20261211T212939Z, 2)
    assert bad == {"W5": ("UNKNOWN", "ln of non-monomial")}


def test_no_decided_verdict_where_julia_does_not_compute_the_flux(ax):
    """Soundness against the committed Julia record: a toy whose flux throws or does not load in Julia is never
    VERIFIED or REFUTED; a toy that computes a flux different from the reference is never VERIFIED."""
    jl = {r["id"]: r for r in json.loads((OUTX / "julia_a2x.json").read_text())["toys"]}
    assert len(jl) == 30 and all(r["as_expected"] for r in jl.values())
    for t in manifest():
        r = ax.A.check_key(toy(t["id"]), "src/flux.jl", "euler1d", **KW)
        got = jl[t["id"]]["got"]
        if got.startswith("throws") or got.startswith("load error"):
            assert r["verdict"] == "UNKNOWN", t["id"]
        elif got == "differs from the reference":
            assert r["verdict"] != "VERIFIED", t["id"]


def test_rebound_index_refused_with_viii(ax):
    for tid in ("g4_rebound_float", "g3_key_rebound_float", "g4_bare_local", "g4_passed_on_rebound"):
        r = ax.A.check_key(toy(tid), "src/flux.jl", "euler1d", **KW)
        f = r["certificate"]["a2"]["failures"]
        assert r["verdict"] == "UNKNOWN" and r["certificate"]["reason_code"] == "unparsed", tid
        assert [x["cond"] for x in f] == ["viii"] and "rebound in the body" in r["reason"], tid
    r = ax.A.check_key(toy("g4_rebound_and_qualified"), "src/flux.jl", "euler1d", **KW)
    assert [x["cond"] for x in r["certificate"]["a2"]["failures"]] == ["iii", "viii"]
    assert r["certificate"]["reason_code"] == "external call"


def test_gap_toys_g3_g4_unchanged(ax):
    for tid in ("orientation_index_call_result", "orientation_index_through_parameter"):
        r = ax.A.check_key(toy(tid, "a2gap"), "src/flux.jl", "euler1d", **KW)
        assert r["verdict"] == "VERIFIED" and r["a2"]["state"] == "admitted" and "ctor:SVector" in r["tags"]


def test_vector_rebound_is_not_an_index_rebound(ax):
    r = ax.A.check_key(toy("g4_vector_rebound"), "src/flux.jl", "euler1d", **KW)
    assert r["verdict"] == "VERIFIED" and r["certificate"]["a2"]["failures"] == []


# ------------------------------------------------------------------------------------------------ records

def test_main_record_shows_the_false_verified():
    rows = {x["id"]: x for x in json.loads((OUTX / "toys_a2x_main.json").read_text())["a2x"]}
    jl = {r["id"]: r["got"] for r in json.loads((OUTX / "julia_a2x.json").read_text())["toys"]}
    false_v = sorted(i for i, x in rows.items() if x["a2"]["counted"] == "VERIFIED"
                     and (jl[i].startswith("throws") or jl[i].startswith("load error")))
    assert false_v == sorted(["g4_rebound_float", "g3_key_rebound_float", "g4_rebound_let", "g4_rebound_opassign",
                              "g4_rebound_tuple", "g4_rebound_local", "g4_passed_on_rebound",
                              "g3_g4_callee_param_rebound", "g4_bare_local", "g4_rebound_typeassert",
                              "g4_rebound_paren", "g4_rebound_namedtuple"])
    new = {x["id"]: x for x in json.loads((OUTX / "toys_a2x.json").read_text())["a2x"]}
    assert all(new[i]["a2"]["counted"] == "UNKNOWN" and new[i]["a6"]["counted"] == "UNKNOWN" for i in false_v)


def test_mutation_round_all_killed():
    m = json.loads((OUTX / "a2x_mutation.json").read_text())
    assert len(m["mutants"]) == 16 and all(x["killed"] for x in m["mutants"])
    assert m["base_failing_toys"] == ["a2/swapped_cons2prim", "a2x/g4_passed_on_wrong"]


def test_step2_no_change_on_existing_sets():
    t = json.loads((OUTX / "step2_toys.json").read_text())
    for k, s in t.items():
        if k.endswith("/a2x"):
            assert len(s["changed"]) == 14 and s["viii_fired"] == 15 and s["viii_fired_main"] == 0, k
        else:
            assert not s["changed"] and not s["tags_only"] and s["viii_fired"] == 0 and s["crash"] == 0, k
    c = json.loads((OUTX / "step2_c3.json").read_text())
    assert all(not s["changed"] and not s["tags_only"] and s["viii_fired"] == 0 for s in c.values())
    f = json.loads((OUTX / "step2_frozen_toys.json").read_text())
    assert f["cases"] == 58 and not f["changed"] and not f["tags_only"]
    r = json.loads((OUTX / "step2_r2.json").read_text())
    for b, x in r.items():
        assert not x["changed_vs_main"] and x["tag_counts_equal_main"] and x["viii_reasons"] == 0, b
        assert all(x["outcomes"].get(k, 0) == 0 for k in ("false_verified", "false_refuted", "crash")), b


# ------------------------------------------------------------------------------------------------ Julia (live)

def test_julia_live_rebound_index_throws():
    sys.path.insert(0, str(V4))
    try:
        import julia_a2x as JA
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("julia_a2x", None)
    jl = JA.julia_bin()
    ok = jl is not None and subprocess.run([jl, "--startup-file=no", "-e", "using StaticArrays"],
                                           capture_output=True, timeout=1200).returncode == 0
    if not ok:
        pytest.skip("no Julia binary or no StaticArrays in its environment")
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        got = {}
        for tid in ("g4_rebound_float", "g4_passed_on"):
            cp = JA._run(jl, JA.TOY, str(V4 / "toys" / "a2x" / tid / "src" / "ToyPkg.jl"), tmp=Path(td))
            got[tid] = next(x for x in cp.stdout.splitlines() if x.startswith("RESULT\t")).split("\t")[1]
    assert got == {"g4_rebound_float": "throws ArgumentError", "g4_passed_on": "reference"}
