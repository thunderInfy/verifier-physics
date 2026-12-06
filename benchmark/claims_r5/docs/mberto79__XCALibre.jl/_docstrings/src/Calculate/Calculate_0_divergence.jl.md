# Docstrings from src/Calculate/Calculate_0_divergence.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: div! (src/Calculate/Calculate_0_divergence.jl, line 188)]
signature: function div!(phi::VectorField, Γf, tensor, BCs, config; Γc=nothing)

    div!(phi::VectorField, Γf, tensor, BCs, config; Γc=nothing)

Cell values of ∇·(Γ tensor): `phi[i] = (1/V_i) Σ_f Γf[f] (tensor_f ⋅ S_f)`, where `tensor` is any
cell tensor field indexed as `tensor[i]` (including lazy forms such as `Dev2(T(gradU))`) and
`S_f` is the outward face area vector. At internal faces `tensor_f` is the linear interpolation
of the two cell values with the mesh weights; at boundary faces it is the owner-cell value.
With a cell coefficient `Γc` (any cell-indexable value, e.g. ν + ν_t) internal faces take the
interpolated product, `w Γc[P] tensor[P] + (1 - w) Γc[N] tensor[N]`, i.e. the face value of
the cell flux tensor Γ·tensor; boundary faces keep `Γf[f]` times the owner value, and periodic
faces take the internal-face value between the two cells of the pair. Interpolating
Γ and the tensor separately instead lets a large neighbour viscosity multiply the steep
gradient of a thin near-wall cell (a face weight close to 1 on the thin side), which makes an
explicit source built this way unstable.
Faces of `Slip`, `Symmetry` and `Empty` boundaries carry no flux. `BCs` are the boundary
conditions of the field `tensor` derives from (e.g. `boundaries.U`). Ghost cells of a
distributed mesh must hold current values of `tensor`.
