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

## Appended after the extension, iteration 1: `muladd(::ExactNum, ::Float64, ::ExactNum)` (all 3 maps)

Added after the sections above were committed (3a3310f); those sections are unchanged. Probe: StepProbe.jl with the
first extension (constructors from integers and rationals with CURRENT_RUN, promote_rule with integers and
rationals, isfinite, decompose, sign, zero/one of the type, iszero, exact isapprox). Same driver and templates; the
driver now also sets `StepProbe.CURRENT_RUN` as probe_once does. All 3 maps get past the first failure and stop at
the next one, a muladd from Trixi's `@muladd` blocks (methods_2N.jl:5, methods_SSP.jl:5, methods_PERK2.jl:5 and
paired_explicit_runge_kutta.jl:5 wrap their whole files):

    promotion of types ExactNum, Float64 and ExactNum failed to change any arguments
      [1] error(::String, ::String, ::String)          @ Base ./error.jl:54
      [2] sametype_error(input::Tuple{ExactNum, Float64, ExactNum})  @ Base ./promotion.jl:428
      [3] not_sametype(...)                            @ Base ./promotion.jl:422
      [4] promote                                      @ ./promotion.jl:411 [inlined]
      [5] muladd(a::ExactNum, b::Float64, c::ExactNum) @ Base ./promotion.jl:486
      [6] step!(integrator::Trixi.SimpleIntegrator2N{ExactNum, ...})   @ Trixi src/time_integration/methods_2N.jl:147
          (SSP: step!(::SimpleIntegratorSSP) @ methods_SSP.jl:191)

- 2N (both): methods_2N.jl:147 `t_stage = integrator.t + integrator.dt * alg.c[stage]` (alg.c is Float64), f called
  0 times.
- SSP: methods_SSP.jl:191 `t_stage = integrator.t + dt * alg.c[stage]`, f called 0 times.
- PERK2 (f called once, by PERK_k1!): `muladd(::ExactNum, ::LinearForm, ::LinearForm)` at
  paired_explicit_runge_kutta.jl:98 (`u_tmp[i] = u[i] + alg.c[2] * integrator.dt * k1[i]`, from PERK_k2!,
  methods_PERK2.jl:262):

      promotion of types ExactNum, LinearForm and LinearForm failed to change any arguments
        [5] muladd(a::ExactNum, b::LinearForm, c::LinearForm)  @ Base ./promotion.jl:486
        [6] macro expansion  @ Trixi src/time_integration/paired_explicit_runge_kutta/paired_explicit_runge_kutta.jl:98
        [9] PERK_k2!         @ Trixi .../paired_explicit_runge_kutta.jl:97 [inlined]
       [12] step!(::Trixi.PairedExplicitRK2Integrator{ExactNum, ...})  @ Trixi .../methods_PERK2.jl:259

Base's generic `muladd(x::Number, y::Number, z::Number) = muladd(promote(x, y, z)...)` (promotion.jl:486) needs a
common type; there is none for ExactNum with Float64 (deliberately: no float promotion) or with a form. Added: muladd
with an ExactNum as first or second factor, computed as `a * b + c` through ExactNum's existing exact operations (a
Float64 factor goes through `scalar()` and is recorded as for any product). Template-independent (the stage times and
the stage update are reached for any time span).

## Appended, iteration 2: `muladd` on the form type, outside the R4-(ii) line (NOT added)

With the muladd above, all 3 maps stop at a muladd that has no ExactNum operand:

    promotion of types LinearForm, Float64 and LinearForm failed to change any arguments
      [5] muladd(a::LinearForm, b::Float64, c::LinearForm)   @ Base ./promotion.jl:486
      [6] macro expansion  @ Trixi src/time_integration/methods_2N.jl:154 [inlined]
     [11] step!(::Trixi.SimpleIntegrator2N{ExactNum, ...})   @ Trixi src/time_integration/methods_2N.jl:152

    promotion of types Float64, LinearForm and LinearForm failed to change any arguments
      [5] muladd(a::Float64, b::LinearForm, c::LinearForm)   @ Base ./promotion.jl:486
      [6] macro expansion  @ Trixi src/time_integration/methods_SSP.jl:212 [inlined]
      [9] step!(::Trixi.SimpleIntegratorSSP{ExactNum, ...})  @ Trixi src/time_integration/methods_SSP.jl:211

    promotion of types Float64, LinearForm and LinearForm failed to change any arguments
      [5] muladd(a::Float64, b::LinearForm, c::LinearForm)   @ Base ./promotion.jl:486
      [6] macro expansion  @ Trixi .../paired_explicit_runge_kutta/methods_PERK2.jl:270 [inlined]
     [11] step!(::Trixi.PairedExplicitRK2Integrator{ExactNum, ...})  @ Trixi .../methods_PERK2.jl:259

- 2N (both, f called once): methods_2N.jl:154 `u_tmp[i] = du[i] - u_tmp[i] * a_stage` (a_stage Float64).
- SSP (f called twice): methods_SSP.jl:212 `u[i] = (a * u_tmp[i] + b * u[i]) / d` (a, b, d Float64).
- PERK2 (f called twice): methods_PERK2.jl:270-272 `u[i] += dt * (alg.b1 * k1[i] + alg.bS * du[i])`.

These are operations on the probe's form type (LinearForm), with a Float64 tableau coefficient; ExactNum is not an
operand. The R4-(ii) line authorises number-interface methods on ExactNum only, so we did not add them. A form muladd
would need its own dated line (it changes how the form type treats a fused multiply-add: computed as a * b + c through
the form's linear operations, which would keep it exact).

Observation only, not a result (a scratch copy of the probe outside the repository, with a form muladd added, run
once outside the sandbox, for the first pair only, nothing scored): all 4 configurations then construct and step,
returning a form vector (f called 5, 4, 3 and 2 times for 2N54, 2N43, SSPRK33 and PERK2). We record no verdict, order
or table for them; that is round-4 scored-run material.

## Appended after the s14 R4-(ii-b) form muladd: status of the 4 configurations

Added after the sections above were committed; those sections are unchanged. Probe: StepProbe.jl with the R4-(ii)
extension and the R4-(ii-b) form muladd (commit b473507, sha256
`bcc79aaac63dcc3e66e55970076c193f236b19428ffa4cc52c8b7c23b7c5453a`): `Base.muladd` for scalar x form + form and form x
scalar + form only, each `a * b + c` through the exact form operations. Same driver (r4_exactnum_diag.jl), same
environment, the R2' templates and instance files unchanged, run under sb.sh as in the Environment section, first
pair only. As the R4-(ii-b) line (3) allows, only 'constructs and steps / fails with X' is recorded:

- trixi__SimpleIntegrator2N__CarpenterKennedy2N54: constructs and steps.
- trixi__SimpleIntegrator2N__CarpenterKennedy2N43: constructs and steps.
- trixi__SimpleIntegratorSSP__SimpleSSPRK33: constructs and steps.
- trixi__PairedExplicitRK2Integrator__PairedExplicitRK2: constructs and steps.

No missing method appeared, so the stopping rule (R4-(ii-b) line (5)) was not triggered. No verdict, order or table
is recorded here; that is round-4 scored-run material.
