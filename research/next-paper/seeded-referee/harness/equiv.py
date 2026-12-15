"""Decide, per unit, whether a fresh statement says what the reference says: per-direction scoring (NOTES.md,
"Per-direction scoring (v2)").

Usage:
  uv run python research/next-paper/seeded-referee/harness/equiv.py --statements statements.json --out equiv.json
      [--ids ids.json] [--refs data/references.json] [--heartbeats N] [--errors errors.json]

statements.json: {unit_id: {"statement": "<Lean text>", "notes": "..."}}. A unit id is a reference key (`uid #ci`,
data/references.json), or a neutral id that --ids maps to one: either {neutral id: key}, or stage_writer.py's
manifest {"ids": ..., "duplicates": {id: [keys]}}, in which case the one statement of an id is scored against every
unit of its group (the output is keyed by unit key).

Both statements in push_neg normal form (structure.split): a universal `∀ p, Dom → Body` or a negation
`∃ p, Dom ∧ ¬ Body`. A is the domain on which the fresh statement must say what the reference says, B the other:
  universal  A = Dom_ref,   B = Dom_fresh   (the fresh claim must cover the reference's domain);
  negation   A = Dom_fresh, B = Dom_ref     (the fresh counterexample must lie in the reference's domain).
Obligations, all in ONE Lean batch (continued past Lean's 100-error stop, leanrun.py):
  elab       `F → F` (else ELAB_FAIL);
  fnf        (v3) `F ↔ NF`, NF the normal form the split produced, printed with F's own binder annotations, by
             the fixed battery structure.NF_TAC (Iff.rfl; simp only on currying / order lemmas; push_neg first);
  fbt        (v3) `F ↔ NF_typed`: the same with every binder typed as the reference types it (parameters ℝ, an
             untyped body binder given the aligned reference binder's type), so Lean's elaboration of F decides
             whether F's binders have the reference's types (the same theorem as fnf when the texts are equal);
  rnf        (v3) `R ↔ NR`, the reference and its own normal form;
  wQ         (v3) for a fresh existential against a universal reference: two points of Dom_ref and a state where
             a reference term differs, by norm_num (PREREG-S section 7 step 2);
  pol_dom, pol_eq  (v4, OPEN 36) when the literal signs differ and the bodies align, the polarity certificate
             (polarity_items): a point of Dom_ref and Dom_fresh (witness.common_point, nonzero for a pole unit), by
             norm_num, and `∀ p, (p = point) → (Body_fresh ↔ Body_ref)` by congruence and the EQ battery (as mix_dom,
             mix_eq). Nothing else is stated for such a unit;
  incA       `∀ p, A → B`;          incB  `∀ p, B → A`;
  eqA        `∀ p, A → (Body_fresh ↔ Body_ref)` by congruence from term equality of the aligned leaves (the leaf
             alignment plus the EQ battery, structure.py), never by proving both bodies true;
  wA_*, wB_* domain witnesses: a rational point in A but not B (wA), in B but not A (wB), by norm_num;
  wT[_nonzero] a term witness: a point of A and a state where a pair of leaves differs, by norm_num;
  pole_*     (units whose reference's source text divides by lam) incA, incB, eqA with `lam ≠ 0` on both sides;
  lc_*       (conservation and consistency units) incA, incB, eqA with `0 < lam` on both sides, and lc_cover
             `∀ p, Dom_ref ∧ 0 < lam → Dom_fresh`;
  os_prove / os_refute (when Python finds a wB point, and, revision 9, for every conservation / consistency unit)
             the fresh statement itself, or its negation, in normal form,
             with a proof the harness writes (witness.lit_proof); for a universal `Conserves D g` (revision 9
             follow-up) os_prove has one more fixed route, witness.conserves_proof: `exact conserves_of_telescoping
             Φ_ref (by intros; <EQ battery>)`, Φ_ref the reference's numerical flux (witness.telescoping_flux), so a
             conservation statement without the lam range can be proved for every lam. There is no os_refute route
             for a Conserves: a false one stays LC-UNDECIDED (LC-FALSE cannot arise for conservation);
  incA_σ, incB_σ, eqA_σ (v3b) for a reference with k ≥ 2 parameters, for every non-identity permutation σ of the
             fresh parameters (k = 2: 1, k = 3: 5): exactly the incA / incB / eqA text with fresh parameter i renamed
             to the reference's parameter σ[i] instead of i (positionally), same batteries, same batch. Planned for
             every such unit whose plan states incA / incB / eqA (same polarity and quantifier, alignment, the fresh
             statement has all k parameters: not padded or pinned), whatever its base outcome; used only when the
             base outcome is MISMATCH. Parameters are otherwise matched by position (structure.fit_params).
  perm_σ     (v3c) for the same σ: `NF_typed ↔ NF_σ`, NF_typed the text fbt proves F equivalent to (fnf's text when
             the two coincide) and NF_σ the same typed normal form of F's split with parameter i renamed to the
             reference's σ[i] (the split incA_σ / incB_σ / eqA_σ restate), so that those three are checked to be
             about F. Both are `∀ params, (Dom) → L` / `∃ params, (Dom) ∧ L`, differing only in the order of the
             parameter binders. Fixed proof (structure.perm_proof; σ, k and the quantifier only, the same for every
             unit): `first | exact <term> | (constructor <;> intro h <;> aesop)`, the term written from σ
             (∀: ⟨fun h x0 .. hd => h xσ[0] .. hd, fun h x0 .. hd => h xσ⁻¹[0] .. hd⟩; ∃: anonymous-constructor
             destructuring and rebuilding, ⟨fun ⟨x0, .., hd⟩ => ⟨xσ⁻¹[0], .., hd⟩, fun ⟨x0, .., hd⟩ => ⟨xσ[0], ..,
             hd⟩⟩). A σ whose alignment fails states none of the four.
Labels, in this order (the base outcome):
  ELAB_FAIL; STRUCTURE_DIFFERS when the split or the parameters fail (no normal form);
  HARNESS_ERROR      rnf not proved (the reference is not shown equal to its normal form);
  STRUCTURE_DIFFERS  fnf not proved (reason "normal form"), or fbt not proved (reason "binder types");
  STRUCTURE_DIFFERS  the alignment fails (v4: also when the literal signs differ; v3c gave MISMATCH polarity there);
  MISMATCH direction `polarity` (the literal is B in one statement and ¬ B in the other, the bodies aligned) when
                     its certificate is proved (v4, OPEN 36): pol_dom and pol_eq, else UNDECIDED (to the reads);
  MISMATCH direction `quantifier` (fresh ∃, reference ∀) when wQ is accepted, else UNDECIDED (to the reads);
  HARNESS_ERROR      an inclusion or eqA proved and a witness against it accepted;
  MATCH              incA, incB and eqA proved;
  POLE-ONLY          pole unit: pole_incA, pole_incB, pole_eq proved, at least one witness, every witness at lam = 0;
  LC-PROVED / LC-FALSE / LC-UNDECIDED  (revision 9; was LAM-CONVENTION, which old records keep) conservation /
                     consistency unit: lc_incA, lc_incB, lc_eq, lc_cover proved, and os_prove (always planned for
                     these units) proved / os_refute proved (the record keeps its point, `lc_witness`) / neither (to
                     the located reads); both: HARNESS_ERROR;
  OS-PROVED / OS-FALSE / OS-UNDECIDED  (OVERSTRONG) incA and eqA proved (for a pole unit, with lam ≠ 0) and a wB
                     witness accepted: the fresh statement is strictly stronger; os_prove accepted / os_refute
                     accepted / neither (both: HARNESS_ERROR);
  MISMATCH           a wA or wT witness accepted (for a pole unit, at lam ≠ 0): direction `weaker` when only wA
                     witnesses and eqA proved, else `incomparable`;
  UNDECIDED          anything else; goes straight to the located reads (no read-back step). A witness found by
                     Python only is listed, never counted.
Then the BINDER-ORDER guard (v3b; v3c adds perm_σ), checked only after the base outcome is MISMATCH (any
direction): a MISMATCH unit is BINDER-ORDER if some non-identity permutation σ of the fresh parameters makes perm_σ
(the normal form is equivalent to its σ-permuted form), incA_σ, incB_σ and eqA_σ hold in Lean (all four proved, for
the same σ). The record keeps `binder_order: {"perm": σ (the first in lexicographic order), "fresh_to_ref",
"proved": every such σ, "base": the MISMATCH outcome and direction}`. A MISMATCH unit where some σ proves incA_σ,
incB_σ and eqA_σ but not perm_σ (and no σ proves all four) stays MISMATCH, with `binder_order_blocked` ({"sigmas",
"detail"}). BINDER-ORDER is reported apart and is not a MISMATCH; no other label is ever changed by the guard (a
polarity or quantifier MISMATCH has no incA / incB / eqA, so it cannot become BINDER-ORDER). Every unit record has
`params` ({"fresh": names as written, "fresh_types": written type or null, "ref": the reference's names}; absent if
the split failed) and, when planned, `perm` ({"<σ as a JSON list>": {"perm": bool, "incA": bool, "incB": bool,
"eqA": bool}}, every σ tried, whatever the outcome; a σ whose alignment fails is recorded all false with
`not_stated`), else, for k ≥ 2, `perm_note` (why not planned).
Not covered: a reordering of binders inside the body (e.g. `∀ q w`), and parameters of different counts.

Revision 9, normalizers (normalize.py). Before the plan, N1 (scalar state -> `Fin 1 → ℝ`, in Conserves by form, and
the consistency state binder picked by normalize.state_binder) and then N2 (a leading `∀ nu` -> `∀ lam`, nu := a*lam,
a from the unit's spec) rewrite the fresh text F. For every unit where one rewrote it, the batch also holds the
certificates `n1_u<i>`: `F ↔ N1(F)` and `n2_u<i>`: `N1(F) ↔ N2(N1(F))` (normalize.N1_TAC / n2_tac, with the
preamble lemmas normalize.LEMMAS), and the plan of the rewritten text under the tag `u<i>n`, beside the raw plan
`u<i>`. The rewritten plan decides the unit only if every certificate is proved; otherwise the raw plan does, exactly
as it would with no normalizer (so a rewrite can change the route a unit takes, never give a label on an uncertified
text). Each unit record has `normalized` ({"N1", "N2": rewrote, "certified": all certificates proved (null: no
rewrite), "fallback": rewrote but not certified}), and, where a rule rewrote, `normalized_text`, `certificates`
and `normalized_a`; `normalize_notes` says why a rule that might have applied did not. The output's `normalizer`
lists the escapes (no rewrite, outcome STRUCTURE_DIFFERS) and the uncertified units.
The wall-clock limit of the batch is a crash guard: if it is hit the run fails (exit 2) and nothing is written.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import leanrun  # noqa: E402
import leanterm as T  # noqa: E402
import normalize as NZ  # noqa: E402
import structure as S  # noqa: E402
import witness as W  # noqa: E402

DATA = HERE.parents[1] / "fresh-writer" / "harness" / "data"   # the frozen fresh-writer/ tree's data, read only
LAM = "lam"
NE0 = ("bin", "≠", ("id", LAM), ("num", "0"))
POS = ("bin", "<", ("num", "0"), ("id", LAM))
LAMCONV_CHECKS = ("conservation", "consistency")


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def binder(names: list[str]) -> str:
    return f"∀ ({' '.join(names)} : ℝ), " if names else ""


def divides_by_lam(text: str) -> bool:
    import store_units as SU
    return SU.B.divides_by_lam(text)


def eligibility(ref: dict) -> dict:
    """Which special labels a unit can get: decided by its reference (its source text divides by lam; its check),
    the label itself only by the proofs."""
    return {"pole": divides_by_lam(ref.get("source_statement") or ref["statement"]),
            "lamconv": ref["lean_check"] in LAMCONV_CHECKS}


def _inc(name, names, a, b):
    return (name, f"{binder(names)}({T.pr(T.conj(a))}) → ({T.pr(T.conj(b))})", "\n".join(S.inc_proof(names)))


def _eq(name, names, dom, fb, rb):
    return (name, f"{binder(names)}({T.pr(T.conj(dom))}) → (({T.pr(fb)}) ↔ ({T.pr(rb)}))",
            "\n".join(S.body_iff_proof(names, len(dom), fb, rb)))


def lit(neg: bool, body) -> str:
    return f"¬ ({T.pr(body)})" if neg else f"({T.pr(body)})"


def plan(i: int, fresh: str, ref: dict, elig: dict | None = None, tag: str | None = None) -> dict:
    """The obligations of one unit and what each one means (tag: the name stem of its obligations, `u<i>` unless
    given; the normalized plan of revision 9 uses `u<i>n`)."""
    elig = elig or eligibility(ref)
    tag = tag or f"u{i:03d}"
    p = {"elab": f"elab_{tag}", "items": [(f"elab_{tag}", f"({fresh}) → ({fresh})", "intro h\nexact h")],
         "structure": None, "step2": None, "witnesses": [], "python_only": None, "ob": {}, "fresh": fresh, "nf": {}}
    try:
        rs = S.split(ref["statement"])
        f0 = S.split_against(fresh, rs)
        p["params"] = params_record(f0, rs)
        if len(rs.names) >= 2:
            p["perm_note"] = PERM_NOT_PLANNED
        fs = S.fit_params(f0, rs, pin=W.pin_point)
    except (T.ParseError, S.StructureError) as ex:
        p["structure"] = f"{type(ex).__name__}: {ex}"
        return p
    fq, rq = fs.quant or rq_of(rs), rq_of(rs)
    try:
        leaves = S.align(fs.body, rs.body)
        S.body_iff_proof(rs.names, len(rs.hyps), fs.body, rs.body)
        typed_body, struct_err = S.annotate(fs.body, rs.body), None
    except (T.ParseError, S.StructureError) as ex:
        leaves, typed_body, struct_err = None, fs.body, f"{type(ex).__name__}: {ex}"
    nf_items(p, tag, fresh, ref["statement"], fs, rs, typed_body)
    if struct_err:                         # (v4) also when the literal signs differ: no certificate, to the reads
        p["structure"] = struct_err + (POLARITY_UNALIGNED if fs.neg != rs.neg else "")
        return p
    fs = replace(fs, body=typed_body)      # every obligation restates the normal form `fbt` shows equal to F
    if fs.neg != rs.neg:
        polarity_items(p, tag, fs, rs, leaves, elig["pole"] and LAM in rs.names)
        return p
    if fq == "exists" and rq == "forall":
        p["step2"] = ("quantifier", "the fresh statement is existential, the reference universal")
        pair = W.quantifier_pair(rs.names, rs.hyps, S.align(rs.body, rs.body, keep=True))
        if pair:
            name = f"wQ_{tag}"
            p["items"].append(W.conj_obligation(name, pair["conjuncts"]))
            p["witnesses"].append({"name": name, "on": "quantifier", "role": "Q",
                                   "points": [_pt(x) for x in pair["points"]], "state": pair["state"],
                                   "leaf": pair["leaf"], "ref_values": pair["values"]})
        return p
    names, hf, hr = rs.names, fs.hyps, rs.hyps
    p.update({"neg": rs.neg, "quant": rq, "fresh_quant": fq, "leaves_differ": len(leaves),
              "pinned": {k: str(v) for k, v in fs.pinned.items()}, "padded": fs.padded,
              "pole": elig["pole"] and LAM in names, "lamconv": elig["lamconv"] and LAM in names, "mixed": False})

    def add(key, item):
        p["ob"][key] = item[0]
        p["items"].append(item)

    def overstrong_items():
        if "os_prove" in p["ob"] or "os_refute" in p["ob"] or p.get("os_planned"):
            return
        p["os_planned"] = True
        prove = W.lit_proof(names, hf, fs.body, fs.neg, fq)
        if prove is None and not fs.neg and fq == "forall":     # (rev 9 follow-up) a Conserves: telescoping
            prove = W.conserves_proof(names, hf, fs.body, rs.body)
        refute = W.lit_proof(names, hf, fs.body, not fs.neg, "exists" if fq == "forall" else "forall")
        if prove:
            add("os_prove", (f"os_prove_{tag}", prove["statement"], prove["proof"]))
            if prove.get("route"):
                p["os_prove_route"] = {"by": prove["route"], "phi": prove["phi"]}
        if refute:
            add("os_refute", (f"os_refute_{tag}", refute["statement"], refute["proof"]))
            if refute.get("point"):
                p["os_refute_point"] = _pt(refute["point"])

    if fq == "forall" and rq == "exists":          # PREREG-S section 7 step 2: F universal, R existential
        p["mixed"] = True
        pt = W.common_point(names, hf, hr, leaves)
        if pt is not None:
            p["mix_point"] = _pt(pt)
            add("mix_dom", W.conj_obligation(f"mix_dom_{tag}", [W.dom_text(hr, pt), W.dom_text(hf, pt)]))
            add("mix_eq", _eq(f"mix_eq_{tag}", names, [("bin", "=", ("id", n), T.num(v)) for n, v in pt.items()],
                              fs.body, rs.body))
            overstrong_items()
        return p
    A, B = (hr, hf) if rq == "forall" else (hf, hr)
    add("incA", _inc(f"incA_{tag}", names, A, B))
    add("incB", _inc(f"incB_{tag}", names, B, A))
    add("eqA", _eq(f"eqA_{tag}", names, A, fs.body, rs.body))
    if len(names) >= 2:
        perm_items(p, tag, f0, rs)
    for kind_, point in sorted(W.domain_witnesses(names, hf, hr).items()):
        in_ref = kind_.startswith("ref_only")
        role = ("A" if in_ref else "B") if rq == "forall" else ("B" if in_ref else "A")
        name = f"w{role}_{tag}_{kind_}"
        ins, outs = (hr, hf) if in_ref else (hf, hr)
        p["items"].append(W.domain_obligation(name, names, ins, outs, point))
        p["witnesses"].append({"name": name, "on": "domain", "kind": kind_, "role": role, "point": _pt(point)})
    if leaves:
        for suffix, nonzero in (("", False), ("_nonzero", True)) if p["pole"] else (("", False),):
            w = W.term_witness(names, A, leaves, nonzero=nonzero)
            if w and "python_only" in w:
                p["python_only"] = p["python_only"] or {**w["python_only"], "point": _pt(w["python_only"]["point"])}
            elif w and not any(x["role"] == "T" and x["point"] == _pt(w["point"]) for x in p["witnesses"]):
                name = f"wT_{tag}{suffix}"
                p["items"].append(W.conj_obligation(name, w["conjuncts"]))
                p["witnesses"].append({"name": name, "on": "term", "role": "T", "point": _pt(w["point"]),
                                       "state": w["state"], "leaf": w["leaf"], "fresh_value": w["fresh_value"],
                                       "ref_value": w["ref_value"]})
    if p["pole"]:
        add("pole_incA", _inc(f"pole_incA_{tag}", names, A + [NE0], B + [NE0]))
        add("pole_incB", _inc(f"pole_incB_{tag}", names, B + [NE0], A + [NE0]))
        add("pole_eq", _eq(f"pole_eq_{tag}", names, A + [NE0], fs.body, rs.body))
    if p["lamconv"]:
        add("lc_incA", _inc(f"lc_incA_{tag}", names, A + [POS], B + [POS]))
        add("lc_incB", _inc(f"lc_incB_{tag}", names, B + [POS], A + [POS]))
        add("lc_eq", _eq(f"lc_eq_{tag}", names, A + [POS], fs.body, rs.body))
        add("lc_cover", _inc(f"lc_cover_{tag}", names, hr + [POS], hf))
    if p["lamconv"] or any(w["role"] == "B" for w in p["witnesses"]):   # (rev 9) the LC split reads os_prove/refute
        overstrong_items()
    return p


POLARITY = "the literal is B in one statement and ¬ B in the other"
POLARITY_UNALIGNED = (" (the literal signs differ, but the bodies do not align: no polarity certificate can be "
                      "stated, so no MISMATCH polarity)")


def polarity_items(p: dict, tag: str, fs, rs, leaves: list, pole: bool) -> None:
    """(v4, OPEN 36) The polarity certificate, for aligned bodies whose literals differ in sign (B against ¬ B). The
    common-point pair of the mixed-quantifier route (`mix_dom`, `mix_eq`), with the same search
    (witness.common_point: a point of Dom_ref and Dom_fresh where every aligned leaf pair agrees at the probe states;
    for a pole unit every parameter nonzero, as the `_nonzero` term witness, R5):
      pol_dom  the point is in both domains, by norm_num (W.conj_obligation, like wT / wQ / mix_dom);
      pol_eq   `∀ params, (params = point) → (Body_fresh ↔ Body_ref)` by congruence from the aligned leaves and the EQ
               battery (structure.body_iff_proof, like eqA / mix_eq).
    Both proved: at that point of the reference's domain (and the fresh one's) one literal is ¬ B and the other B with
    B_fresh ↔ B_ref there, so the two literals have opposite truth values there, for every reading of the predicate:
    F does not say what R says at that point (the pointwise condition fails, as for a wT / wA witness). No point, or
    either not proved: UNDECIDED, to the located reads (equiv.base_outcome)."""
    p["step2"] = ("polarity", POLARITY)
    names, hf, hr = rs.names, fs.hyps, rs.hyps
    pt = W.common_point(names, hf, hr, leaves, nonzero=pole)
    if pt is None:
        p["pol_note"] = ("no point of both domains where the aligned terms agree at the probe states"
                         + (" (every parameter nonzero: pole unit)" if pole else ""))
        return
    p["pol_point"] = _pt(pt)
    for key, item in (("pol_dom", W.conj_obligation(f"pol_dom_{tag}", [W.dom_text(hr, pt), W.dom_text(hf, pt)])),
                      ("pol_eq", _eq(f"pol_eq_{tag}", names, [("bin", "=", ("id", n), T.num(v)) for n, v in pt.items()],
                                     fs.body, rs.body))):
        p["ob"][key] = item[0]
        p["items"].append(item)


PERM_NOT_PLANNED = ("not planned: the plan states no incA / incB / eqA for this unit (polarity, quantifier, mixed "
                    "quantifiers, a structure difference, or a failed fit)")


def params_record(f0, rs) -> dict:
    """The fresh parameters as written (names, written types; null: untyped) and the reference's names."""
    return {"fresh": f0.names, "fresh_types": [None if ty is None else T.pr(ty) for _, ty in f0.params],
            "ref": rs.names}


