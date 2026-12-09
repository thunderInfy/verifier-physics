# Round 7, G1: adapter writers for Trixi.jl #0 and #1

PREREG_R7.md, entries "Round 7, G1" (2026-12-08, items 4 and 7) and "Round 7, G1: adapter writers for Trixi.jl #0 and
#1, fixed before any writer runs" (2026-12-09). One fresh clean-room writer per key, then the round 6 smoke with the
one-rewrite rule (load/step failures only), then a freeze, then the probe (benchmark/claims_r7/g1_member/
probe_g1_r7.py).

## Files

| file | what |
|---|---|
| `ADAPTER_WRITER_BRIEF_G1_R7.md` / `REWRITE_BRIEF_G1_R7.md` | round 6's writer / rewrite brief plus one bullet (MEMBER.txt, the docs file, CONTRACT_G1_R7.md, `const MEMBER`) |
| `templates/adapter_template.jl` | round 6's Julia template plus the "Member channel" comment (`const MEMBER = ...`) |
| `make_g1_inputs.py`, `inputs.json` | the two input folders (`/tmp/r7_g1_inputs`) and their record |
| `spawn_g1_writers.sh` | one `office spawn --clean` line per key |
| `smoke_g1_r7.py` | unpack, the smoke under the G1 launch, rewrite folders and script, freeze |
| `out/<key>/` | each writer's `adapter_r6.json` (+ `.clean.json`), unpacked `adapter.jl` / `resolution.json`, `smoke_r6.json`; `rewrite/` for a rewrite |

The contract (`../CONTRACT_G1_R7.md`, "Member channel") has the adapter bind the member it constructs to
`const MEMBER = ...`; the probe hashes that object in the probe process and checks that the step code runs with it
(`probe_g1_r7.py`: member not exposed / member mismatch / member not used). The smoke never looks at the member.

## Before the writers

    uv run python benchmark/claims_r7/g1_writers/make_g1_inputs.py build --clones CLONES   # or --from-built OLD --out NEW
    sh benchmark/claims_r7/g1_writers/spawn_g1_writers.sh

`--from-built OLD` takes src/ and the docs file from an earlier build instead of a clone, refused unless every one of
those files has the sha256 inputs.json records (the record was made from a clone, tree sha256 checked).

## After the writers (post-writer commands, in order)

    # 1. unpack: verify each out/<key>/adapter_r6.json against inputs.json and unpack adapter.jl + resolution.json
    uv run python benchmark/claims_r7/g1_writers/smoke_g1_r7.py unpack
    # 2. smoke: round 6's smoke (Float64 call + probe-typed call) under sb_g1.sh with the round 7 project and depot;
    #    a FAIL gets its rewrite folder (the key's G1 input folder + TRACEBACK.txt) under /tmp/r7_g1_rewrite_inputs.
    #    Writes SMOKE_G1_R7.json / .md. Long (up to 2 x 1200 s per key): run it detached.
    uv run python benchmark/claims_r7/g1_writers/smoke_g1_r7.py smoke --from-built /tmp/r7_g1_inputs
    # 3. rewrite-script: spawn_g1_rewrites.sh, one rewrite per FAIL key (only if a key failed); run it, then step 2
    #    again: the rewrite's output (out/<key>/rewrite/adapter_r6.json) is smoked; a second failure is UNKNOWN (adapter)
    uv run python benchmark/claims_r7/g1_writers/smoke_g1_r7.py rewrite-script
    sh benchmark/claims_r7/g1_writers/spawn_g1_rewrites.sh
    # 4. freeze: FREEZE_G1_R7.json (the adapter of each key, its sha256, the probe code's sha256); commit before any probe
    uv run python benchmark/claims_r7/g1_writers/smoke_g1_r7.py freeze
    uv run python benchmark/claims_r7/g1_writers/smoke_g1_r7.py freeze --check

No other rerun: a member mismatch, member not exposed, member not used, a writer's reason string or a verdict is never
followed by another writer session (2026-12-09 entry, item 1).

## The smoke override

`smoke_g1_r7.g1_smoke()` wraps round 6's smoke for these two keys only: the smoke's own harvest instance runs every
sandboxed call under `g1_member/sb_g1.sh` (OPENBLAS_NUM_THREADS=1, JULIA_NUM_THREADS=1, depot
`<work>/depot:<r7>/depot:/tmp/w0708/depot`) with `--project=<r7>/jl`, and the environment check reads the round 7 tree.
Nothing pinned is edited; every other key's smoke launch is round 6's (tests/test_smoke_g1_r7.py compares them for
every round 6 key and every population repository).

## Plumbing check (hand-made adapters, not writers' output)

`g1_member/fixtures/hand_adapter_perk2.jl` / `hand_adapter_perk3.jl` build the docs members from copied docs lines;
`probe_g1_r7.probe_config` on them must give member channel OK (MEMBER and every observed step object hash to
MEMBER.txt). `g1_member/fixtures/bitwise_trixi.jl` (under sb_g1.sh) shows the hooks leave one step of the docs ODE
bit for bit unchanged. The fake-Trixi tests (tests/test_probe_g1_member_r7.py) cover the three NOT REACHED outcomes.
