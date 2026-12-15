# P2 arm S revision 9, harness side: pin, controls, pilot-1 rescore

The harness changes of revision 9 (N1/N2 normalizers with per-unit Lean certificates, MINMAX_TAC, the
LAM-CONVENTION split, the stager's `common/functions.md`, two tools) and its follow-up (os_prove for a Conserves
statement, the stager trim, the printed error-rule text), the control rerun at the new pin, and pilot 1 rescored.
`PREREG-S.md`, `SCORING.md`, the prompts and `schema.md` are not edited here. Commits are named by what they contain,
never by id (ids change on rebase); everything below is pinned by tree sha or sha256.

## Supersedes

This record replaces the one written at harness tree `5abe8f585cdad7d1f52cf5ac0ee9663263218c7c` (never signed; git
history keeps it). Its controls, pilot-1 rescore and dry staging were regenerated here, in place, at the new pin.
Three changes moved the pin:

- **P1, landed.** os_prove has one fixed route for a universal `Conserves D g`: `exact conserves_of_telescoping Φ_ref
  (by intros; <EQ battery>)`, Φ_ref the reference's numerical flux (`harness/NOTES.md`, "Revision 9 follow-up").
  C3 L1 and pilot 1 w08, w10 were LC-UNDECIDED and are now LC-PROVED. The tactic closed all three at N on the first
  try (development check, 5 s), and nothing was tuned after that.
- **P2.** `common/functions.md` quotes only the function table of `docs/spec-format.md` (header and the `abs`,
  `min` / `max`, `minmod` rows); the `physverify/expr.py` docstring is no longer a writer input.
- **P3.** `score.py` prints the zero-error rule and the rates line from `ERRORS`: "(MISMATCH + OS-FALSE + LC-FALSE)".

## The pin