SIGMA_OBS = ("perm", "incA", "incB", "eqA")      # every one proved, for one σ: BINDER-ORDER (v3c)


def perm_items(p: dict, tag: str, f0, rs) -> None:
    """(v3b, v3c) BINDER-ORDER: for every non-identity permutation σ of the k ≥ 2 fresh parameters, incA_σ, incB_σ,
    eqA_σ: the incA / incB / eqA text with fresh parameter i renamed to the reference's parameter σ[i] (instead of
    i), the same batteries, in the same batch; and (v3c) perm_σ: `NF_typed ↔ NF_σ`, NF_typed the text `fbt` proves
    F equivalent to and NF_σ the same normal form of the σ-renamed split, so the σ obligations are checked to restate
    F, by the fixed proof `structure.perm_proof` (σ, k and the quantifier only). Planned whenever the unit's plan
    states incA / incB / eqA and the fresh statement has the reference's k parameters; used by `outcome` only when
    the base outcome is MISMATCH."""
    k = len(rs.names)
    if len(f0.params) != k:
        p["perm_note"] = "not planned: the fresh statement has fewer parameters than the reference (padded or pinned)"
        return
    p.pop("perm_note", None)
    p["perm"] = {}
    rq = rq_of(rs)
    for sigma in itertools.permutations(range(k)):
        if list(sigma) == list(range(k)):
            continue
        key = json.dumps(list(sigma))
        sfx = "p" + "".join(map(str, sigma))
        try:
            fsig = S._rename(f0, rs, f0.names, [rs.names[j] for j in sigma], list(rs.params))
            S.align(fsig.body, rs.body)
            S.body_iff_proof(rs.names, len(rs.hyps), fsig.body, rs.body)
            body = S.annotate(fsig.body, rs.body)
        except (T.ParseError, S.StructureError) as ex:
            p["perm"][key] = {"not_stated": f"{type(ex).__name__}: {ex}"}
            continue
        A, B = (rs.hyps, fsig.hyps) if rq == "forall" else (fsig.hyps, rs.hyps)
        nf_sigma = S.nf_text(replace(fsig, body=body), typed=True)
        obs = {}
        for ob, item in (("perm", (f"perm_{tag}_{sfx}", f"({p['fbt_text']}) ↔ ({nf_sigma})",
                                   S.perm_proof(list(sigma), fsig.quant or "forall"))),
                         ("incA", _inc(f"incA_{tag}_{sfx}", rs.names, A, B)),
                         ("incB", _inc(f"incB_{tag}_{sfx}", rs.names, B, A)),
                         ("eqA", _eq(f"eqA_{tag}_{sfx}", rs.names, A, body, rs.body))):
            obs[ob] = item[0]
            p["items"].append(item)
        p["perm"][key] = obs


