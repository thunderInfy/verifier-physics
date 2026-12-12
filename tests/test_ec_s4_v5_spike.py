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

PINS = {  # sha256 of the committed spike files; the JSON and the MD move together (see the render test)
    "ir_inventory.json": "081e137b08c212085568828fe8fc62cec4a443cda495223f0d251f81a5753bb5",
    "codex1_context.json": "99834922a0d51c39bb6099bb40f607b3eb1bed57e8d14d591053f5ebc1821cc5",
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
    for name in ("ir_inventory.json", "IR_INVENTORY.md", "codex1_context.json"):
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
