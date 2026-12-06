# Docstrings from src/Solvers/Solvers_5_Multiphase.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: blend_properties! (src/Solvers/Solvers_5_Multiphase.jl, line 602)]
signature: function blend_properties!(property_field, alpha_field, property_0, property_1)

    blend_properties!(property_field, alpha_field, property_0, property_1)

Linearly blends a per-phase scalar property using the volume-fraction field:

    property_field = property_0 * alpha + property_1 * (1 - alpha)

[docstring: blend_mixture_nu! (src/Solvers/Solvers_5_Multiphase.jl, line 614)]
signature: function blend_mixture_nu!(nu_field, alpha_field, rho_field, mu_0, mu_1)

    blend_mixture_nu!(nu_field, alpha_field, rho_field, mu_0, mu_1)

Mixture kinematic viscosity built from dynamic viscosity field:

    nu = (mu_0 * alpha + mu_1 * (1 - alpha)) / rho_blend

[docstring: compute_gh! (src/Solvers/Solvers_5_Multiphase.jl, line 625)]
signature: function compute_gh!(gh, g, config)

    compute_gh!(gh, g, config)

Computes `g . x` at cell centres. Used for hydrostatic pressure reconstruction.

[docstring: compute_ghf! (src/Solvers/Solvers_5_Multiphase.jl, line 646)]
signature: function compute_ghf!(ghf, g, config)

    compute_ghf!(ghf, g, config)

Computes `g . x` at face centres.

[docstring: phi_gf! (src/Solvers/Solvers_5_Multiphase.jl, line 675)]
signature: function phi_gf!(phi_gf, rho, ghf, rDf, model, config)

    phi_gf!(phi_gf, rho, ghf, rDf, model, config)

Builds the gravity (buoyancy) contribution to the face mass flux. On each
face computes

    phi_gf[f] = -ghf[f] · area · snGrad(rho) · rDf[f]

It is summed into `mdotf` before the pressure solve and reconstructed to
a cell vector (`phi_g`) for the velocity correction. A face with 
no density jump (single-phase region) contributes zero.

[docstring: pressure_grad! (src/Solvers/Solvers_5_Multiphase.jl, line 713)]
signature: function pressure_grad!(p_rgh, ∇p_rghf_deconstructed, phi_gf, rDf, config)

    pressure_grad!(p_rgh, ∇p_rghf_deconstructed, phi_gf, rDf, config)

Builds the face-normal pressure-gradient field used to correct the cell
velocity (Rhie-Chow consistent). On each face computes

    ∇p_rghf_deconstructed[f] = (phi_gf[f] - snGrad(p_rgh)·area·rDf[f]) / (rDf[f])

The result is a face scalar later reconstructed to a cell vector (`reconstruct!`) 
and fed to `correct_velocity_rgh!`.

[docstring: correct_velocity_rgh! (src/Solvers/Solvers_5_Multiphase.jl, line 741)]
signature: function correct_velocity_rgh!(U, Hv, ∇p, rD, config)

    correct_velocity_rgh!(U, Hv, ∇p, rD, config)

Slightly modified version of `correct_velocity!` for convenience.

[docstring: reconstruct! (src/Solvers/Solvers_5_Multiphase.jl, line 776)]
signature: function reconstruct!(phi::VectorField, psif::FaceScalarField, moments, config)

    reconstruct!(phi::VectorField, psif::FaceScalarField, moments, config)

Least-squares reconstruction of a cell-centred vector field `phi` from a
face-normal scalar field `psif`. Both internal and boundary faces contribute to
the least-squares system. `moments` is a preallocated `(ncells, 9)` scratch
array. Required for discretisation consistency.

