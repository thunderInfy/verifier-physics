# Docstrings from src/KernelExecution/cross_terms.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: PreparedCrossTermStorage (src/KernelExecution/cross_terms.jl, line 54)]
signature: struct PreparedCrossTermStorage{D, E} <: AbstractJutulStorage

Cross-term storage carrying a pre-converted kernel evaluation plan. The
ordinary storage interface is forwarded through `data`, keeping the cached
launch details out of the generic multimodel evaluation path.
