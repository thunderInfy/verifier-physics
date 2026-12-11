"""The short claim-kinds table of README.md: one row per kind of the registry (physverify/claimkinds.py), with its
layers, where a decisive verdict for it comes from, and its Lean meaning theorem.

Usage: python -m physverify.claimkinds_readme [--write | --shapes]

`--write` rewrites the table in README.md between the two marker comments; without it the table is printed.
`tests/test_docs.py` fails if the README drifts. The full table (gloss, quantifier, params) is docs/claim-kinds.md,
written by `python -m physverify.claimkinds --write`.

This is not in physverify/claimkinds.py on purpose. That file is the registry: its sha256 is recorded in
benchmark/reading_layer_b.py, and an edit of it is declared in benchmark/READING_POLICY_PREREG.md first. The column
"Decided by" is not part of the registry. For the schemes layer it is read from the code (the guarantee of every
check that bears on the claim in physverify/schemes/claims.py: exact, empirical or both). For the other layers it
is the hand-written table `DECIDED_BY` below, one entry per kind, which restates docs/ and can be corrected here
without touching the registry.

`--shapes` prints `SHAPES`: for each class kind added for v4, the shape of a layer-A claim it expects (scope,
quantifier.scheme, family tag, property and its params, premise and other hypothesis tags, direction), in the
vocabulary of benchmark/reading_schema.py. It is a brief for whoever writes layer-B rows; it is not a row, and no
row of benchmark/reading_layer_b.py uses these kinds yet. `KNOWN_GAPS` names what was not built, and
`SSP_CLASS_NOTE` how far `ssp_class_preserves` reaches in Lean today.
"""

from __future__ import annotations

import sys
from pathlib import Path

from .all_n import ALL_N
from .claimkinds import KINDS
from .schemes import claims

BEGIN, END = "<!-- claim-kinds-short:begin -->", "<!-- claim-kinds-short:end -->"
README = Path(__file__).resolve().parent.parent / "README.md"

LEAN, EXACT, STUDY, INTERVAL = "Lean", "exact Python", "float study", "interval arithmetic"
# kinds outside the schemes layer: where a VERIFIED or REFUTED for the kind comes from
DECIDED_BY = {
    "exact_order_p": EXACT,
    "del_equations": LEAN, "discrete_momentum_conserved": LEAN, "update_conserves": LEAN,
    # for these two the exact check alone decides: a Lean run never changes the verdict (variational.replay_order;
    # reconstruction_lean, whose label is "coefficient identities Lean-checked", never "proven (Lean)")
    "update_conserves_order_p": f"{EXACT}; a {LEAN} replay, when run, changes the label only",
    "reconstruction_order_p": f"{EXACT}; a separate run checks the coefficient identities in {LEAN}",
    "cell_average_max_principle": EXACT, "eno_sign_property": EXACT, "eno_jump_ratio_at_most": EXACT,
    "limiter_keeps_average": EXACT, "limiter_bounds": EXACT, "limiter_accuracy": EXACT,
    "conserved": LEAN, "el_equations": LEAN,
    "dim_mismatch": LEAN, "law_vs_evidence": LEAN, "orbit_excluded": LEAN,
    "trajectory_vs_evidence": f"{INTERVAL} (not Lean)",
}
# appended to the "Decided by" cell: where a kind's reach ends (tests/test_fast.py pins the dim_mismatch boundary)
NOTES = {
    "dim_mismatch": "only for a law whose two sides are each well-dimensioned; a type error inside a side is "
                    "MALFORMED first",
    "orbit_excluded": "for a rational f with r³f(r) equal at both boxes' ends and midpoints the statement is "
                      "HConstant (r³f(r) the same at every r > 0), proved in Lean (`HConstant.refutes`, standard axioms); registry amendment pending",
}


def decided_by(name: str) -> str:
    """Where a decisive verdict for the kind comes from."""
    if name in claims.CLAIMS:
        kinds = {claims.GUARANTEE[check] for check, *_ in claims.CLAIMS[name][1]}
        words = [w for g, w in ((claims.EXACT, EXACT), (claims.EMPIRICAL, STUDY)) if g in kinds]
        return " or ".join(words) + (" only" if words == [STUDY] else "")
    if name in ALL_N:    # the all-n layer: the one-step kind's verdict, lifted by an induction proved once in Lean
        one = ALL_N[name][0]
        return f"as `{one}` ({decided_by(one)}), then induction ({LEAN}, proved once; not replayed per run)"
    return DECIDED_BY[name]


def table() -> str:
    """The README block between the markers, markers excluded."""
    rows = ["| Claim kind | Layer | Decided by | Lean meaning theorem |", "|---|---|---|---|"]
    for name, k in KINDS.items():
        meaning = f"`{k['meaning']}`" if k["meaning"] else "none (gloss only)"
        decided = decided_by(name) + (f"; {NOTES[name]}" if name in NOTES else "")
        rows.append(f"| `{name}` | {', '.join(k['layers'])} | {decided} | {meaning} |")
    return "\n".join(rows)


