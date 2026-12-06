.. currentmodule:: anuga


Boundary Conditions
===================




[docstring: anuga.shallow_water.boundaries.Reflective_boundary (anuga/shallow_water/boundaries.py, line 58)]
signature: class Reflective_boundary(Boundary):

Reflective boundary condition.

Returns the same conserved quantities as the neighbour volume edge but
with the normal momentum component negated, so the net mass flux through
the boundary is zero (wall / no-slip analogue for the shallow-water
equations).

Parameters
----------
domain : anuga.Domain
    The domain to which this boundary is attached.

Examples
--------
>>> import anuga
>>> domain = anuga.rectangular_cross_domain(10, 10)
>>> Br = anuga.Reflective_boundary(domain)
>>> domain.set_boundary({'left': Br, 'right': Br, 'top': Br, 'bottom': Br})

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Dirichlet_boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 200)]
signature: class Dirichlet_boundary(Boundary):

Dirichlet boundary returns constant values for the
conserved quantities

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Time_space_boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 426)]
signature: class Time_space_boundary(Boundary):

Time and spatially dependent boundary returns values for the
conserved quantities as a function of time and space.
Must specify domain to get access to model time and a function of t,x,y
which must return conserved quantities at specified time and location.

Example:
  B = Time_space_boundary(domain,
                          function=lambda t,x,y: [(60<t<3660)*2, 0, 0])

  This will produce a boundary condition with is a 2m high square wave
  starting 60 seconds into the simulation and lasting one hour.
  Momentum applied will be 0 at all times.

[docstring: anuga.shallow_water.boundaries.Flather_external_stage_zero_velocity_boundary (anuga/shallow_water/boundaries.py, line 1219)]
signature: class Flather_external_stage_zero_velocity_boundary(Boundary):

Weakly-reflecting open boundary using a Flather-type characteristic approach.

Sets the exterior stage via a function of time and assumes zero exterior
velocity.  Interior values are taken from the domain.  The boundary
conserved quantities are then computed from characteristic-like variables,
making this boundary weakly reflecting — outgoing waves leave with minimal
spurious reflection while incoming wave forcing is prescribed.

The approach is similar (but not identical) to that described on page 239
of:

.. code-block:: bibtex

    @Article{blayo05,
      title   = {Revisiting open boundary conditions from the point of
                 view of characteristic variables},
      author  = {Blayo, E. and Debreu, L.},
      journal = {Ocean Modelling},
      year    = {2005},
      volume  = {9},
      pages   = {231--252},
    }

Algorithm
---------
1. The exterior stage is set from *function(t)*; exterior velocity is zero;
   interior stage and velocity are taken from the domain edge values.
2. Characteristic-like variables are computed depending on whether flow is
   incoming or outgoing (see Blayo & Debreu 2005).
3. The boundary conserved quantities (stage, x-momentum, y-momentum) are
   recovered from these characteristic variables.

Parameters
----------
domain : anuga.Domain
    The domain to which this boundary is attached.
function : callable
    A function ``f(t)`` returning the exterior stage at model time *t*.
    Typically a :func:`~anuga.file_function` time series.
default_boundary : float, optional
    Stage value returned when model time exceeds the range of *function*
    (e.g. when a file-function time series ends).  ``0.0`` corresponds to
    ambient sea level / no wave forcing.  Default ``0.0``.

Examples
--------
>>> import anuga
>>> domain = anuga.rectangular_cross_domain(10, 10)
>>> Bf = anuga.Flather_external_stage_zero_velocity_boundary(
...     domain, lambda t: 0.1, default_boundary=0.0)
>>> domain.set_boundary({'left': Bf, 'right': Bf, 'top': Bf, 'bottom': Bf})

[docstring: anuga.shallow_water.boundaries.Transmissive_n_momentum_zero_t_momentum_set_stage_boundary (anuga/shallow_water/boundaries.py, line 337)]
signature: class Transmissive_n_momentum_zero_t_momentum_set_stage_boundary(Boundary):

Transmissive normal momentum, zero tangential momentum, prescribed stage.

Returns the same momentum component normal to the boundary as the
neighbour volume edge.  The tangential momentum component is zeroed.
Stage is set by a caller-supplied function of time. Where the set stage
leaves the edge shallower than the interior, the normal momentum is
scaled by the depth ratio, so the boundary carries the interior velocity.

Parameters
----------
domain : anuga.Domain
    The domain to which this boundary is attached.
function : callable
    A function ``f(t)`` returning the stage at time *t*.
default_boundary : float, optional
    Stage value returned when model time exceeds the range of
    *function*.  Default is ``0.0``.

Examples
--------
>>> import anuga
>>> domain = anuga.rectangular_cross_domain(10, 10)
>>> BC = anuga.Transmissive_n_momentum_zero_t_momentum_set_stage_boundary(
...     domain, lambda t: 0.5)
>>> domain.set_boundary({'left': BC, 'right': BC, 'top': BC, 'bottom': BC})

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Transmissive_boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 142)]
signature: class Transmissive_boundary(Boundary):

Transmissive boundary returns same conserved quantities as
those present in its neighbour volume.

Underlying domain must be specified when boundary is instantiated

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.File_boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 527)]
signature: class File_boundary(Boundary):

The File_boundary reads values for the conserved
quantities from an sww NetCDF file, and returns interpolated values
at the midpoints of each associated boundary segment.
Time dependency is interpolated linearly.

Assumes that file contains a time series and possibly
also spatial info. See docstring for File_function in util.py
for details about admissible file formats

File boundary must read and interpolate from *smoothed* version
as stored in sww and cannot work with the discontinuous triangles.

Example:
Bf = File_boundary('source_file.sww', domain)