Harness tree (`git rev-parse <commit>:research/next-paper/fresh-writer/harness`) after the follow-up's commits (P1
Conserves os_prove, P2 stager, P3 score text, NOTES): **`6a880e8eedce90047f7539af186b2c1e66d26bde`** (the previous
revision 9 pin `5abe8f585cdad7d1f52cf5ac0ee9663263218c7c`; revision 8's `c1b16b5100b1cbe82cbcf8f73dd29daa163f1af9`).
The tree is the same before and after the commit that writes this file and the regenerated outputs (checked with
`git rev-parse` on both sides; `controls/COMPARE.md` records it too: no uncommitted change under `harness/` when it
was written).

| file | sha256 | vs `5abe8f58` |
|---|---|---|
| `harness/normalize.py` | `748142edbf5fc8af4d47b828f4da580656e1451b198cf93753b709d8d03a4ef5` | same |
| `harness/structure.py` | `d97f66d07dc49c3f8b5d674b2ce3c3bf96a5f9838dc2a4be78f900337fdb6fe6` | same |
| `harness/leanrun.py` | `d64fecaacb13d1f71b3c54f5c86efe34b0204313379a7efbc3b5ba9420939162` | same |
| `harness/equiv.py` | `16a60e4c6d880ac1d9ddef3d95c1bfb900ae4a8e1d37006e19bdd8e701c5fd1f` | P1 |
| `harness/witness.py` | `48a6215457fb283cfc00db117496f48fc25ac65daccd33922fd0afe3e9e2a29f` | P1 |
| `harness/score.py` | `3aea920972261ff16e37da41776e78a81256264baf29a61768b0555318aa5d6d` | P3 |
| `harness/stage_writer.py` | `aa9160dcb08f086ca94071ea12d76205d8a6c3da70c88a1477efd1c630116b32` | P2 |
| `harness/referee_bundles.py` | `e1db35844bea727d002a58c06d20199ea3c9e378594bf856bbde145c7509f032` | same |
| `harness/NOTES.md` | `a52c336a9fcfc07ee5d51d67923fe6bf87dabe2b0b0cecf45ad0d40847fba423` | new section |
| `harness/test_normalize.py` | `4a3dd9d2b524b32015a914a2e828b0ef237d1e7b2592d8ab3f8b9a5167b018cd` | same |
| `harness/test_minmax.py` | `de9c960adda515a929cb19f6e1b885c571864f8718d34032a8d6c86586deb23f` | same |
| `harness/test_harness.py` | `5a8abd6e5e983b55f102e2095b98833df3c56b369f0a7a915349813b349eba5b` | P1, P2 |
| `harness/test_scoring.py` | `be775886dd872618063af0eb46f45ae9634778cbaa5d63e58fb719afd752985d` | P3 |
| `tools/unit_keys.py` (section 15 pins `e07ace0f...`, so that row needs this value) | `f8a052e4796f584623f44295dd5c3279d693004b13f8fe40bef6726220c13bfa` | same |
| `tools/select_pilot2.py` (the second-pilot selector) | `e2d622011bb5d9da46808bb8ef496f6fb9f0af98fae9986f92fbec12a1c84184` | same |
| `select_pilot.py` (section 15's value) | `822f314474a034ff663e6f52d14ee4fa76d5a0e1aa4cc08ce1711286283880bd` | same |
| `tests/test_fresh_writer_tools.py` | `ae2553e576a6d3404f27cccb4a1a6e6d3f366b638985907589378abea62de16f` | P2 (the minmod agreement test) |
| `tests/test_fresh_writer_diag.py` (it tests the frozen diagnostic copy) | `c99d2e6426f37ef67302b62974e1c6d5d0e3798ee4f2d230ce9459ecddf55407` | same |

Tests at this tree: `uv run pytest -q research/next-paper/fresh-writer/harness/ tests/test_fresh_writer*.py`: 164
passed (with Mathlib built in `lean/`, so the two Lean tests ran: `test_fallback_in_lean` and the new
`test_conserves_os_prove_in_lean`).

## What changed in the harness

Revision 9 (unchanged by the follow-up):

- **N1 / N2** (`normalize.py`, used by `equiv.run`). N1's Conserves clause keys on form (1-ary ℝ domain, 5-ary ℝ
  increment); its state clause on the claim kind (consistency), the reference template (its body binds one
  `q : Fin 1 → ℝ`) and the form of the fresh statement, never on the writer's name for the state. N2 keys on a leading
  binder named `nu`; `a` comes from the unit's spec, never from the fresh text, and is refused if absent, 0 or not a
  literal rational. Each rewrite carries Lean certificates `n1_u<i>`: `F ↔ N1(F)`, `n2_u<i>`: `N1(F) ↔ N2(N1(F))`,
  and the rewritten text's plan under `u<i>n` beside the raw plan `u<i>`.
- **The invariant**: the rewritten plan decides a unit only if every certificate is proved; otherwise the raw plan
  does, exactly as with no normalizer (tested with a deliberately wrong normalizer, with simulated answers and in
  Lean).
- **MINMAX_TAC** (`structure.py`; `abs_min`, `abs_max` in the `leanrun.py` preamble): EQ_SQRT (MINMAX_TAC first) for
  a leaf whose reference side prints `Real.sqrt`, EQ (MINMAX_TAC last) for every other leaf.
- **The LC split** (`equiv.lc_label`, `score.py`): LC-PROVED (faithful), LC-FALSE (an error, `lc_witness`),
  LC-UNDECIDED (routed, counted in stop rule (d)); os_prove and os_refute both proved: HARNESS_ERROR. `score.py`
  reports the LC rows, the sensitivity without them, `lc_share_over_third`, the LC-FALSE lam <= 0 check and the
  normalizer escape / uncertified counters.

The follow-up:

- **P1, Conserves os_prove** (`witness.telescoping_flux`, `witness.conserves_proof`, called from `equiv.plan` when
  `lit_proof` has no proof of a universal un-negated literal). Φ_ref = `fun qm1 q0 qp1 qp2 => -(c * X)`, read off the
  reference increment `(u0 - c * (X - Y)) - u0` only when Y is X shifted one cell left and X does not use qm2 (38 of
  the 40 conservation references; not the two nonconservative ones). It is a Lean proof of F, so it is sound whatever
  Φ_ref is; a wrong Φ_ref only fails to prove. The guard (both proved: HARNESS_ERROR) is untouched. A label proved by
  this route records `os_prove_route`. **No os_refute route was added.** The existing os_refute (a point and a
  searched periodic state, `witness.lit_proof`) does apply to a Conserves, so a false Conserves without the lam range
  is LC-FALSE when that search finds a state and LC-UNDECIDED otherwise. The brief's "LC-FALSE cannot arise for
  conservation" is not true of this harness (tested in Lean on a synthetic false statement); no control or pilot unit
  is LC-FALSE.
- **P2, stager**: below.
- **P3, score text**: `score.ERRORS_TEXT` = " + ".join(ERRORS), printed in the zero-error rule and the rates line.
- Output scoring string unchanged: `per-direction v3c, revision 9 (N1/N2, MINMAX_TAC, LC split)` (the follow-up adds
  a route, no label).

## The staged definition of minmod (A3c, trimmed by P2)

`harness/stage_writer.py` stages `common/functions.md`: `docs/spec-format.md:234-238` only (the function table's
header line, its separator line, and the `abs`, `min` / `max`, `minmod` rows), quoted with file:line by the same
excerpt builder as the other excerpts. The stager refuses if the quoted lines no longer hold the header and the three
rows (a range moved one line up or down is refused; tested). The `physverify/expr.py:151-155` quote is gone. That
the staged minmod row and `piecewise`'s docstring give the same formula, `max(0, min(a, b)) + min(0, max(a, b))`, is
a test outside the writer input (`tests/test_fresh_writer_tools.py::test_staged_minmod_agrees_with_the_checker`).
sha256 of the staged file: **`e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58`** (was
`a3bfcff7...` with the expr.py quote).

Dry staging of the pilot-1 keys (`tools/unit_keys.py pilot-units.txt`, then the stager twice into fresh folders under
`/tmp`, default seed; deleted afterwards). Digest as `signing/STAGING.md`: the sha256 of the `sha256sum` listing,
paths relative to the staged folder, sorted bytewise (computed with `find | sort | xargs sha256sum | sha256sum` and
in Python; the same).

| | revision 8 (`signing/STAGING.md`) | revision 9 at `5abe8f58` | this pin, run A | this pin, run B |
|---|---|---|---|---|
| stage manifest sha256 | `06c5a7d8e9b9412fba1b1f390db07e78c94b70ed07d98c0110a9129f63cb1da7` | the same | `06c5a7d8e9b9412fba1b1f390db07e78c94b70ed07d98c0110a9129f63cb1da7` | the same |
| staged-tree digest | `712705b5ae329e5e359bf365d0da0e073d305c1eb8d014c5c33ef9e6e6dfe7eb` | `e5983fb69729b04721b4d5387badb3c67722e1e3a50df494d16d74cbab6a2025` | **`a83a353fb34fcb5ad630d59acdf00e022a3543d54dc729271ea00d4b928ffa13`** | the same |
| staged files | 15 | 16 | 16 | 16 |
| staged `common/functions.md` sha256 | - | `a3bfcff7505230a9f4f9479fd6daffa76f89650d23d84d83a2098b9ff341daec` | `e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58` | the same |
| staged `schema.md` sha256 | `37d3d04d...08586` | the same | `37d3d04db7d1ae46f3cec9384c7b000339f0504f043febc633142dee52a08586` | the same |
| `input_sha256` = `population.txt` column | 10 of 10 | 10 of 10 | 10 of 10 | 10 of 10 |

The manifest did not move (it lists ids, groups and per-unit input hashes; the input hash covers the spec bytes and
the task line, not common files). The tree digest moves only by `common/functions.md`: without that file the digest
is `712705b5...`, revision 8's value. Runs A and B were byte-identical (`cmp` of the manifests, `diff -r` of the
trees); each printed "staged 10 distinct inputs for 10 units ...; byte-identical to the plan; scan: 0 hits". The
controls are not staged (equiv.py reads their committed statements), so this dry run is the only restaging.

