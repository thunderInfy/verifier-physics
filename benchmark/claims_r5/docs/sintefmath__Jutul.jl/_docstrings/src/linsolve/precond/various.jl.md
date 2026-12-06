# Docstrings from src/linsolve/precond/various.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: LUPreconditioner (src/linsolve/precond/various.jl, line 11)]
signature: mutable struct LUPreconditioner <: JutulPreconditioner

Full LU factorization as preconditioner (intended for smaller subsystems)

[docstring: apply! (src/linsolve/precond/various.jl, line 40)]
signature: function apply!(x, tp::TrivialPreconditioner, r, args...)

Trivial / identity preconditioner with size for use in subsystems.

[docstring: GroupWisePreconditioner (src/linsolve/precond/various.jl, line 61)]
signature: mutable struct GroupWisePreconditioner <: JutulPreconditioner

Multi-model preconditioners
