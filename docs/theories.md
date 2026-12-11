# Theories against data

`uv run python -m physverify <theory.json> <evidence.json>...` checks a physical theory against measurements.
This layer only rejects: there is no `VERIFIED` here.

## Input and judge

A theory is a JSON file: symbols with dimensions, laws, an optional central force, optional equations of motion,
and the regime where the theory claims to hold. Evidence is a JSON file of measurements with their sources.

Untrusted tools search for a refutation and hand the judge a proof. A tool only names what it claims to have
shown (for example "law `kepler3` fails everywhere inside evidence `kepler-earth`"). The judge writes the exact
statement and its assumption list itself, so a tool cannot swap in an easier claim or drop an assumption. If a
proof fails, times out, or Lean is not installed, the result is `UNKNOWN` and the theory is not rejected.

## Checks

| Check | Guarantee | Rests on |
|---|---|---|
| Dimensional consistency of each law | proven | `Law.dimMismatch_refutes`: a law whose sides have different units cannot hold in every unit system |
| Law against measured bounds | proven | `Bnd.*` interval lemmas |
| Well-posedness of the equations of motion | proven theorem, checked on each box | `wellPosed_exists`, `wellPosed_unique` (Picard-Lindelöf) |
| Trajectory against an observed position | validated numerics | Taylor enclosures replayed by the judge; uses well-posedness |
| Orbit existence | proven | `OrbitExcluded.meaning` (the meaning: no orbit has a perihelion and an aphelion in the boxes), reached by two routes: `OrbitExcluded.of_eccentric` (r³f(r) smaller at aphelion than at perihelion, `EccentricExcluded.refutes`) and `OrbitExcluded.of_hconstant` (r³f(r) the same at every r > 0 and disjoint boxes, `HConstant.refutes`) |

A trajectory check that was tried and decided nothing is reported as `UNKNOWN` with the reason: the enclosure
overlaps the observation, or the interval search did not close for 200 or 800 steps. The orbit check is
deliberately weak. It has two routes. `EccentricExcluded` needs h(r) = r³f(r) strictly smaller at every admissible
aphelion than at every admissible perihelion. The constant-h route (since 2026-12-10, `HConstant.refutes`) covers the
borderline case the strict inequality cannot: if h is the same at every r > 0, turning points force ℓ² = h, so
r'' = 0, r' is constant and 0 at the perihelion, and r is constant; a 1/r³ force (h = K) is refuted that way on every
orbit file. For 1/r³ there is a shorter way to see it, a sign argument: with f = c/r³ the radial equation is
r'' = (ℓ² − c)/r³, which has one fixed sign for all r > 0, so r(t) is convex, concave or linear in t. It cannot have
both a local min and a local max unless it is constant, and disjoint boxes rule that out. The Lean proof takes the
equivalent route above: turning points force ℓ² = c, so r'' = 0. Its hypothesis is about every r > 0, because the orbit may leave the boxes, and it is an extra assumption
the finding lists: the radial equation holds with this f at every radius. Both routes are certificates of one meaning,
`PhysVerify.OrbitExcluded` (Orbit.lean), and the finding names the route lemma it went through (`via:`); since
2026-12-11 the registry's meaning theorem for `orbit_excluded` is `OrbitExcluded.meaning`, which names no route (see
docs/claim-kinds.md, "Amendments"). What is still not rejected: a force law
whose h is constant only on part of (0, ∞), or whose h is not monotone between the boxes without being smaller at
every aphelion (the energy condition below is the one extra check we found for that case; no theory here needs it).

Two steps are assumptions, not Lean proofs: the radial equation of motion for a central force, and the
translation from a theory file to the Lean expression. Both are listed on every result that depends on them.
Interval certificates assume non-negative quantities under `*`, `/` and powers; theories that use `sin`, `exp`
or non-integer powers are checked by the trajectory tool only.

### The energy joint condition: analysed, not built (2026-12-10)

A stronger orbit check was considered: with V' = f, energy at the two turning points (r' = 0) gives
ℓ²/(2x²) + V(x) = ℓ²/(2y²) + V(y), so ℓ² = 2(V(y) − V(x)) / (1/x² − 1/y²), and a theory would be refuted if no x
in the perihelion box and y in the aphelion box satisfy both this and h(x) ≤ ℓ² ≤ h(y), h(r) = r³ f(r). We built
it only if it refutes something that neither `EccentricExcluded` nor the constant-h route refutes. It does not:

