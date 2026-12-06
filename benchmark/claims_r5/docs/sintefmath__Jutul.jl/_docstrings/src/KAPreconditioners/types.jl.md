# Docstrings from src/KAPreconditioners/types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Aggregation (src/KAPreconditioners/types.jl, line 21)]
signature: struct Aggregation <: AbstractCoarsening

Unsmoothed, strength-based aggregation.

[docstring: RugeStuben (src/KAPreconditioners/types.jl, line 33)]
signature: struct RugeStuben <: AbstractCoarsening

    RugeStuben(theta=0.25; second_pass=true)

Classical Ruge-Stuben C/F splitting. The second pass enforces the shared
coarse-neighbor condition for classical interpolation. Disable it to use a
cheaper first-pass split, preferably with Extended+i interpolation.

[docstring: ConstantInterpolation (src/KAPreconditioners/types.jl, line 41)]
signature: struct ConstantInterpolation <: AbstractInterpolation end

Piecewise-constant interpolation for unsmoothed aggregation.

[docstring: ClassicalInterpolation (src/KAPreconditioners/types.jl, line 51)]
signature: struct ClassicalInterpolation <: AbstractInterpolation

    ClassicalInterpolation(truncation=0.0, max_elements=0, norm_p=1, rescale=true)

Classical interpolation through strong coarse neighbors. A zero
`max_elements` retains every candidate. By default, truncation compares weight
magnitudes to `truncation` times the largest magnitude, and rescaling preserves
the untruncated row sum. Explicit `norm_p=p` compares the p-th powers instead.

[docstring: ExtendedIInterpolation (src/KAPreconditioners/types.jl, line 75)]
signature: struct ExtendedIInterpolation <: AbstractInterpolation

    ExtendedIInterpolation(truncation=0.0, max_elements=4, norm_p=1, rescale=true)

Configuration for distance-two Extended+i interpolation. When `rescale` is
enabled, truncation preserves the untruncated interpolation-row sum.
A zero `max_elements` retains every candidate. `norm_p` has the same meaning
as for `ClassicalInterpolation`.

[docstring: TwoStageExtendedIInterpolation (src/KAPreconditioners/types.jl, line 102)]
signature: struct TwoStageExtendedIInterpolation <: AbstractInterpolation

    TwoStageExtendedIInterpolation(; truncation=0.0, max_elements=0,
        norm_p=1, rescale=true, stage_truncation=0.0, stage_max_elements=0)

Hypre's two-stage Extended+i aggressive interpolation (`agg_interp_type=1`).
Build P1 from fine points to the first coarse set, then partial Extended+i P2
from that set to the final coarse set using the original matrix. Truncate the
product P1*P2 with `truncation` and `max_elements`. The independent `stage_*`
parameters control both factors (hypre's AggP12 controls); zero row limits
mean unlimited. This variant is only valid for `aggressive_interpolation`.

[docstring: HMIS (src/KAPreconditioners/types.jl, line 119)]
signature: struct HMIS <: AbstractCoarsening

Hybrid modified independent-set coarsening.

[docstring: PMIS (src/KAPreconditioners/types.jl, line 126)]
signature: struct PMIS <: AbstractCoarsening

Parallel modified independent-set coarsening with on-backend AMG setup.

[docstring: AMGOptions (src/KAPreconditioners/types.jl, line 159)]
signature: struct AMGOptions

    AMGOptions(; coarsening=HMIS(), interpolation=default_interpolation(coarsening), ...)

Configuration for the backend-portable AMG hierarchy. Interpolation is an
independent hierarchy option whose default follows the coarsening method:
piecewise constant for aggregation, classical for Ruge-Stuben, and Extended+i
for HMIS. `aggressive_levels` applies a second coarsening pass to that many
levels, starting at the finest level. Its default of zero disables aggressive
coarsening. `aggressive_num_paths=1` retains every direct or distance-two path
in the second strength graph; larger values require more paths and reduce
aggressiveness. This option applies to RS and HMIS, not aggregation.
`aggressive_interpolation=nothing` uses two-stage Extended+i, inheriting ordinary
truncation and row limits for the final product while leaving both factors
untruncated. Supply `TwoStageExtendedIInterpolation(...)` for independent factor
and product controls.

`strength_type` is shared by all coarsening methods: `:signed` uses only
off-diagonal entries opposite in sign to the diagonal, `:absolute` uses all
off-diagonal magnitudes, and the default `:signed_fallback` uses signed
strength unless a row has no opposite-sign entries, then uses magnitudes.
HMIS with classical interpolation receives the classical second-pass repair.

[docstring: GalerkinMap (src/KAPreconditioners/types.jl, line 215)]
signature: struct GalerkinMap{Ti, OFF, PI, AI, PJ}

Triples grouped by coarse nonzero; enables one kernel item per output.

[docstring: CoarseLUState (src/KAPreconditioners/types.jl, line 223)]
signature: mutable struct CoarseLUState{M, F, Map}

Cached sparse LU state for a CPU coarse grid.

[docstring: DenseLUState (src/KAPreconditioners/types.jl, line 230)]
signature: mutable struct DenseLUState{F}

Backend-native dense LU factorization for a coarse grid.

[docstring: SparseLU (src/KAPreconditioners/types.jl, line 235)]
signature: mutable struct SparseLU{F}

Sparse LU for a fixed CSR pattern.

[docstring: HostLUState (src/KAPreconditioners/types.jl, line 240)]
signature: mutable struct HostLUState{F, V, RP, CV, B}

Standard host LU fallback for backends without a native dense LU overload.

[docstring: SetupWorkspace (src/KAPreconditioners/types.jl, line 265)]
signature: mutable struct SetupWorkspace{Tv, Ti}

Host scratch and staging storage retained across symbolic rebuilds.

[docstring: AMGHierarchy (src/KAPreconditioners/types.jl, line 305)]
signature: mutable struct AMGHierarchy{Tv, Ti}

Reusable AMG hierarchy and Krylov-compatible left preconditioner.
