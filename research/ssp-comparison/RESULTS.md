# Paired SSP radius pilot

All **12/12 known tableaux** had a comparable pair in each of four repetitions.
For the supplied full tableau, exact replay proved 11 radii and one enclosure
per repetition. The largest default discrepancy was on **SSP(12,2)**.
NodePy returned `10.99996566763366` against a proved radius of 11.

**Post hoc, across processes.** At `tol=3e-16`, eight sealed search returns
imply rejection at `11 − 9/262144` under the pinned bisection code. In a
separate process, NodePy accepted the higher `float(11 − 10⁻¹²)` at the
same tolerance. Both points pass exact checks even on binary64 inputs.
The archive contains no bisection trace or single execution showing both
outcomes. The rounded tableau fails separately at the endpoint 11.

**Freeze and deviations.** No changes to the scheduled inputs, settings,
order, counts or comparison rules were found. No exclusions or replacement
cases. One scope distinction matters for verification. The recorded preflight
tree `a879e8596b166817f3ab16aa665985833ae92961` covers the eight original
pilot files. The measurement freeze `ssp-primary.freeze` has SHA-256
`2d32b787b51262e5e7d4f0cb936282365907ef682f3cb13dd4055e7e560e54c7`.
It records the measured directory tree
`485c5d01a99f5ce6ac169df1d3f0640fd68fdb07` and the SHA-256 of each of
the 20 files, including the driver. Offline replay verifies all 20 hashes.
`paired.json` retains the original work-branch revision as historical data
for byte-exact reconstruction of the freeze. Replay does not require that
revision to survive a rebase.

[README](README.md) and
[RUNNER](RUNNER.md) remain the premeasurement documents. This is one known
pilot with repeated measurements, no held-out sample and no speed ranking.

## Replay from the repository root

Use Python 3.10+ with binary64 floats. No setup, Git history or native
packages are needed. Run the first command for verification alone. The last
three write the original bytes to stdout after the same checks.

```sh
python3 -B -S research/ssp-comparison/offline.py
python3 -B -S research/ssp-comparison/test_offline.py
python3 -B -S research/ssp-comparison/offline.py summary.json
python3 -B -S research/ssp-comparison/offline.py raw.jsonl
python3 -B -S research/ssp-comparison/offline.py replay.jsonl
```

[paired.json](paired.json) holds the freeze, SHA-256 values, preflight and
ordered attempts. Read each array using `columns` and the side's
`phase_columns`. Common fields, costs constant across attempts and auxiliary
point comparisons are stored once. We checked equality before sharing
returns across repetitions. The 344 attempt rows reference 107 payloads,
including estimates keyed by big-endian bits. Preflight is separate.
The full point rows and summary are deterministic. Replay regenerates them,
matches both schedules including source indices, checks the freeze and both
ledger digests and reproduces the summary digest. The two original sidecars
each consist of the corresponding lowercase ledger hash and a newline.

Hashes check integrity against the published record. They cannot authenticate
the machine, native calls, timing, or a coordinated rewrite. The independent
rational checks below address the matrix question in the README. This
single-process reconstruction makes no new measurements.

## Primary comparison

Repetitions 0, 1, 2 and 3 each had 12 attempted, 12 completed and 12
comparable pairs. Total **48/48 pairs**, 96 calls, two starts per side per
method. Zero exceptions, unsupported cases, input mismatches, timeouts,
transport or process failures, invalid or nonfinite failures, primary cap
returns, missing baselines or failed/unproved replays. Each case gave
identical returns in all four repetitions.

NodePy used `acc=1e-10`, `tol=3e-16`, `rmax=200`. Differences use the exact
binary estimate minus the proved NumSpec C. Only the displayed differences
are rounded. E denotes the enclosure below.