- For x < y, put U(r) = ℓ²/(2r²) + V(r) with the ℓ² above, so U(x) = U(y). Rolle's theorem gives r* in (x, y)
  with U'(r*) = (h(r*) − ℓ²)/r*³ = 0, so ℓ² = h(r*). If h is non-decreasing on [a₁, b₂], then h(x) ≤ ℓ² ≤ h(y):
  the condition holds and refutes nothing. If h is non-increasing there, either h(b₁) > h(a₂), and then
  `EccentricExcluded` already refutes (h(y) ≤ h(a₂) < h(b₁) ≤ h(x) for every x, y in the boxes), or h is constant
  on [b₁, a₂], and x = b₁, y = a₂ satisfy the condition. So it can only add something when h is not monotone
  between the boxes.
- Power laws f = K rⁿ, K > 0, any real n: h = K r^(n+3) is monotone on r > 0 (V = K r^(n+1)/(n+1), or K ln r at
  n = −1). n < −3 is refuted by `EccentricExcluded`, n = −3 by the constant-h route, n > −3 by neither, and not
  by the joint condition either (the Rolle argument above).
- The theories with a central force: newton-gravity (h = GM r) and power-law-2.1 (h ∝ r^0.9) have increasing h,
  inverse-fourth-force (h = K/r) is refuted by `EccentricExcluded`, inverse-cube-force (h = K) by the constant-h
  route. A numeric check at the box midpoints of all 9 orbit files (`tools/orbit_energy_gate.py`: mpmath,
  60 digits, V checked against f) agrees: the condition holds for newton-gravity, power-law-2.1 and inverse-cube-force (ℓ² = K = h there) on
  every file, and fails for inverse-fourth-force on every file.

The list of theories it would add is empty, so the condition was not built: a refutation that refutes nothing new
adds code to trust and no strength. It would matter for a force law whose h has a bump between the two boxes;
there is none in theories/, and we did not add one to make the case.

## Outcomes

`REFUTED` (proven, under the listed assumptions), `EXCLUDED` (statistical), `NOT_REFUTED`, `UNKNOWN`,
`OUT_OF_REGIME` (the theory makes no claim about this data) and `MALFORMED` (the input breaks the format, which
says nothing about the physics). A law with an ill-dimensioned expression, such as a length added to a time,
makes the whole report `MALFORMED` (exit code 3, as for a file that does not load). The report lists every
ill-dimensioned expression; no tool runs and no candidate is evaluated, because a number computed from metres
plus seconds depends on the units of the data file.

## Statistical evidence

`physverify/registry.py` turns every value ± σ in a family of measurements into the box value ± zσ, with
z = Φ⁻¹(1 − α/2K) and K the number of measurements in the whole family on disk (Bonferroni, rounded up). If
each reported σ is a correct Gaussian error, all the true values are inside their boxes with probability at
least 1 − α, and on that event no true theory is excluded, however many theories are tested. The usual checks
then run on the boxes, and a hit is reported as `EXCLUDED` at level α, kept separate from `REFUTED`. Set α with
`--alpha=` (default 0.01). Only value ± σ error bars are taken; full likelihoods with correlations, such as
those on HEPData, are not supported.

## The interval arithmetic under `validated-numeric`

A `validated-numeric` verdict comes from interval arithmetic (mpmath 1.4.1) replayed by the judge, not from a
Lean proof. Its printed assumption about mpmath is tested, not proven. `tests/test_iv_rounding.py` tests it at
the last bit, at 53, 64 and 113 bits, against references in exact rational arithmetic: `+ - * /`, integer
powers and sqrt by exact containment; pi, sin, cos, exp and log against rigorous rational enclosures on the
ranges stated in the file.

- Field operations, integer powers, sqrt, pi, sin, cos: no endpoint was on the wrong side.
- exp and log: mpmath 1.4.1 returns wrong endpoints. The upper endpoint can lie below the true value, by up to
  2.2e-4 of a unit in the last place in the cases found. A seeded search at 64 bits met this at 12 of 100,000
  arguments of exp in [1, 2) and at 0 of 100,000 of log; the file's short-argument tests meet it for both.
  Rational powers such as `(r/r0)^(-1/10)` are computed from exp and log.
