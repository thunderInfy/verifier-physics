# Docstrings from simpeg/electromagnetics/static/resistivity/fields_2d.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.static.resistivity.fields_2d.Fields2D (simpeg/electromagnetics/static/resistivity/fields_2d.py, line 9)]
signature: class Fields2D(TimeFields):

Fancy Field Storage for a 2.5D code.

u[:,'phi', kyInd] = phi
print(u[src0,'phi'])

Only one field type is stored for
each problem, the rest are computed. The fields obejct acts like an array
and is indexed by

.. code-block:: python

    f = problem.fields(m)
    e = f[source_list,'e']
    j = f[source_list,'j']

If accessing all sources for a given field, use the

.. code-block:: python

    f = problem.fields(m)
    phi = f[:,'phi']
    e = f[:,'e']
    b = f[:,'b']

The array returned will be size (``nE`` or ``nF``, ``nSrcs`` :math:`\times`
``nFrequencies``)

[docstring: simpeg.electromagnetics.static.resistivity.fields_2d.Fields2DCellCentered (simpeg/electromagnetics/static/resistivity/fields_2d.py, line 139)]
signature: class Fields2DCellCentered(Fields2D):

Fancy Field Storage for a 2.5D cell centered code.

[docstring: simpeg.electromagnetics.static.resistivity.fields_2d.Fields2DCellCentered._charge (simpeg/electromagnetics/static/resistivity/fields_2d.py, line 193)]
signature: def _charge(self, phiSolution, source_list):

.. math::

    \int \nabla \codt \vec{e} =  \int \frac{\rho_v }{\epsillon_0}

[docstring: simpeg.electromagnetics.static.resistivity.fields_2d.Fields2DCellCentered._charge_density (simpeg/electromagnetics/static/resistivity/fields_2d.py, line 206)]
signature: def _charge_density(self, phiSolution, source_list):

.. math::

    \frac{1}{V}\int \nabla \codt \vec{e} =
    \frac{1}{V}\int \frac{\rho_v }{\epsillon_0}

[docstring: simpeg.electromagnetics.static.resistivity.fields_2d.Fields2DNodal (simpeg/electromagnetics/static/resistivity/fields_2d.py, line 219)]
signature: class Fields2DNodal(Fields2D):

Fancy Field Storage for a 2.5D nodal code.

[docstring: simpeg.electromagnetics.static.resistivity.fields_2d.Fields2DNodal._e (simpeg/electromagnetics/static/resistivity/fields_2d.py, line 247)]
signature: def _e(self, phiSolution, source_list):

In HJ formulation e is not well-defined!!

.. math::

    \vec{e} = -\nabla \phi

[docstring: simpeg.electromagnetics.static.resistivity.fields_2d.Fields2DNodal._charge (simpeg/electromagnetics/static/resistivity/fields_2d.py, line 257)]
signature: def _charge(self, phiSolution, source_list):

.. math::

    \int \nabla \codt \vec{e} =  \int \frac{\rho_v }{\epsillon_0}
