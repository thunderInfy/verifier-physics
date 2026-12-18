# Matched Burgers LF range checks, protocol 1

Frozen after the known pilot and before implementing the comparison. This
is a post hoc diagnostic on **one** input box. No held-out evidence,
independent case counts, speed ranking or horizon-scaling inference.
Both adapters extend the native questions described in README.md. Keep
the original full smoke separate and outside the comparison.

## Questions

Use Phocus 0f3d7485fb59e7f5866fa4b425f88213e8e1614d and NumSpec
d95dd93238ca7dce9dbd975f4f0ad31a95df5534. At i = 0,…,19 put x = 2i.
B is the real Cartesian product of closed intervals centered at
3x max(15−x,0)/200 with radius 1/20. Take Δt = 1, Δx = 2, λ = 1/2.
Simultaneously update from old values by

    F(a,b) = (a²+b²)/4 − (b−a)/(2λ)
    H(L,M,R) = M − λ[F(M,R)−F(L,M)].

Dirichlet copies each endpoint's own initial value throughout. Periodic
wraps across sites 19 and 0, updating every site.

* **Original derived question.** For every real initial vector in B,
  every site and every n = 1,…,25 under Dirichlet, does the value belong
  to J = [−1/16,7/8]? Exclude n = 0.
* **Sensitivity.** For each boundary and k in {1,5}, let U be the maximum
  over sites at row k from the upper corner of B by independent rational
  flux differences. For each t in {U−ε, U, U+ε}, ε = 1/10⁸, ask the same
  universal question on n = k,…,25 with [−1/16,t]. Keep these 12 heavily
  dependent queries separate from J.
* **Propagation.** One further question per boundary. At n = 5 only,
  for all initial vectors and sites require membership in the site's
  own [lᵢ−ε,hᵢ+ε], where l and h are the exact lower and upper corner
  runs at row five. Keep both questions separate from sensitivity.
  Record all signed lower and upper differences from the unpadded hull.
  Positive outward slack measures looseness, negative indicates possible
  undercoverage even if the padded check passes.

## Argument and evidence

Check B and every intermediate pair through row five for order and
containment in [−2,2], including endpoints. On this box the partials
(1+λL)/2, 0, (1−λR)/2 are nonnegative. Copies are projections and wrapping
only selects neighbors. Constants are fixed by flux cancellation and
copies. Thus the two corner trajectories bound every trajectory by
induction and attain each component extremum despite later correlations.
For **both** adapters check a global target interval is ordered, within
the CFL box and invariant by the same algebra, including boundaries.
Test only row k against it. Inclusion persists through 25. A strict
corner miss at k gives a witness including initial vector, site, time
and value. No constant-interval shortcut for propagation.

Use separate independent exact reconstruction of inputs, thresholds,
bounds and witnesses without either package. Give query evaluators actual
rational targets only, never oracle decisions. Compare finite stored
endpoints exactly, without rounding targets. Retain raw bounds and
initial profile errors against B. The floating input may differ from B.
Report discrepancies independently. An enclosure overrun is unknown.
Independent validation neither certifies floating arithmetic nor upgrades
an inconclusive answer.

* Phocus uses the native synthesized LF path for five updates. Validate
  both boundary paths and check Dirichlet prefix parity with the original
  26-row smoke outside measurement. Retain native CFL and TV upper where
  available. Distinguish numerical inclusion from proof.
* NumSpec recomputes exact consistency and order checks on the pinned
  spec, iterates both corners with scalar_step and restores copied ends
  when needed. Charge the checked grid argument to the adapter.
  Separate exact inclusions and strict violations, independently replay
  witnesses. Neither tool alone establishes this extended theorem.

## Execution and accounting

Verify pinned sources and wheel versions. Inspect before executing. Use
fresh offline network-isolated processes, one CPU, 120 s wall and 2 GiB
address space each. Two repetitions in Dirichlet then periodic order.
Start with Phocus on Dirichlet and NumSpec on periodic in repetition one,
reverse both in repetition two. Eight planned primary attempts, no retries.
Each computes rows 0…5 once for its side and boundary including first-use
proofs. Share that batch across all applicable questions. No lookup timing
as a solve. Record end-to-end wall, CPU, peak RSS, bytes, exits, errors
and timeouts, itemizing imports, input, adapter, solve, checking and
output. Separate setup, target construction and independent validation.
Keep native diagnostics separate. Count every planned attempt including
failures and censored runs. Distinguish unsupported, translation, setup,
resource and other errors from unknown and from evidence categories.
Report joint support alongside planned denominators at matching strength.
Keep raw logs private pending review.

Before harness review exercise only the original published Dirichlet
smoke and J, tiny synthetic tests and structural planning. No additional
real-data queries, thresholds, comparison timings or results archive.