- The evaluator therefore widens every exp and log result at both ends by a relative 2^(4 − prec), 8 to 16
  units in the last place (2^-60 at the 64 bits it runs with), and the printed line says so. This is a stopgap.
  The file checks the padded evaluation on the same arguments with no allowance (3907 evaluations of exp and
  log, and the rational powers exactly) and keeps one test asserting that the raw mpmath fault is still there.
- Still assumed: no endpoint of mpmath's exp or log is further off than the pad, and the other operations
  enclose. The intended replacement for exp and log is our own evaluation in exact rationals with a proved
  remainder; it does not exist yet.

The refutation on the front page was first produced by the unpadded code. We have no bound on how one wrong
endpoint would propagate through 200 steps, so we do not argue from the size of the error. What was checked is
the calls: a one-off replay of all 200 steps, outside the test suite, compared every exp and log result with
the references, and 0 of 21,600 endpoints were on the wrong side (the suite repeats this for the first 5
steps). With the padded code the verdict is the same and the printed box agrees to the digits shown.

## Data

`uv run python tools/fetch_data.py` rebuilds everything in `data/` from primary sources. Each file records the
published values, the source URL, the retrieval date, and how each bound was derived.

| Files | Source | Used for |
|---|---|---|
| `kepler-<planet>.json` | NASA NSSDCA fact sheets, JPL DE440 GM☉ | Kepler's third law |
| `orbit-<planet>.json`, `orbit-halley.json` | NASA fact sheets, JPL small-body database | orbit existence |
| `trajectory-mercury-10d.json` | JPL Horizons state vectors | trajectory checks |
| `ppn-will2014.json` | Will, Living Rev. Relativ. 17, 4 (2014) | post-Newtonian gravity parameters |
| `sme-photon-kappa-em.json` | Kostelecký and Russell, Data Tables for Lorentz and CPT Violation (2026) | Lorentz violation in electrodynamics |
| `synthetic/` | generated and labelled synthetic | tests only |

Margins come from independent physical estimates, not from fitting the theory under test. Kepler periods get
±1% because the other planets shift a planet's two-body period by up to 0.6%. Mercury's position after 10 days
gets ±500 km, about ten times the pull of Venus over that time. Will's table of post-Newtonian limits gives no
confidence level, so those limits are read as 1σ; the file says so. Ephemeris data are fitted with
general-relativistic N-body models, so they are not independent of gravitational theory: the files that use
DE440 (its GM_sun or its Horizons vectors) say so in a `caveats` field, and every verdict that uses a data file
lists that file's caveats among its assumptions.

## Example theories

`theories/` has true theories that must never be rejected (Newtonian gravity, the nonlinear pendulum, general
relativity, Brans-Dicke with ω ≥ 40000, Lorentz-invariant electrodynamics) and false ones that should be (wrong
Kepler laws, 1/r⁴ and 1/r²·¹ forces, the linear pendulum at 90°, Brans-Dicke with ω ≤ 1000, Nordström's scalar
gravity, an anisotropic vacuum). The linear pendulum restricted to small angles is `OUT_OF_REGIME` for the 90°
data; `ill-dimensioned-example.json` is `MALFORMED`.

`theories/receipts/` keeps transcripts of real runs of the judge on a machine with Lean built, written by
`tools/judge_receipt.py`: a `.txt` (stdout and stderr, verbatim) with a `.json` sidecar (command, exit code,
commit and git object ids, Lean and Mathlib versions, date). They cover Kepler's law with a² against the Earth
data, and the ill-dimensioned example before and after its headline became `MALFORMED` (see
[FAULTS.md](FAULTS.md)). The tests compare them with what the judge prints now. The commit a sidecar names may
predate a rebase; its git object ids tie the run to a commit on main's history, and a test checks that.

Two more receipts are a pair on one data file, `data/orbit-earth.json` (bounds on the Earth's perihelion and
aphelion distances), made at one commit. `inverse-fourth-force-on-orbit-earth` is the 1/r⁴ force: the judge
prints `REFUTED` and exits 1, with one finding, checked by Lean, that this force law admits no orbit with a
perihelion and an aphelion inside those bounds, under the assumptions the transcript lists.
`newton-gravity-on-orbit-earth` is Newtonian gravity on the same file: `NOT_REFUTED`, exit 0, "no tool found a
refutation". That is all the pair shows: one theory is refuted on this orbit file and the other is not refuted
on it; not being refuted is not a proof. The tests check that each sidecar's object ids for the theory file and
the data file are those of the files as they are now, so a receipt has to be made again when either changes.
