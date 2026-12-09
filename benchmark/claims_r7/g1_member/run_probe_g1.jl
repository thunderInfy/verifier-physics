# Round 7, G1: benchmark/stepmap/julia/run_probe.jl (pinned, not edited) for Trixi.jl #0 / #1 only, plus the member
# channel checks of PREREG_R7.md, 2026-12-09 entry "Round 7, G1: adapter writers ...", item 3. probe_g1_r7.py puts this
# file in place of run_probe.jl in the probe command of the two G1 keys (inside sb_g1.sh, round 7 project); same
# arguments: OUT.jsonl FILE.jl (exactly one adapter here). The main is probe_g1_main.jl's g1_main (run_probe.jl's main
# plus the lines marked "# G1"), called with the Trixi module.
include(normpath(joinpath(@__DIR__, "..", "..", "stepmap", "julia", "StepProbe.jl")))
using .StepProbe
using Trixi
include(joinpath(@__DIR__, "member_hash.jl"))
include(joinpath(@__DIR__, "member_hook.jl"))
include(joinpath(@__DIR__, "probe_g1_main.jl"))

g1_main(ARGS, Trixi)
