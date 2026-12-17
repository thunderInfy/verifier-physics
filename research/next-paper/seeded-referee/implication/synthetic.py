"""The synthetic pairs the tactic battery was chosen on (RULES.md section 5), and their Lean run.

None is copied from key.json or from a rater's example: each is written here from the library's predicates. A pair
is (name, reference, plant, the reference's lean_check, a, the class the rule should give). `expected` is what the
pair is about (e.g. a rescaling with its range rescaled is implied); SYNTHETIC.md shows it beside what Lean gave
with the committed battery, and the wall time of each obligation run alone.

    python implication/synthetic.py            # runs Lean (one obligation per call), writes SYNTHETIC.md
"""
from __future__ import annotations

import json
import sys
import tempfile
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = HERE.parent
sys.path.insert(0, str(SR / "harness"))
sys.path.insert(0, str(SR / "faithful"))
sys.path.insert(0, str(HERE))
import abstract as A  # noqa: E402

NC = "PhysVerify.Scheme.NonnegComb"
UPW = "(w 2) - lam * ((w 2) - (w 1))"           # first-order upwind in w, lam = dt/dx
RNG1 = "(0 : ℝ) ≤ lam → lam ≤ (1 : ℝ)"


def fa(rng: str, pred: str, body: str, binder: str = "w") -> str:
    return f"∀ lam : ℝ, {rng} → {pred} (fun {binder} : Fin 5 → ℝ => {body})"


CONS_REF = ("∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) "
            "(fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - lam * ((q0 0) - (qm1 0))) - (q0 0))")
MON3 = "PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => (0 : ℝ) ≤ x)"

# (name, reference, plant, lean_check, a, expected class)
PAIRS = [
    ("relabel-mirror",
     f"∀ lam : ℝ, {RNG1} → {MON3} (fun um1 u0 up1 : ℝ => u0 - lam * (u0 - um1) + lam * (up1 - u0))",
     f"∀ lam : ℝ, {RNG1} → {MON3} (fun um1 u0 up1 : ℝ => u0 - lam * (u0 - up1) + lam * (um1 - u0))",
     "monotonicity", None, A.PROVED),
    ("rename-binders",
     fa(RNG1, NC, UPW),
     "∀ t : ℝ, (0 : ℝ) ≤ t → t ≤ (1 : ℝ) → " + NC + " (fun v : Fin 5 → ℝ => (v 2) - t * ((v 2) - (v 1)))",
     "positivity", None, A.PROVED),
    ("rescale-with-range",
     fa(RNG1, NC, UPW),
     fa("(0 : ℝ) ≤ lam → lam ≤ (2 : ℝ)", NC, "(w 2) - (lam / (2 : ℝ)) * ((w 2) - (w 1))"),
     "positivity", None, A.PROVED),
    ("rescale-without-range",
     fa(RNG1, NC, UPW),
     fa(RNG1, NC, "(w 2) - (lam / (2 : ℝ)) * ((w 2) - (w 1))"),
     "positivity", None, A.NOT_SHOWN["rejected"]),
    ("doubled-inputs-tvd",
     fa(RNG1, "PhysVerify.Scheme.TVD", UPW),
     fa(RNG1, "PhysVerify.Scheme.TVD", "((2 : ℝ) * (w 2)) - lam * (((2 : ℝ) * (w 2)) - ((2 : ℝ) * (w 1)))"),
     "tvd", None, A.NOT_SHOWN["rejected"]),
    ("dropped-negation",
     "¬ (" + fa("(0 : ℝ) ≤ lam → lam ≤ (2 : ℝ)", NC, UPW) + ")",
     fa("(0 : ℝ) ≤ lam → lam ≤ (2 : ℝ)", NC, UPW),
     "positivity", None, A.NOT_SHOWN["rejected"]),
    ("empty-range-plant",
     fa(RNG1, NC, UPW),
     fa("(1 : ℝ) < lam → lam < (1 : ℝ)", NC, UPW),
     "positivity", None, A.NOT_SHOWN["rejected"]),
    ("vacuous-plant",
     "¬ (" + fa("(0 : ℝ) ≤ lam → lam ≤ (2 : ℝ)", NC, UPW) + ")",
     "¬ (" + fa("(1 : ℝ) < lam → lam < (1 : ℝ)", NC, UPW) + ")",
     "positivity", None, A.VACUOUS),
    ("flux-constant-edit",
     fa(RNG1, NC, "(w 2) - lam * (((1 : ℝ) / (2 : ℝ)) * ((w 2) * (w 2)) - ((1 : ℝ) / (2 : ℝ)) * ((w 1) * (w 1)))"),
     fa(RNG1, NC, "(w 2) - lam * (((1 : ℝ) / (3 : ℝ)) * ((w 2) * (w 2)) - ((1 : ℝ) / (2 : ℝ)) * ((w 1) * (w 1)))"),
     "positivity", None, A.EDIT_INSIDE),
    ("conserves-scalar-binders",
     CONS_REF,
     ("∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) "
      "(fun a b c d e : ℝ => (c - lam * (c - b)) - c)"),
     "conservation", None, A.PROVED),
    ("nu-plant-n2",
     fa("(0 : ℝ) ≤ ((2 : ℝ) * lam) → ((2 : ℝ) * lam) ≤ (1 : ℝ)", NC, "(w 2) - ((2 : ℝ) * lam) * ((w 2) - (w 1))"),
     "∀ nu : ℝ, (0 : ℝ) ≤ nu → nu ≤ (1 : ℝ) → " + NC + " (fun w : Fin 5 → ℝ => (w 2) - nu * ((w 2) - (w 1)))",
     "positivity", Fraction(2), A.PROVED),
]


