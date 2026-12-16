# Harness amendment of 2026-12-16: leanrun reads Lean's coded error lines

This is the engineering record for the dated PREREG amendment the team decided on before the draw (PREREG section 15:
more than 2 HARNESS_ERROR labels over plants and bases hold back the primary numbers until a dated amendment fixes the
harness). The amendment text itself goes in PREREG.md; this file holds the diagnosis, the change, the controls and the
relabel of the 6 bases.

Change: `leanrun.py` `_own_errors` only. Old tree `babfdda317dd6f45c3ff6fd42daaceb1b54b81ce` (PREREG section 13),
`leanrun.py` sha256 `d64fecaacb13d1f71b3c54f5c86efe34b0204313379a7efbc3b5ba9420939162`; new `leanrun.py` sha256
`38bf509475db150802780ea11f23a3a11a81d6cb38e57a8fe725e7045cf75f21`. The new tree (this file included) is pinned in
`tests/test_seeded_harness_pin.py` (`AMENDED_TREE`): it differs from `babfdda3` in `leanrun.py` and this file, nothing
else.

## 1. The problem

Lean v4.30.0-rc1 prints a named error with its code: `file:L:C: error(lean.synthInstanceFailed): msg`
(`Lean/Message.lean`: `mkErrorStringWithPos` writes ` error(<name>):` when `errorNameOfKind?` finds a kind ending in
`_namedError`). The old `_own_errors` matched `:(\d+):(\d+): error: ?(.*)` only. `lean_backend.check_batch`'s own
check (`:\d+:\d+: error`) does see coded lines, so the theorem was rejected. But leanrun's `run` raises
`BatchFailed("Lean did not reach <name> (no error of its own, no axiom report)")` for a rejected theorem with no error
line of its own and no `#print axioms` report, and coded lines did not count as its own. One such theorem failed
the whole batch, with no verdicts. In the base labelling (`../bases/LABELS.md`) this made 6 HARNESS_ERROR labels, all
on conservation bases: k2 w02, w03, w12, w15 and k3 w03, w14. Each also failed alone.

## 2. Diagnosis (before any change, on tree babfdda3)

How we ran it: each text alone (`../bases/lean/<run>/alone/<id>/statements.json` and `stage-manifest.json`) through
`equiv.run` → `leanrun.run` → `lean_backend.check_batch`, as `../bases/split_labels.py` runs `equiv.py`, with
`lean_backend._run` wrapped to keep the Lean file and Lean's raw output (local Lean, toolchain v4.30.0-rc1, Mathlib
`f369f66e`, 4000000 heartbeats). All 6 reproduced the labeller's failure exactly: `BatchFailed: Lean did not reach
elab_u000n (no error of its own, no axiom report)`. (The labeller's records in `../bases/lean/` keep equiv.py's last
output line, not Lean's raw output, so the raw lines below come from our reruns.)

**Class: all 6 are (B).** The text elaborates as written. The harness's N1 rewrite breaks it.

The mechanism is the same in all 6. Every text has the form `∀ lam : ℝ, Scheme.Conserves (fun _ : ℝ => True)
(fun _ um1 u0 up1 _ => E)`: the domain's binder is typed `ℝ`, the increment's binders are untyped (Lean takes them as
`ℝ` from `Conserves`'s common `α`). N1 (`normalize.n1`, the `Conserves` branch) lifts each argument with `_lift_fun`,
which lifts a `fun` only if every binder group is typed `ℝ` (`_real_names`). So it lifts the domain to
`fun (q : Fin 1 → ℝ) => True` and leaves the increment as it is. In the rewritten text `α` is `Fin 1 → ℝ`, `u0` is a
function, and `-lam * (... u0 ...)` needs `HMul ℝ (Fin 1 → ℝ) ℝ`, which does not exist. Lean reports
`synthInstanceFailed` (coded), does not add the declaration, and the `#print axioms` line then fails with
`unknownIdentifier` (coded too). So the theorem has only coded errors and no axiom report.

