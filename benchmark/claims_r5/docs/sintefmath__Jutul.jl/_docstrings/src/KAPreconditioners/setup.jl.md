# Docstrings from src/KAPreconditioners/setup.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: hmis_rs_first_pass! (src/KAPreconditioners/setup.jl, line 219)]
signature: function hmis_rs_first_pass!(

HYPRE-compatible RS first pass shared by classical RS and HMIS.

[docstring: ruge_stuben_second_pass! (src/KAPreconditioners/setup.jl, line 373)]
signature: function ruge_stuben_second_pass!(A, strong, cf, workspace = nothing)

Enforce the classical RS common-C-neighbor condition for strong F-F edges.

[docstring: second_strength_graph (src/KAPreconditioners/setup.jl, line 554)]
signature: function second_strength_graph(

Build HYPRE's second strength graph for aggressive coarsening. Its vertices
are the C points from the first split, and its edges are the direct and
distance-two strong connections between those points (`S + S^2`). An edge
requires at least `num_paths` paths; a direct connection counts as two paths,
as in HYPRE.

[docstring: repair_aggressive_split! (src/KAPreconditioners/setup.jl, line 655)]
signature: function repair_aggressive_split!(A, strong, cf, coarse_map, interpolation)

Promote uncovered F points so aggressive interpolation has no empty rows.

[docstring: BackendBufferPrefix (src/KAPreconditioners/setup.jl, line 1442)]
signature: struct BackendBufferPrefix{T, V, A} <: AbstractVector{T}

Logical prefix retaining the full backend allocation for later reuse.

[docstring: reusable_buffer (src/KAPreconditioners/setup.jl, line 1535)]
signature: reusable_buffer(buffer::BackendBufferPrefix) =

Return the allocation backing a contiguous prefix used for reuse.

[docstring: buffer_prefix (src/KAPreconditioners/setup.jl, line 1557)]
signature: function buffer_prefix(buffer, n::Integer)

Use the first `n` entries of a backend buffer without reallocating it.

[docstring: grown_backend_capacity (src/KAPreconditioners/setup.jl, line 1571)]
signature: function grown_backend_capacity(current::Integer, required::Integer)

Capacity used when an existing backend buffer has to grow.

[docstring: copy_reusing (src/KAPreconditioners/setup.jl, line 1613)]
signature: function copy_reusing(

Copy into an old backend allocation when its type and capacity permit.

[docstring: setup_amg (src/KAPreconditioners/setup.jl, line 2187)]
signature: function setup_amg(A::StaticSparsityMatrixCSR{Tv, Ti}, options::AMGOptions = AMGOptions()) where {Tv, Ti}

    setup_amg(A, options=AMGOptions())

Build an owned, reusable AMG hierarchy. Numerical kernels and all hierarchy
arrays use the backend of `A` (or the backend requested when calling
`csr_matrix`). With `PMIS()`, symbolic setup also runs on that backend.
