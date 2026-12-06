# Docstrings from src/solvers/solvers.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: HalfSweep (src/solvers/solvers.jl, line 71)]
signature: struct HalfSweep <: AbstractFluxDifferencingKernel end

    HalfSweep()

Selects the "half sweep" GPU kernel for [`VolumeIntegralFluxDifferencing`](@ref),
see [`Tuning`](@ref) and [`trixi_adapt`](@ref). This is the default on GPUs. The
KernelAbstractions.jl CPU backend does not support this kernel and uses
[`FullSweep`](@ref) instead.

All diagonal entries of `derivative_split` are zero. Thus, we can skip the
computation of the diagonal terms. In addition, we use the symmetry of the
`volume_flux` to save half of the possible two-point flux computations. Each flux
is staged in shared memory, so that both nodes of the pair can use it. The half
sweep is distributed cyclically over the threads, so that each of them evaluates
the same number of two-point fluxes.

On (recent) NVIDIA GPUs, this kernel should be faster than [`FullSweep`](@ref)
and [`FullSweepGlobal`](@ref) for most configurations. [`FullSweep`](@ref) can
be competitive for systems with few variables and high polynomial degrees, and
for older-generation GPUs such as an AMD MI210.

However, both [`HalfSweep`](@ref) and [`FullSweep`](@ref) use some local storage.
For systems with many variables and/or high polynomial degrees, this can exceed
the available storage on current GPUs, and the resulting workgroup sizes may
exceed limits on some systems. For this case, [`FullSweepGlobal`](@ref)
provides a fallback option that is typically slower but should work for all
configurations.

See also [`FullSweep`](@ref) and [`FullSweepGlobal`](@ref).

For details on the cyclic distribution see Section 4.1 (Eq. 6) of
- Waterhouse, Waruszewski, Wilcox, Warburton, Giraldo (2027)
  GPU Performance of an Entropy-Stable Discontinuous Galerkin Euler Solver
  with Non-Conservative Terms
  [arXiv: 2605.16684](https://arxiv.org/abs/2605.16684)
  [DOI: 10.1016/j.jcp.2026.115543](https://doi.org/10.1016/j.jcp.2026.115543)

[docstring: FullSweep (src/solvers/solvers.jl, line 88)]
signature: struct FullSweep <: AbstractFluxDifferencingKernel end

    FullSweep()

Selects the "full sweep" GPU kernel for [`VolumeIntegralFluxDifferencing`](@ref),
see [`Tuning`](@ref) and [`trixi_adapt`](@ref).

All two-point fluxes are computed for each node.
This doubles the number of flux evaluations,
but no flux has to be exchanged between the threads.
Shared memory is used to avoid repeated slow reads
from the solution vector `u` and the auxiliary variables
(see [`nauxvariables`](@ref)).

See [`HalfSweep`](@ref) for guidance on choosing between the kernels.

[docstring: FullSweepGlobal (src/solvers/solvers.jl, line 104)]
signature: struct FullSweepGlobal <: AbstractFluxDifferencingKernel end

    FullSweepGlobal()

Selects the "global full sweep" GPU kernel for [`VolumeIntegralFluxDifferencing`](@ref),
see [`Tuning`](@ref) and [`trixi_adapt`](@ref).

Same sweep as [`FullSweep`](@ref), but the solution is read from global memory
instead of being copied in shared memory. Therefore, the kernel does not need
synchronization barriers and thus it is not limited by the number of variables
and the number of nodes in each element. For that reason it is useful
in case the faster kernels [`FullSweep`](@ref) and [`HalfSweep`](@ref)
are limited by the shared memory, due to either high number of variables, high
polynomial degree, or both.

[docstring: Tuning (src/solvers/solvers.jl, line 142)]
signature: struct Tuning{FluxDifferencingKernel <:

    Tuning(; flux_differencing_kernel = nothing)

Performance settings of the GPU and KernelAbstractions.jl kernels of a semidiscretization
on a [`P4estMesh`](@ref) or [`T8codeMesh`](@ref). They select between different
implementations of the same discretization, which are equivalent in exact arithmetic.
Thus, they do not change the numerical method, but they can change the performance, the
resources required on a GPU (e.g., shared memory), and the results at the level of
floating-point round-off errors (e.g., due to a different order of operations).
Pass them to [`trixi_adapt`](@ref), e.g.,
```julia
semi = trixi_adapt(semi; storage_type = CuArray, real_type = Float32,
                   tuning = Tuning(flux_differencing_kernel = FullSweep()))
```

Settings that are `nothing` keep their current value in the semidiscretization. A new
semidiscretization uses `Tuning()`, i.e., all settings are `nothing`, which selects the
defaults of the backend (e.g., a GPU or the KernelAbstractions.jl CPU backend) given
below. Thus, the defaults follow the backend if the semidiscretization is adapted to
another `storage_type`.

Optional keyword arguments:
- `flux_differencing_kernel`: GPU kernel used for [`VolumeIntegralFluxDifferencing`](@ref),
  one of [`HalfSweep()`](@ref) (default on GPUs), [`FullSweep()`](@ref) (default on the
  KernelAbstractions.jl CPU backend, which does not support [`HalfSweep()`](@ref)), or
  [`FullSweepGlobal()`](@ref).
