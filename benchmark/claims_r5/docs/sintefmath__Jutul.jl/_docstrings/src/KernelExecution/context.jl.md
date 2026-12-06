# Docstrings from src/KernelExecution/context.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: KernelAbstractionsContext (src/KernelExecution/context.jl, line 52)]
signature: struct KernelAbstractionsContext{B, F, I, L, LF, LI, S} <: GPUJutulContext

    KernelAbstractionsContext(backend; float_type=Float64, index_type=Int,
                              linear_float_type=float_type,
                              linear_index_type=index_type,
                              matrix_layout=EquationMajorLayout(),
                              workgroupsize=nothing,
                              minbatch=minbatch(nothing),
                              use_kernels_for_secondary=!is_cpu_backend,
                              secondary_scheme=:flat,
                              reduce_memory=true, use_vendor_linalg=true)

Execution context for a [`SimulationModel`](@ref) or [`MultiModel`](@ref) on a
KernelAbstractions backend. Build the model and [`Simulator`](@ref) on the CPU,
then use [`transfer_to_backend`](@ref) to adapt the completed simulator. A
multimodel application can select host evaluation, device assembly, or fully
host-side execution per submodel through
`DeviceExecutionMode`.

`minbatch` is the minimum number of entries per CPU batch. CPU loops use
Polyester and execute directly when there is only one batch; accelerator
backends launch KernelAbstractions kernels.

`workgroupsize` accepts a positive size or `nothing` or `0` for automatic
kernel launch sizing. Operations that require a concrete size use 32 in
automatic mode.

`use_kernels_for_secondary` controls whether secondary properties use
KernelAbstractions kernels. It defaults to `false` for the CPU backend, where
the regular host-parallel path is generally preferable, and to `true` for
accelerator backends, which require kernel evaluation for device arrays.

`secondary_scheme` selects host secondary-variable scheduling: `:flat` (default),
`:fused` (cache tiling using `minbatch` entities per tile), or `:strided`
(up to four interleaved batches per worker). See [`secondary_scheme`](@ref).
The non-default schemes require `use_kernels_for_secondary=false`.
For example, `transfer_to_backend(sim, CPU(); secondary_scheme=:fused)` enables
tiling through the regular backend-transfer interface.

`float_type` and `index_type` select assembly and state storage. The
`linear_float_type` and `linear_index_type` keywords select the linearized
system and solver storage, and default to the corresponding assembly types.

With `reduce_memory=true`, TPFA conservation laws without face-variable fluxes
use fused equation assembly, computing cell half-face flux values on the fly
instead of retaining them in backend storage.

`use_vendor_linalg=true` uses cuSPARSE on CUDA and rocSPARSE on AMDGPU for
supported sparse matrix-vector products. Vendor descriptors, analysis and
workspace are retained for repeated products with the same matrix, including
in-place updates of its values. Set it to `false` to use KA kernels instead.
