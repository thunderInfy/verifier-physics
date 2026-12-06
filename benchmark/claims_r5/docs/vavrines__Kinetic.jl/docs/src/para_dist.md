# Distributed computing

The distributed computation is built upon Julia's `@distributed` macro in the `Distributed` module.
[code block removed]
It provides a MPI-type parallelization with a leaner code size.
The specified range is partitioned and locally executed across all workers. 
In case an optional reducer function is specified, `@distributed` performs local reductions on each worker with a final reduction on the calling process.
Without a reducer function, @distributed will execute asynchronously, i.e. it spawns independent tasks on all available workers and returns immediately without waiting for completion. 
To make it wait for completion, prefix the call with `@sync` like :
[code block removed]

In the following, we present an example to conduct distributed computing with the help Julia's `SharedArrays` module, which creates arrays shared by all the processors.
More massive computing can be made with [DistributedArrays](https://github.com/JuliaParallel/DistributedArrays.jl).
First, we consider a distributed computing.

[code block removed]

The benchmark result on a Intel NUC8i7BEH desktop is around `13.620491 seconds (2.26 M allocations: 101.219 MiB, 0.22% gc time)`.
Then, we compare the efficiency with a serial execution.

[code block removed]

The result on the same desktop is around `20.830331 seconds (323.96 M allocations: 24.472 GiB, 16.89% gc time)`.
With more grid cells being used, the performance deviation is expected to be more significant.
