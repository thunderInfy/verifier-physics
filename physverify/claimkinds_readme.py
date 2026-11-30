"""The short claim-kinds table of README.md: one row per kind of the registry (physverify/claimkinds.py), with its
layers, where a decisive verdict for it comes from, and its Lean meaning theorem.

Usage: python -m physverify.claimkinds_readme [--write]

`--write` rewrites the table in README.md between the two marker comments; without it the table is printed.
`tests/test_docs.py` fails if the README drifts. The full table (gloss, quantifier, params) is docs/claim-kinds.md,
written by `python -m physverify.claimkinds --write`.

This is not in physverify/claimkinds.py on purpose. That file is the registry: its sha256 is recorded in
benchmark/reading_layer_b.py, and an edit of it is declared in benchmark/READING_POLICY_PREREG.md first. The column
"Decided by" is not part of the registry. For the schemes layer it is read from the code (the guarantee of every
check that bears on the claim in physverify/schemes/claims.py: exact, empirical or both). For the other layers it
is the hand-written table `DECIDED_BY` below, one entry per kind, which restates docs/ and can be corrected here
without touching the registry.
"""

from __future__ import annotations

import sys
from pathlib import Path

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


def decided_by(name: str) -> str:
    """Where a decisive verdict for the kind comes from."""
    if name in claims.CLAIMS:
        kinds = {claims.GUARANTEE[check] for check, *_ in claims.CLAIMS[name][1]}
        words = [w for g, w in ((claims.EXACT, EXACT), (claims.EMPIRICAL, STUDY)) if g in kinds]
        return " or ".join(words) + (" only" if words == [STUDY] else "")
    return DECIDED_BY[name]


def table() -> str:
    """The README block between the markers, markers excluded."""
    rows = ["| Claim kind | Layer | Decided by | Lean meaning theorem |", "|---|---|---|---|"]
    for name, k in KINDS.items():
        meaning = f"`{k['meaning']}`" if k["meaning"] else "none (gloss only)"
        rows.append(f"| `{name}` | {', '.join(k['layers'])} | {decided_by(name)} | {meaning} |")
    return "\n".join(rows)


def readme_block(text: str) -> str:
    """The current block between the markers in `text`."""
    return text.split(BEGIN, 1)[1].split(END, 1)[0].strip("\n")


def main(argv: list[str]) -> int:
    if "--write" in argv:
        head, rest = README.read_text().split(BEGIN, 1)
        README.write_text(f"{head}{BEGIN}\n{table()}\n{END}{rest.split(END, 1)[1]}")
        return 0
    print(table())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