## Control rerun (C1-C5, D1 at N and 2N)

`controls/COMPARE.md` (generated by `compare.py --tree 6a880e8e...`; `controls/changes.json`,
`controls/SHA256SUMS`). Runs by `run_controls.sh` (equiv.py on the committed `harness/controls-v3c/<c>_statements.json`
and `<c>_ids.json`), 32 min here at 3 in parallel.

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

| control | unit | v3c | previous pin `5abe8f58` | this pin | reason |
|---|---|---|---|---|---|
| C3 | L1 no lam range (conservation) | LAM-CONVENTION | LC-UNDECIDED (N and 2N) | **LC-PROVED** (N and 2N) | lc_incA, lc_incB, lc_eq, lc_cover proved as before; os_prove now stated by the telescoping route (Φ_ref = `-(lam * ((1 : ℝ) * (q0 0)))`) and proved; no os_refute stated (no refuting state exists: the statement is true) |

No other change. Where a normalizer fired on a control, the label stayed (C3 `S1 rename lam, w (tvd)`; C4 `P-pos`,
`P-ref, ¬ ∀ form`, `P-tvd`: N2, certified, MATCH as in v3c). The one escape is C3 `K1 TVD -> LocalMaxPrinciple
(tvd)`, a planted predicate swap whose expected label is STRUCTURE_DIFFERS.

