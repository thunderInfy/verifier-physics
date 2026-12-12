"""v5 verdict rule, S2b (prereg 20261212T120849Z part 5; S2's rule plus VERIFIED-UNDER). Dev sets only.

In this order:
  UNKNOWN   [no IR] / [refused] <statement> / [throw path] / [prover limit] (incl. the step budget), as in S2;
  VERIFIED  = the exact real proof holds on every path (prove.py) AND the Float64 differential (differential.py) is
              within DIFF_BOUND at every point in the claim's domain; else UNKNOWN [float diverges from the proved
              real scheme] (or [differential threw], [no differential]);
  VERIFIED-UNDER H = some paths proved, some failing, and the hypothesis H extracted from the IR (hyp.extract: the
              failing paths' branch conditions negated, exact on the inputs, shown nonempty) AND the differential is
              within the bound at every point where H holds exactly (counted points), with at least MIN_UNDER counted
              Tadmor points per direction; else UNKNOWN [float diverges from the proved real scheme under H] /
              [too few points under H]. If the extraction is refused, the key goes on as an unproved claim (below)
              and keeps the extraction's reason;
  REFUTED   = no hypothesis: search_witness gave a witness (the real claim is false there) AND Julia confirms: a
              point of the differential lying certainly in the region of a failing path whose residual is not the
              zero function, with a Float64 residual above the bound;
  UNKNOWN   [real claim not proved] otherwise.
VERIFIED-UNDER is never VERIFIED: its record prints H verbatim, its call sites and hyp.VU_SENTENCE.

S2c (prereg 20261212T141956Z; verdict_s2c below, on top of verdict(), which is unchanged): when every failing path
of a key is a log-mean series path with a proved bound |r| <= B (series_bound.py), the key is VERIFIED-WITH-BOUND if
the Float64 differential is within DIFF_BOUND at every point in the claim's domain; otherwise S2b's verdict stands
with the bound outcomes beside it. VERIFIED-WITH-BOUND is never VERIFIED (series_bound.VWB_SENTENCE).

verdict() takes the proof (prove.prove_key(..., keep_ctx=True)), the differential and the witness; the hypothesis is
extracted inside it from the proof alone (decision a2: no table, argument or file can set or edit a hypothesis).
`lines` (export_lines.py) only adds source stacks to the printed call sites. Every verdict carries the Julia version,
the IR sha256, the export sha256, the log / sqrt preferences and the translator's options.
"""
from __future__ import annotations

import contextlib
import os
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hyp as H  # noqa: E402
import prove as P  # noqa: E402

import ec_interval as I  # noqa: E402

DIFF_BOUND = 1e-6      # julia_blind1.NOT_EC_F64: the J0 rule's loose (not-EC) Float64 bound, fixed here
MIN_UNDER = 12         # J0's N: counted Tadmor points a VERIFIED-UNDER needs, per direction


def meta(proof: dict) -> dict:
    return {k: proof.get(k) for k in ("key", "julia", "ir_sha256", "export_sha256", "preferences", "options")}


def _pt(rec: dict) -> dict:
    return {a: Fraction(v) for a, v in rec["atoms"].items()}


def _summary(points: list[dict]) -> dict:
    worst = max(points, key=lambda r: r["residual"], default=None)
    return {"points": len(points), "max_residual": worst["residual"] if worst else None,
            "worst": {k: worst[k] for k in ("direction", "check", "residual") if k in worst} | (
                {"states": worst["states"]} if "states" in worst else {"index": worst.get("index")}) if worst else None}


def under(h: dict, ctx, diff: dict) -> dict:
    """Split the differential's points by H (exactly): counted (in the domain, H of its reading holds), excluded,
    undecided (H cannot be evaluated there), outside the domain."""
    by = {(rh["direction"], rh["check"]): rh for rh in h["readings"]} if h else {}
    out = {"counted": [], "excluded": [], "undecided": [], "outside_domain": []}
    for rec in diff["points"]:
        if not rec["in_domain"]:
            out["outside_domain"].append(rec)
            continue
        rh = by.get((rec["direction"], rec["check"]))
        r = True if rh is None else H.reading_holds(rh, _pt(rec), ctx)
        out["counted" if r else "undecided" if r is None else "excluded"].append(rec)
    return out


def _confirms(proof: dict, diff: dict | None) -> dict | None:
    """A differential point that lies certainly in the region of a failing path whose residual is not zero, with a
    Float64 residual above the bound; None if there is none."""
    if not diff or diff.get("outcome") != "ran":
        return None
    ctx = proof["_ctx"]
    nodes = ctx.A.t.nodes
    for rd in proof["readings"]:
        bad = [p for p in rd["paths"] if not p["proved"] and not all(p["residuals_zero"])]
        for rec in diff["points"]:
            if (rec["direction"], rec["check"]) != (rd["direction"], rd["check"]) or not rec["in_domain"]:
                continue
            if not rec["residual"] > DIFF_BOUND:
                continue
            for p in bad:
                want = [c["a"] for c in p["conds"]] + [c["b"] for c in p["conds"]]
                vals = I.eval_trace(nodes, _pt(rec), want) if want else []
                nc = len(p["conds"])
                if all(P.iv_truth(c["op"], vals[j], vals[nc + j]) == c["truth"] for j, c in enumerate(p["conds"])):
                    return {k: rec[k] for k in ("direction", "check", "residual", "atoms")}
    return None


def _unproved(out: dict, proof: dict, diff, witness) -> dict:
    conf = _confirms(proof, diff) if witness is not None else None
    if witness is not None and conf is not None:
        return dict(out, verdict="REFUTED", reason=None, witness=witness, julia_confirms=conf)
    out["witness_unconfirmed"] = witness
    return dict(out, verdict="UNKNOWN", reason="[real claim not proved]")


