"""v5 S2b (prereg 20261212T120849Z): a branch the claim cannot prove becomes a VERIFIED-UNDER hypothesis extracted
from the IR, and Base's log on Julia 1.13.4 is read by default only when its DomainError guard is proved unreachable.
Synthetic two-branch fluxes (extraction, the predicate printed verbatim, a hypothesis that excludes everything, too
few points under H, a Float64 divergence under H), no override path, the log guard both ways, the generalised
residual against J0's, the committed records (13 Trixi keys, dev toys) and their report; live Julia 1.13.4 parts
(line export, the Trixi differential) are registered in tests/SKIPS.md."""
from __future__ import annotations

import gzip
import inspect
import json
import struct
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
V5 = ROOT / "benchmark" / "ec_s4" / "v5"
_PATH_BEFORE = list(sys.path)
_MODS_BEFORE = set(sys.modules)
sys.path.insert(0, str(V5))

import differential as D  # noqa: E402
import export_ir as E  # noqa: E402
import export_lines as EL  # noqa: E402
import hyp as H  # noqa: E402
import prove as P  # noqa: E402
import s2b as S2B  # noqa: E402
import s2b_report as R  # noqa: E402
import translate as T  # noqa: E402
import verdict as V  # noqa: E402
from ec_poly import rf_equal  # noqa: E402

sys.path.insert(0, str(V5.parent / "v4"))
import julia_blind1 as JB  # noqa: E402

# Leave no trace for other test modules (as tests/test_ec_s4_v5_s2.py).
sys.path[:] = _PATH_BEFORE
for _m in set(sys.modules) - _MODS_BEFORE:
    _f = getattr(sys.modules[_m], "__file__", None) or ""
    if "/benchmark/ec_s4/" in _f:
        del sys.modules[_m]

THR = 1e-4
THR_HEX = "0x" + struct.pack(">d", THR).hex()


# ------------------------------------------------------------------------------------------------ synthetic IR
def F(v: float):
    return ["f64", "0x" + struct.pack(">d", v).hex()]


def S(i):
    return ["ssa", i]


def st(op, type="Float64", concrete=True, bottom=False, **kw):
    return dict(op=op, type=type, concrete=concrete, bottom=bottom, **kw)


def ic(name, *args, type="Float64"):
    return st("call", type, f=["intrinsic", name], args=list(args))


def bi(name, *args, type="Float64"):
    return st("call", type, f=["builtin", name], args=list(args))


def burgers(near: list, far: list) -> dict:
    """A Burgers flux that branches on (u_L - u_R)^2 < 1e-4: `near` / `far` are statement lists computing the value
    from %2 = u_L and %4 = u_R, their last statement the result (numbered from 9 / after near's goto)."""
    head = [bi("getfield", ["arg", 2], ["sym", "data"], type="Tuple{Float64}"), bi("getfield", S(1), ["int", 1]),
            bi("getfield", ["arg", 3], ["sym", "data"], type="Tuple{Float64}"), bi("getfield", S(3), ["int", 1]),
            ic("sub_float", S(2), S(4)), ic("mul_float", S(5), S(5)), ic("lt_float", S(6), F(THR), type="Bool")]
    n0 = len(head) + 2                       # first statement of the near side (after the GotoIfNot)
    near_end = n0 + len(near) - 1
    far0 = near_end + 2                      # after near's goto
    far_end = far0 + len(far) - 1
    join = far_end + 2                       # after far's goto
    code = head + [st("gotoifnot", "Any", False, cond=S(7), dest=far0)] + near + \
        [st("goto", "Any", False, dest=join)] + far + [st("goto", "Any", False, dest=join)] + \
        [st("phi", edges=[near_end + 1, far_end + 1], values=[S(near_end), S(far_end)]),
         bi("tuple", S(join), type="Tuple{Float64}"),
         st("new", "SVector{1, Float64}", mutable=False, args=[S(join + 1)]), st("return", "Any", False, val=S(join + 2))]
    at = ["typeof(f)", "SVector{1, Float64}", "SVector{1, Float64}", "Int64", "Eq"]
    root = {"argtypes": at, "argconcrete": [True] * 5, "argmutable": [False] * 5, "rettype": "SVector{1, Float64}",
            "code": code}
    return {"job": {"set": "synthetic", "id": "two_branch", "system": "burgers", "direction": "orientation"},
            "julia": "1.13.4", "ir_sha256": "x" * 64, "export_sha256": "y" * 64, "argtypes": at[1:],
            "equations": {"type": "Eq", "fields": [], "mutable": False},
            "ir": {"root": root, "ctor": None, "methods": {}}}


