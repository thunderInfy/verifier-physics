# Lean certificates for the exact scheme checks, the stored measurement, costs

```
uv run python -m physverify.schemes schemes/*.json schemes/*/*.json --lean
```

runs the checks, then kernel-checks their exact verdicts in one Lean run and upgrades the guarantee label of
each verdict whose theorems are all accepted. Lean never changes a verdict. If Lean is missing or a proof
fails, the verdict keeps `exact (Python Fraction arithmetic; not replayed in Lean)`. A row that is VERIFIED because a general
theorem of `lean/PhysVerify/` covers the spec (`physverify/schemes/lean_cite.py`) reads
`exact (cited Lean theorem; its match to this spec is checked in Python, not in Lean)`.

The judge (`physverify/schemes/lean_cert.py`, trusted) writes every statement from the spec, serializing the
update, the numerical flux and the PDE flux node for node as real expressions. The planner (`lean_planner.py`,
untrusted) writes only the tactics, from the check's witness. The general theorems are in
`lean/PhysVerify/Scheme.lean`.

A claim verdict gets a Lean label when one of its deciding checks, together with the exact checks that check's
row requires, carries Lean labels; the other deciding checks may stay exact Python. The verdict's `lean_check`
names the check that carried it. The label carries the caveats of every check the verdict rests on: the Roe
entropy verdicts read `proven (Lean); semi-discrete inequality only, time stepping not certified`, never a
bare `proven (Lean)`.

| Verdict | Lean statement | Label |
|---|---|---|
| conservation VERIFIED / REFUTED | `Conserves D (H - u_i)` on every periodic grid `Fin (n+1)`, every component of a system, cells in the domain D, for every lam > 0 and positive parameter; or its negation | proven (Lean) |
| consistency VERIFIED / REFUTED | `F(q, q, q, q) = f(q)` for every state in the domain, per component; or its negation | proven (Lean) |
| positivity VERIFIED / REFUTED | `NonnegComb H` for every lam > 0 with nu = a lam in [lo, hi]; or its negation | proven (Lean) |
| monotonicity, tvd_harten (cell form), depth_positivity_exact VERIFIED | per sign cell, every fact the check certifies: `p >= 0` on `{a_j >= 0}` | proven (Lean, per cell; cover in exact Python) |
| tvd_harten VERIFIED in Harten's form with general C, D | `TVD H` for every lam in the claimed range ([class-theorems.md](class-theorems.md)) | proven (Lean) |
| tv_increase, max_principle_violation, monotonicity, entropy_stability REFUTED | the negated claim (`TVD`, `LocalMaxPrinciple`, `MonotoneOn3` or `MonotoneVec`, `Q >= 0`) | proven (Lean) |
| steady_nonentropy_step (both forms) REFUTED | the step identities for every lam > 0, and uL < uR, f'(uL) < f'(uR) | proven (Lean) |
| monotone_class VERIFIED (claim `tvd_monotone_class`) | for all parameters meeting the spec's conditions, every N, every flux F with `Harten.FluxBounds F a_lo a_hi b_lo b_hi` and all periodic u, `TV (consStep F lam u) <= TV u`, through `Harten.tvd_monotone_class_meaning`; "the conditions imply its four inequalities" is one `linear_combination` per inequality with the check's Farkas multipliers (Python finds the certificate, Lean checks it) | proven (Lean) |

Proven once in `Scheme.lean`: `conserves_of_telescoping` (a pointwise telescoping identity gives conservation
on every periodic grid of any length); `NonnegComb.nonneg`, `.step_nonneg`, `.max_principle` and
`not_nonnegComb`; `farkas` (atoms `a_j >= 0`, multipliers `mu_j >= 0`, `r >= 0` and `p = r + sum mu_j a_j`
give `p >= 0`), with `nonneg_of_bernstein` for multipliers polynomial in nu, so the nu-cover of [lo, hi] is
kernel-checked too. Refutations are concrete rational states evaluated by `norm_num`.

## What stays trusted (exact Python) after a replay

