# Positive depth at every step n, in Lean (the induction over n)

2026-12-13, worker w1355, branch `work/w1355-lean-depth-positivity-induction-over-n-s` from main `cda60e70`.
Standalone: nothing under `lean/`, `physverify/`, `tools/`, `benchmark/` or `papers/` changes. No Codex output used.

Since the gated lift (2026-12-14), the production depth obligation (`tools/sign_cover.py` `depth_obligation`) carries
the claim over n itself, `<tag>_positive_depth_all_n`, and that theorem lifts the depth verdicts; the files here are
the earlier standalone proof, kept as a record. `assemble.py` reads the one-step theorem `<tag>_positive_depth` by
name and writes the obligation up to it without the production file's own preamble, so the one-step part is still
the source accepted then, byte for byte.

Files (all under `research/next-paper/depth-induction/`, force-added):

- `DepthInduction.lean`: the generic lemmas and, per unit, the claim over n with the one-step theorem as a hypothesis.
  Imports `Mathlib.Data.Real.Sqrt` and `Mathlib.Data.ZMod.Defs` only.
- `closed_d0.lean`, `closed_d1.lean`: the accepted one-step source of the unit (what `tools/sign_cover.py emit-depth`
  wrote then, byte for byte; its sha256[:20] was the key of the accepted record in
  `benchmark/sign_cover/lean_depth_results.json` until the all-n run replaced those records, and is pinned in
  `tests/test_depth_induction.py`), then `DepthInduction.lean` without its imports, then the closed
  claim theorems and `#print axioms`.
- `assemble.py`: writes the three files above from the specs (`write`, plus `--rusanov DIR` for Rusanov's closed
  file) or checks they are current (`check`). It only reads `tools/sign_cover.py` and `physverify/`: the one-step
  statement is `sign_cover.depth_claim_statement`, the depth and momentum updates are printed by `sign_cover.real`,
  the same printer as the accepted theorems.
- `tests/test_depth_induction.py`: the files are current; the closed files start with the accepted source; the
  claim's premises have the orbit form below; and, when a Lean build is present, each file checks with only the
  standard axioms (skipped without Mathlib, as in CI).

Why not `lean/PhysVerify/DepthInduction.lean`: the tree id of `lean/` is part of the Lean key
(`papers/scheme-claims/measure_lean.py:94`, `KEY_PATHS`) and of numbers.tex's `lean_replay` input hash
(`papers/scheme-claims/paper_numbers.py:5367`). A new file there fails the Lean-store tests until a measured Lean
run, and needs a `numbers.tex` refresh under the frozen `papers/`. Nothing needed registering: the files are
checked with `lake env lean <file>` from `lean/`, and the closed files import only `PhysVerify.Scheme`, as the
generated one-step files do.

## 1. What the claim says