Obligation-level diff against the previous pin's run (the files this commit overwrites), N and 2N alike: the only
difference is the new os_prove, and the only label it moved is L1.

| control | os_prove newly stated | proved | not proved (label unchanged) |
|---|---|---|---|
| C1 | 35 | 35 | - (every conservation unit, all MATCH) |
| C2 | 35 | 35 | - |
| C3 | 5 | 2 (L1 -> LC-PROVED; S2 stays MATCH) | B1, B3 (shallow-water lam / g swaps, UNDECIDED), O2 (sign of the flux difference flipped, MISMATCH: it conserves with +lam X, not Φ_ref) |
| C4 | 1 | 1 (P-cons, MATCH) | - |
| C5 | 0 | - | - |
| D1 | 35 | 35 | - |

Obligations per batch grew by those counts (C1 1125 -> 1160). Every other obligation answer is the previous pin's.

## Pilot 1 rescored (exploratory)

`runs/pilot/rescored-rev9/` (README first line: "EXPLORATORY: pilot 1 was used to design N1/N2/MINMAX_TAC; NOT
PRIMARY, never pooled with the primary analysis."). `EXPECTED.md`'s section "Revision 9 follow-up" was committed
before the rerun. A regression check, not evidence that the redesign works.

| id | stratum | frozen harness (c1b16b51) | diagnostic: unchanged harness on N1+N2 | previous pin `5abe8f58` | expected (EXPECTED.md, follow-up) | this pin N | this pin 2N | normalizer (certified) |
|---|---|---|---|---|---|---|---|---|
| w01 | tvd_harten | UNDECIDED | UNDECIDED | MATCH | MATCH | MATCH | MATCH | N2, a = 1 (yes) |
| w02 | refutation | MATCH | MATCH | MATCH | MATCH | MATCH | MATCH | N2, a = 1 (yes) |
| w03 | tvd_harten | UNDECIDED | UNDECIDED | MATCH | MATCH | MATCH | MATCH | N2, a = 1 (yes) |
| w04 | consistency | STRUCTURE_DIFFERS | LAM-CONVENTION | LC-PROVED | LC-PROVED | LC-PROVED | LC-PROVED | N1 state (yes) |
| w05 | consistency | STRUCTURE_DIFFERS | LAM-CONVENTION | LC-PROVED | LC-PROVED | LC-PROVED | LC-PROVED | N1 state (yes) |
| w06 | positivity | MISMATCH terms differ | MATCH | MATCH | MATCH | MATCH | MATCH | N2, a = 3/2 (yes) |
| w07 | refutation | MATCH | MATCH | MATCH | MATCH | MATCH | MATCH | none |
| w08 | conservation | STRUCTURE_DIFFERS | LAM-CONVENTION | LC-UNDECIDED | LC-PROVED | **LC-PROVED** | **LC-PROVED** | N1 Conserves (yes) |
| w09 | positivity | MATCH | MATCH | MATCH | MATCH | MATCH | MATCH | N2, a = 1 (yes) |
| w10 | conservation | STRUCTURE_DIFFERS | LAM-CONVENTION | LC-UNDECIDED | LC-PROVED | **LC-PROVED** | **LC-PROVED** | N1 Conserves (yes) |

**Found as expected, unit for unit, at N and 2N** (every obligation result the same at N and 2N): MATCH 6,
LC-PROVED 4; LC-UNDECIDED 0, LC-FALSE 0; escapes 0, uncertified 0 (9 rewrites, 9 certified). Against the previous
pin's rescore the only obligation change is os_prove on w08 and w10 (not stated -> proved, route
`conserves_of_telescoping`). `score.py --phase pilot` (`score.json`, `score.md`): 10 scored of 10, errors 0/10;
routed to the reads 0 of 10, so stop rule (d) does not fire; the zero-error rule fires (exploratory, reported only;
printed now as "(MISMATCH + OS-FALSE + LC-FALSE)"); LC share 4/10 = 2/5, **`lc_share_over_third` TRUE**; sensitivity
without the LC rows n = 6, k = 0. (The brief expected the share as 4/8 = 1/2; score.py's denominator is the scored n,
which is 10 once w08 and w10 are scored. Over 1/3 either way.)

