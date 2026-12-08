# Round 6 adapter pipeline: keying, compiled pre-check, probe-typed smoke, coefficient type

Built from `benchmark/claims_r6/REACH_BASELINE.md` (definitions D1-D5) and the team decisions of
`benchmark/claims_r6/DESIGN_FAMILY_CLAIMS.md` section 7. Round 5 files are reused by import and never edited.

## The gate this build feeds

"The replay here is a structural check: it shows the built queue builder and pre-check reproduce REACH_BASELINE's
partition claim by claim. It does not measure reach; 10 of 23 is an upper bound by definition. M3 is measured after
adapter writers for the new keys and the probe have run: actual reach >= 10 of 23 on the round 5 claims. Nothing is
drawn from any round 6 sample until that measured M3 is reported."

## Files

| file | what |
|---|---|
| `queue_r6.py` | queue builder (`rekey`, `build`), compiled pre-check (`precheck`), `replay` and `inputs` commands |
| `REPLAY_R5.json` / `.md` | `queue_r6.py replay` output: the round 5 records through the built code |
| `smoke_r6.py` | round 5's Float64 smoke call (`adapters_r5/smoke.py`, imported) plus one probe-typed call; `frozen` runs it on the frozen round 5 adapters |
| `smoke_typed_run.jl` / `.py` | the inner runners of the probe-typed call (StepProbe.probe_once / physverify.stepmap.probe.probe_once) |
| `SMOKE_R5_FROZEN.json` / `.md` | `smoke_r6.py frozen` output |
| `SMOKE_R6.json` / `.md` | `queue_r6.py post` output: the 7 fresh writers' adapters (record check, unpack, Float64 + typed smoke, LSRK wrapper-text / static / observed (alpha, beta) checks, T_exp! check), rewrite folders of failed keys |
| `smoke_lsrk_ab.jl` | the (alpha, beta) observer of `post` (a harness-side method overlay on the code's IncrementingODEFunction call) |
| `adapters/<key>/` | each writer's `adapter_r6.json` (+ `.clean.json`), unpacked `adapter.jl` and `resolution.json`, `smoke_r6.json`, and `lsrk_ab_r6.json` for LSRK keys |
| `CONTRACT_R6.md` | the round 6 contract (round 5's, with a "Changes from round 5" section) |
| `templates/` | round 6 adapter templates (`COEF_TYPE`, SCHEME.txt) |
| `fixtures/coef_type/` | synthetic Julia fixture: the round 5 coefficient pattern (fails the typed smoke) and the round 6 one (passes) |
| `INPUTS_R6.json` | record of the adapter-writer input folders built for the fresh-writer group, and the two writer groups (no writer started) |
| `ADAPTER_WRITER_BRIEF_R6.md` / `REWRITE_BRIEF_R6.md` | round 5's writer and rewrite briefs adapted to round 6 (SCHEME.txt, COEF_TYPE; changes listed at the end of each) |
| `spawn_writers_r6.sh` | `queue_r6.py spawn-script` output: one `office spawn --clean` line per fresh-writer key (not run here) |

## Keying (D1)

A queue key is (repository, function, scheme) of the resolved claim, exact strings; a null scheme is a value of its
own. No numeric order is ever part of the key (team decision: no order-keying), so moose's ExplicitSSPRungeKutta
claims, which differ only in `order`, stay one key. The claims keyed are the IN DOMAIN claim keys of a round 5 format
queue document: `queue_r5.build_queue` (resolve + domain.classify) is reused unchanged, and `rekey` splits each of its
entries by scheme. Folder names: `queue_r6.folder_of` (`<owner>__<name>__<function slug>__<scheme slug>__<sha10>`,
sha10 over `[repo, function, scheme]`).

## Compiled pre-check (D2, D3) and which resolution it reads

Before a key is queued, its claims are removed with reason 'compiled' iff some cited file (the step_site path and
every call_path path of the resolution) has an extension that, lower-cased, maps in `pack_output.EXT_LANGS` only to
languages in `pack_output.COMPILED` (`run_r5.cited_languages`, imported; '.C' is C/C++). D3s, the step_site path
alone, is computed and reported beside it and decides nothing. A removed claim is never dropped from a report: it is
reader-in-domain, not reached, reason 'compiled'.

**Decision (live round).** The pre-check reads the pre-queue resolution of the round 6 key, the same record the
key comes from, so the queue and the pre-check cannot disagree about which files a key cites. `queue_r6.build` takes
that record through `resolution_of(entry)`; a key given no record is kept and marked `resolution: false`.

**Replay.** No round 6 resolution exists, so the final-attempt resolution.json of the round 5 key each round 6 key
refines stands in (every round 6 key lies inside one round 5 key; sha256-checked against manifest_r5.json). The
pre-check's 13-of-13 agreement with the round 5 adapter-stage reclassifications is therefore near-circular
(REACH_BASELINE open question 1): it reads the same records the adapter-stage rule read. It is not evidence that a
pre-queue resolution would cite the same files.

## Probe-typed smoke

`smoke_r6.py` runs round 5's Float64 call, then one call through the probe's own `probe_once` at its first (t, h)
pair: the state is the probe's LinearForm (a Vector of them for SHAPE (n,)), f the probe's tagging right-hand side,
t and h exact numbers (Float64 if the adapter sets AS_FLOAT). The typed call fails iff it ends in an error that is
not the probe's own stop (a ProbeRaise or the budget are the probe reading the code, not an adapter failure), or the
template's construction log gained a line. PASS iff both calls pass. The log keeps round 5's `result` fields, so
`make_adapter_inputs.traceback_of` builds a rewrite folder from it unchanged and the one-rewrite rule applies as in
round 5. A failure is now caught at smoke time instead of becoming a probe-time UNKNOWN.

## Coefficient type separate from state type

`CONTRACT_R6.md` section "Coefficient type and state type" and the templates' `COEF_TYPE`: coefficients are built
in a coefficient type (Float64 or Rational{BigInt}; float or Fraction), never in `eltype(y)`. The fixture in
`fixtures/coef_type/` reproduces the recorded failure: `old_pattern.jl` lets the code's set-up build its tableau in
the state's element type and fails the typed smoke with `MethodError: no method matching LinearForm(::Int64)` (it
passes the Float64 call, which is why round 5's smoke did not see it); `new_pattern.jl` builds the tableau in
`COEF_TYPE` and passes both calls.

## New keys and split keys (open question 5)

`queue_r6.py inputs --root DIR` builds one input folder per round 6 key of the fresh-writer group (below): the new
keys, whose claims differ from their round 5 key's (listed in REPLAY_R5.md), and the keys whose round 5 adapter
fails the typed smoke; all recorded in INPUTS_R6.json. Each folder holds round 5's subtree reader output
(`make_adapter_inputs.read_subtree`, tree sha256 checked), the round 6 templates, CONTRACT_R6.md (under the
name CONTRACT.md, the name the templates and round 5's writer brief use), round 5's
pack_output.py, FUNCTION.txt and SCHEME.txt, MANIFEST.json last. A round 5 key that splits into several round 6 keys
gets one folder, and so one writer session, per round 6 key; each folder holds only its own scheme string and never
the round 5 adapter. No writer is started here.

## Writer groups (PREREG_R6_SAMPLE.md, 2026-12-08 probe-ran entry, item 4)

`queue_r6.writer_groups` splits the round 6 keys that would be reached in two. A key whose claims equal its round
5 key's and whose frozen round 5 adapter passes the probe-typed smoke (`SMOKE_R5_FROZEN.json`) keeps that adapter
unchanged (3 keys: ClimaTimeSteppers RK4, SSP22Heuns, SSP33ShuOsher). Every other key gets a fresh round 6 writer
under CONTRACT_R6.md with the one-rewrite rule (7 keys: the 5 new keys, and LSRK144NiegemannDiehlBusch and
LSRK54CarpenterKennedy, whose round 5 adapters fail the typed smoke). `inputs` builds a folder for each key of the
fresh group in the same way (fresh folder, no round 5 adapter, no traceback); `spawn-script` checks every folder
against INPUTS_R6.json and writes `spawn_writers_r6.sh`.

## Commands

    uv run python benchmark/adapters_r6/queue_r6.py replay            # writes REPLAY_R5.json / .md here
    uv run python benchmark/adapters_r6/queue_r6.py inputs --root /tmp/r6_adapter_inputs
    uv run python benchmark/adapters_r6/queue_r6.py spawn-script      # writes spawn_writers_r6.sh here
    uv run python benchmark/adapters_r6/smoke_r6.py one --adapter A.jl --repo owner/name --out SMOKE.json
    uv run python benchmark/adapters_r6/smoke_r6.py frozen            # writes SMOKE_R5_FROZEN.json / .md here
    uv run python benchmark/adapters_r6/queue_r6.py post              # writes SMOKE_R6.json / .md; rewrite folders under /tmp/r6_rewrite_inputs
    uv run python benchmark/adapters_r6/queue_r6.py rewrite-script    # writes spawn_rewrites_r6.sh (only if a key failed)
