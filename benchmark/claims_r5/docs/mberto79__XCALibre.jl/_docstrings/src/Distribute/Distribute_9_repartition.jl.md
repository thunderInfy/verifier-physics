# Docstrings from src/Distribute/Distribute_9_repartition.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: repartition (src/Distribute/Distribute_9_repartition.jl, line 19)]
signature: function repartition(dm::DistributedMesh; method=:ptscotch, petsc_options="")

    repartition(dm::DistributedMesh; method=:ptscotch, petsc_options="")

Rebalance a distributed mesh in parallel: PETSc's `MatPartitioning` (`method` `:ptscotch` or
`:parmetis`; PT-Scotch balances cell counts more tightly) partitions the distributed cell graph and cells migrate to their new ranks, so no rank
ever holds the global mesh. Use it after [`distribute`](@ref) of a decomposition that is poorly
balanced, such as `decomposePar -method simple`. Needs `using PETSc` with a PETSc built with the
chosen package. PETSc is initialised here if it is not already, so start-up entries of
`petsc_options` must be given here rather than to the solver.