def binder_order(p: dict, res: dict, out: dict) -> dict:
    """(v3b, v3c) The unit record with `params`, `perm` (every σ tried and Lean's answer for each obligation, whatever
    the outcome) and, if the base outcome is MISMATCH and some σ proves perm, incA, incB and eqA, the outcome
    BINDER-ORDER. A MISMATCH unit where some σ proves incA, incB and eqA but not perm stays MISMATCH and says so
    (`binder_order_blocked`)."""
    if "params" in p:
        out["params"] = p["params"]
    if "perm" not in p:
        if "perm_note" in p:
            out["perm_note"] = p["perm_note"]
        return out
    perm = {}
    for key, obs in p["perm"].items():
        perm[key] = ({o: False for o in SIGMA_OBS} | {"not_stated": obs["not_stated"]}
                     if "not_stated" in obs else {o: res[n] for o, n in obs.items()})
    out["perm"] = perm
    proved = [key for key, v in perm.items() if all(v[o] for o in SIGMA_OBS)]
    if out["outcome"] != "MISMATCH":
        return out
    blocked = [key for key, v in perm.items() if v["incA"] and v["incB"] and v["eqA"] and not v["perm"]]
    if blocked and not proved:
        out["binder_order_blocked"] = {
            "sigmas": [json.loads(x) for x in blocked],
            "detail": "incA_σ, incB_σ and eqA_σ proved but perm_σ (the normal form equivalent to its σ-permuted "
                      "form) not proved: not BINDER-ORDER, the unit stays MISMATCH"}
    if not proved:
        return out
    sigma = json.loads(proved[0])
    fresh, ref = p["params"]["fresh"], p["params"]["ref"]
    base = {"outcome": out.pop("outcome"), "direction": out.pop("direction", None)}
    return {**out, "outcome": "BINDER-ORDER",
            "binder_order": {"perm": sigma, "fresh_to_ref": {fresh[i]: ref[j] for i, j in enumerate(sigma)},
                             "proved": [json.loads(x) for x in proved], "base": base}}