def ec_far(k):
    """(u_L^2 + u_L u_R + u_R^2) / 6, the EC flux, from statement k on."""
    return [ic("mul_float", S(2), S(2)), ic("mul_float", S(2), S(4)), ic("add_float", S(k), S(k + 1)),
            ic("mul_float", S(4), S(4)), ic("add_float", S(k + 2), S(k + 3)), ic("div_float", S(k + 4), F(6.0))]


NEAR_WRONG = [ic("mul_float", S(2), S(4)), ic("mul_float", S(9), F(0.5))]     # u_L u_R / 2: consistent, not EC
NEAR_INCONSISTENT = [ic("mul_float", S(2), S(4))]                              # u_L u_R: not even consistent


def two_branch(near=NEAR_WRONG):
    return burgers(near, ec_far(9 + len(near) + 1))


def diff_burgers(pairs, residual=lambda a, b: 0.0):
    pts = []
    for a, b in pairs:
        pt = D.atoms("burgers", 1, [a], [b], None)
        pts.append({"direction": 1, "check": "tadmor", "atoms": {k: str(v) for k, v in pt.items()},
                    "in_domain": True, "residual": residual(a, b)})
    for a in (1.0, 2.0, -0.5):
        pt = D.atoms("burgers", 1, [a], [a], None)
        pts.append({"direction": 1, "check": "consistency", "atoms": {k: str(v) for k, v in pt.items()},
                    "in_domain": True, "residual": 0.0})
    return {"outcome": "ran", "error": None, "points": pts, "bound": V.DIFF_BOUND, "point_set": "test"}


FAR_PAIRS = [(0.5 + i / 8, -1.0 + i / 5) for i in range(14)]
NEAR_PAIRS = [(1.0, 1.001), (2.0, 2.0005), (0.25, 0.2501)]


# ------------------------------------------------------------------------------------------------ extraction
def test_two_branch_flux_gives_verified_under_with_the_extracted_predicate():
    res = P.prove_key(two_branch(), keep_ctx=True)
    assert res["status"] == "translated" and res["paths_proved"] >= 1 and not res["proof_holds"]
    h = H.extract(res)
    (rh,) = h["readings"]
    assert (rh["direction"], rh["check"]) == (1, "tadmor")
    (lit,) = rh["literals"]
    v = T.exact_decimal(Fraction(THR))
    assert lit["text"] == f"-2*u_L*u_R + u_L^2 + u_R^2 < {v}"
    assert rh["verbatim"] == f"not (-2*u_L*u_R + u_L^2 + u_R^2 < {v})"
    assert rh["minimal"] == f"-2*u_L*u_R + u_L^2 + u_R^2 >= {v}"
    assert rh["candidates"]["in_H"] > 0
    out = V.verdict(res, diff_burgers(FAR_PAIRS + NEAR_PAIRS, lambda a, b: 1.0 if abs(a - b) < 0.01 else 0.0))
    assert out["verdict"] == "VERIFIED-UNDER" and out["reason"] is None
    d = out["differential"]
    assert d["counted"]["points"] == len(FAR_PAIRS) + 3 and d["excluded"]["points"] == len(NEAR_PAIRS)
    assert d["excluded"]["max_residual"] == 1.0          # reported, never counted


