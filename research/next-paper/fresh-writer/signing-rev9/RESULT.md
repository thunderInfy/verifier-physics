# P2 arm S revision 9, harness side: pin, controls, pilot-1 rescore

The harness changes of revision 9 (N1/N2 normalizers with per-unit Lean certificates, MINMAX_TAC, the
LAM-CONVENTION split, the stager's `common/functions.md`, and two tools), the control rerun at the new pin, and pilot
1 rescored. `PREREG-S.md`, `SCORING.md`, the prompts and `schema.md` are not edited here. Commits are named by what
they contain, never by id (ids change on rebase); everything below is pinned by tree sha or sha256.

## The pin

Harness tree (`git rev-parse <commit>:research/next-paper/fresh-writer/harness`) after the five revision 9 commits
(A1 normalizers, A2 MINMAX_TAC, A3 LC split, A3b tools, A3c stager): **`5abe8f585cdad7d1f52cf5ac0ee9663263218c7c`**
(revision 8's was `c1b16b5100b1cbe82cbcf8f73dd29daa163f1af9`). The same tree before and after the commit that adds
this folder and the pilot rescore outputs (checked with `git rev-parse` on both sides; `controls/COMPARE.md` records
it too: no uncommitted change under `harness/` when it was written).

| file | sha256 |
|---|---|
| `harness/normalize.py` | `748142edbf5fc8af4d47b828f4da580656e1451b198cf93753b709d8d03a4ef5` |
| `harness/structure.py` | `d97f66d07dc49c3f8b5d674b2ce3c3bf96a5f9838dc2a4be78f900337fdb6fe6` |
| `harness/leanrun.py` | `d64fecaacb13d1f71b3c54f5c86efe34b0204313379a7efbc3b5ba9420939162` |
| `harness/equiv.py` | `ec492f96b33e5366bf65f607214092de0d095729f3a9cd2eab780f5140697732` |
| `harness/score.py` | `1e57cb96acfbdf4b9651fd9cc605c44fac776389f8bbd39fc8cb1fc4a8c2b6c6` |
| `harness/stage_writer.py` | `3366c77c50f0aefc5cbfdc7f75a5b745206485db0e81bd234688abd9de3a0a03` |
| `harness/referee_bundles.py` (LC labels added to the bundle scan's label tokens) | `e1db35844bea727d002a58c06d20199ea3c9e378594bf856bbde145c7509f032` |
| `harness/test_normalize.py` | `4a3dd9d2b524b32015a914a2e828b0ef237d1e7b2592d8ab3f8b9a5167b018cd` |
| `harness/test_minmax.py` | `de9c960adda515a929cb19f6e1b885c571864f8718d34032a8d6c86586deb23f` |
| `harness/test_harness.py` | `4317bf815df31eaa4362a8175c43534a6e063464734a9ca22ccedc0557d1fb20` |
| `harness/test_scoring.py` | `b8393e4328ed245fcca3ff646592eaa2b97efbd39e0b558548cdbfd38e5208c6` |
| `tools/unit_keys.py` (changed: section 15 pins `e07ace0f...`, so that row needs the new value) | `f8a052e4796f584623f44295dd5c3279d693004b13f8fe40bef6726220c13bfa` |
| `tools/select_pilot2.py` (new; the second-pilot selector) | `e2d622011bb5d9da46808bb8ef496f6fb9f0af98fae9986f92fbec12a1c84184` |
| `select_pilot.py` (unchanged, section 15's value) | `822f314474a034ff663e6f52d14ee4fa76d5a0e1aa4cc08ce1711286283880bd` |
| `tests/test_fresh_writer_tools.py` (new) | `e6499994cdb4cb875eaf3f180601eabd57dde891dfa05942375d48c93da877be` |
| `tests/test_fresh_writer_diag.py` (unchanged; it tests the frozen diagnostic copy) | `c99d2e6426f37ef67302b62974e1c6d5d0e3798ee4f2d230ce9459ecddf55407` |

The diagnostic's normalizer tests were ported (copied and adapted to the harness copy) into
`harness/test_normalize.py`; `tests/test_fresh_writer_diag.py` was kept, not moved, because `DIAGNOSTIC.md`'s
"How to rerun" runs it against the frozen `runs/pilot/diagnostic/normalize.py`.

## What changed in the harness

- **N1 / N2** (`normalize.py`, used by `equiv.run`). N1's Conserves clause keys on form (1-ary ℝ domain, 5-ary ℝ
  increment). Its state clause keys on the claim kind (consistency), the reference template (its body binds one
  `q : Fin 1 → ℝ`) and the form of the fresh statement (exactly one real `: ℝ` binder left once the reference's used
  parameters, and `nu`, are named); the fresh parameters are told apart by the reference's parameter names, never
  by the writer's name for the state (tested with the state renamed `s`, `x`; w07's entropy statement, whose
  reference keeps `uL`, `uR` as parameters, is untouched). N2 keys on a leading binder named `nu`; `a` comes from
  the unit's spec (`sign_cover.unit_specs`), never from the fresh text; refused (no rewrite, a note) if `params.a` is
  absent, 0 or not a literal rational. For each rewrite the batch holds `n1_u<i>`: `F ↔ N1(F)` and `n2_u<i>`:
  `N1(F) ↔ N2(N1(F))`, proved by fixed tactics over three preamble lemmas (`conserves_lift`, `fin1_state_unlift`,
  `courant_rescale`), and the rewritten text's plan under the tag `u<i>n` beside the raw plan `u<i>`.
- **The invariant**: the rewritten plan decides a unit only if every certificate is proved; otherwise the raw plan
  does, exactly as with no normalizer. Tested with a deliberately wrong normalizer (drops the hypothesis `0 ≤ nu`):
  with simulated Lean answers (the rewritten plan would say MATCH, the certificate fails: the label is the raw
  one), and in Lean (`test_fallback_in_lean`: the certificate is not proved and the label and obligations equal a
  run with no normalizer; passed, 59 s).
- **MINMAX_TAC** (`structure.py`; `abs_min`, `abs_max` in the preamble that `leanrun.py` builds; nothing under
  `lean/PhysVerify/` touched). Placement, in the brief's order: (1) appended at the end of `EQ`: the pilot's w03
  `eqA` (its N2-normalized text, as the harness now plans it) still failed at N, by a heartbeat timeout inside an
  earlier alternative's `simp` (534 s); w01's `eqA` and w05's `eqA`, `lc_eq` closed. (2) gated to the front: **used**.
  `EQ_SQRT = first | (MINMAX_TAC) | <the v3c battery>` for a leaf equation whose reference side prints `Real.sqrt`
  (decided in Python when the proof text is written, `structure.eq_for`); every other leaf keeps `EQ` (the v3c
  battery, then MINMAX_TAC last). All four closed at N in 24 s. The gate is per leaf (the reference term of that
  equation), a little narrower than "the reference text contains Real.sqrt", so leaves without a square root never
  pay for it. Every control label is unchanged (below).
- **The LC split** (`equiv.lc_label`, `score.py`): os_prove / os_refute are planned for every conservation /
  consistency unit; LC-PROVED (faithful), LC-FALSE (an error, `lc_witness` keeps the refuting point), LC-UNDECIDED
  (routed, counted in stop rule (d)); both proved: HARNESS_ERROR. `score.py` gives LC-PROVED and LC-FALSE their own
  rows and counts (writer table, referee false-alarm row, caught-by-prover list), the sensitivity without the LC rows,
  `lc_share_over_third`, whether every LC-FALSE witness has lam <= 0, and the two normalizer miss counters (escapes,
  uncertified). Synthetic-record tests cover each path, including exactly 1/3 (not over) and 1/2 (over).
- Output scoring string: `per-direction v3c, revision 9 (N1/N2, MINMAX_TAC, LC split)`.

## A3c: the staged definition of minmod

`harness/stage_writer.py` stages one more common file, `common/functions.md`: `docs/spec-format.md:234-238` (the
function table rows of `abs`, `min`/`max`, `minmod`) and `physverify/expr.py:151-155` (`piecewise`'s docstring:
"minmod(a, b) = max(0, min(a, b)) + min(0, max(a, b)) (the argument of smaller magnitude if a and b have the same
sign, else 0)"), quoted with file:line by the same excerpt builder as the other excerpts; the stager refuses if the
quoted lines no longer hold the definitions. sha256 of the staged file:
`a3bfcff7505230a9f4f9479fd6daffa76f89650d23d84d83a2098b9ff341daec`.

Dry staging of the pilot-1 keys (`tools/unit_keys.py pilot-units.txt`, then the stager twice into fresh folders
under `/tmp`, default seed; deleted afterwards):

| | revision 8 (`signing/STAGING.md`) | revision 9, run A | revision 9, run B |
|---|---|---|---|
| stage manifest sha256 | `06c5a7d8e9b9412fba1b1f390db07e78c94b70ed07d98c0110a9129f63cb1da7` | `06c5a7d8e9b9412fba1b1f390db07e78c94b70ed07d98c0110a9129f63cb1da7` | the same |
| staged-tree digest | `712705b5ae329e5e359bf365d0da0e073d305c1eb8d014c5c33ef9e6e6dfe7eb` | `e5983fb69729b04721b4d5387badb3c67722e1e3a50df494d16d74cbab6a2025` | the same |
| staged files | 15 | 16 | 16 |
| staged `schema.md` sha256 | `37d3d04d...08586` | `37d3d04db7d1ae46f3cec9384c7b000339f0504f043febc633142dee52a08586` | the same |
| `input_sha256` = `population.txt` column | 10 of 10 | 10 of 10 | 10 of 10 |

What changed and why: the manifest is unchanged (it lists ids, groups and per-unit input hashes, and the input hash
covers the spec bytes and the task line, not common files). The tree digest changes only by the one added file: the
digest of the revision 9 tree without `common/functions.md` is `712705b5...`, revision 8's value. The two runs were
byte-identical (`cmp` of the manifests, `diff -r` of the trees). The controls are not staged (equiv.py reads their
committed statements), so this dry run is the only restaging.

## Control rerun (C1-C5, D1 at N and 2N)

`controls/COMPARE.md` (generated by `compare.py --tree 5abe8f58...`; `controls/changes.json`, `controls/SHA256SUMS`).
Runs by `run_controls.sh` (equiv.py on the committed `harness/controls-v3c/<c>_statements.json` and `<c>_ids.json`).

| control | agree / expected N, 2N | changes vs v3c N / 2N | HARNESS_ERROR | perm_σ proved N, 2N | rewritten (certified) | escapes | uncertified |
|---|---|---|---|---|---|---|---|
| C1 | 108/108, 108/108 | 0 / 0 | 0 | 15/15, 15/15 | 0 | 0 | 0 |
| C2 | 108/108, 108/108 | 0 / 0 | 0 | 15/15, 15/15 | 0 | 0 | 0 |
| C3 | 34/34, 34/34 | 1 / 1 (rename) | 0 | 17/17, 17/17 | 1 (1) | 1 | 0 |
| C4 | 7/7, 7/7 | 0 / 0 | 0 | 0/0 | 3 (3) | 0 | 0 |
| C5 | 4/4, 4/4 | 0 / 0 | 0 | 0/0 | 0 | 0 | 0 |
| D1 | 123/123, 123/123 | 0 / 0 | 0 | 16/16, 16/16 | 0 | 0 | 0 |

**0 HARNESS_ERROR; perm_σ proved on every planned σ (63/63 at N and at 2N); N against 2N: 0 changes.**

Every label that changed from v3c (`harness/controls-v3c/`), with the reason:

| control | unit | v3c | revision 9 | reason |
|---|---|---|---|---|
| C3 | L1 no lam range (conservation) | LAM-CONVENTION | LC-UNDECIDED (N and 2N) | the rename: lc_incA, lc_incB, lc_eq, lc_cover proved as before; the statement is a `Conserves`, for which the OS batch has no harness proof and no refutation point, so neither os_prove nor os_refute is stated |

No other change. Where a normalizer fired on a control, the label stayed: C3 `S1 rename lam, w (tvd)` (the mutant
that renames lam to nu, a = 1: N2 maps it back, certified, MATCH as in v3c) and C4 `P-pos`, `P-ref, ¬ ∀ form`,
`P-tvd` (paraphrases over nu, a = 1: N2, certified, MATCH as in v3c). The one escape (no normalizer, STRUCTURE_DIFFERS)
is C3 `K1 TVD -> LocalMaxPrinciple (tvd)`, a planted predicate swap whose expected label is STRUCTURE_DIFFERS: no
normalizer is meant to touch it. Obligations per batch grew (C1 1086 -> 1125) by the os_prove / os_refute now
planned for every conservation / consistency unit and by the certificates and rewritten plans.

## Pilot 1 rescored (exploratory)

`runs/pilot/rescored-rev9/` (README first line: "EXPLORATORY: pilot 1 was used to design N1/N2/MINMAX_TAC; NOT
PRIMARY, never pooled with the primary analysis."). `EXPECTED.md` was committed before the run. A regression check
that the port reproduces the diagnostic, not evidence that the redesign works.

| id | stratum | frozen harness (c1b16b51) | diagnostic: unchanged harness on N1+N2 | expected (EXPECTED.md) | revision 9 N | revision 9 2N | normalizer (certified) |
|---|---|---|---|---|---|---|---|
| w01 | tvd_harten | UNDECIDED | UNDECIDED | MATCH | MATCH | MATCH | N2, a = 1 (yes) |
| w02 | refutation | MATCH | MATCH | MATCH | MATCH | MATCH | N2, a = 1 (yes) |
| w03 | tvd_harten | UNDECIDED | UNDECIDED | MATCH | MATCH | MATCH | N2, a = 1 (yes) |
| w04 | consistency | STRUCTURE_DIFFERS | LAM-CONVENTION | LC-PROVED | LC-PROVED | LC-PROVED | N1 state (yes) |
| w05 | consistency | STRUCTURE_DIFFERS | LAM-CONVENTION | LC-PROVED | LC-PROVED | LC-PROVED | N1 state (yes) |
| w06 | positivity | MISMATCH terms differ | MATCH | MATCH | MATCH | MATCH | N2, a = 3/2 (yes) |
| w07 | refutation | MATCH | MATCH | MATCH | MATCH | MATCH | none |
| w08 | conservation | STRUCTURE_DIFFERS | LAM-CONVENTION | LC-UNDECIDED | LC-UNDECIDED | LC-UNDECIDED | N1 Conserves (yes) |
| w09 | positivity | MATCH | MATCH | MATCH | MATCH | MATCH | N2, a = 1 (yes) |
| w10 | conservation | STRUCTURE_DIFFERS | LAM-CONVENTION | LC-UNDECIDED | LC-UNDECIDED | LC-UNDECIDED | N1 Conserves (yes) |

**Found as expected, unit for unit, at N and 2N** (and every obligation result the same at N and 2N): MATCH 6,
LC-PROVED 2, LC-UNDECIDED 2; LC-FALSE 0; escapes 0, uncertified 0 (9 rewrites, 9 certified). The harness's
normalized texts equal the diagnostic's byte for byte (`test_the_port_reproduces_the_diagnostic_texts`). Two points
EXPECTED.md flagged as not covered by the diagnostic came out as expected: the a = 1 N2 certificates (w01, w02, w03,
w09) are proved, and MINMAX_TAC closes w01's and w03's eqA on their N2-normalized texts (the diagnostic checked the
raw texts). `score.py --phase pilot` (`score.json`, `score.md`): 8 scored of 10, errors 0/8; routed to the reads 2 of
10 (w08, w10), so stop rule (d) does not fire; the zero-error rule fires (exploratory, reported only); LC share 2/8,
`lc_share_over_third` false; sensitivity without the LC rows n = 6, k = 0.

## Normalizer escapes, side by side

| | escapes (no rewrite, STRUCTURE_DIFFERS) | uncertified (rewritten, F ↔ N(F) not proved) |
|---|---|---|
| controls, N | 1 (C3 K1, planted) | 0 |
| controls, 2N | 1 (C3 K1, planted) | 0 |
| pilot 1, N and 2N | 0 | 0 |

## For the text worker

- `common/functions.md` is a new writer input: whatever leak check PREREG-S runs on staged inputs must be rerun on
  it. Its `expr.py` lines say the spec AST "(and its Lean mirror)" writes |x| as sqrt(x^2), which tells the writer
  how the reference prints abs / min / max; the leak check should judge that sentence (the table rows alone carry
  the same "Read as sqrt(x^2)" for `abs`). `writer-prompt.md` lists the staged files and does not name
  `common/functions.md`.
- `tools/unit_keys.py`'s sha256 changed (section 15 pins `e07ace0f...`); the new value is above.
- Section 15's harness tree, the staged-tree digest (`712705b5...` -> `e5983fb6...`, manifest unchanged) and the
  stager / score.py reference shas move with this revision.
- `score.py` prints the pilot zero-error rule as "(MISMATCH + OS-FALSE)"; its k counts LC-FALSE too (ERRORS includes
  it). Only the printed rule text is stale; changing it would move the pin, so it is left for the next harness change.