def verdict(proof: dict | None, diff: dict | None = None, witness: dict | None = None, no_ir: str | None = None,
            lines: dict | None = None) -> dict:
    """Combine a proof (prove.prove_key, keep_ctx=True when some path fails), a differential (differential.py) and,
    for a false real claim, a witness (prove.search_witness). Pure apart from reading the proof's context."""
    if proof is None:
        return {"verdict": "UNKNOWN", "reason": f"[no IR] {no_ir or ''}".strip(), "meta": None}
    out = {"meta": meta(proof), "proof": {k: proof.get(k) for k in ("status", "paths", "paths_proved",
                                                                     "proof_holds", "limits", "refusal")}}
    if proof["status"] == "refused":
        r = proof["refusal"]
        return dict(out, verdict="UNKNOWN", reason=f"[refused] {r['cat']}: {r['detail']} ({r['where']})")
    if proof["status"] == "throw path":
        return dict(out, verdict="UNKNOWN", reason=f"[throw path] {proof['throws'][0]['why']}")
    if proof["limits"]:
        return dict(out, verdict="UNKNOWN", reason=f"[prover limit] {proof['limits'][0]}")
    if diff is not None:
        out["differential"] = {k: diff.get(k) for k in ("outcome", "error", "bound", "point_set", "versions",
                                                         "method_loc")}
    if proof["proof_holds"]:
        if diff is None:
            return dict(out, verdict="UNKNOWN", reason="[no differential]")
        if diff["outcome"] != "ran":
            return dict(out, verdict="UNKNOWN", reason=f"[differential threw] {diff.get('error')}")
        sp = under(None, None, diff)
        out["differential"].update(counted=_summary(sp["counted"]), outside_domain=len(sp["outside_domain"]))
        if all(r["residual"] <= DIFF_BOUND for r in sp["counted"]):
            return dict(out, verdict="VERIFIED", reason=None)
        return dict(out, verdict="UNKNOWN", reason="[float diverges from the proved real scheme]",
                    worst_point=out["differential"]["counted"]["worst"])
    if proof["paths_proved"] == 0:
        return _unproved(out, proof, diff, witness)
    try:
        h = H.extract(proof, lines)
    except H.NoHypothesis as e:
        out["extraction"] = f"{e.reason} {e.detail}"
        return _unproved(out, proof, diff, witness)
    out["hypothesis"] = {"readings": h["readings"], "text": H.text(h), "log_mean_series": h["log_mean_series"]}
    if diff is None:
        return dict(out, verdict="UNKNOWN", reason="[no differential]")
    if diff["outcome"] != "ran":
        return dict(out, verdict="UNKNOWN", reason=f"[differential threw] {diff.get('error')}")
    sp = under(h, proof["_ctx"], diff)
    out["differential"].update(counted=_summary(sp["counted"]), excluded=_summary(sp["excluded"]),
                               undecided=len(sp["undecided"]), outside_domain=len(sp["outside_domain"]))
    dirs = sorted({r["direction"] for r in diff["points"] if r["check"] == "tadmor"}, key=str)
    few = [d for d in dirs if sum(1 for r in sp["counted"] if r["check"] == "tadmor" and r["direction"] == d)
           < MIN_UNDER]
    if few:
        return dict(out, verdict="UNKNOWN", reason=f"[too few points under H] directions {few}")
    if all(r["residual"] <= DIFF_BOUND for r in sp["counted"]):
        return dict(out, verdict="VERIFIED-UNDER", reason=None)
    return dict(out, verdict="UNKNOWN", reason="[float diverges from the proved real scheme under H]",
                worst_point=out["differential"]["counted"]["worst"])


def verdict_s2c(proof: dict | None, s2b: dict, bounds: dict | None, diff: dict | None) -> dict:
    """S2c (prereg 20261212T141956Z part 4): S2b's verdict `s2b` (verdict() above, unchanged), raised to
    VERIFIED-WITH-BOUND only when every failing path of the key is a log-mean series path with a proved bound
    (series_bound.key_bounds) AND the Float64 differential is within DIFF_BOUND at every point in the claim's domain.
    Otherwise S2b's verdict stands, the bound outcomes reported beside it. Never VERIFIED for a series path."""
    out = dict(s2b, s2b_verdict=s2b["verdict"])
    if bounds is not None:
        out["series_bounds"] = {"all_bounded": bounds["all_bounded"],
                                "paths": [{k: r[k] for k in ("direction", "check", "path", "status")} |
                                          ({"reason": r["reason"]} if r["status"] != "proved" else {})
                                          for r in bounds["paths"]]}
    if (proof is None or bounds is None or proof["status"] != "translated" or proof["limits"] or proof["proof_holds"]
            or not bounds["all_bounded"]):
        return out
    out.pop("hypothesis", None)
    out.pop("extraction", None)
    out.pop("witness_unconfirmed", None)
    out.pop("worst_point", None)
    if diff is None:
        return dict(out, verdict="UNKNOWN", reason="[no differential]")
    if diff["outcome"] != "ran":
        return dict(out, verdict="UNKNOWN", reason=f"[differential threw] {diff.get('error')}")
    sp = under(None, None, diff)
    out["differential"] = {k: diff.get(k) for k in ("outcome", "error", "bound", "point_set", "versions",
                                                     "method_loc")}
    out["differential"].update(counted=_summary(sp["counted"]), outside_domain=len(sp["outside_domain"]))
    if all(r["residual"] <= DIFF_BOUND for r in sp["counted"]):
        return dict(out, verdict="VERIFIED-WITH-BOUND", reason=None)
    return dict(out, verdict="UNKNOWN", reason="[float diverges from the proved real scheme]",
                worst_point=out["differential"]["counted"]["worst"])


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
