# Readings of RULES.md section 5 (the prover's route)

16 Dec 2026. RULES.md sha256 `25968aa9fe5145b08bffec8b40868447fc749cda2ee664e2ccb11a2f6aee8a50` (the line in
`SHA256SUMS`, this directory); RULES.md is not changed. The team approved these readings before any study obligation
was run, and the report cites this file by its git commit.

Section 5 fixes the route (4000000, one retry at 8000000 for heartbeat errors, solo runs after a wall-clock
BatchFailed) but leaves some points open. `prover.py` implements readings a-f below; its docstring has the same
letters and content and points here. Each reading gives (i) the section 5 text it reads, quoted verbatim (RULES.md's
line breaks are spaces here), (ii) the reading and (iii) the run-record counter that shows whether it was used.
Counters come from `prover.path_counts(log_dir)`, which the CLI writes into `--out` (`path_counts`) and prints. They
are cumulative over every run on the log directory (a resumed run appends to the same files). They count sends, so an
obligation sent again after a resume counts again.

## a. What counts as a heartbeat failure

(i)
> an obligation not proved with a heartbeat error is run once more at 8000000

(ii) An obligation is a heartbeat failure if any of its error lines (leanrun's per-theorem lines, at most three, each
the first line of Lean's message) contains `maximum number of heartbeats` (the elaborator's heartbeat error) or
`(kernel) deterministic timeout` (the kernel's). Its other lines do not matter. The match is on each line's message
text, not on its `error:` prefix. The kernel case was added on 16 Dec 2026, see "Widening of reading a" below.

(iii) `heartbeat_to_8M`: the obligations sent to an 8000000 batch because a line held the elaborator's phrase, per
family. `kernel_heartbeat_retry`: those sent because of the kernel line alone. An obligation with both lines is
counted under `heartbeat_to_8M` only, so the two counters add up to the obligations sent to 8000000 batches. The
cause is written when the obligation is sent (`retry_causes` on the 8000000 call line, `retry_cause` on its decision
record), and `path_counts` reads those fields. It does not re-read the error text.

Evidence that a heartbeat error reaches this check. We read the sources of the pinned toolchain
(`leanprover/lean4:v4.30.0-rc1`, `~/.elan/toolchains/leanprover--lean4---v4.30.0-rc1/src/lean/`) on 16 Dec 2026; line
numbers are those files'.
- The phrase has one source. `maximum number of heartbeats` occurs once in the toolchain's Lean sources:
  `Lean/CoreM.lean` l.471, in `throwMaxHeartbeat` (l.467-473), which throws ``Exception.error (← getRef) <| .tagged
  `runtime.maxHeartbeats m!"..."`` (l.470), i.e. with tag `runtime.maxHeartbeats`. The elaborator's checks reach it through `checkMaxHeartbeatsCore`
  (l.475-479; `checkMaxHeartbeats`, l.481-482, for `maxHeartbeats`). l.470-471 end in a `\` line continuation, so
  "(deterministic) timeout ..., maximum number of heartbeats (N) has been reached" is the message's first line, the
  one leanrun keeps. The `Use set_option ...` note comes on the next line (l.472).
- It prints as a plain `: error:` line. `SerialMessage.toString` (`Lean/Message.lean` l.528-541) passes
  `errorNameOfKind? msg.kind` to `mkErrorStringWithPos` (l.538), and that function writes ` error(<name>):` if it is
  given a name and ` error:` if not (l.30-41, label at l.36-38). `errorNameOfKind?` (l.506-508) returns a name only
  when the kind's last component is `errorNameSuffix` = `"_namedError"` (l.465). The heartbeat message's kind
  (`MessageData.kind`, l.191-195: the tag) is `runtime.maxHeartbeats`. `throwNestedTacticEx` may add `nested`
  prefix components (stripped by `stripNestedTags`, l.482-497), but the last component stays `maxHeartbeats`. So
  there is no coded prefix: the line is `<file>:<line>:<col>: error: (deterministic) timeout ...`, which leanrun's
  `_own_errors` regex `:(\d+):(\d+): error: ?(.*)` reads.
- The smoke run saw it. In PROVER_SMOKE.md section 2, leanrun's `log=` file (its parsed lines) held
  ``line 1: (deterministic) timeout at `whnf`, maximum number of heartbeats (1000) has been reached`` (and the same
  line at 2000).
- It is not caught on the way. `Core.tryCatch`, the `try`/`catch` of every monad built on `CoreM`, throws runtime
  exceptions again (`Lean/CoreM.lean` l.780-787; `Exception.isRuntime` l.771-772 is `isMaxHeartbeat ||
  isMaxRecDepth`, `isMaxHeartbeat` l.657-661 checks that kind). Only `tryCatchRuntimeEx` (l.794-800) catches it.
  Section 5's text depends on this: "a heartbeat timeout inside one alternative ends the whole `first`".

Evidence for the kernel line (same toolchain sources, read on 16 Dec 2026):
- The kernel's budget is the same option. `Lean/AddDecl.lean` l.24 (`Kernel.Environment.addDecl`) and l.28
  (`Environment.addDeclAux`) pass `(Core.getMaxHeartbeats opts).toUSize` to `addDeclCore`, and
  `Core.getMaxHeartbeats` is `maxHeartbeats.get opts * 1000` (`Lean/CoreM.lean` l.173-174). The preamble's
  `set_option maxHeartbeats 8000000` therefore raises the kernel's budget as well as the elaborator's.
- The message. `Kernel.Exception.toMessageData` renders `deterministicTimeout` as the plain string
  `"(kernel) deterministic timeout"` (`Lean/Message.lean` l.810). `throwKernelException` throws it with
  `Lean.throwError` (`Lean/Exception.lean` l.193-196), and `addDecl`'s `doAdd` reaches it through
  `ofExceptKernelException` (`Lean/AddDecl.lean` l.175-176). The message has no tag, so its kind is anonymous
  (`MessageData.kind`, `Lean/Message.lean` l.191-195), `errorNameOfKind?` returns nothing, and the line is printed
  with a plain `error:` prefix. leanrun's `_own_errors` regex reads it, and so would a reader of coded
  `error(<name>):` lines, because we match the message text.
- Checked with the pinned toolchain's `lean` on a core-only file (no Mathlib, our file, outside the study; nothing
  committed). A theorem whose proof term the kernel must reduce (`slowLen 6000 = 6000` by `Eq.refl`, the proof
  assigned by a tactic without an elaborator check), under `set_option maxHeartbeats 200 in`, printed
  `<file>:15:8: error: (kernel) deterministic timeout`. Line 15 is the theorem's own first line, the line with
  its name, so leanrun reports it as `line 1: (kernel) deterministic timeout` for that theorem. The same theorem
  under `set_option maxHeartbeats 4000000 in` was accepted with no axioms.

Residual cases (verdicts follow section 5's text; none are retried beyond it):
- From section 5's own text: a tactic that does catch the heartbeat exception and reports a failure of its own
  gives no heartbeat line, so the obligation is `rejected` with no 8000000 run. This holds for either line.
- `_own_errors` keeps at most three error lines per theorem (leanrun.py l.121). A heartbeat error that comes after
  three other errors inside the same theorem is not among them, so it is not seen. We have not met this case.
- `synthInstance.maxHeartbeats` (typeclass search; `Lean/Meta/SynthInstance.lean` l.195) goes through the same
  `throwMaxHeartbeat` and prints the phrase. Such an obligation goes to 8000000, but the preamble does not set that
  option, so its limit is the same in both runs and the second run fails the same way (reason `heartbeat`). That
  costs one run. It does not change the verdict.

### Widening of reading a (16 Dec 2026)

This entry widens reading (a). Before it, only the elaborator's phrase `maximum number of heartbeats` counted as a
heartbeat error, so an obligation that timed out in the kernel was `rejected` with no 8000000 run. Now an error line
holding `(kernel) deterministic timeout` counts too, and such an obligation goes to the 8000000 run exactly as an
elaborator heartbeat failure does: the same batch, the same reading b fallbacks, and a heartbeat or kernel timeout at
8000000 is final (reason `heartbeat`). No other verdict changes.

Why: section 5 says "heartbeat error", not "the elaborator's heartbeat message". The kernel's budget is the same
`maxHeartbeats` option (`Lean/AddDecl.lean` l.24 and l.28), so the retry at 8000000 gives the kernel twice the budget
as well, and a kernel timeout is exactly the kind of failure the retry exists for. The line format comes from
`Lean/Message.lean` l.810 (evidence above). The new counter `kernel_heartbeat_retry` shows how often the widening was
used.

The team made this decision on 16 Dec 2026, before any study obligation had run. RULES.md is not changed. The report
cites this entry by the git commit that adds it.

## b. The 8000000 run

(i)
> an obligation not proved with a heartbeat error is run once more at 8000000; nothing else is retried. If a batch fails on the wall-clock guard (BatchFailed), each obligation of it is run alone

(ii) The 8000000 run is one batch of all the call's heartbeat failures, whether they failed in the 4000000 batch or
alone after a BatchFailed. If that batch hits the wall-clock guard, each of its obligations runs alone at 8000000. A
heartbeat failure at 8000000 is final (reason `heartbeat`).

(iii) `heartbeat_to_8M` (the batch); `batch8M_batchfailed_to_solo` (alone at 8000000 after the 8000000 batch hit the
guard).

## c. A batch of one obligation

(i)
> If a batch fails on the wall-clock guard (BatchFailed), each obligation of it is run alone; one that fails alone on the wall-clock guard has failed (timeout).

(ii) A batch of one obligation that hits the wall-clock guard counts as that obligation run alone: it is `timeout`
straight away and is not run a second time.

(iii) `solo_timeout`: every `timeout` decision (`decided_by` = `solo_wall_clock`). Reading c was used for the ones
whose decision record has `trigger` `batch4M` or `heartbeat_to_8M` (a batch that had one obligation from the start).
The rest come from a solo run.

## d. BatchFailed messages other than the wall-clock guard

(i)
> If a batch fails on the wall-clock guard (BatchFailed), each obligation of it is run alone

and

> so a route that fails there for a reason of form (a lemma name, an elaboration) fails like any other proof (section 6), and is reported per family.

(ii) leanrun raises BatchFailed with the message `timeout` for the wall-clock guard; that is section 5's case. Its
other messages are of two kinds. The toolchain is missing (`Lean not available`, `Mathlib not built`): no Lean ran,
so nothing is recorded, the exception ends the run, and the run resumes after the fix (an environment abort). Lean
ran but leanrun could not attribute a theorem (`Lean did not reach ...`, `Lean stopped before ...`): the batch is
handled like a wall-clock BatchFailed (each obligation alone, same budget), and an obligation that still raises it
alone is `rejected`, with the message as its error line. `timeout` stays the wall-clock reason only.

The solo runs after a not-reached batch cost compute but cannot change a verdict: a rejection alone is still a
rejection, and an obligation that Lean never attempted has not failed a proof. Section 5 says "nothing else is
retried", and this is not a retry of a decided obligation, because no obligation of such a batch had a verdict.

(iii) `not_reached_to_solo` (obligations sent alone after such a batch, either budget), `not_reached_solo_rejected`
(decided `rejected` that way, `decided_by` = `solo_not_reached`), `env_aborts` (whole run).

## e. The wall-clock limit

(i)
> If a batch fails on the wall-clock guard (BatchFailed)

(ii) Section 5 sets no limit. The limit is leanrun's own default, 900 s + 5 s per obligation of the batch.

(iii) `batchfailed_to_solo` (alone at 4000000 after the 4000000 batch hit the guard),
`batch8M_batchfailed_to_solo`, `solo_timeout`: all zero means the guard never fired, so the limit did not matter.

## f. Silent rejections

(i)
> nothing else is retried.

and

> so a route that fails there for a reason of form (a lemma name, an elaboration) fails like any other proof (section 6)

(ii) A batch of more than one obligation in which every obligation is rejected and none has an error line of its own
is handled like a non-wall-clock harness BatchFailed (reading d): each obligation alone, same budget. That is what
leanrun returns when Lean dies without output (out of memory, a signal). Alone, a rejection with no error line stays
`rejected`. Every `rejected` record with no error line has `"silent": true`.

leanrun also returns a rejection with no error line for three honest failures that we found:
1. an error printed with a code, `error(lean.xxx):`, which leanrun's per-theorem regex (`: error: ?(.*)`) does not
   read, on a theorem that still has an axiom report;
2. a failing preamble: its error lies outside every theorem's lines, and lean_backend then rejects every theorem;
3. an axiom such as `sorryAx` coming from the statement itself (it elaborates with `sorry`), so the theorem is
   rejected for its axioms with no error inside it.

So the `silent` flag and the `silent_solo` counter count these together with a Lean that died without output. A
nonzero `silent_solo` is a reason to read the error files (`log_dir/errors/`), not proof of a crash. A batch made
only of honest silent rejections also goes solo: that costs time but gives the same verdicts. Verdicts are not
affected: a silent solo is still `rejected`.

The solo runs after an all-silent batch cost compute but cannot change a verdict either: a rejection alone is still a
rejection, and an obligation that Lean never attempted has not failed a proof. The quote above, "nothing else is
retried", is still kept: an all-silent batch gives no obligation a verdict, so no decided obligation is run again.

(iii) `silent_to_solo` (obligations sent alone after an all-silent batch, either budget), `silent_solo` (silent
rejections decided in a runner call of one obligation: `silent` and `batch_size` 1). The CLI's older
`silent_rejections` counts every silent rejection, alone or not.

## Counters and the log fields they read

`batches.jsonl` has one line per event, each with a `kind`: `run_start` (the CLI, at each start: `pin`, `time`,
`argv`), `call` (one runner call: `batch`, `trigger`, `heartbeats`, `n`, `names`, `site_keys`, `outcome`, ...; at
8000000 also `retry_causes`, one entry per obligation in `names` order, `heartbeat_to_8M` or `kernel_heartbeat_retry`)
and `env_abort` (written before the exception propagates). Each `decisions.jsonl` record has `batch`, `trigger`,
`batch_size`, `decided_by` (`verdict`, `solo_wall_clock`, `solo_not_reached`) and `retry_cause` (null if it was
decided at 4000000). Families come from `site_key`
(`F6-negate@1.0` -> `F6`).

| counter | per | read from |
|---|---|---|
| `heartbeat_to_8M` | family | `call` lines with `trigger` `heartbeat_to_8M`, one per `site_keys` entry whose `retry_causes` entry is `heartbeat_to_8M` (every entry of a line with no `retry_causes`, written before the widening) |
| `kernel_heartbeat_retry` | family | the same lines, one per `site_keys` entry whose `retry_causes` entry is `kernel_heartbeat_retry` |
| `batch8M_batchfailed_to_solo` | family | `call` lines with that `trigger` |
| `batchfailed_to_solo` | family | `call` lines with that `trigger` (4000000, wall clock) |
| `solo_timeout` | family | decisions with `decided_by` `solo_wall_clock` |
| `not_reached_to_solo` | family | `call` lines with that `trigger` |
| `not_reached_solo_rejected` | family | decisions with `decided_by` `solo_not_reached` |
| `silent_to_solo` | family | `call` lines with that `trigger` |
| `silent_solo` | family | decisions with `silent` true and `batch_size` 1 |
| `env_aborts` | run | `env_abort` lines |
| `resumes` | run | `run_start` lines minus one |
| `duplicate_decisions` | run | statements with more than one line in `decisions.jsonl` |

`path_counts` also gives `run_starts` and `distinct_pins` (the distinct pins of the `run_start` lines; the CLI warns
when there is more than one, since that means the log directory mixes runs under different pins).

## Caching is all-or-nothing per runner call

Nothing from a runner call reaches the cache file or `decisions.jsonl` unless the runner returned for it. `_settle`,
the only place that writes a decision, runs only after the runner returned for the call that decides the obligation,
or after it raised a non-environment BatchFailed on that obligation alone (readings c, d). `_flush` rewrites the
cache file after that. A call that raises (an environment BatchFailed or any other error) settles nothing, and a
heartbeat failure at 4000000 is never cached (it is undecided until its 8000000 run). The test
`test_env_abort_line_and_all_or_nothing_cache` decides a 4000000 batch and then aborts the 8000000 batch on a
missing toolchain. Afterwards the cache holds exactly the 4000000-decided statements, and a resumed prover sends
only the undecided ones.

Known effects of resuming after an environment abort:
- Obligations that were in the middle of the solo runs of a batch when the abort hit are sent again on resume as a
  fresh batch, not alone. Only the wall-clock guard depends on the batch size (900 s + 5 s per obligation), so this
  can change only a `timeout` outcome.
- Heartbeat failures at 4000000 whose 8000000 run had not finished run at 4000000 again before going to 8000000.
  Heartbeats are deterministic, so this costs time but gives the same results.
- Duplicate decisions. A kill between `_settle` and `_flush` (an interrupt or a crash of the process, not an
  environment abort, which raises before `_settle`) leaves decision lines whose results never reached the cache
  file. On resume those obligations are decided again and appear twice in `decisions.jsonl`, so the decision-based
  counters (`solo_timeout`, `not_reached_solo_rejected`, `silent_solo`) count them twice: counters count sends.
  Verdicts are unaffected, and the last line per statement is the one in the cache. `path_counts` reports
  `duplicate_decisions`, the number of statements with more than one decision line over the whole log directory
  (test `test_kill_between_settle_and_flush_duplicates_decisions`).

The `resumes` counter shows that a run was resumed; `env_aborts` shows why.

## The pin covers prover.py

A cache holds only under the pin it was made with (`prover.pin()`, PinMismatch otherwise; prover.py's docstring).
`sources_sha256` covers the Lean modules every batch imports (transitively), `physverify/lean_backend.py`, the
harness's `leanrun.py` and `research/next-paper/seeded-referee/faithful/prover.py`, whose logic decides verdicts
(which errors go to 8000000, the solo fallbacks), so a cache made before a change to these readings is refused. Any
edit to prover.py, even a comment, invalidates caches.

16 Dec 2026: prover.py joined the pin, after the widening of reading a and before any study obligation ran.