[docstring: mules_limit! (src/Solvers/Solvers_5_Multiphase.jl, line 950)]
signature: function mules_limit!(mp_model::AbstractMultiphaseModel,

    mules_limit!(mp_model::AbstractMultiphaseModel,
                 phiAf, alpha_prev, phiLf,
                 Pplus, Pminus, Qplus, Qminus, Rplus, Rminus,
                 alphaMaxLocal, alphaMinLocal,
                 dt, mesh, config)

Unified MULES (Zalesak FCT) flux-limiter for explicit alpha transport, shared by
both `VOF` and `Mixture` sub models. Limits the anti-diffusive
face flux `phiAf = phiHf - phiLf` so the explicit update
`α^{n+1} = α^n - dt/V · div(phiLf + phiAf)` stays bounded.

Logic:

  1. `mules_set_bounds!`: sets per-cell `alphaMax`, `alphaMin`
      Dispatched:
        - `VOF`     local neighbour extrema of `alpha_prev` between [0,1];
                    prevents isolated alpha=1 cells; preserves sharp interface.
        - `Mixture` hard `[0,1]` limit; must tolerate uniform alpha
                                without freezing the anti-diffusive drift flux.
  2. Build low-order α*, P+-, Q+-
  3. Ratios: R+- = clamp(Q+-/P+-, 0, 1).
  4. Per-face apply lambda_f (scales phiAf).

Boundary faces are left unlimited (lambda = 1).

[docstring: compression_flux! (src/Solvers/Solvers_5_Multiphase.jl, line 1116)]
signature: function compression_flux!(phirf, ∇alphaf, mdotf, C_alpha, config)

    compression_flux!(phirf, ∇alphaf, mdotf, C_alpha, config)

Anti-diffusive compression face flux:

    phir_f · Sf = min(Cα · |phi_f|/|Sf|, Phi_max) · (nnhatf · Sf)

[docstring: cell_grad_magnitude! (src/Solvers/Solvers_5_Multiphase.jl, line 1173)]
signature: function cell_grad_magnitude!(mag_field, grad, config)

    cell_grad_magnitude!(mag_field, grad, config)

Cell-centred `|∇alpha|` from a gradient field, used as the |∇alpha|-weighted face
interpolation weight for kappa_f so that near wall cells with small |∇alpha| don't
ruin the surface-tension force.

[docstring: interpolate_weighted! (src/Solvers/Solvers_5_Multiphase.jl, line 1194)]
signature: function interpolate_weighted!(phif::FaceScalarField, phi::ScalarField,

    interpolate_weighted!(phif, phi, weight_field, config)

Weighted face interpolation: `phif[f] = (phi_c1·w_c1 + phi_c2·w_c2) /
(w_c1 + w_c2)`. With `w = |∇alpha|` it preserves kappa_f at interfaces and zeros
it in bulk where kappa is noisy.

[docstring: nhat_prep! (src/Solvers/Solvers_5_Multiphase.jl, line 1225)]
signature: function nhat_prep!(nhatf_prep, alpha, ∇alphaf, config)

    nhat_prep!(nhatf_prep, alpha, ∇alphaf, config)

Builds a face-normal unit vector field from the face-interpolated alpha grad.

[docstring: surface_tension_flux! (src/Solvers/Solvers_5_Multiphase.jl, line 1273)]
signature: function surface_tension_flux!(rDf, sigma, kappaf, alpha, phi_gf, config)

    surface_tension_flux!(rDf, sigma, kappaf, alpha, phi_gf, config)

CSF surface-tension contribution to the face flux:
`phi_gf -= σ · κf · (∇αf · Sf) · rDf`.

[docstring: well_balanced_pressure_grad! (src/Solvers/Solvers_5_Multiphase.jl, line 1310)]
signature: function well_balanced_pressure_grad!(

    well_balanced_pressure_grad!(grad_field, face_buf, p_rgh, rho, ghf,
                                  mesh, moments, config; sigma=0, kappaf=nothing,
                                  alpha=nothing)

Overrides `grad_field.values` with a face-snGrad reconstruction of the predictor body force terms:

    face_buf[f] = area_f · ( snGrad(p_rgh) + ghf · snGrad(rho) - sigma·kappaf · snGrad(alpha) )

*Important for stability.