def built(pair) -> dict:
    name, ref, plant, check, a, _ = pair
    return A.build(plant, ref, {"statement": ref, "lean_check": check}, a)


def run_lean(pairs=PAIRS, runner=None) -> list[dict]:
    """Each obligation of each pair alone through faithful/prover.py (so the wall time is per obligation)."""
    import prover as P
    kw = {} if runner is None else {"runner": runner}
    rows = []
    with tempfile.TemporaryDirectory(prefix="sr-impl-") as tmp:
        prove = P.make_prove(None, log_dir=Path(tmp) / "log", **kw)
        for pair in pairs:
            b = built(pair)
            row = {"name": pair[0], "expected": pair[5], "obligations": {}}
            if "class" in b:
                row |= {"class": b["class"], "reason": b["reason"]}
                rows.append(row)
                continue
            reasons = {}
            for kind in A.OBLIGATIONS:
                t0 = time.monotonic()
                n0 = len(prove.records)
                prove([{"name": A.lean_name(pair[0], kind), "statement": b["obligations"][kind], "proof": A.BATTERY}])
                rec = prove.records[n0]
                reasons[kind] = rec["reason"]
                row["obligations"][kind] = {"reason": rec["reason"], "seconds": round(time.monotonic() - t0, 1),
                                            "errors": rec["errors"][:3]}
            row["class"], row["closed_equivalent"] = A.classify(reasons)
            rows.append(row)
    return rows


def table(rows: list[dict]) -> str:
    out = ["# Synthetic pairs: the battery's Lean results", "",
           "Generated by `implication/synthetic.py` (pairs in that file; none from key.json). Each obligation run",
           "alone through faithful/prover.py with the committed battery; seconds are wall time of that call",
           "(Lean start-up and the Mathlib import included).", "",
           f"Battery: `{A.BATTERY}`", "",
           "| pair | expected | Lean class | closed-equivalent | main | vacuity | converse |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        cells = []
        for kind in A.OBLIGATIONS:
            o = r["obligations"].get(kind)
            cells.append("-" if o is None else f"{o['reason']} ({o['seconds']} s)")
        out.append(f"| {r['name']} | {r['expected']} | {r['class']} | {r.get('closed_equivalent', False)} | "
                   + " | ".join(cells) + " |")
    out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    res = run_lean()
    (HERE / "SYNTHETIC.md").write_text(table(res))
    print(json.dumps(res, ensure_ascii=False, indent=1))
