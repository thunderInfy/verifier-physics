# Do the pinned run's VERIFIED verdicts stand on the current tree?

The objection: the workshop paper reports the pinned Lean run (`papers/scheme-claims/lean_measured_b2cafbe.json`,
collected at 1d73a80 on 2026-11-28: 107 specs, 278 claim verdicts, 161 `VERIFIED`). Faults were fixed after that
date (fault (1) on 2026-11-29, the empty-set family, the denominator work, the 2026-12-13 domain checks), and the
vacuity sweep found 18 vacuous inputs. Nobody had shown that the 161 still stand.

**Result: all 161 pinned `VERIFIED` verdicts are `VERIFIED` again on main at db1a91b9, on byte-identical inputs
with the same parameters and premises. So are all 278 verdicts: none moved. 3 labels are stale (the pin's label
is weaker than the label on main).** None of the 161 is one of the sweep's inputs, and no pinned spec has a swept
key with an emptying value. 3 of the 161 rest on a fault that is still open on main (fault 32 below).

## Method

1. **How the pin was produced.** `measure_lean.py collect` (in `papers/scheme-claims/`) runs `measure_lean.units()`,
   every spec the paper counts, through the checker's own path (`schemes.check` + `lean_cert.certify` for
   schemes/, the scheme-claims benchmark readings and the outside dev readings; `variational.judge_file` for
   benchmark/variational and benchmark/kernels). Lean is answered from the store (`measure_lean.Replay`), and the
   per-spec claims, verdicts and labels are written into `specs`. The store's unit ids are the join's unit ids.
2. **Rejudge (`rejudge.py`).** The same `units()` at HEAD, restricted to the 107 pinned unit ids, one result
   file per unit in `out/units/` (the run resumes and skips units already done). No Lean is run. `Replay` answers
   each Lean call from the store measured for HEAD's Lean key (`lean_measured_key_60c39062c670.json`). That store
   is carried from the real Lean run at ff34f79 (2026-12-11, lean-build, the same lean/ tree, toolchain and
   Mathlib rev as HEAD) and is looked up by the sha of the exact theorem file. 0 theorem files were missing from
   it, and 0 units raised. `--no-lean` answers every Lean call as failed and writes `out/units_nolean/`, so it
   shows the verdicts Python reaches with no Lean at all.
3. **Vacuity (`sweep_scan.py`).** The sweep's 255 inputs are specs it generated, not committed ones, so the
   question for the pin is whether a pinned spec carries a sweep value. Every pinned spec, read as it was at
   1d73a80 with its override applied, was checked at every swept key (47 pairs, 33 keys) against the sweep's own
   forms: a reversed range, a negative bound (a zero bound is reported too), an empty list.
4. **Faults (`faults.py`).** Every checker-fault row of `docs/FAULTS.md` dated 2026-11-28 or later that bears on
   the scheme, variational or kernel layers, plus the post-pin checker commits on physverify/ that have no row
   (`git log 1d73a80..HEAD -- physverify/`: 138 commits, whose subjects were searched for fix-like words). For
   each one, a wide predicate on the pinned input marks whether the fault could bear on a verdict. The rows that
   cannot bear on these layers are listed with the reason (`skipped_rows` in `out/faults.json`).
5. **Join (`join.py`).** Old and new are joined per claim by (unit id, claim kind, claim label, parameters,
   occurrence). The unit id is the spec path, or (spec path, override) for a benchmark reading. Parameters are the
   claim object minus prose for variational/kernel files, and the spec's `claims` block for the scheme layer. The
   input files are compared by git blob id at 1d73a80 and HEAD, and the premise fields (`pde`, `params`,
   `scheme`, `reconstruction`, `kind`; for variational/kernels everything except `claims` and `name`) are
   compared as parsed JSON.

## Commands (main at db1a91b9, 2026-12-13)

```
uv run python research/next-paper/p1-rejudge/rejudge.py run --jobs 3            # 5 units 10 s, then 102 units 85 s wall
uv run python research/next-paper/p1-rejudge/rejudge.py run --jobs 3 --no-lean  # 107 units 98 s wall
uv run python research/next-paper/p1-rejudge/sweep_scan.py
uv run python research/next-paper/p1-rejudge/join.py
uv run python research/next-paper/p1-rejudge/faults.py
```

The whole rejudge took about 3 minutes of wall time on 3 cores, so no cheap-version fallback was needed and
coverage is 107 of 107 units, 278 of 278 verdicts.

## The table (161 pinned `VERIFIED`)

| on main at db1a91b9 | count |
|---|---|
| survived `VERIFIED` (input byte-identical, same parameters, same premise) | **161** |
| now `REFUTED` | 0 |
| now `UNKNOWN` | 0 |
| now ill-posed (`MALFORMED`) or vacuous | 0 |
| input missing, or changed (spec blob differs) | 0 |
| premise text changed | 0 |
| stale label (pin's label differs from main's; the verdict stands) | 3 |

All 278: `VERIFIED` 161 -> 161, `REFUTED` 78 -> 78, `NOT_REFUTED` 20 -> 20, `REFUTED_EMPIRICALLY` 7 -> 7,
`UNKNOWN` 12 -> 12. The check rows with a Lean note (`checks`) are equal in all 107 units.