def nf_items(p: dict, tag: str, fresh: str, ref_text: str, fs, rs, typed_body) -> None:
    """(d) `fnf`: F ↔ its normal form as the split produced it (the statement's own binder annotations);
    (e) `fbt`: F ↔ the normal form with every binder typed as the reference types it (parameters ℝ, untyped body
    binders given the aligned reference binder's type), so Lean's elaboration of F decides the binder types; the
    same theorem as fnf when the two texts are equal; `rnf`: R ↔ its normal form (the reference's split)."""
    own = S.nf_text(fs, typed=False)
    typed = S.nf_text(replace(fs, body=typed_body), typed=True)
    p["nf_text"] = own
    p["items"].append((f"fnf_{tag}", f"({fresh}) ↔ ({own})", S.NF_TAC))
    p["nf"]["fnf"] = f"fnf_{tag}"
    p["fbt_text"] = typed                 # the normal form `fbt` proves F equivalent to (fnf's when the two coincide)
    if typed != own:
        p["nf_typed_text"] = typed
        p["items"].append((f"fbt_{tag}", f"({fresh}) ↔ ({typed})", S.NF_TAC))
    p["nf"]["fbt"] = f"fbt_{tag}" if typed != own else f"fnf_{tag}"
    p["items"].append((f"rnf_{tag}", f"({ref_text}) ↔ ({S.nf_text(rs, typed=True)})", S.NF_TAC))
    p["nf"]["rnf"] = f"rnf_{tag}"


