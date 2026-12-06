.. _s:vofm:

Multilayer VOF
==============

Multilayer VOF is a method for solving the advection equation
that can represent multiple interfaces in the same cell.
This enables simulations of foams, suspensions,
and other multiphase systems where bubbles and drops that do not coalesce.

The split conservative advection scheme :cite:t:`weymouth2010conservative` operates on a volume
fraction field and uses the PLIC reconstruction to compute the fluxes.
In three dimensions, one advection step is split into three sub-steps, or
sweeps. To ensure conservation, a divergence term is added explicitly.
The normals are estimated using the mixed Youngs-centered scheme.

The multilayer VOF implements the same advection scheme
but operates on *multilayer fields*.
A multilayer field *(u,q)* stores mappings between *colors* *q* and *values* *u*.
The colors are real numbers, and *none=-1* denotes an empty color.
Assuming that each cell can contain at most *L=4* values,
the mappings are represented as *L*-tuples up to reordering.
For example, the following tuples encode a field *(u,q)*
with three values in cell *c1* and two values in cell *c2*

::

  u[c1]: {0.2, 0.4,  0.1,    0}
  q[c1]: {  0,   1,    2, none}
  u[c2]: {0.3, 0.7,    0,    0}
  q[c2]: {  1,   2, none, none}

The ordering of tuples is insignificant, so simultaneous permutation
of values and colors gives equivalent representations

::

  u[c1]: {0.4, 0.1, 0.2,    0}
  q[c1]: {  1,   2,   0, none}
  u[c2]: {0.7,    0, 0.3,    0}
  q[c2]: {  2, none,   1, none}

A conventional field can be constructed from a multilayer field
by selecting values with a given color.
For example, selecting the values with color *qs=2* gives a conventional field
*us*

::

  us[c1]: 0
  us[c2]: 0.7

The following pseudocode implements the multilayer VOF method.
One advection step is split in the spatial directions
and in three dimensions consists of three substeps, or sweeps.

[code block removed]

Given the PLIC reconstruction of the interface,
one sweep computes fluxes, updates the volume fractions
and propagates the colors to downwind cells

[code block removed]

Function ``Plic()`` builds the PLIC reconstruction in interfacial cells
and returns normals *n* and plane constants *a*:

[code block removed]

Normals *n* are estimated using the standard Youngs-centered scheme ``Normal()``
applied to stencil values assembled by ``Stencil3()``,
which selects values with given color (or zero if the requested color is not
found) on the *3x3x3* stencil.
After all advection sweeps,
``Recolor()`` detects new connected components
and recomputes the colors as described in :ref:`s:vofm_recolor`.

The complete implementation of the multilayer VOF
is given in :linkpath:`solver/vofm.ipp`.

.. _s:vofm_recolor:

Connected-component labeling
----------------------------

After each advection step, the colors need to be updated to detect new
connected components.  The following function initializes the color field with
unique values, then iteratively joins the colors from adjacent cells by taking
the minimal color until equilibration.

[code block removed]

To reduce the number of iterations, function ``RecolorCorners()``
runs the same algorithm for corners from cubic subdomains.
The colors propagate through the domain faster.


[code block removed]
