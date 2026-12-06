# Evolution

[docstring: evolve! (example/gas/sod_from_scratch.jl, line 182)]
signature: function evolve!(KS, ctr, face, dt;)

Calculate fluxes


The evolution solver calculate the interface numerical fluxes based on two neighbor cells.
Different flux functions can be used with the option `model`.
- macroscopic: Godunov, Lax, Roe, HLL, wave-propagation
- mesoscopic: upwind, central-upwind, gas-kinetic scheme

The available flux solvers are listed as follows.
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[docstring: flux_kfvs! (example/gas/sod_from_scratch.jl, line 209)]
signature: function flux_kfvs!(fw, fh, fb, hL, bL, hR, bR, u, ω, dt)

Kinetic flux vector splitting method

[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
