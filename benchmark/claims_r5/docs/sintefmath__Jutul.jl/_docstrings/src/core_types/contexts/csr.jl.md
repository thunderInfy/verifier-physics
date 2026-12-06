# Docstrings from src/core_types/contexts/csr.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: ParallelCSRContext (src/core_types/contexts/csr.jl, line 16)]
signature: struct ParallelCSRContext <: CPUJutulContext

    ParallelCSRContext()
    # 5 threads (provided that Julia was started at least --threads=5)
    ParalellCSRContext(5)
    # Use @threads :static for the threaded loops
    ParalellCSRContext(thread_type = :threads_static)
    # Use batch threading for the threaded loops
    ParalellCSRContext(thread_type = :batch)
    # Use serial loops for the threaded loops
    ParalellCSRContext(thread_type = :serial)

A context that uses a CSR sparse matrix format together with threads.
See [`secondary_scheme`](@ref) for secondary-variable scheduling.
