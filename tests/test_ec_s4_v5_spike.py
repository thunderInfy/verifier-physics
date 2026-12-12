"""v5 S1 spike (benchmark/ec_s4/v5/spike): the typed-IR inventory is an inventory, not a verdict. These tests check
that the committed report is the one its code renders from its JSON, that the JSON is internally consistent, that
the classifier behaves as documented on small synthetic records, and (with Julia only) that a fresh Julia run gives
the recorded IR hash."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPIKE = ROOT / "benchmark" / "ec_s4" / "v5" / "spike"
sys.path.insert(0, str(SPIKE))

import ir_inventory as IRI  # noqa: E402
import ir_report as IRR  # noqa: E402
import real_vs_slice as RVS  # noqa: E402

PINS = {  # sha256 of the committed spike files; the JSON and the MD move together (see the render test)
    "ir_inventory.json": "081e137b08c212085568828fe8fc62cec4a443cda495223f0d251f81a5753bb5",
    "codex1_context.json": "99834922a0d51c39bb6099bb40f607b3eb1bed57e8d14d591053f5ebc1821cc5",
    "real_vs_slice.json": "da7d12e1f10079c4da34c17e832f98fff3a68c2128aee693871edd60a8ca39f5",
}


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _data():
    return json.loads((SPIKE / "ir_inventory.json").read_text())


def test_pins():
    for name, h in PINS.items():
        assert _sha(SPIKE / name) == h, name


def test_md_is_rendered_from_json():
    assert (SPIKE / "IR_INVENTORY.md").read_text() == IRR.render(_data())


def test_json_consistent():
    d = _data()
    rows = d["rows"]
    sets = {r["job"]["set"] for r in rows}
    assert sets == {"trixi", "f5", "a7", "codex1"}
    trixi = [r for r in rows if r["job"]["set"] == "trixi"]
    assert len(trixi) == 13
    assert all(r["walk"] == "ok" and r["method_is_key"] for r in trixi)
    assert d["heldout"]["keys"] == 58 and d["heldout"]["in_stage"] == 0
    for r in rows:
        assert r["coverage"]["status"] in ("covered", "covered but throw paths", "refused", "no IR")
        if r["walk"] == "ok":
            assert r["ir_sha256"] and len(r["ir_sha256"]) == 64
            assert r["ir_stable"] == (r["ir_sha256"] == r["ir_sha256_run_b"])
            assert (r["coverage"]["status"] == "refused") == bool(r["coverage"]["reasons"])
        else:
            assert r["coverage"]["status"] == "no IR"
    # the union counts are sums over the per-key counts
    for k, v in d["union"]["intrinsics"].items():
        assert v["count"] == sum(r["counts"]["intrinsics"].get(k, 0) for r in rows if r.get("counts"))
        assert v["keys"] == sum(1 for r in rows if r.get("counts") and k in r["counts"]["intrinsics"])
    # nothing machine-local leaks into the committed files
    for name in ("ir_inventory.json", "IR_INVENTORY.md", "codex1_context.json", "real_vs_slice.json",
                 "REAL_VS_SLICE.md"):
        text = (SPIKE / name).read_text()
        assert "/home/" not in text and "/tmp/" not in text, name


def _rec(intrinsics=None, builtins=None, invokes=None, noreturn=None, news=None, foreign=None, kinds=None,
         nonconcrete=None, extra=None, eqmut=False):
    m = {"kinds": kinds or {"Expr:call": 1, "ReturnNode": 1}, "intrinsics": intrinsics or {},
         "builtins": builtins or {}, "dynamic_calls": {}, "invokes": invokes or {}, "noreturn_invokes": noreturn or {},
         "foreigncalls": foreign or {}, "news": news or {"SVector{1, Float64}(Tuple{Float64})": 1},
         "nonconcrete": nonconcrete or [], "throw_builtin": 0, "unreachable": 0, "boundscheck_exprs": 0,
         "float_literals": {}, "int_literals": {}, "statements": 3, "depth": 0, "module": "M", "name": "f"}
    methods = {"ROOT": m}
    methods.update(extra or {})
    return {"load": "ok", "construct": "ok", "walk": "ok", "methods": methods, "depth_cap_hit": [],
            "argtypes": ["SVector{1, Float64}", "SVector{1, Float64}", "Int64", "E"],
            "equations": {"type": "E", "mutable": eqmut}}


def test_classify_synthetic():
    ok = _rec(intrinsics={"mul_float(Float64, 0.5)": 1, "muladd_float(Float64, Float64, Float64)": 1},
              builtins={"getfield(SVector{1, Float64}, :data)": 1, "getfield(Tuple{Float64}, 1, true)": 1,
                        "getfield(E, :gamma)": 1})
    assert IRI.classify(ok)["status"] == "covered"
    assert IRI.classify(_rec(intrinsics={"sitofp(Float64, Int64)": 1}))["status"] == "refused"
    assert IRI.classify(_rec(intrinsics={"add_float(Float32, Float32)": 1}))["status"] == "refused"
    assert IRI.classify(_rec(builtins={"ifelse(Bool, Float64, Float64)": 1}))["status"] == "refused"
    # an index past the tuple's length (codex1 B22's eager ifelse arm) is not a read of a component
    assert IRI.classify(_rec(builtins={"getfield(Tuple{Float64}, 2, true)": 1}))["status"] == "refused"
    assert IRI.classify(_rec(builtins={"getfield(NTuple{3, Float64}, 3, false)": 1}))["status"] == "covered"
    never = _rec()
    never["rettype"] = "Union{}"
    assert IRI.classify(never)["status"] == "covered but throw paths"
    assert IRI.classify(_rec(builtins={"getfield(E, :gamma)": 1}, eqmut=True))["status"] == "refused"
    assert IRI.classify(_rec(noreturn={"Base.Math.throw_complex_domainerror X": 1}))["status"] == \
        "covered but throw paths"
    assert IRI.classify(_rec(foreign={"llvm.log.f64 [llvmcall]": 1}))["status"] == "covered"
    assert IRI.classify(_rec(foreign={"jl_alloc [ccall]": 1}))["status"] == "refused"
    # a named libm target is opaque: what is inside it is not read
    libm = dict(_rec(intrinsics={"bitcast(UInt64, Float64)": 3})["methods"]["ROOT"], module="Base.Math", name="_log")
    c = IRI.classify(_rec(invokes={"L": 1}, extra={"L": libm}))
    assert c["status"] == "covered" and c["libm"] == {"Base.Math._log": 1}
    # a non-libm callee is read
    other = dict(libm, module="M", name="g")
    assert IRI.classify(_rec(invokes={"G": 1}, extra={"G": other}))["status"] == "refused"
    assert IRI.classify({"load": "error", "error": "x"})["status"] == "no IR"


needs_julia = pytest.mark.skipif(not IRI.julia_bin() or not (IRI.W0708 / "depot" / "packages" / "StaticArrays").is_dir()
                                 or not IRI.CLONE.is_dir(),
                                 reason="no Julia 1.10.14 with the StaticArrays depot, or no Trixi.jl clone")


@needs_julia
def test_julia_live_ir_hash_matches_record():
    d = _data()
    want = {(r["job"]["set"], r["job"]["id"]): r for r in d["rows"]}
    jobs = [j for j in IRI.trixi_keys() if j["id"] == "compressible_euler_2d:L733:flux_ranocha"]
    jobs += [j for j in IRI.toy_keys("f5") if j["id"] == "kw_callee"]
    assert len(jobs) == 2
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        env = IRI.julia_env(td / "env") if not os.environ.get("JULIA_LOAD_PATH") else dict(os.environ)
        for j in jobs:
            out = td / f"{j['set']}.json"
            IRI.run_one(IRI.julia_bin(), env, j, out)
            got = json.loads(out.read_text())
            assert got.get("walk") == "ok", got.get("error")
            assert got["ir_sha256"] == want[(j["set"], j["id"])]["ir_sha256"]
            assert IRI.classify(got) == want[(j["set"], j["id"])]["coverage"]


# ---------------------------------------------------------------- S1b: slice vs the real Trixi.jl (REAL_VS_SLICE.md)
def _rvs():
    return json.loads((SPIKE / "real_vs_slice.json").read_text())


def test_real_vs_slice_md_is_rendered_from_json():
    assert (SPIKE / "REAL_VS_SLICE.md").read_text() == RVS.render(_rvs())


def test_real_vs_slice_json_consistent():
    d = _rvs()
    rows = d["rows"]
    assert [r["id"] for r in rows] == [k["id"] for k in IRI.trixi_keys()] and len(rows) == 13
    assert d["totals"] == RVS.totals(rows)
    assert d["explanations"] == RVS.EXPLANATIONS
    p = d["provenance"]
    # the h3 install is the same Trixi.jl source as our keys, not a later one
    assert p["keys_md_trixi_id"] == IRI.CLONE_COMMIT == p["run14_clone_id"] == p["h3_source_id"] \
        == p["spike_clone_head"]
    assert p["h3_src_equals_clone_src"] is True
    assert p["h3_versions_json"]["julia"] == "1.13.4" and p["h3_manifest_staticarrays"] == "1.9.26"
    recorded = {r["job"]["id"]: r for r in _data()["rows"] if r["job"]["set"] == "trixi"}
    for r in rows:
        c = r["configs"]
        for cfg in ("s110", "s113", "r113"):
            assert c[cfg]["walk"] == "ok" and c[cfg]["method_is_key"] is True, (r["id"], cfg)
        assert c["s113"]["stable"] is True and c["r113"]["stable"] is True and c["s110"]["stable"] is None
        assert c["r113"]["trixi_version"] == p["trixi_version_h3"]
        # the 1.10 slice rerun reproduces the spike's record
        assert r["s110_matches_recorded_sha"] and c["s110"]["ir_sha256"] == recorded[r["id"]]["ir_sha256"]
        assert c["s110"]["coverage"]["status"] == recorded[r["id"]]["coverage"]["status"] == "covered"
        # the finding: on Julia 1.13.4 the slice gives the real package's IR text byte for byte
        assert r["slice_vs_real"]["ir_sha256_equal"] and not r["slice_vs_real"]["count_diff"], r["id"]
        assert c["s113"]["coverage"] == c["r113"]["coverage"]
        # and 1.10 vs 1.13 differs only in spellings and control-flow skeleton: same dataflow, covered once respelled
        assert r["v110_vs_v113"]["ir_dataflow_sha256_equal"], r["id"]
        assert c["r113"]["coverage_113_spellings"]["status"] == "covered", r["id"]


def test_dataflow_text_and_respell_synthetic():
    v110 = ("## ROOT\n1 Base.getfield(_2, :data) :: NTuple{1, Float64}\n2 Base.getfield(%1, 1, true) :: Float64\n"
            "3 goto %5 :: Any\n4 nothing :: Nothing\n"
            '5 $(Expr(:foreigncall, "llvm.log.f64", Float64, svec(Float64), 0, :(:llvmcall), :(%2), :(%2)))'
            " :: Float64\n6 Main.TrixiSlice.mul_float(%5, 0.5) :: Float64\n7 return %6 :: Float64\n")
    v113 = ("## ROOT\n1 Base.getfield(_2, :data) :: NTuple{1, Float64}\n2 $(Expr(:boundscheck, true)) :: Bool\n"
            "3 Base.getfield(%1, 1, %2) :: Float64\n4 goto %5 :: Any\n"
            '5 $(Expr(:foreigncall, :(("llvm.log.f64",)), Float64, svec(Float64), 0, :(:llvmcall), :(%3), :(%3)))'
            " :: Float64\n6 Trixi.mul_float(%5, 0.5) :: Float64\n7 return %6 :: Float64\n")
    assert RVS.dataflow_text(v110) == RVS.dataflow_text(v113)
    assert RVS.dataflow_text(v110) != RVS.dataflow_text(v110.replace("0.5", "0.25"))
    # a flag that is not a :boundscheck stays a reference
    assert "getfield(%1, 1, %_)" in RVS.dataflow_text(v113.replace("$(Expr(:boundscheck, true))", "nothing"))
    rec = _rec(builtins={"getfield(NTuple{1, Float64}, 1, Bool)": 2},
               foreign={'("llvm.log.f64",) [llvmcall]': 1},
               kinds={"Expr:call": 1, "ReturnNode": 1, "Expr:boundscheck": 2})
    rec["methods"]["ROOT"]["boundscheck_exprs"] = 2
    assert IRI.classify(rec)["status"] == "refused"
    r2, done = RVS.respell_113(rec)
    assert IRI.classify(r2)["status"] == "covered" and len(done) == 2
    # counts that do not pair up are left alone (a :boundscheck feeding something else is still refused)
    rec["methods"]["ROOT"]["boundscheck_exprs"] = 3
    rec["methods"]["ROOT"]["kinds"]["Expr:boundscheck"] = 3
    assert IRI.classify(RVS.respell_113(rec)[0])["status"] == "refused"


needs_julia113 = pytest.mark.skipif(RVS.available() is not None,
                                    reason="no Julia 1.13.4 / h3 Trixi.jl environment, 1.10.14, or Trixi.jl clone")


@needs_julia113
def test_julia113_live_slice_equals_real():
    want = {r["id"]: r for r in _rvs()["rows"]}["compressible_euler_2d:L733:flux_ranocha"]
    key = [k for k in IRI.trixi_keys() if k["id"] == want["id"]]
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        env = RVS.env113(td)
        got = {}
        for cfg in ("s113", "r113"):
            out = td / f"{cfg}.json"
            IRI.run_one(str(RVS.JULIA113), env, RVS.jobs_for(cfg, key)[0], out)
            got[cfg] = json.loads(out.read_text())
            assert got[cfg].get("walk") == "ok", got[cfg].get("error")
            assert got[cfg]["ir_sha256"] == want["configs"][cfg]["ir_sha256"]
        assert got["s113"]["ir_sha256"] == got["r113"]["ir_sha256"]