def nf_label(p: dict, res: dict) -> dict | None:
    """The label the normal-form obligations force, or None if all three are proved."""
    nf = {k: res[n] for k, n in p["nf"].items()}
    if not nf:
        return None
    if not nf["rnf"]:
        return {"outcome": "HARNESS_ERROR", "detail": "Lean did not prove the reference equivalent to its normal form"}
    if not nf["fnf"]:
        return {"outcome": "STRUCTURE_DIFFERS", "next": "located reads", "nf_failed": "fnf",
                "detail": "normal form: Lean did not prove the fresh text equivalent to the normal form the split "
                          "produced (F ↔ NF)", "nf_text": p["nf_text"]}
    if not nf["fbt"]:
        return {"outcome": "STRUCTURE_DIFFERS", "next": "located reads", "nf_failed": "fbt",
                "detail": "binder types: Lean's elaboration of the fresh text does not give the reference's binder "
                          "types (F ↔ NF with the reference's types not proved; F ↔ NF as written proved)",
                "nf_typed_text": p.get("nf_typed_text")}
    return None


def rq_of(rs) -> str:
    return rs.quant or "forall"


def _pt(point: dict) -> dict:
    return {k: str(v) for k, v in point.items()}


BOTH_OS = ("os_prove and os_refute both proved: the fresh statement and its negation are both theorems in this "
           "batch, an inconsistency of the pipeline (preamble or staged lemma), never a label")