Claim text, `physverify/schemes/claims.py:118` (`_DEPTH_STEP`, the reading of `depth_positivity_exact` for
`positive_depth_under_cfl`, `claims.py:256-258`): "induction over n: if h_j^n > 0 and the CFL condition holds on
every stencil i-1, i, i+1, the step gives h_i^{n+1} > 0, so positive initial data stay positive at every step at
which the CFL condition holds; [...] Shallow water, three-point schemes, any boundary that copies grid states into
ghost cells; wet/dry states (h = 0) are outside the claim". The registry's quantifier (`physverify/claimkinds.py:157`):
"for all positive data and every step at which the CFL condition holds on every stencil: h_i^{n+1} > 0". The check's
docstring (`physverify/schemes/systems.py:794-801`): "Induction over n then gives h > 0 for all time from positive
data, as long as the CFL condition holds at every step (the claim's hypothesis)".

Read precisely:

- Data: lam = dt/dx > 0 fixed, g > 0, h_i^0 > 0 at every cell, any m_i^0.
- Orbit: (h^{n+1}, m^{n+1}) is the unit's full update of (h^n, m^n) on a grid of N cells; the depth update reads the
  stencil i-1, i, i+1 of (h^n, m^n) only (the check refuses anything else, `systems.py:847-850`).
- CFL premise: lam (|m_j^n / h_j^n| + sqrt(g h_j^n)) <= c at every cell j of step n, as a fact about the orbit.
  For h^n_i > 0 it is needed at steps 0, ..., n-1 and not at step n. This is the only reading under which "every
  step at which the CFL condition holds" yields a theorem: if the CFL condition failed at an earlier step, h^n could
  already be <= 0, and the claim's one-step argument says nothing at step n.
- Momentum update: it does not matter. It enters only through the CFL premise, which is assumed on the orbit itself.
  So the claim holds for any momentum sequence; the unit's momentum update is the special case the claim names.
- Grid: periodic, `ZMod N`, neighbours i - 1 and i + 1. The theorems hold for every N : ℕ (N = 1, 2 included; N = 0
  is the integer line), with no `[NeZero N]`, which is weaker than the `Harten.lean` convention. Other ghost-copy
  boundaries are not stated per unit; `step_induction` covers them with other neighbour maps (e.g. on `Fin N`,
  L 0 = 0 and R (N-1) = N-1).

## 2. The generic lemmas (`DepthInduction.lean`)

```lean
theorem step_induction {ι : Type*} (L R : ι → ι) (h : ℕ → ι → ℝ) (cfl : ℕ → ι → Prop)
    (step : ∀ n i, 0 < h n (L i) → 0 < h n i → 0 < h n (R i) →
      cfl n (L i) → cfl n i → cfl n (R i) → 0 < h (n + 1) i)
    (h0 : ∀ i, 0 < h 0 i) :
    ∀ n, (∀ k < n, ∀ i, cfl k i) → ∀ i, 0 < h n i

theorem orbit_positive_depth {N : ℕ} (F : (ZMod N → ℝ) × (ZMod N → ℝ) → (ZMod N → ℝ) × (ZMod N → ℝ))
    (cfl : ℝ → ℝ → Prop)
    (step : ∀ (s : (ZMod N → ℝ) × (ZMod N → ℝ)) (i : ZMod N), 0 < s.1 (i - 1) → 0 < s.1 i → 0 < s.1 (i + 1) →
      cfl (s.1 (i - 1)) (s.2 (i - 1)) → cfl (s.1 i) (s.2 i) → cfl (s.1 (i + 1)) (s.2 (i + 1)) → 0 < (F s).1 i)
    (q : ℕ → (ZMod N → ℝ) × (ZMod N → ℝ)) (hq : ∀ n, q (n + 1) = F (q n)) (h0 : ∀ i, 0 < (q 0).1 i) :
    ∀ n, (∀ k < n, ∀ i, cfl ((q k).1 i) ((q k).2 i)) → ∀ i, 0 < (q n).1 i

theorem stencil_positive_depth {N : ℕ} (D : ℝ → ℝ → ℝ → ℝ → ℝ → ℝ → ℝ) (cfl : ℝ → ℝ → Prop)
    (step : ∀ hm1 h0 hp1 mm1 m0 mp1 : ℝ, 0 < hm1 → 0 < h0 → 0 < hp1 →
      cfl hm1 mm1 → cfl h0 m0 → cfl hp1 mp1 → 0 < D hm1 h0 hp1 mm1 m0 mp1)
    (h m : ℕ → ZMod N → ℝ)
    (hh : ∀ n i, h (n + 1) i = D (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1)))
    (h0 : ∀ i, 0 < h 0 i) :
    ∀ n, (∀ k < n, ∀ i, cfl (h k i) (m k i)) → ∀ i, 0 < h n i
```

`orbit_positive_depth` is the lemma the brief asks for (any update map on periodic (h, m) grids, the CFL premise on
the actual orbit). `stencil_positive_depth` is the any-momentum form. Both are `step_induction` with L i = i - 1 and
R i = i + 1.

## 3. The claim theorems, per unit

For each unit, with `<tag>` = d0, d1, d2 as in `emit-depth` (`DEPTH` and `MOM` the unit's depth and momentum
updates in the stencil variables, printed exactly as in the accepted statements; c = 9/10 for all three):

```lean
theorem <tag>_positive_depth_all_n :
    ∀ (N : ℕ) (lam g : ℝ) (h m : ℕ → ZMod N → ℝ), 0 < lam → 0 < g → (∀ i, 0 < h 0 i) →
      (∀ n i, h (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => DEPTH)
                              (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) →
      (∀ n i, m (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => MOM)
                              (h n (i - 1)) (h n i) (h n (i + 1)) (m n (i - 1)) (m n i) (m n (i + 1))) →
      ∀ n, (∀ k < n, ∀ i, lam * (|m k i / h k i| + Real.sqrt (g * h k i)) ≤ ((9 : ℝ) / 10)) → ∀ i, 0 < h n i
```

proven through `orbit_positive_depth` with F the unit's full (h, m) update, and `<tag>_positive_depth_any_momentum`,
the same without the momentum hypothesis (any sequence m), through `stencil_positive_depth`. In
`DepthInduction.lean` each is `<tag>_..._of_step (step : S)`, where S is the statement of `<tag>_positive_depth`
verbatim (`benchmark/sign_cover/ASSURANCE.md:249-261`); in the closed files `step` is discharged by the accepted
theorem: `<tag>_positive_depth_all_n := <tag>_positive_depth_all_n_of_step _root_.<tag>_positive_depth`.
The full statements with DEPTH and MOM written out are in `DepthInduction.lean` (generated, current by test).

| unit | tag | DepthInduction.lean (step as hypothesis) | closed file (step = accepted theorem) |
|---|---|---|---|
| schemes/systems/broken-shallow-water-nonconservative.json | d0 | proven | `closed_d0.lean`: proven |
| schemes/systems/shallow-water-lax-friedrichs.json | d1 | proven | `closed_d1.lean`: proven |
| schemes/systems/shallow-water-rusanov.json | d2 | proven | proven in `/tmp/w1355-d2/closed_d2.lean` (0.95 MB, not committed; `assemble.py write --rusanov DIR` rewrites it, same sha256) |

Still assumed, as the claim states it: lam > 0 and g > 0 fixed for all steps, positive initial depth, the CFL
condition at every cell of every step before n (a hypothesis about the orbit). Not assumed: anything at step n
itself, anything about the momenta beyond the CFL premise. What the claim says that these do not state: boundaries
other than periodic (see section 1), and a dt that varies per step (the claim's lam = dt/dx is one number;
`step_induction` would take a per-step lam if a claim needed it).

## 4. Builds and axioms

`lake env lean <file>` from `lean/`, one file at a time except that d0/d1 ran alongside the Rusanov run, on the
office worker VM (4 CPUs), Mathlib from `lake exe cache get`, `lake build PhysVerify.Scheme`:

| file | wall s | result |
|---|---:|---|
| DepthInduction.lean | 5.7 | exit 0; warnings only: unused `h0`, `m0` in d0's printed depth update (the broken scheme does not read them) |
| closed_d0.lean | 48.9 | exit 0 |
| closed_d1.lean | 43.1 | exit 0 |
| closed_d2.lean (/tmp, sha256 32a834eb...) | 2559.0 | exit 0 (all 35 one-step theorems re-checked, then the claim theorems) |

`#print axioms` on every closed claim theorem (`DepthInduction.d0_positive_depth_any_momentum`, `..._all_n`, same for
d1 and d2): `[propext, Classical.choice, Quot.sound]`.

Log tails:

```
'DepthInduction.d0_positive_depth_any_momentum' depends on axioms: [propext, Classical.choice, Quot.sound]
'DepthInduction.d0_positive_depth_all_n' depends on axioms: [propext, Classical.choice, Quot.sound]
wall 48.93 s
'DepthInduction.d1_positive_depth_any_momentum' depends on axioms: [propext, Classical.choice, Quot.sound]
'DepthInduction.d1_positive_depth_all_n' depends on axioms: [propext, Classical.choice, Quot.sound]
wall 43.13 s
'd2_positive_depth' depends on axioms: [propext, Classical.choice, Quot.sound]
'DepthInduction.d2_positive_depth_any_momentum' depends on axioms: [propext, Classical.choice, Quot.sound]
'DepthInduction.d2_positive_depth_all_n' depends on axioms: [propext, Classical.choice, Quot.sound]
wall 2558.99 s
```

The closed files' time is the one-step file's: the induction and the claim theorems are what `DepthInduction.lean`
checks in 5.7 s with its import. Rusanov's 2559 s here against 3171.9 s in the accepted record is VM noise (shared
VM, d0/d1 and the test ran alongside for part of it). So no step theorem had to stay a hypothesis.

