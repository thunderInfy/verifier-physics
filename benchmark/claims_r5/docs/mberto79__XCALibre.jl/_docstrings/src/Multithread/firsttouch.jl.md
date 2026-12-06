# Docstrings from src/Multithread/firsttouch.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: FirstTouch (src/Multithread/firsttouch.jl, line 17)]
signature: struct FirstTouch end

    FirstTouch()

Adapt.jl target that copies every `Array` of a structure with the backend given to
[`activate_multithread`](@ref); see [`first_touch`](@ref).

[docstring: first_touch (src/Multithread/firsttouch.jl, line 39)]
signature: first_touch(x)

    first_touch(mesh)

Copy `mesh` (or any structure of `Array`s) in parallel so that, with `CPU(static=true)` passed to
[`activate_multithread`](@ref) and pinned threads, each thread first writes, and so places in its
NUMA domain, the chunk of cells, faces or nodes it later works on. The mesh is read on one thread,
so call it before building the model: `mesh = first_touch(mesh)`. Pays on multi-socket (NUMA)
nodes; results are unchanged.
