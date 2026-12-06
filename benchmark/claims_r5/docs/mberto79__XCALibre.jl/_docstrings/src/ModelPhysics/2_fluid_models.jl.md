# Docstrings from src/ModelPhysics/2_fluid_models.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Fluid (src/ModelPhysics/2_fluid_models.jl, line 33)]
signature: struct Fluid{T,ARG}

    Fluid <: AbstractFluid

Abstract fluid model type for constructing new fluid models.

### Fields
- 'args' -- Model arguments.

[docstring: Incompressible (src/ModelPhysics/2_fluid_models.jl, line 49)]
signature: @kwdef struct Incompressible{S1, S2, F1, F2} <: AbstractIncompressible

    Incompressible <: AbstractIncompressible

Incompressible fluid model containing fluid field parameters for incompressible flows.

### Fields
- 'nu'   -- Fluid kinematic viscosity.
- 'rho'  -- Fluid density.

### Examples
- `Fluid{Incompressible}(nu=0.001, rho=1.0)` - Constructor with default values.

[docstring: Incompressible_MRF (src/ModelPhysics/2_fluid_models.jl, line 87)]
signature: @kwdef struct Incompressible_MRF{S1, S2, F1, F2, RefFrames} <: AbstractIncompressible

    Incompressible_MRF <: AbstractIncompressible

Incompressible fluid model containing fluid field parameters for incompressible flows that utilise multiple reference frames (MRF).

### Fields
- 'nu'   -- Fluid kinematic viscosity.
- 'rho'  -- Fluid density.
- 'frames' -- Reference frames information.

### Examples
- `Fluid{Incompressible}(nu=0.001, rho=1.0)` - Constructor with default values.

[docstring: WeaklyCompressible (src/ModelPhysics/2_fluid_models.jl, line 129)]
signature: struct WeaklyCompressible{S1, S2, F1, F2, T, VM} <: AbstractCompressible

    WeaklyCompressible <: AbstractCompressible

Weakly compressible fluid model containing fluid field parameters for weakly compressible 
    flows with constant parameters - ideal gas with constant viscosity.

### Fields
- 'nu'   -- Fluid kinematic viscosity.
- 'cp'   -- Fluid specific heat capacity.
- `gamma` -- Ratio of specific heats.
- `Pr`   -- Fluid Prandtl number.

### Examples
- `Fluid{WeaklyCompressible}(; nu=1E-5, cp=1005.0, gamma=1.4, Pr=0.7)` - Constructor with 
default values.

[docstring: Compressible (src/ModelPhysics/2_fluid_models.jl, line 176)]
signature: @kwdef struct Compressible{S1, S2, F1, F2, T, VM} <: AbstractCompressible

    Compressible <: AbstractCompressible

Compressible fluid model containing fluid field parameters for compressible flows with 
    constant parameters - ideal gas with constant viscosity.

### Fields
- 'nu'   -- Fluid kinematic viscosity.
- 'cp'   -- Fluid specific heat capacity.
- `gamma` -- Ratio of specific heats.
- `Pr`   -- Fluid Prantl number.

### Examples
- `Fluid{Compressible}(; nu=1E-5, cp=1005.0, gamma=1.4, Pr=0.7)` - Constructur with default values.

[docstring: Phase (src/ModelPhysics/2_fluid_models.jl, line 218)]
signature: struct Phase{E<:AbstractEosModel, V<:AbstractViscosityModel} <: AbstractPhase

    Phase <: AbstractPhase

Configuration structure for a single fluid phase.

### Fields
- `rho` -- Density model (Equation of State) for the phase.
- `mu`  -- Viscosity model for the phase.

[docstring: VOF (src/ModelPhysics/2_fluid_models.jl, line 269)]
signature: @kwdef struct VOF{T1,T2} <: AbstractMultiphaseModel

    VOF(; sigma=0.0, cAlpha=1.0) <: AbstractMultiphaseModel

Volume-of-Fluid interface-capturing settings.

### Fields
- `sigma`  -- Surface tension coefficient [N/m].
- `cAlpha` -- Interface compression coefficient (MULES), default is 1.0.

[docstring: Mixture (src/ModelPhysics/2_fluid_models.jl, line 283)]
signature: @kwdef struct Mixture{T1} <: AbstractMultiphaseModel

    Mixture(; diameter=1.0e-3) <: AbstractMultiphaseModel

Manninen drift-flux mixture-model settings.

### Fields
- `diameter` -- Dispersed-phase particle/bubble diameter [m].

[docstring: Multiphase (src/ModelPhysics/2_fluid_models.jl, line 307)]
signature: @kwdef struct Multiphase{M,P1,P2,S1,F1,S2,F2,S3,F3,S4,F4} <: AbstractMultiphase

    Multiphase <: AbstractMultiphase

Multiphase fluid model containing multiple phases and their interaction properties.

### Fields
- 'model'              -- Multiphase model selecting the solver pathway (`VOF` or `Mixture`).
- 'phases'             -- Tuple of PhaseState structures.
- 'physics_properties' -- NamedTuple of physical models (drag, surface tension, etc.).
- 'volume_fraction'    -- Index of the phase tracked by the volume fraction field.
- 'alpha'              -- Volume fraction ScalarField.
- 'alphaf'             -- Volume fraction FaceScalarField.
- 'rho'                -- Mixture density ScalarField.
- 'rhof'               -- Mixture density FaceScalarField.
- 'nu'                 -- Mixture kinematic viscosity ScalarField.
- 'nuf'                -- Mixture kinematic viscosity FaceScalarField.
- 'p_rgh'              -- Dynamic pressure ScalarField.
- 'p_rghf'             -- Dynamic pressure FaceScalarField.

[docstring: SupersonicFlow (src/ModelPhysics/2_fluid_models.jl, line 384)]
signature: struct SupersonicFlow{S1, S2, F1, F2, T} <: AbstractCompressible

    SupersonicFlow <: AbstractCompressible

Fluid model for density-based (explicit) supersonic flow solver.
Uses Rusanov (Local Lax-Friedrichs) flux with Forward Euler time integration.

### Fields
- `nu`    -- Kinematic viscosity (ConstantScalar).
- `rho`   -- Density field (ScalarField, updated each iteration).
- `nuf`   -- Face kinematic viscosity.
- `rhof`  -- Face density field.
- `cp`    -- Specific heat at constant pressure (ConstantScalar).
- `gamma` -- Ratio of specific heats (ConstantScalar).
- `Pr`    -- Prandtl number (ConstantScalar).
- `R`     -- Specific gas constant cp*(1 - 1/gamma) (ConstantScalar).

### Examples
- `Fluid{SupersonicFlow}(nu=1E-5, cp=1005.0, gamma=1.4, Pr=0.7)` - Constructor with default values.