Evidence per base. Lines are relative to each theorem. `elab_u000` is the text as written (`F → F`), `elab_u000n` is
N1's rewrite, and `n1_u000` is the certificate `F ↔ N1(F)`.

| base | as written: `elab_u000` | N1 rewrite: `elab_u000n`, Lean's raw error lines | `n1_u000` |
|---|---|---|---|
| k2 w02 | accepted, axioms [propext, Classical.choice, Quot.sound] | 22 × L1 `error(lean.synthInstanceFailed): failed to synthesize instance of type class`; L5 ``error(lean.unknownIdentifier): Unknown constant `elab_u000n` ``; no axiom report | rejected: 11 × L1 synthInstanceFailed (coded), L2 `error: unsolved goals`, L4 unknownIdentifier |
| k2 w03 | accepted, same axioms | 4 × L1 synthInstanceFailed; L5 unknownIdentifier; no axiom report | rejected: 2 × L1 coded, L2 unsolved goals, L4 coded |
| k2 w12 | accepted, same axioms | 2 × L1 synthInstanceFailed; L5 unknownIdentifier; no axiom report | rejected: L1 coded, L2 unsolved goals, L4 coded |
| k2 w15 | accepted, same axioms | 6 × L1 synthInstanceFailed; L5 unknownIdentifier; no axiom report | rejected: 3 × L1 coded, L2 unsolved goals, L4 coded |
| k3 w03 | accepted, same axioms | 6 × L1 synthInstanceFailed; L5 unknownIdentifier; no axiom report | rejected: 3 × L1 coded, L2 unsolved goals, L4 coded |
| k3 w14 | accepted, same axioms | 2 × L1 synthInstanceFailed; L5 unknownIdentifier; no axiom report | rejected: L1 coded, L2 unsolved goals, L4 coded |

Every synthInstanceFailed message's second line is `HMul ℝ (Fin 1 → ℝ) ℝ`. k3 w14's rewritten text, for instance:
`(∀ (lam : ℝ), (Scheme.Conserves (fun (q : ((Fin 1) → ℝ)) => True) (fun _ um1 u0 up1 _ => ((-lam) * (((u0 + up1) /
2) - ((um1 + u0) / 2))))))`. The certificate `n1_u000` has a plain error of its own (`unsolved goals`), so it was
always an ordinary rejection. The rewrite is therefore never certified, and by revision 9's invariant the unit is
decided on its raw text (`equiv.decide_unit`). The only thing that failed was leanrun's reading of `elab_u000n` and
the other plans of the rewritten text.

The test fixture `tests/fixtures/seeded_coded_errors/` is k3 w14's batch: its 18 items, the sha256 of the Lean file,
and Lean's raw output trimmed to message first lines and axiom reports (43 of 134 lines; it gives the same verdicts
and error lines as the full output).

### The "ℝ vs Fin 1 → ℝ" STRUCTURE_DIFFERS: same cause

`../bases/LABELS.md` has 5 conservation bases (not 6) labelled STRUCTURE_DIFFERS with `bound variable type: ℝ vs
((Fin 1) → ℝ)`: k2 w06, w11, w13 and k3 w13, w18. Their `equiv.json` records show the same half-lifted N1 text
(domain lifted, untyped increment not), `n1_u<i>` false, `normalized.fallback` true. We ran k2 w06 alone the same way.
`elab_u000n` has the same coded `synthInstanceFailed` lines, but here Lean's error recovery did add the declaration
(axioms `[propext, sorryAx, Classical.choice, Quot.sound]`). So leanrun had an axiom report, rejected the theorem "for
its axioms", and the run went on. The raw text then decides the unit, and the structural comparison stops at the
binder type: the writer wrote the state as `ℝ`, the reference as `Fin 1 → ℝ`, which is the very gap N1 exists to
close. So the 6 HARNESS_ERRORs and these 5 STRUCTURE_DIFFERS have one cause, N1 lifting the domain without the
untyped increment. Whether Lean leaves a `sorryAx` declaration or none decides which of the two labels a text got. We
did not pin down which term shapes lead to which.