## 5. Wiring into sign_cover after the freeze (not done)

All in `tools/sign_cover.py`; then a measured run, the referee, and the table.

1. Lean text: put `step_induction`, `orbit_positive_depth` (and `stencil_positive_depth` if the any-momentum form
   is wanted) in a depth-only preamble, or in `GENERIC` (line 73) if the other files may carry them (it moves every
   generated file's hash, so every stored record goes stale: a depth-only preamble is the cheaper choice). They
   import nothing beyond `PhysVerify.Scheme`.
2. `depth_obligation` (line 1442): after `<tag>_positive_depth`, append `<tag>_positive_depth_all_n` with the
   statement `assemble.claim(u, True)` and the proof of `assemble.unit_block` with `step` replaced by
   `<tag>_positive_depth`. It needs the momentum update: `systems.read(spec)["update"][1]` printed with `real`
   (refuse, as `Unsupported`, a spec whose update is not two components). Keep `<tag>_positive_depth` as is so the
   referee's one-step review still applies.
3. `depth_status` (line 2037): the claim statement becomes the item ending `_positive_depth_all_n`
   (`n.endswith("_positive_depth")` there now picks the step).
4. `_depth_section` (line 2053): drop "(the induction over n is not part of the theorem)" and describe the claim
   over n; the table keeps the same columns.
5. Level: `lifted` (line 2245) lifts only `lean_check == "monotonicity"`. For these three verdicts (G2 to G1) it
   must also accept `depth_positivity_exact` when the unit's `_all_n` record is accepted, through the same table
   and level code paths. That is a counted change: the inventory row `positive_depth_under_cfl` and the level
   counts move.
6. Then `emit-depth`, a Lean run of the three files (Rusanov about 3000 s), `ingest-depth` into
   `lean_depth_results.json`, a referee review of the `_all_n` statements against `claims.py:118` (the CFL reading
   in section 1 is the point to check), and regenerating `ASSURANCE.md` / `ASSURANCE_PIN.md`.
