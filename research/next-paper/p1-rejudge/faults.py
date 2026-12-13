"""Which pinned VERIFIED verdicts could a fault logged after the pin have touched? (the cheap check)

Usage: uv run python research/next-paper/p1-rejudge/faults.py   -> out/faults.json (needs out/join.json, out/sweep_scan.json)

The faults: the rows of docs/FAULTS.md (first table) dated 2026-11-28 or later that are faults of the checking of
scheme, variational or kernel claims (the layers the pinned store holds). Rows about other layers (theories,
trajectories, the Julia source reader, our scorers and harnesses) and wording-only rows are listed in SKIPPED with
the reason. For each fault a predicate on the pinned input (the spec file as it was at the pinned commit, read by
join.py / sweep_scan.py) says whether the fault's trigger is present. The predicates are deliberately wide (a
spec that divides by anything that is not a numeral counts as touched by the denominator faults), so "touched"
means "the fault could bear on it", not "it was wrong". The outcome column is the rejudge at HEAD (join.py).
"""
from __future__ import annotations

import json
import re
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PIN_COMMIT = "1d73a80e0d344eefb250d34cc0ba3649686009d1"
FAULTS_MD = "docs/FAULTS.md"

# docs/FAULTS.md row date -> (id, short name, fix on main, predicate name)
FAULTS = {
    "F-zero-denominator": ("2026-11-29", "a spec dividing by an identically zero expression was judged (false VERIFIED "
                           "for a flux defined at no state; the workshop's fault (1))",
                           "540f739, 4e27cae (physverify/defined.py)", "divides"),
    "F-vanishing-denominator": ("2026-11-29", "a spec dividing by something that vanishes at some states was judged with "
                                "no word about it (the workshop's fault (2), uL/uL)",
                                "865e521, cd56498, 87e4587, 5a88c01; 5b56ae03 (2026-12-01: exactly-0 denominator at a "
                                "rational state is MALFORMED)", "divides"),
    "F-cancelled-flux": ("2026-11-29", "a PDE flux equal to the shallow-water flux only after cancelling (m/m) was "
                         "taken for it", "cdb1a9c", "cancels"),
    "F-tv-duplicates": ("2026-11-29", "the TV-search candidate list had duplicates (counts only; no verdict changed)",
                        "80958ca", "tvd_claim"),
    "F-unreplayed-label": ("2026-11-29", "the label 'Lean certificate pending' of an unreplayed exact verdict "
                           "(wording of a label)", "4a59c73", "pending_label"),
    "F-batch-injection": ("2026-11-30", "a proof text in a batch file could issue a command so that Lean accepted a "
                          "later false statement (bears on Lean labels; no recorded run shows it)", "b0a7b72",
                          "lean_label"),
    "F-amplification-witness": ("2026-11-30", "stated_identity amplification form took its refuting point from a "
                                "normal form that read abs/sqrt as nu (refutation side)",
                                "schemes/replay.py:complex_value", "abs_sqrt_identity"),
    "F-empty-set": ("2026-11-30", "claims over an empty set (reversed range, negative bound, empty list) were "
                    "vacuously VERIFIED (the workshop's fault (6); the vacuity sweep's 18 inputs)",
                    "1d0690a (key-path batch)", "sweep_hit"),
    "F-semidiscrete-convexity": ("2026-11-30", "selects_entropy_solution_semidiscrete takes Tadmor's inequality as "
                                 "sufficient without checking that the flux is strictly convex; NOT FIXED on main "
                                 "(tests/test_convexity_assumption.py, strict xfail)", "open", "semidiscrete"),
    "F-lost-refutation-nu0": ("2026-12-01", "lost refutations at nu = 0 on a flux written with /lam (positivity, "
                              "von Neumann, negative_coefficient; refutation side)", "1d0690a (key-path batch)",
                              "nu0_lam"),
    "F-binary-float": ("2026-12-02", "a JSON number with a fraction part read as a binary float in params/claims",
                       "commit adding the row (schemes.exact_numbers)", "json_float"),
    # checker commits after the pin with no row of their own in docs/FAULTS.md (subjects from
    # `git log 1d73a80..HEAD -- physverify/`); they are on main, so the rejudge at HEAD runs them
    "C-lam-restrictions": ("2026-12-13", "a scheme VERIFIED needs a common point of the lam restrictions it rests on, "
                           "else MALFORMED; SSP at CFL 0", "742a2b37, ee4debb8", "scheme_layer"),
    "C-identity-domain": ("2026-12-13", "stated_identity: a VERIFIED needs a point of the stated domain (else "
                          "MALFORMED or UNKNOWN) and names what its domain decision assumed",
                          "2387d424, 4dc72c96, baf856ff", "identity"),
}
SKIPPED = {
    "4e700316 (2026-12-13) half an entropy pair is MALFORMED, not KeyError": "changes an exception into a verdict; "
                                                                             "every pinned unit ran without exception",
    "8cb0129a (2026-12-01) ill-posed input is MALFORMED, never UNKNOWN": "moves UNKNOWNs only",
    "2026-11-28 MALFORMED finding did not make the report MALFORMED": "theories layer (not in the pinned store)",
    "2026-11-28 DE440 data caveat": "trajectory/Kepler verdicts (not in the pinned store)",
    "2026-11-29 mpmath iv.exp/iv.log": "interval library of the theories layer; no module the pinned units run "
                                       "imports mpmath (checked: grep in physverify/schemes, variational.py, kernel.py)",
    "2026-11-29..30 text corrections (superbee sentence, ENO bound, blind/read, gloss, front page, FTCS)":
        "wording of documents, no verdict",
    "2026-11-30 no-answer inputs": "inputs with no verdict (a run that does not end); a pinned unit that ended is "
                                   "not one",
    "2026-11-30 cell-average empty hypotheses": "reconstruction layer (not in the pinned store)",
    "2026-12-01 differential-test harness, godunov_order_barrier document, scorer rows": "our harness, a frozen "
                                                                                         "document, scorers",
    "2026-12-02 pipeline end to end (reading, routing)": "the reading pipeline of the later readings, not the "
                                                         "checker on a given spec",
    "2026-12-08 and later": "environment, Julia source reader, J0 harness rows",
}