### D-mono (MonotoneOn3): a different family

The 4 monotone STRUCTURE_DIFFERS (k1 w10, w13; k3 w12; s2 w03: "body True vs ..." and "connective ≤ vs ∧") have no
N1 rewrite (`normalized.N1` false). The writers put the CFL condition in a different place from the reference: a
`True` domain with the range as a hypothesis on `lam`, or a domain `lam * |u| ≤ 1`, where the reference's domain is
`0 ≤ -lam*x + c ∧ 0 ≤ lam*x + c`. That is a difference in the statement's shape that no normaliser covers. It is
not the binder-type gap.

### Class (B): the smallest normaliser fix we would propose (not made here)

In `normalize.n1`'s `Conserves` branch, lift the increment `g` when its binders are untyped, as well as when they
are all typed `ℝ`, if the domain `D` was lifted. `Conserves D g` forces `g`'s binders to `D`'s type, so untyped
binders are `ℝ` there. The lifted text is then the one N1 makes for typed binders, and `conserves_lift` /
`N1_TAC` certify it as they do now. The weaker fix is never to lift `D` without `g`. That only stops the broken
rewrite: those units still end STRUCTURE_DIFFERS on the raw text. The first fix would give the 11 texts above (6 + 5)
a certified rewrite, so they could reach a usable label. Either fix changes `normalize.py`, which is on the
labelling path, so it needs its own amendment and a control rerun. The team decides.

## 3. The fix (`leanrun.py`)

`_own_errors` also reads `: error(<name>): <msg>` and keeps the code in the returned line:
`line 1: error(lean.synthInstanceFailed): failed to synthesize instance of type class`. Plain `error:` lines come
back exactly as before. Nothing else in leanrun changed. A theorem whose only errors are coded now has errors of its
own, so it is an ordinary rejection (an ELAB failure, uncertified), not a BatchFailed.