## Normalizer escapes, side by side

| | escapes (no rewrite, STRUCTURE_DIFFERS) | uncertified (rewritten, F ↔ N(F) not proved) |
|---|---|---|
| controls, N | 1 (C3 K1, planted) | 0 |
| controls, 2N | 1 (C3 K1, planted) | 0 |
| pilot 1, N and 2N | 0 | 0 |

## For the text worker

- `common/functions.md` is a writer input; whatever leak check PREREG-S runs on staged inputs must be rerun on its
  new text (sha256 `e5af8885...`): now the spec-format table rows only. The `abs` row still says "Read as
  sqrt(x^2)", which tells the writer how the spec language reads abs; the `expr.py` sentence about the AST "(and its
  Lean mirror)" is gone. `writer-prompt.md` lists the staged files and does not name `common/functions.md`.
- Section 15's harness tree (`6a880e8e...`), the staged-tree digest (`712705b5...` -> `a83a353f...`, manifest
  `06c5a7d8...` unchanged) and the stager / score.py / equiv.py / witness.py shas move with this revision;
  `tools/unit_keys.py`'s value above replaces section 15's `e07ace0f...`.
- **LC share now over 1/3 on pilot 1** (4/10). If PREREG-S ties an action to `lc_share_over_third`, it would fire on
  this exploratory rescore; whether that matters for the second pilot is for the text.
- LC-FALSE for conservation: PREREG-S or SCORING.md should not say it cannot arise (see "What changed"); it arises
  only when the existing refutation search finds a state.
- The pilot zero-error rule's printed text now names LC-FALSE; PREREG-S section 12 and SCORING.md still say "MISMATCH
  + OS-FALSE".