def show(rev: str, path: str) -> dict | None:
    r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def texts(x) -> list[str]:
    if isinstance(x, str):
        return [x]
    if isinstance(x, dict):
        return [t for v in x.values() for t in texts(v)]
    if isinstance(x, list):
        return [t for v in x for t in texts(v)]
    return []


def floats(x, path="") -> list[str]:
    if isinstance(x, float):
        return [path]
    if isinstance(x, dict):
        return [p for k, v in x.items() for p in floats(v, f"{path}.{k}")]
    if isinstance(x, list):
        return [p for i, v in enumerate(x) for p in floats(v, f"{path}[{i}]")]
    return []


DIV = re.compile(r"/\s*(\(|[A-Za-z_]\w*)")


def denominators(t: str) -> list[str]:
    """The denominators of t that are not numerals: an identifier, or a parenthesised group (balanced)."""
    out = []
    for m in DIV.finditer(t):
        if m.group(1) != "(":
            out.append(m.group(1))
            continue
        i, depth = m.start(1), 0
        for j in range(i, len(t)):
            depth += {"(": 1, ")": -1}.get(t[j], 0)
            if depth == 0:
                break
        grp = t[i:j + 1]
        if re.search(r"[A-Za-z_]", grp):
            out.append(grp)
    return out


CANCEL = re.compile(r"\(\s*([A-Za-z_]\w*)\s*/\s*\1\s*\)")


def expr_fields(spec: dict, unit_kind: str):
    if unit_kind in ("variational", "kernels"):
        return {k: v for k, v in spec.items() if k not in ("claims", "name", "symbols", "domain")}
    return {k: spec.get(k) for k in ("pde", "scheme", "params", "reconstruction")}


