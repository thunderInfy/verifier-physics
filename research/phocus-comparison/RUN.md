# Running protocol 1

Read [the freeze](PROTOCOL.md) and [the pilot](README.md) first. Use the
repository root and a fresh ignored scratch directory on Linux x86-64
with pidfd support, CPython 3.12.3, uv 0.13.4 and bubblewrap 0.9.0.
Use a checkout containing the pinned NumSpec commit. No project sync.

## Review commands

```sh
d=research/phocus-comparison
s="$d/.scratch"
mkdir -p "$s/home" "$s/cache" "$s/tmp"
export HOME="$PWD/$s/home" TMPDIR="$PWD/$s/tmp" XDG_CACHE_HOME="$PWD/$s/cache"
export UV_CACHE_DIR="$XDG_CACHE_HOME/uv" UV_PYTHON_DOWNLOADS=never
uv run --offline --no-project --python /usr/bin/python3 python -B "$d/pilot.py" -v
uv run --offline --no-project --python /usr/bin/python3 python -B "$d/test_matched.py" -v
uv run --offline --no-project --python /usr/bin/python3 python -B "$d/runner.py" plan
```

The plan only enumerates batches. Tests use tiny fixtures, including
subprocesses for failure accounting. They never need the native packages.

For the optional smoke use the pilot README's commands from
`git clone --no-checkout` through `uv venv` inclusive. Inspect the pinned
scripts and imports before execution, including the driver, LF solver,
affine bounds, diagnostics, spec loader, checks and scalar replay. Use
the following locked install in place of the pilot's unpinned resolution.

```sh
uv pip install --python "$s/env/bin/python" --only-binary :all: --require-hashes -r "$d/wheels.txt"
uv run --offline --no-project --python /usr/bin/python3 python -B "$d/runner.py" smoke
```

The lock pins the 18 resolved wheels including transitive dependencies
by version and SHA-256 for this platform. No host cache paths. A fresh
environment matters. The runner checks the Phocus revision and the
actual source bytes against the two pinned commits, including the JSON
spec, and rejects extra source files. Preflight checks interpreter and
distribution versions in the isolated environment. It exercises both
concrete paths and asymmetric dyadic boxes through both synthesized
boundaries. The smoke also calls the original pilot, intercepting the
synthesized return to compare all stored bounds in rows 0…5 exactly with
a five-update call. Both shorter adapters check J only. This reproduction
has no comparison timing or secondary target generation.

## After review only

After a successful smoke, the separate comparison command is

```sh
uv run --offline --no-project --python /usr/bin/python3 python -B "$d/runner.py" compare
```

This constructs real secondary targets and runs eight primary processes.
It repeats synthetic preflight separately. It never runs the full pilot.
Keep the printed private directory under scratch local. Each invocation
creates a new directory with no automatic retry. A nonzero comparison
exit indicates a failed or discrepant attempt, including setup failure.
Inspect the records even on success.

* `setup.json` records source and lock identifiers, verification and
  preflight costs and separate rational target construction per mode.
  Setup wall includes the translation child. Its own entry details that
  subset. Parent CPU and child CPU are separate. Acquisition, installation,
  manual inspection and the original smoke are external setup steps.
* `attempts.json` records end-to-end wall from process launch through
  exit, Linux wait4 user plus system CPU, peak RSS in KiB, stream sizes,
  exit and state. Limits include the sandbox launcher. CPU affinity is
  one allowed core, thread counts one, address space 2 GiB per process,
  wall and CPU limits 120 seconds. Each sandbox has isolated networking,
  read-only inputs and fresh temporary storage. Timeouts are censored.
  wait4 covers reaped children, peak RSS is a maximum, and killed runs
  can have incomplete resource and phase data. Only explicit MemoryError
  is labeled memory. Other crashes retain their exit and stderr.
* Each stem has `.in` (rational targets only), `.out` (raw rows, answers,
  profile errors, slack and diagnostics) and `.err` (native messages and
  phase pairs in wall and CPU seconds). Input includes profile or spec
  construction. Adapter setup precedes first-use proof and propagation.
  Checking includes diagnostics, target parsing and evaluation. Output
  includes serialization and flush. Interpreter startup and teardown are
  in the total. Phocus CFL scans rows 0…4 and TV at five omits the wrap
  edge. NumSpec checks are local. All range answers use extensions.
* The parent independently reconstructs B and both corner trajectories
  by rational face differences after each successful process. The
  `.validation` file includes exact rows, oracle decisions, strict
  witnesses, discrepancies and every site of possible undercoverage.
  Validation costs include parsing and report output. Parent peak RSS
  is a cumulative high-water mark. This replay cannot strengthen native
  evidence. The source trees and oracle are separate from the evaluator
  code, and the oracle is absent from native sandboxes.
* `counts.json` includes planned and jointly supported pairs by question
  group **including repetitions**. Unknown counts as supported. Read
  joint evidence in Phocus/NumSpec order. Numeric means numerical
  containment only. Unknown includes a finite enclosure crossing a limit.
  Inclusion and violation require the exact adapter and matching replay.
  Translation, unsupported checks, setup, timeouts, memory, errors,
  invalid output and discrepancies remain in planned denominators.
  The two repetitions duplicate questions. Avoid interpreting the counts
  as independent observations or the costs as comparative solve speeds.

## Arithmetic

All row endpoints in the logs are exact rational strings. For Affapy's
finite mpf values use the stored signed integer mantissa times two to
the binary exponent. For float use its exact integer ratio. Reject
nonfinite, inverted or incomplete output. The pilot's float conversion
via intervalize remains in the native CFL diagnostic. No rational target
is converted to a float. Profile errors are stored endpoint minus intended
endpoint in lower, upper order. The 10⁻¹⁵ absolute translation tolerance
applies only to the initial floating profile and cannot ensure containment
of B. Report undercoverage even on numerically included queries.

At row five, for native [a,b], lower slack is lᵢ−a and upper slack is
b−hᵢ. A negative entry misses part of the exact hull. A positive entry
above 10⁻⁸ exceeds the padding. Both flags can occur at the same site.
These are comparisons against the specified real input, with no claim
that rounding, the initial representation or a particular transformer
caused a discrepancy. Equality is inclusive.