def test_predicate_printed_verbatim_with_its_call_site():
    res = P.prove_key(two_branch(), keep_ctx=True)
    out = V.verdict(res, diff_burgers(FAR_PAIRS))
    text = "\n".join(out["hypothesis"]["text"])
    exact = "0.000100000000000000004792173602385929598312941379845142364501953125"
    assert f"lt_float(%6, {exact} [{THR_HEX}])" in text
    assert "ROOT stmt 7" in text and "branch ROOT stmt 8" in text
    assert "IR statement only" in text                      # no line export for a synthetic key
    assert H.VU_SENTENCE in text and "VERIFIED-UNDER is not VERIFIED" in text
    assert H.LOG_MEAN_SENTENCE not in text                  # no ln_mean frame: no log-mean sentence


def test_call_site_source_stack_from_lines_and_log_mean_sentence():
    res = P.prove_key(two_branch(), keep_ctx=True)
    lines = {"methods": {"ROOT": {"same_ir": True, "7": [["Trixi.flux_x", "<pkg>/src/a.jl", 10],
                                                         ["Trixi.ln_mean", "<pkg>/src/auxiliary/math.jl", 201]]}}}
    h = H.extract(res, lines)
    assert h["log_mean_series"] and H.LOG_MEAN_SENTENCE in h["sentences"]
    t = "\n".join(H.text(h))
    assert "Trixi.ln_mean at <pkg>/src/auxiliary/math.jl:201 <- Trixi.flux_x at <pkg>/src/a.jl:10" in t
    # the lines change the printed call sites only, never the hypothesis
    h0 = H.extract(res)
    assert [r["verbatim"] for r in h["readings"]] == [r["verbatim"] for r in h0["readings"]]
    assert [r["excluded_paths"] for r in h["readings"]] == [r["excluded_paths"] for r in h0["readings"]]


def test_failing_path_without_a_branch_excludes_everything_unknown():
    res = P.prove_key(two_branch(NEAR_INCONSISTENT), keep_ctx=True)
    assert res["paths_proved"] >= 1 and not res["proof_holds"]
    with pytest.raises(H.NoHypothesis) as e:
        H.extract(res)
    assert e.value.reason == "[hypothesis excludes everything]"
    out = V.verdict(res, diff_burgers(FAR_PAIRS))
    assert out["verdict"] == "UNKNOWN" and out["extraction"].startswith("[hypothesis excludes everything]")


def test_minimal_form_of_complementary_cubes_is_empty():
    assert H.minimal_form(1, [{0: True}, {0: False}]) == []
    assert H.minimal_form(2, [{0: True, 1: True}, {0: True, 1: False}, {0: False, 1: True}]) == [{0: False, 1: False}]


def test_inexact_literal_refused():
    assert H._exact_rf(T.RF.atom("u_L") * T.RF.atom("lam(u_L)")) is not None
    assert H._exact_rf(T.RF.atom("u_L") * T.RF.atom("rho_R")) is None


def test_too_few_points_under_h_and_float_divergence_under_h():
    res = P.prove_key(two_branch(), keep_ctx=True)
    assert V.verdict(res, diff_burgers(FAR_PAIRS[:5] + NEAR_PAIRS))["reason"].startswith("[too few points under H]")
    bad = V.verdict(res, diff_burgers(FAR_PAIRS, lambda a, b: 1e-3 if a == FAR_PAIRS[3][0] else 0.0))
    assert bad["verdict"] == "UNKNOWN" and bad["reason"] == "[float diverges from the proved real scheme under H]"
    assert V.verdict(res, None)["reason"] == "[no differential]"


def test_wrong_where_it_matters_gets_no_verified_under():
    """Log side wrong, near side right: H would be the near region only (u_L = u_R up to 1e-2); the differential's
    points there are too few, so no VERIFIED-UNDER."""
    exp = burgers(ec_far(9), NEAR_WRONG[:1] + [ic("mul_float", S(16), F(0.5))])
    res = P.prove_key(exp, keep_ctx=True)
    out = V.verdict(res, diff_burgers(FAR_PAIRS, lambda a, b: 0.1))
    assert out["verdict"] != "VERIFIED-UNDER" and out["verdict"] != "VERIFIED"