def predicates(row: dict, spec: dict, sweep_hits: set) -> dict[str, str]:
    """predicate name -> evidence, for the predicates that hold."""
    out = {}
    ex = texts(expr_fields(spec, row["unit_kind"]))
    dens = sorted({d for t in ex for d in denominators(t)})
    if dens:
        out["divides"] = "divides by: " + ", ".join(dens)
    canc = sorted({m.group(0) for t in ex for m in CANCEL.finditer(t)})
    if canc:
        out["cancels"] = " ".join(canc)
    if row["claim_kind"] in ("tvd_under_cfl", "tvd_monotone_class", "local_max_principle_under_cfl"):
        out["tvd_claim"] = row["claim_kind"]
    g = row["pinned"].get("guarantee", "") or ""
    if "pending" in g:
        out["pending_label"] = g
    if "Lean" in g:
        out["lean_label"] = g
    if row["claim_kind"] == "stated_identity" or row["spec_path"].startswith("schemes/identity/"):
        if any(re.search(r"\b(abs|sqrt)\b", t) for t in texts(spec)):
            out["abs_sqrt_identity"] = "abs/sqrt in the stated identity"
    if row["unit_kind"] in ("schemes", "bench", "outside"):
        out["scheme_layer"] = "a scheme-layer VERIFIED"
    if row["claim_kind"] == "stated_identity" or row["spec_path"].startswith("schemes/identity/"):
        out["identity"] = "a stated identity"
    if row["unit"] in sweep_hits:
        out["sweep_hit"] = "a swept key holds an emptying value"
    if row["claim_kind"] == "selects_entropy_solution_semidiscrete":
        out["semidiscrete"] = "flux " + str((spec.get("pde") or {}).get("flux"))
    if row["unit_kind"] not in ("variational", "kernels"):
        cl = spec.get("claims") or {}
        nu0 = [k for k in ("positive_cfl", "von_neumann_cfl", "tvd_cfl")
               if isinstance(cl.get(k), list) and cl[k] and str(cl[k][0]).strip() in ("0", "-" + str(cl[k][-1]))]
        if nu0 and any("/lam" in t.replace(" ", "") or "/(2*lam)" in t.replace(" ", "") for t in ex):
            out["nu0_lam"] = f"range from 0 or symmetric ({', '.join(nu0)}) and a flux written with /lam"
        fl = [p for p in floats({"params": spec.get("params"), "claims": {k: v for k, v in cl.items()
                                                                          if not k.startswith("order")}})]
        if fl:
            out["json_float"] = " ".join(fl)
    return out


def main() -> None:
    join = json.loads((HERE / "out" / "join.json").read_text())
    scan = json.loads((HERE / "out" / "sweep_scan.json").read_text())
    sweep_hits = {r["uid"] for r in scan["units_with_hit"]}
    by_pred: dict[str, list[str]] = {}
    for fid, (_, _, _, pred) in FAULTS.items():
        by_pred.setdefault(pred, []).append(fid)
    rows, cache = [], {}
    for r in join["rows"]:
        if r["pinned"]["verdict"] != "VERIFIED":
            continue
        path = r["spec_path"]
        if path not in cache:
            cache[path] = show(PIN_COMMIT, path)
        spec = dict(cache[path])
        override = json.loads(r["unit"].split(" ", 1)[1])[1] if r["unit_kind"] in ("bench", "outside") else {}
        for k, v in override.items():
            spec[k] = {**spec[k], **v} if isinstance(v, dict) and isinstance(spec.get(k), dict) else v
        hold = predicates(r, spec, sweep_hits)
        touched = [{"fault": f, "evidence": ev} for p, ev in hold.items() for f in by_pred.get(p, [])]
        rows.append({"unit": r["unit"], "claim": r["claim"], "claim_kind": r["claim_kind"],
                     "pinned_guarantee": r["pinned"].get("guarantee"),
                     "head": r["head"], "category": r["category"], "touched_by": touched})
    count = Counter(t["fault"] for x in rows for t in x["touched_by"])
    verdict_faults = {"F-zero-denominator", "F-vanishing-denominator", "F-cancelled-flux", "F-empty-set",
                      "F-semidiscrete-convexity", "F-binary-float", "C-lam-restrictions", "C-identity-domain"}
    out = {"faults": {k: {"date": d, "what": w, "fix": f, "predicate": p} for k, (d, w, f, p) in FAULTS.items()},
           "skipped_rows": SKIPPED, "verified": len(rows),
           "touched_per_fault": dict(count),
           "touched_by_a_verdict_bearing_fault": sum(any(t["fault"] in verdict_faults for t in x["touched_by"])
                                                     for x in rows),
           "touched_and_changed_at_head": [x for x in rows if x["touched_by"] and x["category"] != "survived"],
           "rows": rows}
    (HERE / "out" / "faults.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    print(json.dumps({k: v for k, v in out.items() if k not in ("rows", "faults", "skipped_rows")}, indent=1))


if __name__ == "__main__":
    main()
