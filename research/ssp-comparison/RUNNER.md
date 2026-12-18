# Paired radius pilot driver

The frozen README defines the target, cases and settings. This implements
its reviewed plan for a future measurement. All inputs are known. There is
no speed ranking, solver selection or cohort result here.

## Reproduction

Use the frozen Linux and wheel prerequisites, with a kernel supporting
pidfd_open (5.3+) and /proc. Use a clean checkout with Git objects for the
frozen tree and pinned package. Run each command separately at the repository
root. Setup is the supplied wheel-only setup after checking its script and
lock. Use a fresh label for the miniature.

```bash
bash research/ssp-comparison/cli.sh setup
bash research/ssp-comparison/cli.sh preflight
bash research/ssp-comparison/cli.sh dry
bash research/ssp-comparison/cli.sh test
bash research/ssp-comparison/cli.sh run --smoke miniature
bash research/ssp-comparison/cli.sh replay miniature
bash research/ssp-comparison/cli.sh summary miniature
```

Dry prints the complete schedule as JSON without importing either solver.
Test uses the structural plan, tiny synthetic data and simulated failures.
The miniature runs one primary pair each for SSPRK22 and explicit midpoint,
the two forward Euler caps, and two replay slots. It omits the grid, point
and instrumented passes.

Only after the measurement freeze, the full commands would be

```bash
bash research/ssp-comparison/cli.sh run paired
bash research/ssp-comparison/cli.sh replay paired
bash research/ssp-comparison/cli.sh summary paired
```

Keep outputs local pending review. Labels consist of lowercase letters,
digits, underscores or hyphens, starting with a letter or digit. Run creates
a fresh mode-0700 directory inside ignored `.scratch`. Replay writes a new
ledger there. Neither command resumes, replaces, or retries. An interrupted
or damaged ledger is incomplete. Retain it for review. Summary writes
deterministic JSON to stdout and can be regenerated from both complete ledgers
with the same code and input bytes.

## Budgets and timing

One host, serial execution, one child per job. The same interpreter,
single-thread settings and cache locations apply throughout. A bounded
preflight checks frozen files, zip member names and bytes against a fresh
pinned Git archive, interpreter, distribution versions and installed Python
and shared library files against wheel RECORD hashes. It runs the shared
exact input check on all cases and records signed cast deltas, CPU, BLAS
build information and versions. Wheel archive hashes are enforced at setup.
The preflight warms shared caches. There is no cache flush between jobs.

| Budget | Slots | Scope |
| --- | ---: | --- |
| Preflight | 1 | Included in run |
| Primary | 96 | Four repetitions of 12 adjacent pairs |
| Cap | 8 | Two separate NodePy caps per repetition |
| Sensitivity | 144 | Three further NodePy settings per pair |
| Point | 36 | Three radii per case, both tolerances per point |
| Generation | 12 | One instrumented NumSpec pass per case |
| Replay | 48 | One per primary NumSpec result, missing if no return |

Each child has 120 seconds including startup, input, output and teardown.
The 345 slots therefore budget up to 11 h 30 min of child wall time, plus
driver overhead and any termination latency. Installation, standalone checks
and reduction are separate from these budgets. Primaries run first in
manifest order in each repetition. NodePy starts on even zero-based case
index plus repetition, NumSpec on odd. Each starts twice per case. Controls
follow in fixed order, then diagnostics. There is no balancing claim for
the controls.

Both native sides import the supplied pilot, which imports both packages.
Each prepares and checks only its own representation after preflight. NodePy
calls the same native method directly so invalid values can be retained.
The only inputs to the timed adapters are tableau data and native settings.
Only point jobs receive a probe radius. Generation wraps the two evidence
functions in memory for one process. Its durations are nested in its own
pass. Its result digest is compared with each primary return, without adding
a fifth primary or a second evidence set.

Elapsed times are monotonic nanoseconds. Each JSON line records child user
and system seconds and peak KiB from Linux wait4, exit code (negative signal
on termination), request, response stream and discarded stderr byte counts.
Phase markers retain partial time on failure. Startup includes staging and
the initial standard library imports. Native time brackets just the radius
call, inclusive of bundled NumSpec evidence. A killed call can only be timed
from its last marker. Serialization includes response encoding and flush.
Run and replay elapsed totals also cover parent work through record writes,
excluding final sealing. Ledger record bytes count encoded attempt lines.
Phase and attempt totals overlap. RSS peaks are maxima. Spawn failures have
no child usage. Inspect individual raw lines for partial or failed phases.
No exception text, paths, host names or environment dump are collected.

## Reading the records

Each of `raw.jsonl` and `replay.jsonl` has a header, one line per slot in
schedule order and a count and elapsed trailer. The replay header links the
raw SHA-256. Code hashes, regenerated jobs, unique JSON fields, exact count,
ordered matching and file digests catch accidental edits and omissions.
A missing native return yields a missing replay slot. A checker rejection
is recorded, remaining checks proceed, and replay exits unsuccessfully after
sealing. Summary still shows the failures. An unproved bound is a separate
outcome. Sidecars cannot authenticate records against deliberate rewriting
of both files. Replay cannot reproduce past timings, verify machine load,
authenticate solver provenance, or certify the numerical estimates.

Fractions are reduced strings. NodePy returns include raw text, an integer
flag, binary64 bits in big-endian hex and the finite exact binary rational.
The positive infinity sentinel is cap-censored. NaN and negative infinity
are nonfinite failures. Settings use round-tripping JSON numbers. Null C
means an enclosure. For positive exact C the returned hi is a sample beyond
C. At zero the witness step may differ from hi. Keep the raw binding list
and narrative as native annotations, independent of the sign proof.

Replay runs in a fresh isolated interpreter with site packages disabled.
It checks the folded canonical form at the certificate radius, convexity,
ratios and reconstruction against every supplied stage. It evaluates the
single-valued witness on every stage and checks forward Euler images on
the nonnegative half-line, including the stated default elsewhere. It
separates negative internal stages from negative output. For a push it also
reconstructs the original scalar function and checks the claimed lowering.
A missing optional witness is null. It supplies no tightness argument.

For an endpoint L, triangular polynomial substitution at r = L − x builds
v and B. On 0 ≤ x ≤ L, P = (L − x)B has a nonnegative first factor.
Nonnegative coefficients of v and B therefore suffice for feasibility.
At zero check v and P directly, allowing signed B. For exact C = L, replace
x by −h and account for the factor C + h. One negative leading term proves
failure for every sufficiently small positive h. Otherwise tightness stays
unproved. For an enclosure, check the lower interval and exact infeasibility
at hi. This does not identify an exact root. The certificate at r may be
below lo. Replay checks the bound independently of the native root search.

The report counts completed primary calls in pairs (including a cap return)
and, conservatively, compares only finite estimates paired with a proved
baseline. Every repetition has its full denominator and exclusions. Within
a case, the primary and three other cells show exact signed and absolute
differences or signed intervals and distances. Changes always subtract the
first listed level from the second at fixed other setting. No setting wins
by construction. Point predicates are ordered v,P then v,B. Raw point rows
give indexed values, signs and all minimum columns in each matrix, including
zeros. Auxiliary comparisons list mixed or mismatching entries. The two
native tolerance checks use the rounded radius. Point diagnostics, replay
and generation checks never count as primary measurements.