def readme_block(text: str) -> str:
    """The current block between the markers in `text`."""
    return text.split(BEGIN, 1)[1].split(END, 1)[0].strip("\n")


# The shape of a layer-A claim each class kind added for v4 expects: (kind, scope, quantifier.scheme, family tag,
# class_params, property with its params, hypothesis tags, direction, a note on polarity and the other readings).
# Tags are those of benchmark/reading_schema.py (FAMILIES, PROPERTIES, PROPERTY_PARAMS, HYPOTHESIS_TAGS, and
# `premise:<property>` for a property assumed of the scheme). tests/test_class_kinds_v4.py checks every tag.
SHAPES = [
    ("local_max_principle_monotone_class", "class", "universal", "conservative_scheme", {"points": 3},
     ("maximum_principle", {"bounds": "stencil"}), ("premise:monotone", "flux_condition", "cfl_bound"), "sufficient",
     "positive; a negative reading ('some such scheme breaks it') is the same kind negated"),
    ("tvd_monotone_class_exists", "class", "existential", "conservative_scheme", {"points": 3}, ("tvd", {}),
     ("flux_condition", "cfl_bound"), "sufficient",
     "positive only; 'some scheme of the class is not TVD' is tvd_monotone_class negated"),
    ("local_max_principle_monotone_class_exists", "class", "existential", "conservative_scheme", {"points": 3},
     ("maximum_principle", {"bounds": "stencil"}), ("flux_condition", "cfl_bound"), "sufficient",
     "positive only; the negative existential is local_max_principle_monotone_class negated"),
    ("tvd_limiter_class_exists", "class", "existential", "limited_scheme",
     {"limiter": "flux", "problem": "linear_advection"}, ("tvd", {}), ("coefficient_condition", "cfl_bound"),
     "sufficient", "positive only; the negative existential is tvd_limiter_class negated"),
    ("ssp_class_preserves_exists", "class", "existential", "runge_kutta", {"stages": "s"}, ("ssp", {}),
     ("coefficient_condition", "cfl_bound"), "sufficient",
     "positive only; the negative existential is ssp_class_preserves negated"),
    ("godunov_order_barrier", "class", "universal", "linear_scheme", {"problem": "linear_advection"},
     ("order_of_accuracy", {"order": 1, "bound": "at_most"}), ("premise:monotone", "premise:consistency"),
     "sufficient", "positive = at most first order; 'monotone linear schemes are (can be) second order' "
     "(order 2, bound at_least, or scheme existential) is this kind negated, REFUTED"),
    ("conservation_class", "class", "universal", "conservative_scheme", {}, ("conservation", {}),
     ("boundary_condition",), "sufficient",
     "positive; boundary_condition = periodic data; a sentence about non-periodic boundaries is not this kind"),
]

KNOWN_GAPS = [
    "von Neumann (l2) stability for a CLASS of linear schemes (every scheme whose coefficients meet stated "
    "conditions has |g(theta)| <= 1): not built. Deciding it needs quantifier elimination or a sum-of-squares "
    "certificate over theta and the coefficients; the instance kinds von_neumann_stable_under_cfl and "
    "stable_for_small_cfl decide one scheme only.",
]

SSP_CLASS_NOTE = (
    "ssp_class_preserves is unchanged. Its meaning theorem, ssp_class_preserves_meaning (lean/PhysVerify/SSP.lean), is "
    "recorded as accepted on the standard axioms in the registry block of the stored Lean receipts "
    "(papers/scheme-claims/lean_measured_*.json). What Lean does not do: no per-spec statement is written for an "
    "ssp_class VERIFIED (lean_cert.CLASS_SCOPE has the monotone-flux checks only), so a verdict of the kind is "
    "decided by the exact Python check (the Farkas certificates of ssp_class.py) and carries the label exact. Should "
    "a build of SSP.lean on the current Mathlib fail, read the kind as gloss only until it builds again.")


def shapes() -> str:
    rows = ["| Kind | Scope | quantifier.scheme | Family | class_params | Property (params) | Hypothesis tags | "
            "Direction | Polarity and other readings |", "|---|---|---|---|---|---|---|---|---|"]
    for kind, scope, q, fam, cp, (prop, pp), tags, direction, note in SHAPES:
        show = lambda d: ", ".join(f"{k}: {v}" for k, v in d.items()) or "-"
        rows.append(f"| `{kind}` | {scope} | {q} | `{fam}` | {show(cp)} | `{prop}` ({show(pp)}) | "
                    f"{', '.join(f'`{t}`' for t in tags)} | {direction} | {note} |")
    return "\n".join(rows + ["", "Known gaps:", *[f"- {g}" for g in KNOWN_GAPS], "", SSP_CLASS_NOTE])


def main(argv: list[str]) -> int:
    if "--shapes" in argv:
        print(shapes())
        return 0
    if "--write" in argv:
        head, rest = README.read_text().split(BEGIN, 1)
        README.write_text(f"{head}{BEGIN}\n{table()}\n{END}{rest.split(END, 1)[1]}")
        return 0
    print(table())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
