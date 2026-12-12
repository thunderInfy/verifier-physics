"""v5 S2: the verdict rule, as plumbing for S3. Nothing here is run on a held-out or blind set, and no verdict on a
run-14 key is recorded by S2.

  VERIFIED  = the exact real proof holds (prove.py) AND J0's Float64 differential (julia_blind1.py's driver and
              residuals, its counted point set P, bound DIFF_BOUND) is within the bound;
  UNKNOWN [float diverges from the proved real scheme] = the proof holds, the differential does not (the proof and
              the worst point are kept);
  REFUTED   = the real claim is false at a witness (prove.search_witness: some path's residual interval excludes 0
              with every condition of that path certainly true) AND Julia evaluates the witness and confirms it;
  UNKNOWN otherwise, with the reason: [no IR], [refused] <statement>, [throw path], [prover limit], [real claim not
              proved], [no differential].
Every verdict carries the Julia version, the IR sha256 (the spike's canonical text), the export sha256, the log /
sqrt preferences and the translator's options.
"""
from __future__ import annotations

import contextlib
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

DIFF_BOUND = 1e-6      # julia_blind1.NOT_EC_F64: the J0 rule's loose (not-EC) Float64 bound, fixed here


def meta(proof: dict) -> dict:
    return {k: proof.get(k) for k in ("key", "julia", "ir_sha256", "export_sha256", "preferences", "options")}


def verdict(proof: dict | None, diff: dict | None = None, witness: dict | None = None,
            julia_confirms: bool | None = None, no_ir: str | None = None) -> dict:
    """Combine a proof (prove.prove_key), a differential (differential() below) and, for a false real claim, a
    witness and Julia's confirmation of it. Pure."""
    if proof is None:
        return {"verdict": "UNKNOWN", "reason": f"[no IR] {no_ir or ''}".strip(), "meta": None}
    out = {"meta": meta(proof), "proof": {k: proof.get(k) for k in ("status", "paths", "paths_proved",
                                                                     "proof_holds", "limits", "refusal")}}
    if proof["status"] == "refused":
        r = proof["refusal"]
        return dict(out, verdict="UNKNOWN", reason=f"[refused] {r['cat']}: {r['detail']} ({r['where']})")
    if proof["status"] == "throw path":
        return dict(out, verdict="UNKNOWN", reason=f"[throw path] {proof['throws'][0]['why']}")
    if proof["proof_holds"]:
        if diff is None:
            return dict(out, verdict="UNKNOWN", reason="[no differential]")
        out["differential"] = diff
        if diff["within"]:
            return dict(out, verdict="VERIFIED", reason=None)
        return dict(out, verdict="UNKNOWN", reason="[float diverges from the proved real scheme]",
                    worst_point=diff.get("worst"))
    if proof["limits"]:
        return dict(out, verdict="UNKNOWN", reason=f"[prover limit] {proof['limits'][0]}")
    if witness is not None and julia_confirms:
        return dict(out, verdict="REFUTED", reason=None, witness=witness)
    out["witness_unconfirmed"] = witness
    return dict(out, verdict="UNKNOWN", reason="[real claim not proved]")


@contextlib.contextmanager
def _environ(env: dict):
    old = dict(os.environ)
    os.environ.clear()
    os.environ.update(env)
    try:
        yield
    finally:
        os.environ.clear()
        os.environ.update(old)


def differential(jl: str, env: dict, toy_dir: Path, system: str) -> dict:
    """J0's Float64 run of one toy (julia_blind1.run_process, point set P, the same Julia and environment as the IR),
    residuals per point (julia_blind1.residuals), the worst point kept. Toys only (J0's driver calls
    ToyPkg.flux_toy, orientation 1, Burgers or Euler 1D)."""
    if str(HERE.parent / "v4") not in sys.path:
        sys.path.insert(0, str(HERE.parent / "v4"))
    import julia_blind1 as JB  # noqa: PLC0415
    sets = JB.point_sets(system)
    pairs, nd = sets["P"]
    with tempfile.TemporaryDirectory() as td, _environ(env):
        r = JB.run_process(jl, toy_dir, "float64", system, {"P": sets["P"]}, Path(td))
    if "sets" not in r or r["sets"]["P"]["outcome"] != "ok":
        err = r.get("error") or r["sets"]["P"].get("error")
        return {"within": False, "outcome": "threw", "error": err, "bound": DIFF_BOUND, "worst": None}
    vals = [[JB._num(x, "float64") for x in f] for f in r["sets"]["P"]["values"]]
    worst, wv = None, -1.0
    for i, (pr, f) in enumerate(zip(pairs, vals)):
        t, c = JB.residuals(system, [pr], [f], 1 if i < nd else 0, 50)
        v = t if i < nd else c
        if v > wv:
            worst, wv = {"index": i, "pair": pr, "residual": v, "check": "tadmor" if i < nd else "consistency"}, v
    tad, con = JB.residuals(system, pairs, vals, nd, 50)
    return {"within": max(tad, con) <= DIFF_BOUND, "outcome": "ran", "tadmor": tad, "consistency": con,
            "bound": DIFF_BOUND, "points": "P", "worst": worst}
