# R5 stage B, batch 1: post + smoke of 18 keys

`queue_r5.py post --queue benchmark/adapters_r5/QUEUE.json --root /tmp/r5_adapter_inputs --key K` (README step 3),
run once per key, one key at a time, without `--rewrite`. Every input folder was already present and `post` checked its
MANIFEST sha256 against `inputs_manifest_sha256` in the key's entry before unpacking. Smoke ran in the round-4
environments (`/tmp/w0708`, via `benchmark/stepmap/sb.sh`). The 7 `idaholab__moose__*` keys had no writer output on
main yet and are not part of this batch.

| key | status | smoke | note |
|---|---|---|---|
| CliMA__ClimaTimeSteppers.jl__ExplicitAlgorithm__ae2c32e955 | NOT REACHED | none | every constructor needs a tableau/name argument with no default (the method is not named) |
| CliMA__ClimaTimeSteppers.jl__LSRK144NiegemannDiehlBusch__a222d9f315 | resolved | pass | step site src/solvers/lsrk.jl:56 |
| CliMA__ClimaTimeSteppers.jl__LSRK54CarpenterKennedy__9016889bc0 | resolved | pass | step site src/solvers/lsrk.jl:56 |
| CliMA__ClimaTimeSteppers.jl__LSRKEulerMethod__30738fd030 | resolved | pass | step site src/solvers/lsrk.jl:56 |
| CliMA__ClimaTimeSteppers.jl__RK4__2b0758db70 | resolved | pass | src/solvers/imex_ark.jl:69; records a "default method/order" choice (DEFAULT-CONFIG) |
| CliMA__ClimaTimeSteppers.jl__SSP22Heuns__2a7ba676ad | resolved | pass | step site src/solvers/imex_ssprk.jl:95 |
| CliMA__ClimaTimeSteppers.jl__SSP33ShuOsher__183903b883 | resolved | pass | src/solvers/imex_ssprk.jl:95; records a "default method/order" choice (DEFAULT-CONFIG) |
| GeoscienceAustralia__anuga_core__DE1__cc802437b6 | OUT OF DOMAIN | none | compiled step site (anuga/shallow_water/gpu/core_kernels.c) |
| GeoscienceAustralia__anuga_core__DE2__58e96ecda0 | OUT OF DOMAIN | none | compiled step site (Cython, sw_domain_openmp_ext.pyx) |
| GeoscienceAustralia__anuga_core__evolve-one-rk2-step__908ca2d841 | OUT OF DOMAIN | none | compiled step site (quantity_openmp.c) |
| GeoscienceAustralia__anuga_core__evolve-one-rk3-step__9fac99c102 | OUT OF DOMAIN | none | compiled step site (Cython, quantity_openmp_ext.pyx) |
| mberto79__XCALibre.jl__RK2__53e3562b01 | NOT REACHED | none | step hard-wired to the compressible finite-volume residual, no injectable right-hand side |
| mberto79__XCALibre.jl__RK3__683fa16633 | NOT REACHED | none | same: RKJST{3} step has no injectable right-hand side |
| mberto79__XCALibre.jl__RK4__2b0758db70 | NOT REACHED | none | same: RKJST{4} step has no injectable right-hand side |
| mberto79__XCALibre.jl__RK5__5e8d0c43b8 | NOT REACHED | none | same: RKJST{5} step has no injectable right-hand side |
| trixi-framework__Trixi.jl__Trixi-PairedExplicitRK2__7d96e1878f | NOT REACHED | none | num_stages has no default (the method is not named) |
| trixi-framework__Trixi.jl__Trixi-PairedExplicitRK3__e7e5b732e7 | NOT REACHED | none | num_stages and A-matrix coefficients have no default |
| trixi-framework__Trixi.jl__Trixi-PairedExplicitRK4__bd5e2ce57e | NOT REACHED | none | num_stages and A-matrix coefficients have no default |

Counts (18 keys): resolved 6 (smoke pass 6, fail 0, NOT RUN (environment) 0); OUT OF DOMAIN 4 (all 'compiled');
NOT REACHED 8. PENDING REWRITE: none. 2 of the 6 passing adapters take a default method/order (DEFAULT-CONFIG).
Not in this batch: 7 idaholab__moose keys (no writer output yet).