**What the verdicts rest on.** With no Lean answer at all (`--no-lean`), 144 of the 161 are still `VERIFIED`:
the Python judge decides them on its own. The other 17 (11 variational, 6 kernel claims, all labelled
`proven (Lean)`) are decided by Lean: without a Lean answer they read `UNKNOWN`. For these 17, the theorem files
HEAD writes are byte-identical to the pinned ones, and both the pinned run and the 2026-12-11 run on HEAD's lean/
tree accepted them. Over all 107 units HEAD writes 1046 theorem files (with repeats). 858 are byte-identical to
the pin's, and the other 188 are answered from the 2026-12-11 measurement.

**Stale labels (3).** The pinned label understates the label on main:
- `schemes/limiters/advection-superbee.json` `tvd_under_cfl`: `proven (Lean, per cell; cover in exact Python)`
  -> `proven (Lean)` (the whole-domain TVD theorem was measured later).
- the same claim in the scheme-claims benchmark reading of `advection-superbee.json`: the same change.
- scheme-claims reading `specs/burgers-godunov-squared-form.json` `consistent`: `exact` -> `proven (Lean)`
  (`lean_check` consistency).

## Vacuity sweep and later faults (the cheap check)

- **Vacuity sweep.** 0 of the 107 pinned specs carry an emptying value at a swept key. 122 swept-key values are
  present in them (for example 26 `monotone_cfl`, 19 `positive_cfl`, 17 `von_neumann_cfl`, 11 `tvd_cfl`), and
  none is a reversed range, a negative or zero bound, or an empty list (`out/sweep_scan.json`). So the 18 vacuous
  inputs are not pinned inputs, and no pinned spec is of their form (pinned `VERIFIED` of the same claim kinds,
  e.g. `positive_under_cfl`, exist, on non-empty ranges).
- **Faults after the pin** (`out/faults.json`, one row per pinned `VERIFIED` listing the faults that could bear on
  it, with the evidence). The predicates are deliberately wide. Counts of pinned `VERIFIED` per fault:
  fault (1) identically-zero denominator and fault (2) vanishing denominator, 57 each (the spec divides by a
  non-numeral: `(2*lam)`, `h`, `hL`, `hR`, `(4 + h^2*w^2)`, ...); the lam-restriction common point
  (742a2b37, ee4debb8), 128 (every scheme-layer `VERIFIED`); the stated_identity domain (2387d424, 4dc72c96,
  baf856ff), 7; Lean batch injection (b0a7b72, labels only), 110; lost refutations at nu = 0 (refutation side), 13;
  TV-search duplicates (counts only), 7; the cancelled shallow-water flux, the binary float and the empty-set
  family, 0. **All 161 are touched by at least one predicate, and none of them changed on main.** HEAD contains
  every one of these fixes, so the rejudge above is their test.
- **Still open on main: fault 32** (docs/FAULTS.md, 2026-11-30). `selects_entropy_solution_semidiscrete` takes
  Tadmor's inequality as sufficient without checking that the flux is strictly convex (strict xfail
  `tests/test_convexity_assumption.py::test_a_non_convex_flux_is_not_verified_to_select_the_entropy_solution`).
  3 pinned `VERIFIED` are of this kind: `schemes/burgers-engquist-osher.json`, `schemes/burgers-lax-friedrichs.json`
  and `schemes/burgers-rusanov.json`, all with flux `u^2/2`. That flux is strictly convex, so the premise the
  checker skips holds for them by form, and
  `test_every_committed_spec_that_names_the_claim_has_a_strictly_convex_flux` pins it. They survive, but the
  checker did not establish that premise; the paper should not count them as checked end to end. Their label
  already says "semi-discrete inequality only, time stepping not certified", and convergence stays an assumption
  of the kind's gloss.

## Non-survivors

None. No pinned `VERIFIED` (and no pinned verdict of any kind) is missing, changed or on a changed input at
db1a91b9.

## A sentence the paper could print

> Rejudged on the current tree (commit db1a91b9, 2026-12-13; Lean answered from recorded measurements,
> not re-run), all 161 \V{} of the pinned run are \V{} again on byte-identical inputs, and none of the 278
> verdicts changed; 144 of the 161 are reached by the Python judge alone, the other 17 rest on Lean files
> identical to the pinned ones; no pinned input is one of the sweep's vacuous inputs, and 3 \V{} (one claim
> kind) rest on a convexity premise the checker does not yet check, which holds for their flux $u^2/2$.

## Files

- `rejudge.py`, `sweep_scan.py`, `join.py`, `faults.py`: the scripts (they read only, and write only under `out/`).
- `out/join.json`: the per-verdict join (278 rows: key, pinned and HEAD verdict and label, verdict with no Lean,
  spec blob ids, flags, category).
- `out/faults.json`: per pinned `VERIFIED`, the faults that could bear on it, with evidence. `out/sweep_scan.json`:
  the vacuity scan.
- `out/units/`, `out/units_nolean/`: the raw per-unit results at HEAD (claims, checks, theorem names and shas used,
  pending, seconds).

Caveats. "Survived" means that the checker at HEAD, given the same inputs, prints the same verdict. A wrong
verdict that no fix has reached would survive too, and fault 32 is the known case. The fault predicates are wide
and syntactic: "touched" means the fault could bear on the verdict, not that it did. Lean was not re-run here; the
Lean answers are the recorded ones (the pin's run and the 2026-12-11 run).