| Tableau | NodePy raw | Proved C | Signed difference | Absolute or distance |
|---|---:|---:|---:|---:|
| Forward Euler | 0.9999999999308784 | 1 | −6.91216e−11 | 6.91216e−11 |
| SSPRK22 | 0.9999999999308784 | 1 | −6.91216e−11 | 6.91216e−11 |
| SSPRK33 | 0.9999999999308784 | 1 | −6.91216e−11 | 6.91216e−11 |
| Explicit midpoint | 0 | 0 | 0 | 0 |
| Classical RK4 | 0 | 0 | 0 | 0 |
| SSP(3,2) | 1.9999999999527063 | 2 | −4.729372e−11 | 4.729372e−11 |
| SSP(4,2) | 2.999999999974534 | 3 | −2.546585e−11 | 2.546585e−11 |
| SSP(6,2) | 4.99999999992724 | 5 | −7.275958e−11 | 7.275958e−11 |
| SSP(8,2) | 6.999999999970896 | 7 | −2.910383e−11 | 2.910383e−11 |
| SSP(12,2) | 10.99996566763366 | 11 | −3.433237e−5 | 3.433237e−5 |
| boundary_plus | 1.8189894035458565e-10 | E | [−1.81010596723e−11, −1.81010596452e−11] | 1.81010596452e−11 |
| boundary_minus | 0 | 0 | 0 | 0 |

**44 exact returns and four enclosures.** All four enclosures are
`boundary_plus`. NumSpec returned `C=null` with the following endpoints.

```text
lo = 2049638230204963823/10248191151036042893682802688
hi = 73786976297378697629/368934881437297544172580896768
```

Width ≈ 2.71051e−20. The lower certificate uses `100/500000000001`, below
lo. The estimate x is below lo, so the signed interval is [x−hi, x−lo]
and the distance is lo−x. Separately, the README's formula for output
B[2,0] gives the analytic value **2/9999999999**, inside E. It was used
as a probe center only in the diagnostics and never substituted for the
enclosure in the comparison.

For each of the 48 linked results, `evidence.check` verifies the lower
interval and either immediate sign loss past C or infeasibility at hi.
It checks the 36 positive certificates against the supplied tableaux.
At exact zero there is no positive certificate and the witness step is 1/2
despite hi = 0. For positive exact C, hi is a witness sample beyond C.

All 48 optional witnesses were present and produced negative output.
28 also had negative internal stages (SSPRK33, RK4 and all five SSP(s,2)
cases). RK4 cites internal stage 2 and uses a checked push to reach the
output. The other 11 methods cite the output directly. Replay checks the
function, stages, internal indices, output flag and full proof status against
the saved checks. A witness at one larger step alone cannot prove tightness.
NodePy supplies no native proof to replay.

## Separate controls and point evidence

The eight forward Euler controls returned `inf` four times at cap 0.5
(bits `7ff0000000000000`, cap-censored) and `1.0` four times at cap 2.
The sentinel gives no evidence of an infinite radius.

The grid reused 48 primaries and added 144 finite estimates, 36 per
repetition at cap 200. All four cells repeated identically. Each row below
counts distinct cases per repetition. Changes are second minus first,
with the range over positive changes only.

| Change | Held fixed | Increased | Unchanged | Positive range (approx.) |
|---|---|---:|---:|---:|
| tol 3e−16 → 1e−9 | acc 1e−10 | 12/12 | 0 | 1.00044e−9 to 3.434334e−5 |
| tol 3e−16 → 1e−9 | acc 1e−13 | 12/12 | 0 | 1.00000e−9 to 3.434328e−5 |
| acc 1e−10 → 1e−13 | tol 3e−16 | 9/12 | 3 | 1.80300e−11 to 8.14460e−11 |
| acc 1e−10 → 1e−13 | tol 1e−9 | 12/12 | 0 | 1.71418e−11 to 8.99725e−11 |

At both accuracies the three exact zeros stayed zero at strict tolerance.
At loose tolerance all three became positive, all 11 exact cases were
overestimated and the remaining estimate exceeded hi. See
`cases.<id>.pairs` in the summary for both settings, exact errors and
all four changes per repetition. For SSP(12,2), tightening acc alone
gave `10.999965667715106`. The default shortfall is exactly
9437209/274877906944, much larger than acc. Search width alone cannot
bound the distance to the true radius. The saved probes do not identify
a causal floating-point operation or reconstruct the bisection trace.

There were 36 point jobs once, with two recorded native decisions apiece.
Replay uses exact forward substitution for both the rational inputs and
the exact binary64 casts of A, b and r. It checks signed cast errors and
regenerates every indexed v, B and P row, including signs and tied matrix
minima. The following counts denote accepted points.

