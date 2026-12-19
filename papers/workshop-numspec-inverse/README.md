# Finding sharp Courant bounds and constructing optimal fluxes in NumSpec

Working draft. [main.tex](main.tex) compares the two updates,
[forward.tex](forward.tex) derives the sharp bound for the given flux and
[inverse.tex](inverse.tex) constructs an optimal flux and finds the range
of fourth values among all optimizers for the worked example.
[Appendix A](fourth.tex) gives the exact range for arbitrary
nonnegative observation parameters at the optimal CFL number.
[Appendix B](price.tex) gives the exact CFL cost of prescribing all four
values. For the three local Rusanov observations at unit scale, requiring
`F(1,−1) = 2` lowers the optimum from `1/2` to `2/5`.
We used AI assistance for drafting and formalization.

## Build the paper

Run from the repository root with the Tectonic resources already cached.
The PDF, extracted text and log stay outside the source tree.

```sh
out=$(mktemp -d)
tectonic --only-cached --keep-logs --outdir "$out" papers/workshop-numspec-inverse/main.tex
pdftotext -layout "$out/main.pdf" "$out/main.txt"
```

The two references use entries `leveque2002` and `rusanov1961` in the
[archived bibliography](../workshop-sclit-2027/references.bib). The latter
entry gives 1962 as the year of the cited edition. The archived
[Rusanov section](../workshop-sclit-2027/rusanov.tex) already gives the
sharp bound. Here we ask how to compute it without a proposed value.

## Offline proof replay

The [cached reproduction record](../../research/numspec-semantics/reproduction/README.md)
covers the original forward and inverse results at
`ca08010f20ca58ef9e8df201cf6765ef171a3fd6` and a separate 68-report
check at `4502bcaf2b26320de8f045743222f36099d2a564` of the fourth-value
interval when the sum constraint binds.

Appendix A uses the [fourth-value proofs](../../research/numspec-semantics/fourth-value/README.md)
in Git tree `952858418548a7e85288ae593a3f33545d65c839`.
Neither earlier replay covers the six additional results in
`fourth-value/Slack.lean` or the four-observation theorem in Appendix B.
The appendix commands below are separate checks. We claim no independent
clean replay of these extensions.

Paths below are relative to [research/numspec-semantics](../../research/numspec-semantics)
unless stated otherwise. Run the commands from the repository root with
`uv`, Python 3, the [pinned toolchain](../../lean/lean-toolchain) and matching
prebuilt dependencies. The drivers use `lean/.lake/packages/*/.lake/build/lib/lean`
by default or an absolute list of library directories in `LEAN_PATH`.
They assemble source fragments in memory and run Lean on standard input.

### Given a file

The first command checks the [archived file](../sclit-2027/local.json).
The second includes deletion of the proposal and both parts of the
independent Rusanov statement. The last two check the tie and the
discovery examples separately.

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/pipeline/check.py papers/sclit-2027/local.json
uv run --offline --no-project --no-cache python -B research/numspec-semantics/pipeline/check.py
uv run --offline --no-project --no-cache python -B research/numspec-semantics/pick/replay.py
uv run --offline --no-project --no-cache python -B research/numspec-semantics/discover/replay.py
```

The expected file result uses `z,l,r` for the paper's triples Z, A, B
in left, center, right coordinate order.

```text
certified radius=1/3 z=(1, (-1, 1)) l=(0, (-1, 0)) r=(0, (0, 0)) proposal=1/2 refuted
```

Only `scheme.numerical_flux` can vary in each of two literal layouts.
Keep the named claim, whitespace and final LF of the archived file.
The second layout replaces the entire claims block by the following
line including two leading spaces.

```text
  "claims": {}
