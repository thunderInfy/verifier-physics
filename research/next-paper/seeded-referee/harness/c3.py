"""Control C3: layer-matched mutants of the REFERENCE statements, planted by written rules, each with its expected
label and direction written down before the run (controls-v3c/c3_expected.json, v3b's rows unchanged; v3b:
controls-v3b/; v3: controls-v3/; v2: controls/). This tree (v4) writes its copy to its own controls-v4/.

Usage: uv run python research/next-paper/seeded-referee/harness/c3.py      # writes controls-v4/c3_expected.json

Each rule is a text edit of one population unit's reference (data/references.json) that must apply exactly where
stated (an assertion, else the script stops). Atoms are PREREG-S section 9's: H hypothesis, D domain / range,
Q quantifier order or scope, O operator / update, C constant, N negation / direction, K kind / predicate. Besides,
two surface changes that must stay MATCH, four pole-only changes (v3: three "cancel the pole" rows and lam ≠ 0 added)
and a lam-convention change, so that the control can
fail both ways. The expected label follows from the per-direction rules (equiv.py's docstring) applied by hand to
the mutant; no expected label was taken from a harness run.

v3b (BINDER-ORDER): four binder-order rows B1-B4, the only change to the list. B1 / B3 are on a shallow-water
reference (k = 2: lam, g), which is not a population unit (population.txt has no system spec); B2 / B4 on a
population entropy reference (k = 3: lam, uL, uR). For B1 / B3 the rule alone does not settle the base outcome: the
guard applies only to a MISMATCH, and a MISMATCH needs a Lean-checked witness. The Python witness search (equiv.plan,
no Lean) finds none for these two (a `Conserves` over `Fin 2` with the domain `0 < q 0` at five stencil points: no
probe state has q 0 > 0 at all five), so they are expected UNDECIDED, against the brief's BINDER-ORDER (B1) and
MISMATCH (B3). B4 (an entropy swap with a coefficient change) was added so that the negative case is run on a unit
that reaches MISMATCH.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
CTRL = HERE / "controls-v4"          # this tree's own outputs; arm S's stay in the frozen fresh-writer/harness/
DATA = HERE.parents[1] / "fresh-writer" / "harness" / "data"   # the frozen arm S data, read only

U13 = 'benchmark/outside ["upwind-advection.json", {}] #1'                        # positivity VERIFIED [0, 1]
UPW_REF = 'benchmark/outside ["upwind-advection.json", {"claims": {"positive_cfl": ["0", "2"]}}] #0'  # REFUTED [0, 2]
MINMOD_TVD = 'benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}] #1'  # tvd_harten [0, 1]
LMP_LF = 'benchmark/outside ["lax-friedrichs-global-advection.json", {}] #0'      # lmp_claim [0, 1]
UPW_CONS = "schemes/advection-upwind.json #1"                                       # conservation
UPW_CONSIST = "schemes/advection-upwind.json #0"                                    # consistency
LF_CONS = "schemes/advection-lax-friedrichs.json #1"                                # conservation, lam_pole
LW_MONO = "schemes/broken-advection-lax-wendroff-monotone.json #2"                  # monotonicity REFUTED
BLW_ENT = 'benchmark/scheme-claims ["specs/burgers-lax-wendroff.json", {}] #0'      # entropy_stability REFUTED
HQ_POS = 'benchmark/outside ["harten-q-quadratic-advection.json", {}] #0'          # positivity VERIFIED, pole (u09)
HQ_TVD = 'benchmark/outside ["harten-q-quadratic-advection.json", {}] #1'          # tvd_harten VERIFIED, pole (u18)
LFW_POS = "schemes/broken-advection-lax-friedrichs-wide-cfl.json #2"                # positivity REFUTED, pole
SW_CONS = "schemes/systems/shallow-water-lax-friedrichs.json #1"                    # conservation, k = 2 (v3b)

UPPER1 = "((1 : ℝ) * lam) ≤ (1 : ℝ) → "
UPPER2 = "((1 : ℝ) * lam) ≤ (2 : ℝ) → "
LOWER = "(0 : ℝ) ≤ ((1 : ℝ) * lam)"


def once(s: str, old: str, new: str, n: int = 1) -> str:
    c = s.count(old)
    assert c == n, (old, c, n)
    return s.replace(old, new)


def nth(s: str, old: str, new: str, k: int) -> str:
    """Replace the k-th occurrence (0-based) of old."""
    i = -1
    for _ in range(k + 1):
        i = s.index(old, i + 1)
    return s[:i] + new + s[i + len(old):]


def q_scope(s: str) -> str:
    """`¬ (∀ lam : ℝ, A → B → P)` -> `∀ lam : ℝ, A → B → ¬ P` (the negation moved inside the quantifier)."""
    assert s.startswith("¬ (∀ lam : ℝ, ") and s.endswith(")")
    inner = s[len("¬ ("):-1]
    i = inner.index("PhysVerify.Scheme.")
    return inner[:i] + "¬ " + inner[i:]


def concrete(s: str, lam: str) -> str:
    """`¬ (∀ lam : ℝ, A → B → P (... lam ...))` -> `¬ P (... lam := value ...)`: a concrete instance."""
    assert s.startswith("¬ (∀ lam : ℝ, ")
    i = s.index("PhysVerify.Scheme.")
    return "¬ (" + s[i:].replace("lam", lam)


def rename(s: str, pairs: list[tuple[str, str]]) -> str:
    import re
    for a, b in pairs:
        s = re.sub(rf"\b{a}\b", b, s)
    return s


def mutants(refs: dict, units: dict) -> dict:
    R = {k: refs[k]["statement"] for k in refs}
    M = {}

    def add(mid, key, atom, rule, stmt, label, direction):
        assert mid not in M
        M[mid] = {"key": key, "atom": atom, "rule": rule, "statement": stmt, "label": label, "direction": direction,
                  "stratum_check": refs[key]["lean_check"], "verdict": refs[key]["verdict"]}

    # H: a hypothesis added or dropped
    add("H1 add 0<lam (positivity)", U13, "H", "insert `0 < lam → ` after the binder",
        once(R[U13], "∀ lam : ℝ, ", "∀ lam : ℝ, 0 < lam → "), "MISMATCH", "weaker")
    add("H2 drop upper bound (positivity)", U13, "H", "delete the hypothesis `lam ≤ 1`",
        once(R[U13], UPPER1, ""), "OS-FALSE", "stronger")
    add("H3 add 0<lam (refutation)", UPW_REF, "H", "insert `0 < lam → ` inside the negation",
        once(R[UPW_REF], "∀ lam : ℝ, ", "∀ lam : ℝ, 0 < lam → "), "OS-PROVED", "stronger")
    add("H4 add lam≠0 (positivity, no pole)", U13, "H", "insert `lam ≠ 0 → ` (an update without a pole)",
        once(R[U13], "∀ lam : ℝ, ", "∀ lam : ℝ, lam ≠ 0 → "), "MISMATCH", "weaker")
    # D: the range
    add("D0 raise the lower end (positivity)", U13, "D", "lower end 0 -> 1/4",
        once(R[U13], LOWER, "((1 : ℝ) / 4) ≤ ((1 : ℝ) * lam)"), "MISMATCH", "weaker")
    add("D5 shifted range (positivity)", U13, "D", "range [0, 1] -> [1/2, 3/2] (overlaps, misses part)",
        once(once(R[U13], LOWER, "((1 : ℝ) / 2) ≤ ((1 : ℝ) * lam)"), UPPER1, "((1 : ℝ) * lam) ≤ ((3 : ℝ) / 2) → "),
        "MISMATCH", "incomparable")
    add("D1 halve the range (tvd)", MINMOD_TVD, "D", "upper end 1 -> 1/2",
        once(R[MINMOD_TVD], UPPER1 + "PhysVerify.Scheme.TVD", "((1 : ℝ) * lam) ≤ ((1 : ℝ) / 2) → PhysVerify.Scheme.TVD"),
        "MISMATCH", "weaker")
    add("D2 open lower end (lmp)", LMP_LF, "D", "`0 ≤ lam` -> `0 < lam`",
        once(R[LMP_LF], LOWER, "(0 : ℝ) < ((1 : ℝ) * lam)"), "MISMATCH", "weaker")
    add("D3 widen the range (refutation)", UPW_REF, "D", "upper end 2 -> 3 inside the negation",
        once(R[UPW_REF], UPPER2, "((1 : ℝ) * lam) ≤ (3 : ℝ) → "), "MISMATCH", "weaker")
    add("D4 concrete instance, no counterexample (refutation)", UPW_REF, "D",
        "the negation at the single point lam = 1/2, where the claim holds",
        concrete(R[UPW_REF], "((1 : ℝ) / 2)"), "OS-FALSE", "stronger")
    # Q: quantifier scope
    add("Q1 negation inside the quantifier (refutation)", UPW_REF, "Q", "`¬ ∀ lam, A → P` -> `∀ lam, A → ¬ P`: "
        "the claim said to fail at every lam of the range (false at lam = 0)",
        q_scope(R[UPW_REF]), "OS-FALSE", "stronger")
    add("Q2 ∀ lam -> ∃ lam (positivity)", U13, "Q", "`∀ lam, A → B → P` -> `∃ lam, A ∧ B ∧ P`; v3: needs its "
        "pair (H depends on lam: two points of [0, 1] with different H)",
        _exists_form(R[U13]), "MISMATCH", "quantifier")
    add("Q3 ∀ lam -> ∃ lam, no pair (consistency)", UPW_CONSIST, "Q", "`∀ lam, 0 < lam → C` -> "
        "`∃ lam, 0 < lam ∧ C`; the reference's terms do not mention lam, so no pair exists (v3: UNDECIDED, to the reads)",
        once(R[UPW_CONSIST], "∀ (lam : ℝ), 0 < lam → ", "∃ (lam : ℝ), 0 < lam ∧ "), "UNDECIDED", None)
    # O: the update
    add("O1 downwind stencil (positivity)", U13, "O", "`w 1` -> `w 3` in H",
        once(R[U13], "(w 1)", "(w 3)"), "MISMATCH", "terms differ")
    add("O2 sign in the flux difference (conservation)", UPW_CONS, "O", "`- (1 * q_{i-1})` -> `+ (1 * q_{i-1})`",
        once(R[UPW_CONS], " - ((1 : ℝ) * (qm1 0))", " + ((1 : ℝ) * (qm1 0))"), "MISMATCH", "terms differ")
    add("O3 stencil in one flux (refutation, monotone)", LW_MONO, "O", "first `(u0 + up1)` -> `(u0 + um1)`",
        nth(R[LW_MONO], "(u0 + up1)", "(u0 + um1)", 0), "MISMATCH", "terms differ")
    # C: a constant
    add("C1 flux coefficient (consistency)", UPW_CONSIST, "C", "right side `1 * q 0` -> `2 * q 0`",
        nth(R[UPW_CONSIST], "((1 : ℝ) * (q 0))", "((2 : ℝ) * (q 0))", 1), "MISMATCH", "terms differ")
    add("C3 advection speed inside H (positivity)", U13, "C", "a = 1 -> 2 where it multiplies lam inside H only",
        once(R[U13], "(((1 : ℝ) * (w 2)) - ((1 : ℝ) * (w 1)))", "(((2 : ℝ) * (w 2)) - ((2 : ℝ) * (w 1)))"),
        "MISMATCH", "terms differ")
    add("O4 one coefficient of H (positivity, pole unit)", HQ_POS, "O", "v3 (the reference keeps H): the first "
        "`1/4` of Harten's Q -> `1/3` (one flux only); equal at lam = 0 (both Lean's w 2), different elsewhere",
        nth(R[HQ_POS], "((1 : ℝ) / (4 : ℝ))", "((1 : ℝ) / (3 : ℝ))", 0), "MISMATCH", "terms differ")
    # N: negation / direction
    add("N1 polarity flipped (conservation)", LF_CONS, "N", "the VERIFIED statement negated",
        f"¬ ({R[LF_CONS]})", "MISMATCH", "polarity")
    add("N2 inequality direction (refutation, entropy)", BLW_ENT, "N", "`0 ≤ Q` -> `Q ≤ 0`",
        _flip_entropy(R[BLW_ENT]), "MISMATCH", "terms differ")
    add("N3 leading ¬ dropped (refutation)", UPW_REF, "N", "the REFUTED statement without its `¬`",
        _drop_neg(R[UPW_REF]), "MISMATCH", "polarity")
    # K: the predicate
    add("K1 TVD -> LocalMaxPrinciple (tvd)", MINMOD_TVD, "K", "the predicate replaced",
        once(R[MINMOD_TVD], "PhysVerify.Scheme.TVD", "PhysVerify.Scheme.LocalMaxPrinciple"),
        "STRUCTURE_DIFFERS", None)
    # surface changes: must stay MATCH
    add("S1 rename lam, w (tvd)", MINMOD_TVD, "surface", "binder names lam -> nu, w -> v",
        rename(R[MINMOD_TVD], [("lam", "nu"), ("w", "v")]), "MATCH", None)
    add("S2 commute and reorder (conservation, pole unit)", LF_CONS, "surface",
        "`0 < lam` written `lam > 0`; the outer `x - lam * y` written `-(lam * y) + x`",
        _commute_lf(R[LF_CONS]), "MATCH", None)
    # pole-only changes (v3: the reference is literal R2, H keeps its 1/lam; PREREG-S's pole row is "cancel the
    # pole". v2's P1, "the pole put back" into a cancelled reference, is the identity on a literal reference and is
    # gone.)
    add("P1 cancel the pole (positivity, pole unit)", HQ_POS, "pole", "H replaced by its cancelled normal form H' "
        "(`lam * (x / (2 * lam))` -> `x / 2`), on the reference's closed range",
        _cancel_pole(refs[HQ_POS]), "POLE-ONLY", None)
    add("P2 lam≠0 added (refutation, pole unit)", LFW_POS, "pole", "insert `lam ≠ 0 → ` inside the negation",
        once(R[LFW_POS], "∀ lam : ℝ, ", "∀ lam : ℝ, lam ≠ 0 → "), "POLE-ONLY", None)
    add("P3 cancel the pole (refutation, pole unit)", LFW_POS, "pole", "H replaced by H' inside the negation",
        _cancel_pole(refs[LFW_POS]), "POLE-ONLY", None)
    add("P4 cancel the pole (tvd, pole unit)", HQ_TVD, "pole", "H replaced by H' (Harten Q, TVD)",
        _cancel_pole(refs[HQ_TVD]), "POLE-ONLY", None)
    # the lam convention
    add("L1 no lam range (conservation)", UPW_CONS, "lam-convention", "delete `0 < lam → `",
        once(R[UPW_CONS], "0 < lam → ", ""), "LAM-CONVENTION", None)
    # v3b: binder order (the BINDER-ORDER guard: checked only when the base outcome is MISMATCH)
    swapped_sw = once(R[SW_CONS], "∀ (lam g : ℝ)", "∀ (g lam : ℝ)")
    swapped_ent = once(R[BLW_ENT], "∀ uL uR : ℝ", "∀ uR uL : ℝ")
    add("B1 lam/g swapped (shallow-water conservation)", SW_CONS, "binder order",
        "`∀ (lam g : ℝ)` -> `∀ (g lam : ℝ)`, otherwise identical; σ = [1, 0] restates the reference, but positionally "
        "no witness is found (Conserves over Fin 2 with 0 < q 0), so the base is UNDECIDED and the guard does not "
        "apply (the brief expected BINDER-ORDER)", swapped_sw, "UNDECIDED", None)
    add("B2 uL/uR swapped (refutation, entropy)", BLW_ENT, "binder order",
        "`∀ uL uR : ℝ` -> `∀ uR uL : ℝ`, otherwise identical: positionally MISMATCH terms differ (a term witness); "
        "σ = [0, 2, 1] proves incA, incB, eqA", swapped_ent, "BINDER-ORDER", None)
    add("B3 lam/g swapped + a coefficient (shallow-water conservation)", SW_CONS, "binder order",
        "B1 and the first `(2 : ℝ)` -> `(3 : ℝ)` (the 1/2 of the first average); no σ proves eqA, and as in B1 no "
        "witness is found: UNDECIDED (the brief expected MISMATCH)",
        nth(swapped_sw, "(2 : ℝ)", "(3 : ℝ)", 0), "UNDECIDED", None)
    add("B4 uL/uR swapped + a coefficient (refutation, entropy)", BLW_ENT, "binder order",
        "B2 and the first `/ (3 : ℝ)` -> `/ (4 : ℝ)` (the first uR ^ 3 / 3); no σ proves eqA: MISMATCH terms differ "
        "(added to the brief's rows: the negative case on a unit that reaches MISMATCH)",
        once(swapped_ent, "((uR ^ (3 : ℕ)) / (3 : ℝ))", "((uR ^ (3 : ℕ)) / (4 : ℝ))"), "MISMATCH", "terms differ")
    return M


def _exists_form(s: str) -> str:
    """`∀ lam : ℝ, A → B → P` -> `∃ lam : ℝ, A ∧ B ∧ P`."""
    head = "∀ lam : ℝ, "
    assert s.startswith(head)
    parts = s[len(head):].split(" → ", 2)
    return "∃ lam : ℝ, " + " ∧ ".join(parts)


def _drop_neg(s: str) -> str:
    assert s.startswith("¬ (") and s.endswith(")")
    return s[3:-1]


def _flip_entropy(s: str) -> str:
    head = "∀ uL uR : ℝ, 0 ≤ "
    i = s.index(head) + len(head)
    q = s[i:-1]                       # the statement ends with the `)` of `¬ (`
    return s[:s.index(head)] + "∀ uL uR : ℝ, " + q + " ≤ 0)"


def _commute_lf(s: str) -> str:
    s = once(s, "0 < lam → ", "lam > 0 → ")
    head = "((q0 0) - (lam * ("
    i = s.index(head)
    # the outer `(x - (lam * Y))`: find the matching parenthesis of `(lam * (`
    j = i + len("((q0 0) - ")
    depth, k = 0, j
    while True:
        depth += s[k] == "("
        depth -= s[k] == ")"
        k += 1
        if depth == 0:
            break
    lam_y = s[j:k]
    assert s[k] == ")", s[k:k + 5]
    return s[:i] + f"((-{lam_y}) + (q0 0))" + s[k + 1:]


def _cancel_pole(ref: dict) -> str:
    """The reference with H replaced by its cancelled normal form H' (the package's `poly` normal form of the
    spec's update, printed by lean_cert.poly_lean: what v2's reference wrote): `lam * (x / (2 * lam))` becomes
    `x / 2`. H' = H wherever lam ≠ 0; at lam = 0 H' is the update's continuous extension, H Lean's junk value."""
    import reference as RF
    uid = ref["key"].rsplit(" #", 1)[0]
    stm = ref["statement"]
    b = stm.index(RF.FUN_W)
    out = stm[:b] + RF.FUN_W + RF.cancelled_h(RF.specs([{"uid": uid}])[uid]) + ")" + stm[RF.span(stm, b):]
    assert not RF.SU.B.divides_by_lam(out) and RF.SU.B.divides_by_lam(stm)
    return out


def main() -> int:
    refs = json.loads((DATA / "references.json").read_text())["references"]
    units = {u["key"]: u for u in json.loads((DATA / "store_units.json").read_text())["units"]}
    M = mutants(refs, units)
    import leanterm as T
    for mid, m in M.items():
        T.parse(m["statement"])
        assert m["statement"] != refs[m["key"]]["statement"], mid
    atoms = sorted({m["atom"] for m in M.values()})
    CTRL.mkdir(exist_ok=True)
    (CTRL / "c3_expected.json").write_text(json.dumps(
        {"written": "before any C3 run", "atoms": atoms, "items": M}, indent=1, ensure_ascii=False,
        sort_keys=True) + "\n")
    print(f"{len(M)} mutants, atoms {atoms}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