| Radii | Original v,P | Original v,B | Rounded v,P | Rounded v,B | Native 3e−16 | Native 1e−9 |
|---|---:|---:|---:|---:|---:|---:|
| Positive (33) | 18 | 18 | 16 | 16 | 18 | 33 |
| Zero (3) | 3 | 2 | 3 | 2 | 2 | 3 |

* At positive radii the strict native decisions matched the original
  predicates. All 15 infeasible points were accepted at loose tolerance.
  Only SSP(6,2) at 5 and SSP(12,2) at 11 changed feasibility on rounding.
  Internal v[1] changed from zero to −2⁻⁵⁴ and −2⁻⁵⁵ respectively.
  Both native tolerances accepted both points.
* At zero, midpoint and RK4 passed both predicates. For `boundary_minus`,
  P vanishes but B = K has negative output B[2,0] on both data sets.
  The native B test rejected at strict tolerance and accepted at loose
  tolerance. The numerical search starts at zero without testing it.
* The recorded NumSpec `am_at` and separate NodePy symbolic canonical
  comparisons each had zero mixed or mismatching entries in 36 probes.
  The symbolic calculation is auxiliary. The native radius algorithm uses
  binary64. Offline replay preserves those comparison reports and decisions
  without executing either package. Point samples cannot certify a supremum.

## Post hoc SSP(12,2) bisection check

This inference is outside the planned counts. [The check](posthoc.py) reads
the validated `summary.json` bytes from `offline.reconstruct(offline.load())`.
Run from the repository root under the same conditions as offline replay.

```sh
python3 -B -S research/ssp-comparison/posthoc.py
python3 -B -S research/ssp-comparison/test_posthoc.py
```

**Assumed control flow.** In NodePy 1.1.1, `absolute_monotonicity_radius`
in `runge_kutta_method.py` calls `bisect` in `utils.py` on [0, 200].
While `hi − lo > acc`, the search tests `0.5*(hi + lo)` with
`_is_absolutely_monotonic` at the supplied tolerance. Acceptance replaces
lo and rejection replaces hi. The predicate forms K from binary64 A and
b with a zero last column. It rejects if `|det(I+rK)| < tol`, otherwise
solves `(I+rK)B = K` and rejects if any entry of B or `(I−rB)e` is
strictly below `−tol`. All remaining cases pass. Bisection
returns lo. The wrapper returns infinity if `lo >= 200 − acc`, else lo.

**What the returns force.** In each of repetitions 0–3 at `tol=3e-16`,
the finite, uncensored lower returns were exactly
`3023647539175/274877906944` for `acc=1e-10` and
`3096215080138125/281474976710656` for `acc=1e-13`. Put
`h = 200/2²¹ = 25/2¹⁸`. Both accuracies are smaller than h, so at least
21 halvings occur. Through step 21, scaling by 2¹⁸ makes every endpoint
and width an integer below 2²⁶ and every endpoint sum below 2²⁷.
Halving these sums is exact too. This needs at most 27 significant bits
of binary64's 53.

All eight returns satisfy `115342h < lo < 115343h`. The final lo belongs
to every nested bracket. Only one level-21 bracket contains that interior
point. Its upper endpoint has odd grid index 115343, so it was the new
midpoint on step 21 (level-20 indices are even). It became hi, hence was
rejected. This needs neither a monotone predicate nor any reconstruction
of later decisions.

**Separate point evidence.** At the same tolerance a separate native call
accepted the predeclared near point, strictly above the rejected midpoint.

```text
11 − 9/262144 = 2883575/262144 < 6192449487633869/562949953421312 = float(11 − 10⁻¹²) < 11
```

A common monotone cutoff accepting the higher radius would also accept
the lower one. These outcomes across processes therefore cannot share
such a cutoff. They establish neither a reversal within one run nor a
specific numerical cause or a general reliability claim.

**Rational checks.** At both radii and separately at 11, we use
`probes.canonical` to check (v,B) and (v,P) over rationals with original A, b and r,
then with their exact binary64 casts. For an independent entrywise check,
let a be the constant below the internal diagonal, b the common output
weight and `d = 1 − ra`. Summing the geometric series in each row gives
the following zero-based formulas, with B zero elsewhere and P = rB.

