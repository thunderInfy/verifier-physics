# s14 R4-(ii) (0) diagnosis: why the 3 Trixi maps with R2' templates fail on ExactNum

Written 2026-12-05, before any change to benchmark/stepmap/julia/StepProbe.jl (the pinned file, sha256
`00a561c41ea6a5c8f2901cdda5774cecd68b3e7d011ecf10995c77261a190e93`, PIN_CANDIDATE.md). Every stack trace below was
produced with that file unchanged and the R2' templates and instance files unchanged
(benchmark/stepmap/adapters/harvest/trixi__*.jl, as in the AMENDMENT D manifest).

## Environment

- The round-3 environment is still on disk: `/tmp/w0708/h3/jl/trixi-framework__Trixi.jl` (Julia project), depot
  `/tmp/w0708/depot`, Julia `/tmp/w0708/julia` (1.13.4), source `/tmp/w0708/h3/src/trixi-framework__Trixi.jl`
  (`.h3_commit` = bf8b8f74d37311527e0cd5a83a212543689bb077, the record commit). Nothing was reinstalled.
- Source tree check: the R1 tree sha256 (population.py `read_archive`: for every blob of `git ls-tree -r` at the
  record commit, "mode sha256(bytes) path", sorted by path), computed with the bytes read from the on-disk source
  directory, is `e24cb997cd4c0f9e4e045ee83c2b682251e95ceab97622c2feea3e88c314ee40` over 1174 files, equal to the
  pinned value in benchmark/stepmap/population_archives.json. So the path:line citations below are of the pinned tree.
- Driver: benchmark/stepmap/r4_exactnum_diag.jl (added with this file; used by no scored run). It loads StepProbe.jl,
  includes one instance file into a fresh module as run_probe.jl does, and calls its `step` exactly as
  `StepProbe.probe_once` does for the first pair (strict mode, t = ExactNum(1/2), h = ExactNum(1/8), y the fresh
  form vector, f the Tagger). Instead of catching the error into the trace, it prints `Base.current_exceptions()`:
  that list keeps the exception a template caught before re-raising it as AdapterConstructionFailed, so the original
  failing call's stack trace is visible. Run as harvest.py runs a Julia map, under sb.sh (no network, sources
  read-only):

      bash benchmark/stepmap/sb.sh OUT /tmp/w0708/julia/bin/julia --startup-file=no \
        --project=/tmp/w0708/h3/jl/trixi-framework__Trixi.jl benchmark/stepmap/r4_exactnum_diag.jl INSTANCE.jl

- Julia Base lines cited are of that Julia (`/tmp/w0708/julia/share/julia/base/`).

## Failure 1: SimpleIntegrator2N (CarpenterKennedy2N54 and CarpenterKennedy2N43), `decompose(::ExactNum)`

Both instance files give the same trace (frames 1-6; the frames below 6 are the driver). f is called 0 times.

    MethodError: no method matching decompose(::ExactNum)
      [1] isfinite(x::ExactNum)                       @ Base ./float.jl:712
      [2] #isapprox#728                               @ ./floatfuncs.jl:226 [inlined]
      [3] isapprox                                    @ ./floatfuncs.jl:222 [inlined]
      [4] limit_dt!                                   @ Trixi src/time_integration/time_integration.jl:48 [inlined]
      [5] step!(integrator::Trixi.SimpleIntegrator2N{ExactNum, Vector{LinearForm}, ...})
                                                      @ Trixi src/time_integration/methods_2N.jl:142
      [6] (::Main.Fixture.var"#step")(t::ExactNum, y::Vector{LinearForm}, h::ExactNum, f::Main.StepProbe.Tagger)
                                                      @ adapters/harvest/trixi__SimpleIntegrator2N.jl:42