- The cell decomposition and its cover. For "proven (Lean, per cell; cover in exact Python)" every cell fact
  is kernel-checked; the case split covering the state space is checked in exact Python. The judge re-derives
  each cell's polynomial and atoms with the check's own code, so those derivations are trusted too, as is the
  argument from cell facts to the claim (piecewise-polynomial H with non-negative partials on closed covering
  cells is non-decreasing; Harten's lemma for the cell form; the depth induction step). Lower-dimensional
  cells are pruned in Python.
- Relaxations. Depth positivity quantifies over `z_j = lam sqrt(g h_j)` with only `z_j >= 0`; its statements
  have weaker hypotheses over more variables, and so are sound.
- The step from identities to a claim. A steady-step refutation proves the identities in Lean; that they make
  the step a steady state, and that this rules out entropy selection, is the argument in
  `checks.steady_nonentropy_step`.
- Statement generation itself (the serializer `lean_cert.real`, the binders, the domain).
- The relation table `claims.py`. A wrong row can give a wrong verdict whose evidence line names the wrong
  rule.

Junk values. Lean has `x/0 = 0` and `sqrt(x) = 0` for `x < 0`. A statement is written only if every
denominator is a monomial in variables it assumes `> 0`; a division by anything else makes the verdict keep
its Python label. Every statement with square roots comes with a second theorem, `<name>_sqrt`, that each
argument is `>= 0` on the statement's domain; the two together upgrade the verdict.

Not certified (the verdicts keep the exact-Python label): consistency of a flux recovered from an update; the
cells of the five-point monotonicity check; the entropy check's `VERIFIED` cells; truncation order, von
Neumann, hyperbolicity, the shock-study scope checks; the SSP instances; stated identities. For
reconstruction, only coefficient identities are checked ([reconstruction.md](reconstruction.md)).

## The stored measurement

The Lean results quoted in the paper and in these docs come from stored runs
(`papers/scheme-claims/lean_measured_<commit>.json`), one Lean process per theorem on the machine each file
names. The loop is `papers/scheme-claims/measure_lean.py collect`, the jobs on the Lean machine, then `ingest`
(steps in its docstring).

A store is tied to a commit by the git tree ids of the code that writes the theorems (`KEY_PATHS`), so an edit
there that changes no theorem would still ask for a full run. `measure_lean.py carry --from
lean_measured_<old>.json` covers that case without Lean: it runs every spec at HEAD with Lean answered from the
old store, and writes a store for HEAD only if every theorem file HEAD writes is byte-identical to one the old
run compiled, each with a consistent record, and the `lean/` tree, the toolchain, the Mathlib rev and the
registry's `#print axioms` file are the same. Otherwise it writes nothing and names what differs.

A carried store keeps each theorem's original record (host, time, exit, axioms, date) and says at top level
(`carried`) which store it came from, at which commit the theorems were measured, and that none was re-run. It
shows that the checker at HEAD states exactly the theorems Lean accepted in that run, against the same Lean
project. It does not show a Lean run at HEAD, and its times are not new measurements. The verdicts and labels
it records per spec are recomputed at HEAD, because Python decides them.

The run the store on main carries (`lean_measured_41167ab.json`, carried as `lean_measured_key_0770f12f172c.json`, then
as `lean_measured_key_08664a3c968a.json`)
was made on 2026-12-01 at commit `41167ab` of main, after the class kinds of the fourth set's pin (`ClassKinds.lean`
and the new theorems of `Harten.lean`): 686 theorems and 19 registry meaning theorems, all accepted.

The run the stores on main carried before it (`lean_measured_991f974.json`) was made at commit `991f974`, on a work branch
that was rebased when it was merged, so that commit is in no public ref. Its twin on main is `0830584`
(2026-11-28): every key path has the same tree id there, with the same toolchain and Mathlib rev. To see it
(`True` and the full id of `0830584`; `tests/test_measure_lean_carry.py` makes the first comparison where the
history is there):

    uv run python -c "import json, sys; sys.path.insert(0, 'papers/scheme-claims'); import measure_lean as m; k = json.load(open('papers/scheme-claims/lean_measured_991f974.json'))['key']; print(m.lean_key('0830584') == k, m.commit_with_key(k, 'main'))"

## Costs

Measured on 2-CPU, 7–8 GB VMs shared with other jobs; indicative only.

| Step | Time |
|---|---|
| `import Mathlib`, cold (about 5 GB of `.olean`) | did not finish in 20 min, twice |
| `lake exe cache get` (fresh clone of Mathlib and its cache) | 7 min 16 s |
| full `lake build`, cold (fresh Mathlib cache, nothing in the page cache) | 7 min 32 s (5 min 16 s in `Expr`, the first module to map Mathlib); 3 min 58 s right after `cache get` |
| same, warm (our outputs deleted, Mathlib in the page cache) | 1 min 29 s |
| `lake build` with nothing to rebuild (hashes 2679 jobs) | about 1 min |
| one derivation or conserved-quantity certificate, warm | 6–30 s, typically about 10 s; 80–103 s after the page cache was evicted |
| a benchmark with Lean, warm: derivations (23 claims); conserved (13); variational with update maps (38); kernels (19) | 4 min 24 s to 7 min; about 3 min; 2 min 18 s; 1 min 31 s |
| `pytest tests/test_lean.py` (50 tests at the time), warm | 19–20 min; the conserved (17 tests, about 4 min), variational/update (25 tests, 6 min 13 s) and kernel (14 tests, 3 min 23 s to 4 min 5 s) tests added since come on top |

No module imports all of Mathlib, and certificates import a single module; the first row is why.

A full scheme pass with `--lean` (30 specs at the time, one Lean file):

| run | load at start | wall | Lean | Python | theorems accepted | peak RSS (Lean) |
|---|---|---|---|---|---|---|
| first after build | 3.2 | 799 s | 745 s | 54 s | 532 / 532 | 3.5 GB |
| warm repeat | 2.5 | 638 s | 562 s | 76 s | 532 / 532 | 3.7 GB |

To run Lean on a remote machine instead, set `PHYSVERIFY_LEAN=vm`; `tools/vm.sh` lists the variables it reads.
