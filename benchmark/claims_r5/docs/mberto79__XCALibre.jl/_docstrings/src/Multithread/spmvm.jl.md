# Docstrings from src/Multithread/spmvm.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: activate_multithread (src/Multithread/spmvm.jl, line 77)]
signature: activate_multithread(backend::CPU; nthreads=1)

    activate_multithread(backend::CPU; nthreads=1)

Set the CPU backend that fields, equations and preconditioners are built with, and the number of
OpenBLAS threads.

# Input arguments

- `backend` is the only required input which must be `CPU()` from `KernelAbstractions.jl`. With
  `CPU(static=true)` and pinned threads, arrays are allocated by parallel first touch, so each
  thread's chunk sits in its NUMA domain; pass the mesh, built before, through [`first_touch`](@ref).
- `nthreads` is the number of BLAS threads (default: 1)

!!! note
    The CPU linear solvers run their vector operations on Julia's own threads (`-t`), so BLAS
    needs no threads of its own. Julia picks its OpenBLAS thread count from the machine rather
    than from `-t`, and a second thread pool competes with Julia's for the same cores.
