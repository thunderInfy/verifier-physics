# Post hoc TVD comparison

[Protocol](PROTOCOL.md) fixes the question, selection, reduction and budgets.
The authors knew historical outcomes. The two independent implementations
received projected formulas and mathematical instructions including the
reduction. [Provenance](PROVENANCE.md) records their inputs and assumptions.
This diagnostic makes no claim of novelty, speedup, general verifier
improvement or formal certification. It leaves all historical results and
denominators intact.

## Before review

From the repository root, use unoptimized Linux Python 3.12 with the locked
development wheels cached locally. Solver tests and runs need Linux pidfds,
`/proc` and CPU affinity support.

```sh
uv run --offline --frozen python -B research/sclit-tvd/tvd_encoder.py --self-test
uv run --offline --frozen python -B research/sclit-tvd/tvd_check.py --self-test
uv run --offline --frozen python -B research/sclit-tvd/test_synthetic.py -v
uv run --offline --frozen python -B research/sclit-tvd/study.py prepare
```

The tests use invented data only. Preparation verifies both source hashes
before executing the generator, joins 516 unique IDs, reconstructs complete
selected specs and checks both JSON byte hashes. The generator also produces
expectations. Only the five projected fields enter translation and independent
structural validation. The checker parses all 38 inputs, interpolates and
verifies the 36 linear proposals and recognizes the two wide rejections.
Preparation stops there. An optional new directory argument saves
`input.json` and `queries.json`. No Git history is needed.

## After review and a frozen commit only

Record the commit separately. Use a fresh directory for the single primary run.
Keep its files together outside version control.

```sh
uv run --offline --frozen python -B research/sclit-tvd/study.py run tvd-primary
uv run --offline --frozen python -B research/sclit-tvd/study.py replay tvd-primary
```

* The parent verifies installed wheel versions against the pins and `uv.lock`.
  All children inherit the first available logical CPU. Supported rows alternate
  Z3 first and cvc5 first. There are 72 sequential attempts with no retries.
  Each isolated child reads just the common SMT body after removal of the
  single terminal check. Each solver issues one API check after successful parsing.
* `attempts.jsonl` is flushed and synced after each child. It records original
  and body hashes, byte counts, limits, exit code (negative for signals),
  normalized diagnostics and exact rational models. Native error text is
  discarded to avoid leaking paths. Explicit allocation failures are recorded
  separately. A signal alone cannot establish memory exhaustion.
* Child wall time runs from before process creation through reaping, including
  startup, parsing, checking and model extraction. The parent enforces a 60 s
  deadline, subject to scheduling and process creation delays. The 2 GiB
  address-space cap applies before exec. Linux `wait4` gives per-PID user plus
  system CPU and peak RSS in KiB, which may include the pre-exec footprint.
  Failed spawns have no child usage. Byte counts cover SMT and child streams.
* `manifest.json` gives phase wall and parent CPU times in ns. Collection
  includes logging. Checking includes log validation and original-expression
  replay. Totals span run entry through report writing and log verification,
  excluding CLI startup and final manifest serialization. Total CPU adds
  measured child CPU. CPU model, logical CPU and start/end system load provide
  context. Cache warmth and contention are uncontrolled. No caches are flushed.
* `report.json` gives per-ID evidence and separate counts for each solver,
  both checked and agreeing (each denominator 36), and direct tests (2).
  SAT needs strict growth on periodic 000111 at the supplied admissible step.
  UNSAT needs a matching affine identity and both closure bounds. Only wide
  rejections use periodic 01 at the upper endpoint. No growth there leaves
  the question open. Invalid evidence gets no credit and implies no converse.
  Archive verdict and historical sentence relation are attached last.
  Disagreements compare definite claim directions, including raw solver
  answers. Invalid checks are also flagged separately.
* Replay regenerates both projections, checks digests, versions, attempt
  identities, order, counts and response structure, then recomputes the
  exact checks and report without solver calls. It refuses incomplete or
  inconsistent bundles. Local hashes detect corruption. They cannot prove
  log authenticity, execution, resource use or solver correctness.

## Separate post hoc observation for g230

For a conservative triple at a fixed admissible step, the weights sum to one.
If all are nonnegative, the triangle inequality proves TVD on every periodic
grid. Otherwise both signs occur and the absolute sum exceeds one. On a
five-cell ring take a block of ones in zeros. Its differences are opposite
unit impulses. If the outer weights have product at most zero, use a block of
length two. The two translated responses overlap only at the outer taps,
where subtraction loses no absolute mass. If the outer weights have the same
strict sign, the center has the opposite sign. Use a block of length one.
Each overlap then pairs adjacent weights of opposite signs, again without
loss. Thus the five-cell test suffices under this premise. The primary
six-cell argument works without conservation. This observation supplies
no case verdict and does not enter the harness.