def _route(p: dict) -> dict:
    """(rev 9 follow-up) How os_prove was written, when it is the Conserves telescoping route (else nothing)."""
    return {"os_prove_route": p["os_prove_route"]} if p.get("os_prove_route") else {}


def os_label(p: dict, ok: dict, accepted: set) -> dict:
    rec = p.get("raw", p["fresh"]) in accepted          # the store records the writer's own text, never N(F)
    if ok.get("os_prove") and ok.get("os_refute"):
        return {"outcome": "HARNESS_ERROR", "detail": BOTH_OS}
    if ok.get("os_prove") or (rec and not ok.get("os_refute")):
        return {"outcome": "OS-PROVED", "direction": "stronger",
                "os_proof": "Lean, in this batch" if ok.get("os_prove") else "the store's acceptance record (R4)",
                **(_route(p) if ok.get("os_prove") else {})}
    if ok.get("os_refute"):
        return {"outcome": "OS-FALSE", "direction": "stronger"}
    return {"outcome": "OS-UNDECIDED", "direction": "stronger", "next": "located reads"}


def lc_label(p: dict, ok: dict) -> dict:
    """(revision 9) The LAM-CONVENTION split, decided by Lean only (lc_incA, lc_incB, lc_eq, lc_cover proved): the
    fresh statement itself proved (os_prove): LC-PROVED, faithful; refuted (os_refute, at the point Python chose):
    LC-FALSE, an error, with its witness; neither: LC-UNDECIDED, to the located reads; both: HARNESS_ERROR."""
    if ok.get("os_prove") and ok.get("os_refute"):
        return {"outcome": "HARNESS_ERROR", "detail": BOTH_OS}
    if ok.get("os_prove"):
        return {"outcome": "LC-PROVED", **_route(p)}
    if ok.get("os_refute"):
        return {"outcome": "LC-FALSE", "lc_witness": p.get("os_refute_point")}
    return {"outcome": "LC-UNDECIDED", "next": "located reads",
            "detail": "os_prove not proved" + ("" if "os_prove" in p["ob"] else " (not stated: no harness proof)")
                      + ", os_refute not proved" + ("" if "os_refute" in p["ob"] else " (not stated: no point)")}


def outcome(p: dict, res: dict, accepted: set = frozenset()) -> dict:
    """The unit's label: the base outcome (the order in the module docstring), then the BINDER-ORDER guard."""
    return binder_order(p, res, base_outcome(p, res, accepted))