```text
i = 0,…,11     v[i]  = d^i                    B[i,j]  = a d^(i−1−j)  for j < i
output         v[12] = 1 − (b/a)(1 − d^12)    B[12,j] = b d^(11−j)   for j < 12
```

At the midpoint and near point, both inputs have `0 < b < a` and `0 < d < 1`,
so both predicates pass. At 11 the original has d = 0 and passes. The
rounded tableau has `v[1] = d = −2⁻⁵⁵` and fails both exact predicates,
despite recorded native acceptance. This endpoint is unnecessary for
the cutoff argument.

## Recorded costs

All 345 slots ran with a 120 s limit per process. These historical totals
include startup, imports, preparation, serialization and shutdown. CPU and
wall times are seconds. Peak RSS is the largest individual child value.
The phase column is already included in wall time.

| Budget | Slots | Wall | User | System | Peak KiB | Selected phase (s) |
|---|---:|---:|---:|---:|---:|---|
| Preflight | 1 | 11.4281 | 9.9251 | 0.5328 | 110956 | pins 1.6176 |
| Primary NodePy | 48 | 512.6958 | 402.2874 | 12.5979 | 112608 | native 0.5353 |
| Primary NumSpec | 48 | 516.8000 | 410.3196 | 12.7560 | 111384 | native incl. evidence 6.4151 |
| Caps | 8 | 111.7585 | 69.7861 | 2.2867 | 111140 | native 0.0600 |
| Sensitivity | 144 | 1950.6132 | 1285.2054 | 42.3444 | 111224 | native 2.8540 |
| Points | 36 | 372.4683 | 300.8575 | 9.4097 | 109928 | point 1.5020 |
| Generation | 12 | 128.2483 | 102.0934 | 2.9856 | 109400 | generation 1.4358 |
| Evidence replay | 48 | 5.0071 | 3.8552 | 0.7718 | 20896 | replay 0.5833 |
| All | 345 | 3609.0193 | 2584.3297 | 83.6851 | 112608 | imports 3379.6445 |

The instrumented generation pass matched all four primary result hashes
per case. Its nine certificate calls took 0.293105 s and 12 witness calls
0.296510 s in total, nested in that pass. Historical replay used separate
processes. The run and replay trailers include driver work through record
writes (3606.1212 s and 5.0575 s). They overlap the child totals. Setup,
standalone checks, sealing and summary reduction are outside these budgets.

Request, response stream and stderr totals were 119266, 470431 and 0 bytes.
The raw and replay ledgers occupy 515795 and 48631 bytes including headers
and trailers (556222 combined attempt-line bytes). The summary is 190435
bytes. Its per-case `costs` include phase ranges and totals for every budget.

### Wall seconds per attempt, minimum–maximum over four repetitions

| Tableau | Primary NodePy | Primary NumSpec | Evidence replay |
|---|---:|---:|---:|
| Forward Euler | 8.881–14.834 | 8.052–14.056 | 0.085–0.124 |
| SSPRK22 | 8.386–12.890 | 6.756–14.446 | 0.087–0.090 |
| SSPRK33 | 6.527–12.905 | 7.595–11.853 | 0.085–0.122 |
| Explicit midpoint | 6.713–11.383 | 7.658–12.030 | 0.087–0.091 |
| Classical RK4 | 8.119–14.708 | 8.242–12.373 | 0.092–0.097 |
| SSP(3,2) | 6.846–13.850 | 6.564–13.480 | 0.088–0.104 |
| SSP(4,2) | 8.690–12.717 | 7.176–10.716 | 0.089–0.168 |
| SSP(6,2) | 9.538–11.041 | 8.868–11.906 | 0.097–0.144 |
| SSP(8,2) | 9.734–11.400 | 8.813–10.637 | 0.112–0.179 |
| SSP(12,2) | 5.957–11.443 | 9.637–14.485 | 0.161–0.169 |
| boundary_plus | 6.819–21.872 | 7.299–40.356 | 0.088–0.090 |
| boundary_minus | 9.845–14.582 | 8.800–14.436 | 0.087–0.090 |

Both primary processes imported both packages. Shared caches were warm,
machine load is unknown and evidence requirements differ. The measurements
describe this run only.