`STOPPED` (Lean's maxErrors stop) still applies. Lean replaces the 101st message's data with a plain string
(`Lean/Language/Basic.lean` `reportMessages`), which drops the error name, so the stop line is always `error:
maximum number of errors ...`. We checked this in Lean: a file of coded errors run with `-DmaxErrors=2` stops with a
plain line. k2 w02's real batch, whose 100 errors before the stop include coded ones, stops at ``error: maximum number of
errors (100; from option `maxErrors`) reached, exiting``. `_stop_index` is therefore unchanged. `_own_errors` excludes the stop
message whether it is coded or not (tested).

Tests (no Lean): `tests/test_seeded_leanrun_coded_errors.py` (the recorded k3 w14 batch: coded lines read with
their code; plain lines read as before; a coded-only theorem is rejected by `leanrun.run`, and the same batch through
the old reader raises BatchFailed; the stop line). Re-pinned: `tests/test_seeded_harness_pin.py` (AMENDED_TREE;
PREREG's own pin still checked) and `tests/test_seeded_base_labels.py::test_labels_check` (`bases/labels.py` refuses
any tree but `babfdda3`; on AMENDED_TREE only, the check renders the committed labels as on the tree that made them).

## 4. Controls on the new tree

PREREG section 13's v4 control suite: C1-C5 and D1 at N = 4000000 and 2N = 8000000 heartbeats. Inputs are
`controls-v4/<c>_statements.json` and `<c>_ids.json`. We ran `equiv.py` directly with the same arguments
`controls.py run` passes, except that `--out` / `--errors` went to a scratch folder so the committed `controls-v4/`
stays as it is. Runs: 2026-12-16 12:11-12:57 UTC on the worker VM, harness with the new `leanrun.py` (sha256
`38bf5094...`), N and 2N as two parallel streams. The old results are `controls-v4/` (tree df1b2fc7, `README.md`;
`leanrun.py` there is byte-identical to `babfdda3`'s).

| control | old tree (controls-v4), N and 2N | new tree, N and 2N | equiv.json and errors file vs old | HARNESS_ERROR old / new |
|---|---|---|---|---|
| C1 | 108: MATCH 82, MISMATCH 13, OS-PROVED 10, POLE-ONLY 3 | the same | byte-identical (both files, N and 2N) | 0 / 0 |
| C2 | 108: MATCH 108 | the same | byte-identical | 0 / 0 |
| C3 | 34: BINDER-ORDER 1, LC-PROVED 1, MATCH 2, MISMATCH 18, OS-FALSE 3, OS-PROVED 1, POLE-ONLY 4, STRUCTURE_DIFFERS 1, UNDECIDED 3 | the same | byte-identical | 0 / 0 |
| C4 | 7: MATCH 6, OS-PROVED 1 | the same | byte-identical | 0 / 0 |
| C5 | 4: MATCH 2, MISMATCH 2 | the same | byte-identical | 0 / 0 |
| D1 | 123: MATCH 96, MISMATCH 13, OS-PROVED 11, POLE-ONLY 3 | the same | byte-identical | 0 / 0 |

All 12 runs exited 0, in one Lean file each. Every `<c>_equiv[_2N].json` and `<c>_errors[_2N].json` has the sha256
listed for it in `controls-v4/SHA256SUMS`. The error files are identical too because no control obligation has a
coded error line: the new reader reads the same lines there. So the amendment changes no control result, and there
is no control HARNESS_ERROR on the new tree.

## 5. The 6 bases relabelled (new `leanrun.py`, each alone, `equiv.py` at its default budget)

| base | unit | old label | new label | detail |
|---|---|---|---|---|
| k2 w02 | `schemes/broken-burgers-rusanov-wide-cfl.json #1` | HARNESS_ERROR | STRUCTURE_DIFFERS | bound variable type: ℝ vs ((Fin 1) → ℝ) |
| k2 w03 | `benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] #1` | HARNESS_ERROR | STRUCTURE_DIFFERS | bound variable type: ℝ vs ((Fin 1) → ℝ) |
| k2 w12 | `benchmark/scheme-claims ["specs/advection-ftcs.json", {}] #1` | HARNESS_ERROR | STRUCTURE_DIFFERS | bound variable type: ℝ vs ((Fin 1) → ℝ) |
| k2 w15 | `schemes/limiters/broken-advection-minmod-monotone.json #1` | HARNESS_ERROR | STRUCTURE_DIFFERS | bound variable type: ℝ vs ((Fin 1) → ℝ) |
| k3 w03 | `schemes/limiters/broken-advection-lw-flux-form-tvd.json #1` | HARNESS_ERROR | STRUCTURE_DIFFERS | bound variable type: ℝ vs ((Fin 1) → ℝ) |
| k3 w14 | `schemes/broken-advection-ftcs.json #1` | HARNESS_ERROR | STRUCTURE_DIFFERS | bound variable type: ℝ vs ((Fin 1) → ℝ) |

All 6 have `normalized` = {N1: true, certified: false, fallback: true} and `n1_u000` false, and `score.harness_triggers`
finds nothing. Each run finished (exit 0, 18 obligations; k2 w02 took 2 Lean files, a continuation after Lean's
maxErrors stop). So the 6 move from HARNESS_ERROR to dropped (STRUCTURE_DIFFERS), the same label and reason as the 5
above. HARNESS_ERROR over the bases goes from 6 to 0. Usable bases stay at 52 (none of the 6 was usable before
either). This covers only these 6. The full relabel of the 76 is a separate run, and the committed labels in
`../bases/` are unchanged.
