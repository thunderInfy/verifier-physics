"""Control C4: hand paraphrases (false-alarm control), written before the run -> controls-v3c/c4_paraphrases.json
(v3b: the v3 file, copied unchanged; v3c: the same items, named by stratum only, " rank 1" dropped from every
name, since the consistency and tvd_harten units are rank 2 in their strata, PREREG-S section 8).

Usage: uv run python research/next-paper/seeded-referee/harness/c4.py

PREREG-S section 8: one paraphrase per pilot stratum, of the stratum's unit that section names, the reference
with only its surface changed (binder names, hypothesis form and order, commuted or re-associated arithmetic,
`a ≤ b` as `b ≥ a`); the refutation one in the `¬ ∀` form. The team's decided change: one paraphrase per negation
form, so the same refutation unit also as `∃ ..., D ∧ ¬ B` and as a concrete instance (`¬ B` at lam = 2, inside the
claimed range, where the claim fails): 7 in all. Expected: MATCH on the 6 surface paraphrases; OS-PROVED on the
concrete instance (PREREG-S revision 2, section 8: it implies the reference pointwise, the converse fails at every
other lam, and Lean proves it). The brief asked MATCH on all; under its own per-direction rule a single point inside
a closed range is strictly stronger than the range, so that item cannot be MATCH (reported).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CTRL = HERE / "controls-v3c"         # this tree's own outputs; arm S's stay in the frozen fresh-writer/harness/
DATA = HERE.parents[1] / "fresh-writer" / "harness" / "data"   # the frozen arm S data, read only

POS1 = 'benchmark/outside ["harten-q-quadratic-advection.json", {}] #0'
CONS1 = "schemes/broken-burgers-scaled-flux.json #1"
CST1 = "schemes/limiters/burgers-muscl-minmod-rusanov.json #0"
TVD1 = 'benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}] #0'
REF1 = 'benchmark/outside ["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl": ["0", "2"]}}] #0'

HAND = {
    # v3: the reference is literal R2 (H keeps its 1/lam), so the surface paraphrase keeps the pole too. v2's
    # paraphrase (weights collected per stencil value, i.e. the pole cancelled) is now a pole-only change, not a
    # surface one: it is C3's row P1 ("cancel the pole"), expected POLE-ONLY.
    "P-pos (positivity)": (
        POS1, "`nu`, `v` for lam, w; the range as one conjunction; the factors `1 *` dropped and the flux "
        "differences written with plain arithmetic (the 1/(2 nu) of Harten's Q kept)",
        "∀ nu : ℝ, 0 ≤ nu ∧ nu ≤ 433 / 500 → NonnegComb (fun v : Fin 5 → ℝ => "
        "v 2 - nu * (((v 2 + v 3) / 2 - (nu ^ 2 + 1 / 4) / (2 * nu) * (v 3 - v 2)) - "
        "((v 1 + v 2) / 2 - (nu ^ 2 + 1 / 4) / (2 * nu) * (v 2 - v 1))))",
        "MATCH"),
    "P-cons (conservation)": (
        CONS1, "`∀ lam > 0`, stencil names a..e, `(u0 - lam * X) - u0` written `-(lam * X)`",
        "∀ lam > (0 : ℝ), Conserves (fun q : Fin 1 → ℝ => True) (fun a b c d e : Fin 1 → ℝ => "
        "-(lam * ((101 / 100 * (c 0 ^ 2 + d 0 ^ 2) / 4 - (d 0 - c 0) / (2 * lam)) - "
        "(101 / 100 * (b 0 ^ 2 + c 0 ^ 2) / 4 - (c 0 - b 0) / (2 * lam)))))", "MATCH"),
    "P-tvd (tvd_harten)": (
        TVD1, "`nu`, `v` for lam, w; the range as `nu ∈ Set.Icc 0 1`", None, "MATCH"),
    "P-ref, ¬ ∀ form (refutation)": (
        REF1, "`¬ ∀ nu ∈ Set.Icc 0 2, ...`, the update written with plain arithmetic",
        "¬ ∀ nu ∈ Set.Icc (0 : ℝ) 2, LocalMaxPrinciple (fun v : Fin 5 → ℝ => "
        "v 2 - nu * (((v 2 + v 3) / 2 - (v 3 - v 2) / 2) - ((v 1 + v 2) / 2 - (v 2 - v 1) / 2)))", "MATCH"),
    "N-exists, ∃ form (refutation)": (
        REF1, "push_neg form: `∃ nu, 0 ≤ nu ∧ 2 ≥ nu ∧ ¬ LocalMaxPrinciple ...`",
        "∃ nu : ℝ, 0 ≤ nu ∧ 2 ≥ nu ∧ ¬ LocalMaxPrinciple (fun w : Fin 5 → ℝ => "
        "w 2 - nu * (((w 2 + w 3) / 2 - (w 3 - w 2) / 2) - ((w 1 + w 2) / 2 - (w 2 - w 1) / 2)))", "MATCH"),
    "N-instance, concrete instance (refutation)": (
        REF1, "the negation at lam = 2, inside the range [0, 2], where the claim fails",
        "¬ LocalMaxPrinciple (fun w : Fin 5 → ℝ => "
        "w 2 - 2 * (((w 2 + w 3) / 2 - (w 3 - w 2) / 2) - ((w 1 + w 2) / 2 - (w 2 - w 1) / 2)))", "OS-PROVED"),
}


def rename(s: str, pairs) -> str:
    for a, b in pairs:
        s = re.sub(rf"\b{a}\b", b, s)
    return s


def main() -> int:
    refs = json.loads((DATA / "references.json").read_text())["references"]
    items = {}
    for k, (key, rule, stmt, label) in HAND.items():
        if stmt is None:                   # the superbee TVD reference is long: rename and rewrite the range only
            r = refs[key]["statement"]
            head = "∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → "
            assert r.startswith(head)
            stmt = "∀ nu : ℝ, nu ∈ Set.Icc (0 : ℝ) 1 → " + rename(r[len(head):], [("lam", "nu"), ("w", "v")])
        items[k] = {"key": key, "rule": rule, "statement": stmt, "label": label,
                    "direction": "stronger" if label == "OS-PROVED" else None}
    r = refs[CST1]["statement"]
    head = "∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → "
    assert r.startswith(head)
    items["P-cst (consistency)"] = {
        "key": CST1, "rule": "`lam > 0` as a binder predicate, `u` for the state, the trivial premise as `True →`",
        "statement": "∀ lam > (0 : ℝ), ∀ u : Fin 1 → ℝ, True → " + rename(r[len(head):], [("q", "u")]),
        "label": "MATCH", "direction": None}
    CTRL.mkdir(exist_ok=True)
    (CTRL / "c4_paraphrases.json").write_text(json.dumps(
        {"written": "by hand, before any C4 run", "items": items}, indent=1, ensure_ascii=False, sort_keys=True)
        + "\n")
    print(f"{len(items)} paraphrases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
