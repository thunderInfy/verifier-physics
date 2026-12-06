# Benchmark

Here we provide a benchmark to identity the performance variation between Julia and Fortran implementations.
For brevity, we direct make use of the dynamic library [kitmod.so](https://github.com/vavrines/KitFort.jl/tree/main/src/fortran) by `ccall` function in Julia, and
compare the efficiency of computing numerical fluxes by [BenchmarkTools.jl](https://github.com/JuliaCI/BenchmarkTools.jl).

[code block removed]

The results on a intel NUC8i7BEH with i7-8559U with 101 velocity points is as follows

Kinetic.jl
- KFVS flux ~ 6.747 μs (13 allocations: 11.38 KiB)
- UGKS flux ~ 13.344 μs (123 allocations: 20.94 KiB)

KitFort.jl
- KFVS flux ~ 5.421 μs (37 allocations: 800 bytes)
- UGKS flux ~ 11.413 μs (55 allocations: 1.09 KiB)

As presented, there is an improvement on efficiency by around 15%.
