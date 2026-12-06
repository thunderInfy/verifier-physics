# Docstrings from src/KernelExecution/interface.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: transfer_to_backend (src/KernelExecution/interface.jl, line 11)]
signature: function transfer_to_backend end

    transfer_to_backend(simulator, backend; kwargs...)

Transfer an initialized simulator to an execution backend. Backend modules
implement this interface for the contexts they support.

[docstring: backend_copyto! (src/KernelExecution/interface.jl, line 19)]
signature: backend_copyto!(destination, source)

    backend_copyto!(destination, source)

Copy compatible simulation storage from host evaluation buffers to backend
buffers. Unsupported metadata is deliberately left unchanged by default.

[docstring: prepare_backend_transfer! (src/KernelExecution/interface.jl, line 27)]
signature: prepare_backend_transfer!(storage, model)

    prepare_backend_transfer!(storage, model)

Application hook for refreshing host-side numeric buffers immediately before
they are copied to a backend mirror.

[docstring: prepare_host_transfer! (src/KernelExecution/interface.jl, line 36)]
signature: prepare_host_transfer!(backend, value)

    prepare_host_transfer!(backend, value)

Backend hook called during simulator transfer for host buffers that will be
copied to or from the backend repeatedly. Backends can use this hook to pin or
otherwise optimize the host allocation. The default implementation is a no-op.

[docstring: factorize_linear_system (src/KernelExecution/interface.jl, line 39)]
signature: factorize_linear_system(constructor, matrix)

Create a factorization for a linear-system block.

[docstring: refactorize_linear_system! (src/KernelExecution/interface.jl, line 42)]
signature: refactorize_linear_system!(update!, factorization, matrix) =

Refresh an existing factorization for a linear-system block.

[docstring: transfer_csr_to_backend (src/KernelExecution/interface.jl, line 46)]
signature: transfer_csr_to_backend(reference, matrix)

Copy a CPU CSR matrix to the backend used by a reference CSR matrix.