Call chain:
1. template `Trixi.step!(integ)` (trixi__SimpleIntegrator2N.jl:42) -> `step!` (methods_2N.jl:131).
2. methods_2N.jl:134 `t_end = last(prob.tspan)`; methods_2N.jl:142 `limit_dt!(integrator, t_end)`.
3. time_integration.jl:46-52: `if integrator.t + integrator.dt > t_end || isapprox(integrator.t + integrator.dt,
   t_end)` (the `if` is on line 48, the isapprox on line 49; the inlined frame reports 48).
4. Base `isapprox(x::Number, y::Number; atol = 0, rtol = rtoldefault(x, y, atol), ...)` (floatfuncs.jl:222-229):
   `x == y || (isfinite(x) && isfinite(y) && norm(x - y) <= max(atol, rtol * ...)) || ...` (line 226-227).
   For ExactNum, rtoldefault is 0 (floatfuncs.jl:265, `rtoldefault(::Type{<:Real}) = 0`), so with Trixi's call
   (no keywords) the tolerance is 0 and Base's isapprox would be exact equality if it got past isfinite.
5. `isfinite(x::Real) = decompose(x)[3] != 0` (float.jl:712); ExactNum <: Real defines neither isfinite nor decompose
   (StepProbe.jl:114-177).

Missing methods: `Base.isfinite(::ExactNum)` (reached first; if it existed, decompose would not be reached) and
`Base.decompose(::ExactNum)` (named by the error). isapprox itself is reached and is Base's generic one.

Does the template decide that the path is reached? Yes. The template builds `ODEProblem(f!, y, (t, t + 10h))`
(trixi__SimpleIntegrator2N.jl:38), so t_end = t0 + 10h. At the first pair t + dt = 5/8 and t_end = 7/4: the `>` on
line 48 is false and `x == y` in isapprox is false, so isfinite is called. With t_end = t0 + h, `x == y` would be true
and isapprox would return before isfinite. The template is not changed (AMENDMENT D (ii); the R4-(ii) line (4)).

## Failure 2: SimpleIntegratorSSP (SimpleSSPRK33), `ExactNum(::Int64)` in init

Two exceptions are being handled when the template's `catch` re-raises; the first is the original one. f is called
0 times.

    MethodError: no method matching ExactNum(::Int64)
      [1] convert(::Type{ExactNum}, x::Int64)         @ Base ./number.jl:7
      [2] oftype(x::ExactNum, y::Int64)               @ Base ./essentials.jl:716
      [3] sign(x::ExactNum)                           @ Base ./number.jl:206
      [4] init(ode::SciMLBase.ODEProblem{Vector{LinearForm}, Tuple{ExactNum, ExactNum}, ...}, alg::SimpleSSPRK33; ...)
                                                      @ Trixi src/time_integration/methods_SSP.jl:128
      [5] (::Main.Fixture.var"#step")(t::ExactNum, ...) @ adapters/harvest/trixi__SimpleIntegratorSSP.jl:39
    AdapterConstructionFailed: MethodError: no method matching ExactNum(::Int64)
      [1] error(s::String)                            @ Base ./error.jl:44
      [2] _construction_failed(e::MethodError)        @ adapters/harvest/trixi__SimpleIntegratorSSP.jl:29
      [3] (::Main.Fixture.var"#step")(...)            @ adapters/harvest/trixi__SimpleIntegratorSSP.jl:41

Call chain:
1. template `Trixi.init(prob, SimpleSSPRK33(); dt = h, callback = nothing)` (trixi__SimpleIntegratorSSP.jl:39) ->
   `init(ode::ODEProblem, alg::SimpleAlgorithmSSP; dt, ...)` (methods_SSP.jl:121).
2. methods_SSP.jl:128 `tdir = sign(ode.tspan[end] - ode.tspan[1])` (an ExactNum: the tspan holds ExactNums).
3. Base `sign(x::Real) = ifelse(x < zero(x), oftype(one(x), -1), ifelse(x > zero(x), one(x), typeof(one(x))(x)))`
   (number.jl:206). `ifelse` is a function, so all its arguments are evaluated whatever the sign of x, and
   `oftype(one(x), -1)` is always called.
