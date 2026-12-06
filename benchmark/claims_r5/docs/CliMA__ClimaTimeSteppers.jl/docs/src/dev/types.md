# Type Hierarchies

The type trees below are generated from the loaded package and reflect the
current state of the code. They are useful for understanding how algorithms,
tableau names, constraints, and ODE function types relate to each other.

[code block removed]

## Algorithms

All concrete solvers are subtypes of [`ClimaTimeSteppers.TimeSteppingAlgorithm`](@ref):

```@example types
AT.print_tree(CTS.TimeSteppingAlgorithm)
```

## Algorithm Names (Tableaux)

Each named tableau is a subtype of `AbstractAlgorithmName`:

```@example types
AT.print_tree(CTS.AbstractAlgorithmName)
```

## Algorithm Constraints

```@example types
AT.print_tree(CTS.AbstractAlgorithmConstraint)
```

## ODE Function Types

```@example types
AT.print_tree(CTS.AbstractClimaODEFunction)
```

## Internal Types

### `OffsetODEFunction`

Multirate algorithms (MIS, Wicker-Skamarock) solve an "inner ODE" representing the fast tendency ``f_F`` during each outer stage. The inner problem runs over a substep interval ``\tau \in [\tau_{i-1}, \tau_i]`` with the slow tendency ``f_S`` held fixed as a constant forcing term.

To reuse standard timesteppers for the inner problem without allocating new functions, `ClimaTimeSteppers.jl` uses `OffsetODEFunction`. This wrapper dynamically offsets the inner integration time and adds the constant slow forcing:

```math
f_{\text{offset}}(u, p, \tau) = f_F(u, p, \alpha + \beta \tau) + \gamma \cdot x
```

The parameters ``\alpha, \beta, \gamma, x`` are mutated in-place by the outer multirate solver at the start of each stage. This design achieves zero-allocation multirate stepping.

### Sparse Containers and Coefficients

To achieve zero-allocation stepping and eliminate operations on zero coefficients at compile time, `ClimaTimeSteppers.jl` uses specialized sparse structures for storing and masking Butcher tableaux.

[docstring: SparseContainer (src/sparse_containers.jl, line 23)]
signature: struct SparseContainer{SIM, T}

    SparseContainer(compressed_data, sparse_index_map)

A compact container that allows dense-like
indexing into a sparse, uniform, container.

# Examples

```julia
using Test
a1 = ones(3) .* 1
a2 = ones(3) .* 2
a3 = ones(3) .* 3
a4 = ones(3) .* 4
v = SparseContainer((a1,a2,a3,a4), (1,3,5,7))
@test v[1] == ones(3) .* 1
@test v[3] == ones(3) .* 2
@test v[5] == ones(3) .* 3
@test v[7] == ones(3) .* 4
```

[docstring: SparseCoeffs (src/utilities/sparse_coeffs.jl, line 9)]
signature: struct SparseCoeffs{S, m, C}

    SparseCoeffs(coefficients)

A mask for coefficients. Supports `getindex(::SparseCoeffs, ijk...)`
that forwards to coefficients, and `getindex(::Type{SparseCoeffs}, ijk...)`
that forwards (at compile time) to the mask, which behaves as a
BitArray of the coefficients.