```

The expression must be printable ASCII without double quotes or
backslashes. The grammar admits no spaces, unary signs or numeric
atoms. The parser must succeed and the tree must spell the input
byte for byte. Here D is one digit from 1 to 9.

```text
E ::= T | E "+" T | E "-" T
T ::= Q | T "*" Q | T "/" D
Q ::= A | A "^2"
A ::= "uL" | "uR" | "(" E ")" | "abs(" E ")" | "max(" E "," E ")"
```

Decoding failure gives `malformed`. Failure to resolve even one sector
gives `unsupported` with no monotonicity verdict. A resolved expression
that fails real consistency gives `inconsistent`. The sharp result
requires `certified`. A checked status can exit successfully, while
input, Lean or report errors are command failures.

The following declarations are under `NumSpec`. A certificate concerns
ordered pairs of real triples in the same closed box at each fixed
positive step ratio.

| Claim | Files and declarations |
| --- | --- |
| Layout, spelling and preservation of real values | `decode/Decode.lean` has `Decode.decode_iff` and `decode_delete`. See `text/Parser.lean` for `Text.parse` and `text/Grammar.lean` for `Text.Tree.correct`. |
| From bytes to a sharp result | `pipeline/Pipeline.lean` has `Pipeline.run`, `success_iff`, `sound`, `Spec.sharp`, `Spec.counterexample`, `Spec.verdict` and `delete`. In `pipeline/Display.lean`, `Pipeline.Input.checked` proves equality with the displayed data by kernel reduction. |
| Removing the proposed half | `pipeline/Regression.lean` has `Pipeline.Input.submitted`, `stripped`, `compilation` and `paper`. The same certificate survives, with no verdict. |
| Sector and consistency tests | `rays/Evaluate.lean` has `Rays.selectMax` and `quadratic_sound`. See `sectors/Check.lean` for `Sectors.coefficients`, `classify/Classify.lean` for `Classify.spec` and `discover/Burgers.lean` for `Discover.samples_iff`, `accepts_iff` and `burgers_spec`. |
| Common center and boundaries | `center/Check.lean` has `Center.endpoints` and `sound`, `center/Glue.lean` has `glue` and `center/Sharp.lean` has `certify`, `lower_sound` and `step_iff`. |
| Maximum and selected sign | `pick/Select.lean` has `Pick.select`, `dominates` and `lower`. See `pick/Positive.lean` for `one_le_M` and `pick/Examples.lean` for `Pick.Examples.local_tie`. |
| Two segments, including the zero bound | `transfer/Endpoints.lean` has `Transfer.endpoint_transfer`. See `join/Positive.lean` for `Join.positive_delta`, `join/Zero.lean` for `zero_delta`, and `rays/Certificate.lean` for `Rays.check` and `sound`. |
| General discovery | `discover/Solve.lean` has `Discover.solve`, `spec`, `step_iff` and `counterexample`. The raw unlimited case cannot pass the Burgers consistency test. |

### Given three observations

The same consistent flux must give a monotone update for every positive
step ratio. The commands cover the general theorem against the supplied target,
rational synthesis at unit scale and the two fluxes in the illustration,
respectively.

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/inverse-target/replay.py
uv run --offline --no-project --no-cache python -B research/numspec-semantics/rigidity/inverse/replay.py
uv run --offline --no-project --no-cache python -B research/numspec-semantics/rigidity/inverse/blend/replay.py
```

The declarations below are under `NumSpec.Rigidity`.

| Claim | Files and declarations |
| --- | --- |
| Necessary conditions without regularity assumptions | `rigidity/Rigidity.lean` has `UnderCFL.center`, `J_step`, `J_upper`, `axis_upper`, `nonneg_bound`, `nonpos_bound` and `quadratic_increment`. The paper applies the same subdivision argument directly to both axes. |
| Real construction and optimum | `rigidity/sharp/Sharp.lean` contains `Sharp.E`, `E_center` and `shifted_sq`. In `rigidity/joint/Joint.lean` see `Joint.flux`, `G_center`, `flux_underCFL`, `necessary`, `exists_iff`, `radius_isGreatest` and `simultaneous`. |
| Executable synthesis and failure | `rigidity/inverse/Inverse.lean` has `Inverse.synthesize`, `compile_quadratic`, `eval_compile`, `synthesize_complete`, `synthesize_sound`, `Solution.optimal` and `rejected_iff`. Failure excludes every positive bound for any consistent real competitor. The output is a rational expression tree and certificate. No file serialization is required. |
| Measurements, bounds, fourth value and rejected observation | In that file see `Inverse.Examples.local_observations`, `local_third`, `synthesized_half` and `rejected_sample`. |
| Opening comparison and all eight rays | `rigidity/inverse/blend/Blend.lean` has `Blend.G_eq_joint`, `same_sign`, `mixed`, `agreement`, `paper_inputs`, `paper_box`, `paper_values`, `optimizer_values` and `step_iff`. Use blend parameters 0 and 1. |

### Appendix A. The fourth value at the optimum

For `a,b,z ≥ 0` and `t > 0`, prescribe `F(t,0) = A = (1+a)t²/2`,
`F(0,−t) = B = (1+b)t²/2` and `F(−t,t) = −zt²/2`. Put
`d = max(a,b,(a+b+z)/2)` and `δ = 2d − a − b − z`. At the optimal
CFL number `c = 1/(1+d)` the exact interval is

```text
max(A,B) ≤ F(t,−t) ≤ A + B + min(1,δ)t²/2.
```

The observations at one scale suffice for the bounds. For every
coefficient `k` in the interval at `t = 1`, one fixed optimizer gives
`F(t,−t) = k t²` and matches the three observations at every positive
scale. The witnesses are real functions.
This result concerns only the optimum and does not establish compilation
of the family into solver expressions.

For local Rusanov, `δ = 0` and `c = 1/2`, giving `[3t²/4, 3t²/2]`.
With positive slack the bound from `W` allows an extra `δt²/2` above
`A+B`, but a single center move limits the gain to `t²/2`. At `t = 1`
the bounds agree for `(2,0,1)`, giving `[3/2,5/2]`. For `(5,0,1)` the
second bound lowers the upper endpoint from the `W` estimate of `11/2`
to `4`, giving `[3,4]`.