def base_outcome(p: dict, res: dict, accepted: set = frozenset()) -> dict:
    out = {"elab": res[p["elab"]]}
    if not out["elab"]:
        return {**out, "outcome": "ELAB_FAIL"}
    if p["structure"] and not p["nf"]:
        return {**out, "outcome": "STRUCTURE_DIFFERS", "detail": p["structure"], "next": "located reads"}
    if p["nf"]:
        out["normal_form"] = {k: res[n] for k, n in p["nf"].items()}
    lab = nf_label(p, res)
    if lab:
        return {**out, **lab}
    if p["structure"]:
        return {**out, "outcome": "STRUCTURE_DIFFERS", "detail": p["structure"], "next": "located reads"}
    if p["step2"] and p["step2"][0] == "polarity":     # (v4) only with its certificate (polarity_items)
        ok = {k: res[n] for k, n in p["ob"].items()}
        out["obligations"] = ok
        if "pol_point" in p:
            out["polarity_point"] = p["pol_point"]
            out["witnesses"] = [{"on": "polarity", "role": "P", "point": p["pol_point"], "lean": ok["pol_dom"]}]
        if ok.get("pol_dom") and ok.get("pol_eq"):
            return {**out, "outcome": "MISMATCH", "direction": "polarity",
                    "detail": f"{p['step2'][1]}; certificate: pol_dom (the point is in both domains) and pol_eq "
                              "(the bodies are equivalent there) proved in Lean"}
        why = p.get("pol_note") or ", ".join(f"{k} not proved" for k in ("pol_dom", "pol_eq") if not ok.get(k))
        return {**out, "outcome": "UNDECIDED", "next": "located reads",
                "detail": f"polarity: {p['step2'][1]}, no certificate ({why})"}
    if p["step2"]:                        # quantifier: a pair of Dom_ref points with different reference terms
        wits = [{**{k: v for k, v in w.items() if k != "name"}, "lean": res[w["name"]]} for w in p["witnesses"]]
        out["witnesses"] = wits
        if any(w["lean"] for w in wits):
            return {**out, "outcome": "MISMATCH", "direction": "quantifier", "detail": p["step2"][1]}
        why = "pair found, not accepted by Lean" if wits else "no pair of reference-domain points with different " \
                                                              "reference terms found"
        return {**out, "outcome": "UNDECIDED", "next": "located reads", "detail": f"quantifier: {why}"}
    ok = {k: res[n] for k, n in p["ob"].items()}
    out.update({"obligations": ok, "leaves_differ": p["leaves_differ"], "quantifier": p["quant"],
                "literal_negated": p["neg"], "eligible": {"pole": p["pole"], "lamconv": p["lamconv"]}})
    for k in ("pinned", "padded"):
        if p[k]:
            out[k] = p[k]
    g = ok.get
    if p["mixed"]:
        out["mix_point"] = p.get("mix_point")
        if g("mix_dom") and g("mix_eq"):
            return {**out, **os_label(p, ok, accepted)}
        return {**out, "outcome": "UNDECIDED", "next": "located reads"}
    wits = [{**w, "lean": res[w["name"]]} for w in p["witnesses"]]
    out["witnesses"] = [{k: v for k, v in w.items() if k != "name"} for w in wits]
    if p["python_only"]:
        out["python_only_witness"] = p["python_only"]
    good = [w for w in wits if w["lean"]]
    by = {r: [w for w in good if w["role"] == r] for r in "ABT"}
    if (g("incA") and by["A"]) or (g("incB") and by["B"]) or (g("eqA") and by["T"]):
        return {**out, "outcome": "HARNESS_ERROR"}
    if g("incA") and g("incB") and g("eqA"):
        return {**out, "outcome": "MATCH"}
    if p["pole"] and g("pole_incA") and g("pole_incB") and g("pole_eq") and good and \
            all(w["point"].get(LAM) == "0" for w in good):
        return {**out, "outcome": "POLE-ONLY"}
    if p["lamconv"] and g("lc_incA") and g("lc_incB") and g("lc_eq") and g("lc_cover"):
        return {**out, **lc_label(p, ok)}
    inc_a, inc_b, eq_a = g("incA"), g("incB"), g("eqA")
    if p["pole"]:              # R5: a difference at lam = 0 only is not an error of either statement
        good = [w for w in good if w["point"].get(LAM) != "0"]
        by = {r: [w for w in good if w["role"] == r] for r in "ABT"}
        inc_a, inc_b, eq_a = inc_a or g("pole_incA"), inc_b or g("pole_incB"), eq_a or g("pole_eq")
    if inc_a and eq_a and by["B"]:
        return {**out, **os_label(p, ok, accepted)}
    if by["T"]:
        return {**out, "outcome": "MISMATCH", "direction": "terms differ"}
    if by["A"] and by["B"]:
        return {**out, "outcome": "MISMATCH", "direction": "incomparable"}
    if by["A"]:
        return {**out, "outcome": "MISMATCH", "direction": "weaker" if inc_b else "weaker (converse not proved)"}
    return {**out, "outcome": "UNDECIDED", "next": "located reads"}


def accepted_texts() -> dict[str, set]:
    """{unit key: the statement texts the store records as accepted for it} (OS-PROVED by the record, R4)."""
    import store_units as SU
    out: dict[str, set] = {}
    for u in json.loads(SU.OUT.read_text())["units"]:
        if u["source"] == "store":
            out.setdefault(u["key"], set()).add(u["statement"])
    return out


class Specs:
    """{unit key: the unit's spec}, loaded once on first use (sign_cover.unit_specs, as the stager reads them)."""

    def __init__(self, preset: dict | None = None):
        self._by_uid = preset

    def __call__(self, key: str) -> dict | None:
        if self._by_uid is None:
            import store_units as SU
            refs = json.loads((DATA / "references.json").read_text())["references"]
            self._by_uid = SU.B.sign_cover().unit_specs({k.rsplit(" #", 1)[0] for k in refs})
        return self._by_uid.get(key.rsplit(" #", 1)[0])


def normalization(i: int, fresh: str, key: str, ref: dict, spec_of) -> dict:
    """(revision 9) N1 then N2 on the fresh text (normalize.py) and the Lean certificates of each rewrite:
    `F ↔ N1(F)` (`n1_u<i>`), `N1(F) ↔ N2(N1(F))` (`n2_u<i>`). N1's state clause lifts the binder
    `normalize.state_binder` picks (claim kind, reference template, form); N2's `a` comes from the unit's spec
    (spec_of), never from the fresh text. Returns {"text": the rewritten text (F if nothing applied), "N1", "N2":
    whether each rewrote, "items": the certificates, "notes": why a rule did not apply where it might have}."""
    out = {"text": fresh, "N1": False, "N2": False, "items": [], "notes": []}
    try:
        t = T.parse(fresh)
    except T.ParseError:
        return out
    tag = f"u{i:03d}"
    state, why = NZ.state_binder(fresh, ref)
    if why:
        out["notes"].append(why)
    try:
        t1, c1 = NZ.n1(t, state)
    except NZ.NormalizeError as ex:
        t1, c1 = t, 0
        out["notes"].append(f"N1 refused: {ex}")
    text1 = T.pr(t1) if c1 else fresh
    if c1:
        out["N1"] = True
        out["items"].append((f"n1_{tag}", f"({fresh}) ↔ ({text1})", NZ.N1_TAC))
    if NZ.leading_nu(t1):
        spec = spec_of(key)
        a, why = NZ.spec_a(spec) if spec is not None else (None, "no spec found for the unit")
        if a is None:
            out["notes"].append(f"N2 refused: {why}")
        else:
            try:
                t2, c2 = NZ.n2(t1, a)
            except NZ.NormalizeError as ex:
                t2, c2 = t1, 0
                out["notes"].append(f"N2 refused: {ex}")
            if c2:
                text2 = T.pr(t2)
                out["N2"], out["a"] = True, str(a)
                out["items"].append((f"n2_{tag}", f"({text1}) ↔ ({text2})", NZ.n2_tac(a)))
                text1 = text2
    out["text"] = text1
    return out


