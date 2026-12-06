# Docstrings from anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 1)]
signature: module anuga.abstract_2d_finite_volumes.generic_boundary_conditions

boundary.py - Classes for implementing boundary conditions

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 15)]
signature: class Boundary:

Base class for boundary conditions.
Specific boundary conditions must provide values for
the conserved_quantities

A boundary object has one neighbour; the one it
serves.

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Boundary.evaluate_segment (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 42)]
signature: def evaluate_segment(self, domain=None, segment_edges=None):

Evaluate boundary condition at edges of a domain in a list
defined by segment_edges

segment_edges are a sublist of the list of edges definded by the
arrays domain.boundary_cells  and domain.boundary_edges

Go through list of boundary objects and update boundary values
for all conserved quantities on boundary.
It is assumed that the ordering of conserved quantities is
consistent between the domain and the boundary object, i.e.
the jth element of vector q must correspond to the jth conserved
quantity in domain.

This implementation uses the evaluate proceudure, but for efficiency
it is recommended to overload this procedure with a numpy or C based
implementation.

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Transmissive_boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 142)]
signature: class Transmissive_boundary(Boundary):

Transmissive boundary returns same conserved quantities as
those present in its neighbour volume.

Underlying domain must be specified when boundary is instantiated

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Transmissive_boundary.evaluate (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 161)]
signature: def evaluate(self, vol_id, edge_id):

Transmissive boundaries return the edge values
of the volume they serve.

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Dirichlet_boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 200)]
signature: class Dirichlet_boundary(Boundary):

Dirichlet boundary returns constant values for the
conserved quantities

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Compute_fluxes_boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 271)]
signature: class Compute_fluxes_boundary(Boundary):

Associate the Compute_fluxes_boundary BC
to each boundary segment where a special calculation
of the fluxes will occur.

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Compute_fluxes_boundary.__repr__ (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 284)]
signature: def __repr__(self):

Return a representation of this instance. 

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Compute_fluxes_boundary.evaluate (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 288)]
signature: def evaluate(self, vol_id, edge_id):

Do something basic

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Compute_fluxes_boundary.evaluate_segment (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 293)]
signature: def evaluate_segment(self, domain, segment_edges):

Don't do any calculation when applying this BC.
The work will be done in compute_fluxes.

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

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.File_boundary.evaluate (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 660)]
signature: def evaluate(self, vol_id=None, edge_id=None):

Return linearly interpolated values based on domain time
at midpoint of segment defined by vol_id and edge_id.

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.AWI_boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 730)]
signature: class AWI_boundary(Boundary):

The AWI_boundary reads values for the conserved
quantities (only STAGE) from an sww NetCDF file, and returns interpolated values
at the midpoints of each associated boundary segment.
Time dependency is interpolated linearly.

Assumes that file contains a time series and possibly
also spatial info. See docstring for File_function in util.py
for details about admissible file formats

AWI boundary must read and interpolate from *smoothed* version
as stored in sww and cannot work with the discontinuos triangles.

Example:
Ba = AWI_boundary('source_file.sww', domain)


Note that the resulting solution history is not exactly the same as if
the models were coupled as there is no feedback into the source model.

This was added by Nils Goseberg et al in April 2009

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.AWI_boundary.evaluate (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 845)]
signature: def evaluate(self, vol_id=None, edge_id=None):

Return linearly interpolated values based on domain time
at midpoint of segment defined by vol_id and edge_id.