The [focused replay](../../research/numspec-semantics/fourth-value/replay.py)
checks 74 axiom reports, including the previous 68 and six from
`fourth-value/Slack.lean`. Run it separately from the inverse target.

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/fourth-value/replay.py
```

The declarations below are in `NumSpec.Rigidity.Fourth`.

| Claim | Files and declarations |
| --- | --- |
| Lower bound and optimal family | [Fourth.lean](../../research/numspec-semantics/fourth-value/Fourth.lean) has `lower_bound`, `T_consistent`, `T_values`, `T_fourth`, `T_one`, `T_underCFL`, `optimal` and `simultaneous_minimum`. |
| Local Rusanov data and both endpoints | `fourth-value/Fourth.lean` has `rusanov_data`, `rusanov_optimal` and `rusanov_endpoints`. |
| Two center moves and subdivision | [Interval.lean](../../research/numspec-semantics/fourth-value/Interval.lean) has `W_step`, `W_upper`, `upper_bound` and `upper_bound_of_binding`. |
| Attainment across scales and exactness when the sum binds | `fourth-value/Interval.lean` has `simultaneous_interval` and `interval_iff`. |
| Rusanov interval and one optimizer per coefficient | `fourth-value/Interval.lean` has `rusanov_interval_iff` and `rusanov_simultaneous`. |
| Two upper bounds and exact range for all nonnegative parameters | [Slack.lean](../../research/numspec-semantics/fourth-value/Slack.lean) has `optimal_upper_bound` and `full_interval_iff`. |
| One flux across scales from a prescribed value or coefficient | `fourth-value/Slack.lean` has `simultaneous_full_interval` and `simultaneous_coefficient`. |
| Unit examples with slack 1 and 4 | `fourth-value/Slack.lean` has `slack_one_interval` and `slack_four_interval`. |

### Appendix B. Prescribing all four values

The [normalized proof](../../research/numspec-semantics/four-data/Four.lean)
uses `a = 2A/T − 1`, `b = 2B/T − 1`, `z = −2C/T` and `k = w/T` with
`T = t²`. See the [proof map](../../research/numspec-semantics/four-data/README.md)
for `NumSpec.Rigidity.Four.exists_iff`, `radius_isGreatest` and `simultaneous`.
The [raw proof](../../research/numspec-semantics/four-target/Bridge.lean)
translates the observations and the five terms of the maximum back to
the supplied statement. Its `IndependentFour.fourObservationClaim` gives
the feasibility conditions, exact positive interval and one maximizing
flux across scales.

Run the [standalone replay](../../research/numspec-semantics/four-target/replay.py)
from the repository root. It checks the claim and target hashes and
requires 100 ordered axiom reports, 83 inherited (including nine from
the normalized proof) and 17 new.

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/four-target/replay.py
```

### What the independent statements test

* The [Rusanov target](../../research/next-paper/independent-target/full/target.lean)
  defines its own flux, order and box. In `pipeline/Regression.lean`,
  `Pipeline.Input.target_i` and `target_ii` use `File.update_eq` in
  `file/File.lean` and `Paper.update_eq` in `Bridge.lean` to prove
  monotonicity for positive bounds through one third and strict failure
  above it at every positive ratio. The singleton case follows separately.
* The [inverse target](../../research/numspec-semantics/inverse-target/Target.lean)
  translates the [general claim](../../research/numspec-semantics/inverse-target/claim.tex).
  In `inverse-target/Bridge.lean`, `IndependentInverse.inverseCFL` combines
  `feasibilityEquivalence`, `attainedOptimalValue` and `simultaneousAttainment`.
  `supportsCFL_iff` retains positivity. `flux_piecewiseQuadratic` gives six
  pieces where the target permits any finite selector of polynomials of
  total degree at most two. The replay checks the hashes of both supplied
  inputs.
* The [four-observation target](../../research/numspec-semantics/four-target/Target.lean)
  is a third translation, from a [separate reading](../../research/numspec-semantics/four-target/README.md)
  of the [draft claim](../../research/numspec-semantics/four-target/claim.tex).
  The claim writes `W` for the fourth value. Appendix B uses `w` because
  `W(t) = w − C` already denotes a difference.

Rational synthesis, the opening comparison, agreement on the eight rays
and the appendix results have separate proofs outside the three-observation
target. The example for `λ = 1` alone, changing three values
of `E`, is a hand calculation outside the Lean checks.

The [forward record](../../research/next-paper/independent-target/full/README.md)
and [inverse record](../../research/numspec-semantics/inverse-target/README.md)
document the first two readings. Lean checks the translated statements.
Readers must judge their fidelity to the prose. These checks establish
neither independent discovery nor priority.

Trust file selection, binary input, source assembly and transport, the
pinned Lean kernel and libraries, the replay drivers and output rendering.
The drivers check axiom reports against `propext`, `Classical.choice` and
`Quot.sound`. The layouts and interpretation of the claim are manual choices.
The proofs do not establish parser completeness, general JSON support,
equivalence to the existing command-line checker, verification of that
entire checker, floating-point behavior, accuracy or convergence.
