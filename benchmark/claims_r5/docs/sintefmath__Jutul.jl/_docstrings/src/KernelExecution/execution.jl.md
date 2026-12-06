# Docstrings from src/KernelExecution/execution.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: transfer_to_backend (src/KernelExecution/execution.jl, line 1100)]
signature: function transfer_to_backend(

    transfer_to_backend(simulator, backend; do_copy=true, kwarg...)
    transfer_to_backend(simulator, context::KernelAbstractionsContext; do_copy=true)

Adapt a fully initialized CPU simulator to a KernelAbstractions backend.
[`SimulationModel`](@ref) and [`MultiModel`](@ref) are supported. Sparsity
discovery and Jacobian/cross-term alignment finish on the CPU before the CSR
arrays are moved. Array aliases used by primary variables, parameters, residual
views and Jacobian buffers are rebuilt against the adapted root arrays.

With `do_copy=true` (default), copy buffers as needed to keep the original
simulator valid. Set `do_copy=false` to reuse its buffers, including modifying
CSR alignment in place. The original simulator is then modified and cannot be
assumed to work. Copies required for independent host/backend evaluation mirrors
are still made.

Submodels marked `AssembleOnDevice` retain their CPU model and storage and copy
into preallocated backend mirrors after evaluation. Mixed host/device cross
terms execute on the host by default; set `mixed_cross_terms_on_host=false` to
use backend evaluation instead.