Note that the resulting solution history is not exactly the same as if
the models were coupled as there is no feedback into the source model.

Optional keyword argument default_boundary must be either None or
an instance of class descending from class Boundary.
This will be used in case model time exceeds that available in the
underlying data.

[docstring: anuga.shallow_water.boundaries.Field_boundary (anuga/shallow_water/boundaries.py, line 1094)]
signature: class Field_boundary(Boundary):

Boundary condition driven by an SWW field file with optional stage offset.

Reads stage, x-momentum and y-momentum time series from an SWW file and
applies them as a boundary condition, linearly interpolating in time.
An optional *mean_stage* offset can be added to the stage values, which
avoids regenerating the SWW file when running at different tide levels.

This is a thin wrapper around :class:`File_boundary`; the only difference
is the *mean_stage* offset capability.

Parameters
----------
filename : str
    Path to the SWW file containing stage and momentum time series.
domain : anuga.Domain
    The domain to which this boundary is attached.
mean_stage : float, optional
    Constant offset added to the stage read from the file.  Useful for
    running at different tidal datums without recreating the SWW file.
    Default ``0.0``.
time_thinning : int, optional
    Read every *time_thinning*-th time step from the file.  Larger values
    speed up model setup at the cost of temporal resolution.  Default
    ``1`` (all steps).
time_limit : float or None, optional
    Stop reading the file after this time (seconds).  ``None`` means
    read to the end.
boundary_polygon : list or None, optional
    Clip the SWW points to this polygon.  ``None`` means use all points.
default_boundary : float or None, optional
    Stage returned when model time exceeds the file's time range.
    ``None`` raises an exception on out-of-range.
use_cache : bool, optional
    Cache the interpolated field function.  Default ``False``.
verbose : bool, optional
    Emit progress messages.  Default ``False``.

Examples
--------
>>> import anuga
>>> domain = anuga.rectangular_cross_domain(10, 10)
>>> Bf = anuga.Field_boundary('boundary.sww', domain, mean_stage=0.5)
>>> domain.set_boundary({'left': Bf, 'right': Bf, 'top': Bf, 'bottom': Bf})

[docstring: anuga.shallow_water.boundaries.Time_stage_zero_momentum_boundary (anuga/shallow_water/boundaries.py, line 539)]
signature: class Time_stage_zero_momentum_boundary(Boundary):

Time-varying stage boundary with zero momentum.

Sets stage as a scalar function of time while holding both momentum
components at zero.

Parameters
----------
domain : anuga.Domain
    The domain to which this boundary is attached.
function : callable
    A function ``f(t)`` returning the stage value at model time *t*.
    Must be convertible to a scalar float.
default_boundary : float or None, optional
    Stage value returned when model time is out of the function's
    range.  ``None`` means raise an exception on out-of-range.
verbose : bool, optional
    If ``True``, emit informational messages.  Default ``False``.

Examples
--------
>>> import anuga
>>> domain = anuga.rectangular_cross_domain(10, 10)
>>> # 2 m square wave from t=60 s to t=3660 s, zero elsewhere
>>> Bt = anuga.Time_stage_zero_momentum_boundary(
...     domain, function=lambda t: (60 < t < 3660) * 2.0)
>>> domain.set_boundary({'left': Bt, 'right': Bt, 'top': Bt, 'bottom': Bt})

[docstring: anuga.shallow_water.boundaries.Transmissive_stage_zero_momentum_boundary (anuga/shallow_water/boundaries.py, line 481)]
signature: class Transmissive_stage_zero_momentum_boundary(Boundary):

Transmissive stage with zero momentum boundary.

Copies the stage from the neighbour volume edge while forcing both
momentum components to zero.  Useful as a simple open boundary where
water level is inherited from the interior but no momentum is imposed.

Parameters
----------
domain : anuga.Domain
    The domain to which this boundary is attached.

Examples
--------
>>> import anuga
>>> domain = anuga.rectangular_cross_domain(10, 10)
>>> Bt = anuga.Transmissive_stage_zero_momentum_boundary(domain)
>>> domain.set_boundary({'left': Bt, 'right': Bt, 'top': Bt, 'bottom': Bt})

[docstring: anuga.shallow_water.boundaries.Transmissive_momentum_set_stage_boundary (anuga/shallow_water/boundaries.py, line 226)]
signature: class Transmissive_momentum_set_stage_boundary(Boundary):

Transmissive momentum boundary with prescribed stage.

Returns the same momentum conserved quantities as the neighbour volume
edge (transmissive / open condition) while overriding stage with a
caller-supplied scalar function of time. Where the set stage leaves the
edge shallower than the interior, the momentum is scaled by the depth
ratio, so the boundary carries the interior velocity.

Parameters
----------
domain : anuga.Domain
    The domain to which this boundary is attached.
function : callable
    A function ``f(t)`` returning the stage value at time *t*.  May
    also be a scalar ``int`` or ``float``, in which case the stage is
    held constant.

Examples
--------
>>> import anuga
>>> domain = anuga.rectangular_cross_domain(10, 10)
>>> BC = anuga.Transmissive_momentum_set_stage_boundary(domain, lambda t: 0.5)
>>> domain.set_boundary({'left': BC, 'right': BC, 'top': BC, 'bottom': BC})

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Time_boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 302)]
signature: class Time_boundary(Boundary):

Time dependent boundary returns values for the
conserved quantities as a function of time.
Must specify domain to get access to model time and a function of t
which must return conserved quantities as a function time.

Example:
  B = Time_boundary(domain,
                    function=lambda t: [(60<t<3660)*2, 0, 0])

  This will produce a boundary condition with is a 2m high square wave
  starting 60 seconds into the simulation and lasting one hour.
  Momentum applied will be 0 at all times.

   
