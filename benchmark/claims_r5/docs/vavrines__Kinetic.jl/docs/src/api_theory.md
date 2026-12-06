# Theory

[docstring: prim_conserve (example/gas/sod_from_scratch.jl, line 138)]
signature: function prim_conserve(prim, γ)

Transform primitive -> conservative variables

[docstring: conserve_prim (example/gas/sod_from_scratch.jl, line 125)]
signature: function conserve_prim(W, γ)

Transform conservative -> primitive variables

[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[docstring: maxwellian (example/gas/sod_from_scratch.jl, line 151)]
signature: function maxwellian(u, prim, K)

Calculate reduced Maxwellian distributions

[code block removed]
[code block removed]
[code block removed]
[code block removed]
[docstring: ref_vhs_vis (example/gas/sod_from_scratch.jl, line 161)]
signature: ref_vhs_vis(Kn, alpha, omega) =

Calculate viscosity coefficient in the reference state using hard-sphere model

[docstring: vhs_collision_time (example/gas/sod_from_scratch.jl, line 168)]
signature: function vhs_collision_time(prim, μᵣ, ω)

Calculate viscosity coefficient using variable hard-sphere model

[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[docstring: sound_speed (example/gas/sod_from_scratch.jl, line 176)]
signature: sound_speed(prim, γ)

Calculate speed of sound