# ------------------------------------------------------------------------------------------------ no override
def test_no_override_path():
    assert list(inspect.signature(H.extract).parameters) == ["proof", "lines"]
    assert list(inspect.signature(V.verdict).parameters) == ["proof", "diff", "witness", "no_ir", "lines"]
    for mod in (H, V):
        src = inspect.getsource(mod).lower()
        assert "override" not in src.replace("no override", "").replace("decision a2", "")
    # nothing module-level in hyp holds per-key data
    assert not [k for k, v in vars(H).items() if isinstance(v, dict) and not k.startswith("_") and k not in ("NEGATE", "SYSTEMS")]


# ------------------------------------------------------------------------------------------------ rule (b)
def _log_ctx(**kw):
    return T.new_ctx({"methods": {}}, **kw)


def _log(c, x):
    target = "Base.Math.log Tuple{typeof(log), Float64}"
    code = [st("invoke", module="Base.Math", name="log", target=target, args=[["arg", 2]]),
            st("return", "Any", False, val=S(1))]
    ci = {"argtypes": ["typeof(f)", "Float64"], "argconcrete": [True, True], "argmutable": [False, False],
          "rettype": "Float64", "code": code}
    return T.run(c, ci, {("arg", 1): ("self",), ("arg", 2): x}, "t", 0, None)


def test_base_log_113_default_guard_proved_reads_the_log():
    c = _log_ctx()
    assert c.base_log_113
    out = _log(c, T.keep(c, c.A.atom("p_L")))
    assert out[0][0] == "value" and rf_equal(out[0][1].rf, T.RF.atom("lam(p_L)"))


def test_base_log_113_guard_not_proved_refused():
    c = _log_ctx()
    with pytest.raises(T.Refuse) as e:
        _log(c, T.keep(c, c.A.atom("w1_L")))
    assert e.value.cat == "invoke" and "DomainError guard not proved unreachable" in e.value.detail


def test_base_log_113_off_refuses_even_a_positive_argument():
    c = _log_ctx(base_log_113=False)
    with pytest.raises(T.Refuse) as e:
        _log(c, T.keep(c, c.A.atom("p_L")))
    assert "not on the allowlist" in e.value.detail


# ------------------------------------------------------------------------------------------------ the differential
def test_residual_generalisation_equals_j0_at_d1():
    pairs, nd = JB.point_sets("euler1d")["P"]
    for i in (0, 5, nd):
        pr = pairs[i]
        f = [x * 1.000001 for x in pr[:3]]
        t, c = JB.residuals("euler1d", [pr], [f], 1 if i < nd else 0, 50)
        mine = D.residual("euler1d", 1, "tadmor" if i < nd else "consistency", pr[:3], pr[3:], (1.0,), f)
        assert mine == pytest.approx(t if i < nd else c, rel=1e-12)


def test_point_set_t_and_exact_atoms():
    pts = D.point_set_t("euler2d", 2, "normal")
    assert len(pts) == 2 * 36 and sum(p["check"] == "tadmor" for p in pts) == 60
    a = D.atoms("euler2d", 2, D.conserved("A", 2, "euler2d"), D.conserved("B", 2, "euler2d"), (0.6, 0.8))
    assert a["rho_L"] == Fraction(1.0) and a["G"] == Fraction(1.4) - 1 and a["n2"] == Fraction(0.8)
    assert abs(float(a["p_L"]) - 1.0) < 1e-12 and D.in_domain(a)


# ------------------------------------------------------------------------------------------------ the records
def _trixi():
    return json.loads(S2B.TRIXI_JSON.read_text())


def _dev():
    return json.loads(S2B.DEV_JSON.read_text())


def test_report_renders():
    assert S2B.REPORT_MD.read_text() == R.render(_trixi(), _dev())


