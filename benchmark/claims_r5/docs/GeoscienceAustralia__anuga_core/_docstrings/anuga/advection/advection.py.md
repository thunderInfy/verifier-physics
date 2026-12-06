# Docstrings from anuga/advection/advection.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.advection.advection (anuga/advection/advection.py, line 1)]
signature: module anuga.advection.advection

Class Domain -
2D triangular domains for finite-volume computations of
the advection equation.

This module contains a specialisation of class Domain from module domain.py
consisting of methods specific to the advection equantion

The equation is

  u_t + (v_1 u)_x + (v_2 u)_y = 0

There is only one conserved quantity, the stage u

The advection equation is a very simple specialisation of the generic
domain and may serve as an instructive example or a test of other
components such as visualisation.

Ole Nielsen, Stephen Roberts, Duncan Gray, Christopher Zoppou
Geoscience Australia, 2004

[docstring: anuga.advection.advection.Advection_Domain.distribute_to_vertices_and_edges (anuga/advection/advection.py, line 79)]
signature: def distribute_to_vertices_and_edges(self):

Extrapolate conserved quantities from centroid to
vertices and edge-midpoints for each volume

Default implementation is straight first order,
i.e. constant values throughout each element and
no reference to non-conserved quantities.

[docstring: anuga.advection.advection.Advection_Domain.flux_function (anuga/advection/advection.py, line 102)]
signature: def flux_function(self, normal, ql, qr, zl=None, zr=None):

Compute outward flux as inner product between velocity
vector v=(v_1, v_2) and normal vector n.

if <n,v> > 0 flux direction is outward bound and its magnitude is
determined by the quantity inside volume: ql.
Otherwise it is inbound and magnitude is determined by the
quantity outside the volume: qr.

[docstring: anuga.advection.advection.Advection_Domain.compute_fluxes (anuga/advection/advection.py, line 128)]
signature: def compute_fluxes(self):

Compute all fluxes and the timestep suitable for all volumes
in domain.

Compute total flux for each conserved quantity using "flux_function"

Fluxes across each edge are scaled by edgelengths and summed up
Resulting flux is then scaled by area and stored in
domain.explicit_update

The maximal allowable speed computed by the flux_function
for each volume
is converted to a timestep that must not be exceeded. The minimum of
those is computed as the next overall timestep.

Post conditions:
domain.explicit_update is reset to computed flux values
domain.timestep is set to the largest step satisfying all volumes.

[docstring: anuga.advection.advection.Advection_Domain.compute_fluxes_python (anuga/advection/advection.py, line 200)]
signature: def compute_fluxes_python(self):

Compute all fluxes and the timestep suitable for all volumes
in domain.

Compute total flux for each conserved quantity using "flux_function"

Fluxes across each edge are scaled by edgelengths and summed up
Resulting flux is then scaled by area and stored in
domain.explicit_update

The maximal allowable speed computed by the flux_function
for each volume
is converted to a timestep that must not be exceeded. The minimum of
those is computed as the next overall timestep.

Post conditions:
domain.explicit_update is reset to computed flux values
domain.timestep is set to the largest step satisfying all volumes.