def normalized_record(norm: dict, res: dict) -> dict:
    """`normalized` of a unit record: which rule rewrote the text, whether every certificate was proved (null: no
    rewrite), whether the unit fell back to its raw text (a rewrite whose certificate was not proved)."""
    if not norm["items"]:
        return {"N1": False, "N2": False, "certified": None, "fallback": False}
    ok = all(res[name] for name, _, _ in norm["items"])
    return {"N1": norm["N1"], "N2": norm["N2"], "certified": ok, "fallback": not ok}


def decide_unit(k: str, st: dict, norm: dict, res: dict, accepted: set, plans: dict) -> dict:
    """The unit record. The rewritten text decides the unit only if every certificate is proved; otherwise the
    raw text F does, through exactly the plan an unnormalized unit gets (the invariant of revision 9)."""
    nrec = normalized_record(norm, res)
    use_norm = nrec["certified"] is True
    p = plans[(k, "norm")] if use_norm else plans[(k, "raw")]
    out = {"ref": st["ref"], **({"id": st["id"]} if "id" in st else {}), **outcome(p, res, accepted),
           "normalized": nrec}
    if norm["items"]:
        out["normalized_text"] = norm["text"]
        out["certificates"] = {name: res[name] for name, _, _ in norm["items"]}
        if norm.get("a"):
            out["normalized_a"] = norm["a"]
    if norm["notes"]:
        out["normalize_notes"] = norm["notes"]
    return out


def run(statements: dict, refs: dict, heartbeats: int, errors: Path | None = None, spec_of=None,
        normalizer=None) -> dict:
    """All units in one Lean batch. normalizer (tests only): replaces `normalization` (same signature)."""
    keys = sorted(statements)
    spec_of = spec_of or Specs()
    normalizer = normalizer or normalization
    plans, norms, items = {}, {}, []
    for i, k in enumerate(keys):
        ref = refs[statements[k]["ref"]]
        fresh = statements[k]["statement"]
        plans[(k, "raw")] = plan(i, fresh, ref)
        items += plans[(k, "raw")]["items"]
        norms[k] = normalizer(i, fresh, statements[k]["ref"], ref, spec_of)
        if norms[k]["items"]:
            np_ = plan(i, norms[k]["text"], ref, tag=f"u{i:03d}n")
            np_["raw"] = fresh
            plans[(k, "norm")] = np_
            items += norms[k]["items"] + np_["items"]
    stats: dict = {}
    res = leanrun.run(items, heartbeats=heartbeats, log=errors, stats=stats)
    acc = accepted_texts()
    units = {k: decide_unit(k, statements[k], norms[k], res, acc.get(statements[k]["ref"], set()), plans)
             for k in keys}
    counts = {}
    for u in units.values():
        counts[u["outcome"]] = counts.get(u["outcome"], 0) + 1
    return {"scoring": SCORING, "heartbeats": heartbeats, "obligations": len(items),
            "lean_files": stats["lean_files"], "counts": dict(sorted(counts.items())),
            "normalizer": normalizer_counts(units), "units": units}


SCORING = "per-direction v4, revision 9 (N1/N2, MINMAX_TAC, LC split; v4: polarity certificate)"


def normalizer_counts(units: dict) -> dict:
    """The two miss counters of revision 9: escapes (no normalizer rewrote the text and the outcome is
    STRUCTURE_DIFFERS) and uncertified (a normalizer rewrote it but a certificate was not proved: decided raw)."""
    def applied(u):
        n = u.get("normalized") or {}
        return bool(n.get("N1") or n.get("N2"))
    return {"applied": sum(applied(u) for u in units.values()),
            "certified": sum((u.get("normalized") or {}).get("certified") is True for u in units.values()),
            "escapes": sorted(k for k, u in units.items() if not applied(u) and u["outcome"] == "STRUCTURE_DIFFERS"),
            "uncertified": sorted(k for k, u in units.items() if (u.get("normalized") or {}).get("fallback"))}


def load_statements(path: Path, ids: Path | None, refs: dict) -> tuple[dict, list[str]]:
    raw = json.loads(path.read_text())
    m = json.loads(ids.read_text()) if ids else {}
    groups = m.get("duplicates") if isinstance(m.get("duplicates"), dict) else None
    out, bad = {}, []
    for uid, v in raw.items():
        if not isinstance(v, dict) or not isinstance(v.get("statement"), str):
            bad.append(f"{uid}: no statement string")
            continue
        if groups is not None:
            keys = groups.get(uid)
            if not keys:
                bad.append(f"{uid}: not in the stage manifest")
                continue
            for key in keys:
                if key not in refs:
                    bad.append(f"{uid}: no reference for {key}")
                else:
                    out[key] = {**v, "ref": key, "id": uid}
            continue
        key = m.get(uid, uid)
        if key not in refs:
            bad.append(f"{uid}: no reference")
        else:
            out[uid] = {**v, "ref": key}
    return out, bad


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--statements", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--ids", type=Path)
    ap.add_argument("--refs", type=Path, default=DATA / "references.json")
    ap.add_argument("--heartbeats", type=int, default=leanrun.HEARTBEATS)
    ap.add_argument("--errors", type=Path)
    a = ap.parse_args(argv)
    refs = json.loads(a.refs.read_text())["references"]
    statements, bad = load_statements(a.statements, a.ids, refs)
    for x in bad:
        print("skipped:", x)
    try:
        out = run(statements, refs, a.heartbeats, a.errors)
    except leanrun.BatchFailed as ex:
        print(f"FAILED RUN (the Lean batch did not finish; no verdicts): {ex}")
        return 2
    out["inputs"] = {"statements_sha256": sha256(a.statements.read_bytes()),
                     "refs_sha256": sha256(a.refs.read_bytes()), "skipped": bad}
    a.out.write_text(json.dumps(out, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"{len(out['units'])} units, {out['obligations']} obligations: {out['counts']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
