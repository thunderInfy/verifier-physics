# Certified CFL discovery from flux syntax

`NumSpec.Discover.solve : Flux → Result` takes only the expression tree.
It computes all sector data, selects the radius and constructs the rays
in Lean using exact rational arithmetic. No optimizer, table, witness or
proof is supplied by the caller.

## What the result proves

[Solve.lean](Solve.lean) proves `spec f : Spec f (solve f)`.
Use `spec_of_eq` to specialize it after a case split.

* `.unsupported` occurs exactly when `Classify.Resolved f` fails
  (`unsupported_iff`). All 16 sectors must resolve before any negative
  coefficient is used.
* `.unlimited` implies `MonotoneUnderCFL f c` at every real `c ≥ 0`
  (`unlimited`).
* `.finite d` returns a `Rays.Certificate`. Given `h : solve f = .finite d`,
  `finite_of_eq h` gives a `FiniteSpec f d`. Its fields are `nonneg`,
  `ternary`, `certified` and `sharp`. The radius is nonnegative, all nine
  coordinates of `z`, `l` and `r` belong to {−1, 0, 1}, and
  `Center.certify f d = true`.

For every real CFL value `c ≥ 0`, `(finite_of_eq h).sharp.1` characterizes
monotonicity exactly by `c ≤ d.radius`. The update on a triple (a, b, w)
is b − λ(F(b, w) − F(a, b)). Each coordinate x satisfies λ|x| ≤ c.
For each fixed λ > 0, `step_iff h hc hl` gives the same equivalence for
this update on ordered triples. For every c above the radius and λ > 0,
`counterexample h c hc lam hl` gives two ordered triples in that box
whose updates are strictly reversed. `radius_unique` compares any two
certificates accepted by `Center.certify` for the same flux.

The classifier supplies the bits for `Join.zero` if a coefficient is
negative. Otherwise, `Pick.select` maximizes the sum M of the two interface
slopes at a shared center sign and magnitude. For positive M, `Join.positive`
uses both selected vertices to produce a certificate at 1/M. The two
endpoint proofs ensure compatibility, and `Pick.lower` supplies the lower
bound. Nonpositive M gives the unlimited case.

## Burgers consistency

[Burgers.lean](Burgers.lean) defines `burgers f`. It returns `.unsupported`
for unresolved syntax and `.invalid` for a resolved flux that fails
consistency. An unlimited result is invalid because the positive sample
alone rules it out on the resolved domain. The two failure cases are
characterized by `burgers_unsupported_iff` and `burgers_invalid_iff`.

* `accepts_iff` proves that some `.accepted d` is returned exactly when
  the flux resolves and F(x, x) = x²/2 for every real x. The executable
  test `samples` requires F(1, 1) = F(−1, −1) = 1/2 over the rationals.
  `samples_iff` justifies the test using resolution.
* `accepted_iff` identifies the exact certificate returned by `solve`.
  Given `h : burgers f = .accepted d`, decompose `burgers_spec h` as
  `⟨he, le, facts⟩` for the solver equality, `d.radius ≤ 1`, and the
  complete `FiniteSpec`. Use `he` with `step_iff` or `counterexample`.
* `of_samples` and `of_consistent` prove existence of a returned finite
  certificate with these bounds and guarantees for any resolved flux
  satisfying the two samples or the real identity, respectively.
  `of_quadratic` needs only `Language.Quadratic f` and the real identity.
  The proofs derive finiteness from classification and the bound M ≥ 1
  in the positive branch.

## Focused replay and reuse

From the repository root with the pinned toolchain installed and its
dependencies prebuilt, run

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/discover/replay.py
```

[replay.py](replay.py) uses an external `LEAN_PATH` of absolute library
directories when supplied. Otherwise it joins the library directories
under `lean/.lake/packages`. It reads `lean/lean-toolchain` and runs
`lean -j1 -DwarningAsError=true --stdin` in `lean/`. It checks the axiom
reports against `propext`, `Classical.choice` and `Quot.sound`. It also checks
the printed data after Lean completes.

[Examples.lean](Examples.lean) uses kernel reduction to check the local
flux at 1/3, the exact `Center.Challenge.flux` tree at 1/2, and L²/2
and R²/2 at zero. It also checks unlimited zero flux, unsupported
`Language.crossing`, and rejection of a changed radius. The signed square
L|L|/2 has raw radius 1 but fails the negative sample. Two
`#eval` commands display the computed local and challenge certificates.

The sources are fragments assembled as one Lean module. A separate driver
can append Lean code to `replay.source()`, which ends after the Burgers
proofs. The challenge and example files are added only for the full replay.
There is no text parser or standalone Lake module integration here.

Resolution depends on syntax. The absolute value in |L − 2R|² switches
branches inside a sector even though the full expression equals (L − 2R)².
Unsupported syntax carries no conclusion about monotonicity. The grammar
is sufficient and may omit resolved expressions. The guarantees concern exact real
arithmetic for the three-point update. Floating-point execution and
convergence of a full numerical scheme are outside their scope.
