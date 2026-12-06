# Docstrings from src/KAPreconditioners/reset.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: release_replaced_backend_storage! (src/KAPreconditioners/reset.jl, line 185)]
signature: release_replaced_backend_storage!(backend)

Backend hook invoked after symbolic hierarchy rebuilds have accumulated enough
replaced device storage. Accelerators whose array storage is released by host
finalizers can collect those wrappers and release allocator cache here.

[docstring: resetup_amg! (src/KAPreconditioners/reset.jl, line 375)]
signature: function resetup_amg!(

    resetup_amg!(H, A, reuse=:operators)

Refresh a hierarchy for new coefficients.

* `:operators` preserves C/F splits, interpolation values, sparse patterns,
  and every array; Galerkin operators and all smoother coefficients are
  recomputed.
* `:sparsity` additionally recomputes the retained interpolation weights in
  place using the configured interpolation method.
* `:memory` refreshes symbolic data while recycling compatible hierarchy buffers.
  PMIS reuses the split and Galerkin maps where their inputs are unchanged.
  The finest sparsity pattern must be unchanged. Coefficients may alter
  strength, splitting, interpolation, and every coarse pattern.
* `:partial_operators` and `:partial_sparsity` retain the first
  `n_levels_partial_keep` levels (default 3), updating them as in `:operators`
  and `:sparsity`, respectively. `n_partial_keep` (default -1, disabled)
  can end the retained prefix sooner: the first level with a matrix size below
  that value is rebuilt. Remaining levels are rebuilt as in `:memory`.
* `:none` is a completely fresh setup and is useful as a reference baseline.

The first two modes perform no hierarchy-array allocation.