4. `oftype(x, y) = y isa typeof(x) ? y : convert(typeof(x), y)::typeof(x)` (essentials.jl:716) ->
   `convert(::Type{T}, x::Number) where {T<:Number} = T(x)::T` (number.jl:7) -> `ExactNum(-1)`.
5. ExactNum has only the 3-argument struct constructor and `ExactNum(v, run)` (StepProbe.jl:114-119); there is no
   1-argument constructor from an Int64, and a 1-argument constructor has no run to attach the value to.

Missing method: `ExactNum(::Int64)` (more generally `convert(::Type{ExactNum}, ::Integer)`), reached from
`Base.sign(::ExactNum)`. A `Base.sign(::ExactNum)` that returns an ExactNum of the same run would avoid the oftype
call altogether; the generic path would still need the 1-argument constructor.

Does the template decide that the path is reached? No. Line 128 runs for every time span; the sign of the span does
not matter, because ifelse evaluates the `-1` branch every time. Only giving init non-ExactNum times would avoid it,
which is a probe-level change, not a template one. This confirms the reading from source in HANDCHECK_RESULT.md
(known doubt 2) with a stack trace.

## Failure 3: PairedExplicitRK2 (PairedExplicitRK2Integrator), `ExactNum(::Int64)` in init

    MethodError: no method matching ExactNum(::Int64)
      [1] convert(::Type{ExactNum}, x::Int64)         @ Base ./number.jl:7
      [2] oftype(x::ExactNum, y::Int64)               @ Base ./essentials.jl:716
      [3] sign(x::ExactNum)                           @ Base ./number.jl:206
      [4] init(ode::SciMLBase.ODEProblem{Vector{LinearForm}, Tuple{ExactNum, ExactNum}, ...}, alg::PairedExplicitRK2; ...)
                                                      @ Trixi src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:227
      [5] (::Main.Fixture.var"#step")(t::ExactNum, ...) @ adapters/harvest/trixi__PairedExplicitRK2Integrator.jl:41
    AdapterConstructionFailed: MethodError: no method matching ExactNum(::Int64)
      [1] error(s::String)                            @ Base ./error.jl:44
      [2] _construction_failed(e::MethodError)        @ adapters/harvest/trixi__PairedExplicitRK2Integrator.jl:30
      [3] (::Main.Fixture.var"#step")(...)            @ adapters/harvest/trixi__PairedExplicitRK2Integrator.jl:43

Call chain: as failure 2, from template line 41 `Trixi.init(...)` -> `init(ode, alg::PairedExplicitRK2; dt, ...)`
(methods_PERK2.jl:217) -> methods_PERK2.jl:227 `tdir = sign(ode.tspan[end] - ode.tspan[1])` -> Base number.jl:206
-> essentials.jl:716 -> number.jl:7 -> `ExactNum(-1)`. Same missing method; not decided by the template (any time
span reaches it). f is called 0 times.

## Side observation (not a failure)

Both SSP and PERK2 runs print a Julia 1.12+ world-age warning to stderr ("Detected access to binding
`Fixture._construction_failed` in a world prior to its definition world") from the template's catch block. It is a
warning, the call goes through (exception 2 above is raised by `_construction_failed`), and it is the templates' own
code; we record it and change nothing.

## What the extension must cover (from this diagnosis and the R4-(ii) line (1))

| missing method | reached through | failure |
|---|---|---|
| `isfinite(::ExactNum)` | `isapprox` (floatfuncs.jl:226) from `limit_dt!` (time_integration.jl:48-49) | 1 |
| `decompose(::ExactNum)` | `isfinite(::Real)` (float.jl:712) | 1 |
| `ExactNum(::Int64)` / `convert(ExactNum, ::Integer)` | `oftype(one(x), -1)` in `sign(::Real)` (number.jl:206) from init (methods_SSP.jl:128, methods_PERK2.jl:227) | 2, 3 |

Plus the methods the line names (construction and promotion from integers and rationals, hash, zero, one, sign) and
an exact `isapprox`. Whatever the 3 configurations reach after these is appended below as a new section, with its
stack trace.