def test_trixi_record():
    rows = _trixi()["rows"]
    assert len(rows) == 13
    for r in rows:
        v = r["verdict"]
        assert v["meta"]["julia"] == "1.13.4" and v["meta"]["options"] == {"base_log_113": True}
        if r["key"].startswith("inviscid_burgers"):
            assert v["verdict"] == "VERIFIED", r["key"]
            continue
        assert v["verdict"] == "VERIFIED-UNDER", (r["key"], v.get("reason"))
        assert v["hypothesis"]["log_mean_series"]
        text = "\n".join(v["hypothesis"]["text"])
        assert H.VU_SENTENCE in text and H.LOG_MEAN_SENTENCE in text and "ln_mean" in text
        for rh in v["hypothesis"]["readings"]:
            assert rh["check"] == "tadmor" and len(rh["literals"]) == 2
            assert all(lit["op"] == "<" and "0.0001000000000000000047921736023859" in lit["text"]
                       for lit in rh["literals"])
        assert v["differential"]["excluded"]["points"] > 0 and v["differential"]["counted"]["points"] >= V.MIN_UNDER


def test_trixi_verdicts_regenerate_without_julia():
    """The verdicts follow from the committed IR, lines and Float64 points (no Julia): rerun the rule."""
    for r in _trixi()["rows"]:
        p = next(q for q in S2B.S2.exports("trixi") if T.load_export(q)["job"]["id"] == r["key"])
        diff = {"outcome": "ran", "error": None, "points": r["differential_points"], "bound": V.DIFF_BOUND}
        _, v = S2B.judge(T.load_export(p), diff, lines=EL.load_lines(p))
        assert v["verdict"] == r["verdict"]["verdict"], r["key"]
        assert v.get("hypothesis", {}).get("text") == r["verdict"].get("hypothesis", {}).get("text"), r["key"]


def test_dev_record_off_reproduces_s2_and_no_not_ec_is_verified():
    rows = _dev()["rows"]
    s2 = {(r["set"], r["id"]): r for r in json.loads(S2B.S2.DEV_JSON.read_text())["rows"]}
    assert len(rows) == len(s2) == 133
    for r in rows:
        assert r["outcome_off"] == s2[(r["set"], r["id"])]["outcome"], r["id"]
    for sfx in ("_off", "_on"):
        assert not [r["id"] for r in rows if r["julia_label_110"] == "not EC"
                    and r["verdict" + sfx]["verdict"] in ("VERIFIED", "VERIFIED-UNDER")]
    assert _dev()["allowlist"] == json.loads(json.dumps(T.ALLOW))


def test_dev_hypotheses_are_printed():
    for r in _dev()["rows"]:
        v = r["verdict_on"]
        if v["verdict"] == "VERIFIED-UNDER":
            assert H.VU_SENTENCE in v["hypothesis"]["text"]


# ------------------------------------------------------------------------------------------------ live Julia
needs_julia113 = pytest.mark.skipif(E.RVS.available() is not None,
                                    reason="no Julia 1.13.4 / h3 Trixi.jl environment (see real_vs_slice.available)")


@needs_julia113
def test_julia113_live_lines_reproduce():
    key = "inviscid_burgers_1d:L127:flux_ec"
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td)
        j = [x for x in E.jobs({"trixi"}, raw) if x["id"] == key][0]
        env = E.RVS.env113(raw / "env113")
        E.IRI.run_one(str(E.RVS.JULIA113), dict(env, IR_LINES=str(raw / "l.json")), j, raw / "o.json")
        got = json.loads(E._strip((raw / "l.json").read_text(), raw))
    want = json.loads(gzip.decompress(EL.lines_path("trixi", E.fname(j)).read_bytes()))
    assert got == want


@needs_julia113
def test_julia113_live_trixi_differential_reproduces():
    key = "inviscid_burgers_1d:L117:flux_ec"
    exp = next(T.load_export(p) for p in S2B.S2.exports("trixi") if T.load_export(p)["job"]["id"] == key)
    with tempfile.TemporaryDirectory() as td:
        got = D.trixi_runs([exp["job"]], Path(td))[key]
    want = next(r for r in _trixi()["rows"] if r["key"] == key)["differential_points"]
    assert json.loads(json.dumps(got["points"], default=str)) == want
