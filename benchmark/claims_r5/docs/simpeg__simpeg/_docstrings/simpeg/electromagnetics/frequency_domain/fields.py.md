# Docstrings from simpeg/electromagnetics/frequency_domain/fields.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM (simpeg/electromagnetics/frequency_domain/fields.py, line 8)]
signature: class FieldsFDEM(Fields):

Base class for storing FDEM fields.

FDEM fields classes are used to store the discrete solution of the fields for a
corresponding FDEM simulation; see :class:`.BaseFDEMSimulation`.
Only one field type (e.g. ``'e'``, ``'j'``, ``'h'``, or ``'b'``) is stored, but certain field types
can be rapidly computed and returned on the fly. The field type that is stored and the
field types that can be returned depend on the formulation used by the associated simulation class.
Once a field object has been created, the individual fields can be accessed; see the example below.

Parameters
----------
simulation : .BaseFDEMSimulation
    The FDEM simulation object used to compute the discrete field solution.

Examples
--------
We want to access the fields for a discrete solution with :math:`\mathbf{e}` discretized
to edges and :math:`\mathbf{b}` discretized to faces. To extract the fields for all sources:

.. code-block:: python

    f = simulation.fields(m)
    e = f[:,'e']
    b = f[:,'b']

The array ``e`` returned will have shape (`n_edges`, `n_sources`). And the array ``b``
returned will have shape (`n_faces`, `n_sources`). We can also extract the fields for
a subset of the source list used for the simulation as follows:

.. code-block:: python

    f = simulation.fields(m)
    e = f[source_list,'e']
    b = f[source_list,'b']

[docstring: simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM._GLoc (simpeg/electromagnetics/frequency_domain/fields.py, line 50)]
signature: def _GLoc(self, fieldType):

Return grid locations of the fieldType.

Parameters
----------
fieldType : str
    The field type.

Returns
-------
str
    The grid locations. One of {``'CC'``, ``'N'``, ``'E'``, ``'F'``}.

[docstring: simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM._e (simpeg/electromagnetics/frequency_domain/fields.py, line 65)]
signature: def _e(self, solution, source_list):

Total electric field is sum of primary and secondary

:param numpy.ndarray solution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: total electric field

[docstring: simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM._b (simpeg/electromagnetics/frequency_domain/fields.py, line 88)]
signature: def _b(self, solution, source_list):

Total magnetic flux density is sum of primary and secondary

:param numpy.ndarray solution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: total magnetic flux density

[docstring: simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM._bSecondary (simpeg/electromagnetics/frequency_domain/fields.py, line 111)]
signature: def _bSecondary(self, solution, source_list):

Total magnetic flux density is sum of primary and secondary

:param numpy.ndarray solution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: total magnetic flux density

[docstring: simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM._h (simpeg/electromagnetics/frequency_domain/fields.py, line 129)]
signature: def _h(self, solution, source_list):

Total magnetic field is sum of primary and secondary

:param numpy.ndarray solution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: total magnetic field

[docstring: simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM._j (simpeg/electromagnetics/frequency_domain/fields.py, line 152)]
signature: def _j(self, solution, source_list):

Total current density is sum of primary and secondary

:param numpy.ndarray solution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: total current density

[docstring: simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM._eDeriv (simpeg/electromagnetics/frequency_domain/fields.py, line 175)]
signature: def _eDeriv(self, src, du_dm_v, v, adjoint=False):

Total derivative of e with respect to the inversion model. Returns
:math:`d\mathbf{e}/d\mathbf{m}` for forward and
(:math:`d\mathbf{e}/d\mathbf{u}`, :math:`d\mathb{u}/d\mathbf{m}`)
for the adjoint

:param simpeg.electromagnetics.frequency_domain.Src.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: derivative of the solution vector with
    respect to the model times a vector (is None for adjoint)
:param numpy.ndarray v: vector to take sensitivity product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: derivative times a vector (or tuple for adjoint)

[docstring: simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM._bDeriv (simpeg/electromagnetics/frequency_domain/fields.py, line 207)]
signature: def _bDeriv(self, src, du_dm_v, v, adjoint=False):

Total derivative of b with respect to the inversion model. Returns
:math:`d\mathbf{b}/d\mathbf{m}` for forward and
(:math:`d\mathbf{b}/d\mathbf{u}`, :math:`d\mathb{u}/d\mathbf{m}`) for
the adjoint

:param simpeg.electromagnetics.frequency_domain.Src.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: derivative of the solution vector with
    respect to the model times a vector (is None for adjoint)
:param numpy.ndarray v: vector to take sensitivity product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: derivative times a vector (or tuple for adjoint)

[docstring: simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM._bSecondaryDeriv (simpeg/electromagnetics/frequency_domain/fields.py, line 239)]
signature: def _bSecondaryDeriv(self, src, du_dm_v, v, adjoint=False):

Total derivative of b with respect to the inversion model. Returns
:math:`d\mathbf{b}/d\mathbf{m}` for forward and
(:math:`d\mathbf{b}/d\mathbf{u}`, :math:`d\mathb{u}/d\mathbf{m}`) for
the adjoint

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: sorce
:param numpy.ndarray du_dm_v: derivative of the solution vector with
    respect to the model times a vector (is None for adjoint)
:param numpy.ndarray v: vector to take sensitivity product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: derivative times a vector (or tuple for adjoint)

[docstring: simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM._hDeriv (simpeg/electromagnetics/frequency_domain/fields.py, line 258)]
signature: def _hDeriv(self, src, du_dm_v, v, adjoint=False):

Total derivative of h with respect to the inversion model. Returns
:math:`d\mathbf{h}/d\mathbf{m}` for forward and
(:math:`d\mathbf{h}/d\mathbf{u}`, :math:`d\mathb{u}/d\mathbf{m}`)
for the adjoint

:param simpeg.electromagnetics.frequency_domain.Src.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: derivative of the solution vector with
    respect to the model times a vector (is None for adjoint)
:param numpy.ndarray v: vector to take sensitivity product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: derivative times a vector (or tuple for adjoint)

[docstring: simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM._jDeriv (simpeg/electromagnetics/frequency_domain/fields.py, line 290)]
signature: def _jDeriv(self, src, du_dm_v, v, adjoint=False):

Total derivative of j with respect to the inversion model. Returns
:math:`d\mathbf{j}/d\mathbf{m}` for forward and
(:math:`d\mathbf{j}/d\mathbf{u}`, :math:`d\mathb{u}/d\mathbf{m}`) for
the adjoint

:param simpeg.electromagnetics.frequency_domain.Src.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: derivative of the solution vector with
    respect to the model times a vector (is None for adjoint)
:param numpy.ndarray v: vector to take sensitivity product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: derivative times a vector (or tuple for adjoint)

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField (simpeg/electromagnetics/frequency_domain/fields.py, line 323)]
signature: class Fields3DElectricField(FieldsFDEM):

Fields class for storing 3D total electric field solutions.

This class stores the total electric field solution computed using a
:class:`.frequency_domain.Simulation3DElectricField`
simulation object. This class can be used to extract the following quantities:

* ``'e'``, ``'ePrimary'``, ``'eSecondary'`` and ``'j'`` on mesh edges.
* ``'h'``, ``'b'``, ``'bPrimary'`` and ``'bSecondary'`` on mesh faces.
* ``'charge'`` on mesh nodes.
* ``'charge_density'`` at cell centers.

See the example below to learn how fields can be extracted from a
``Fields3DElectricField`` object.

Parameters
----------
simulation : .frequency_domain.Simulation3DElectricField
    The FDEM simulation object associated with the fields.

Examples
--------
The ``Fields3DElectricField`` object stores the total electric field solution
on mesh edges. To extract the discrete electric fields and magnetic flux
densities for all sources:

.. code-block:: python

    f = simulation.fields(m)
    e = f[:, 'e']
    b = f[:, 'b']

The array ``e`` returned will have shape (`n_edges`, `n_sources`). And the array ``b``
returned will have shape (`n_faces`, `n_sources`). We can also extract the fields for
a subset of the source list used for the simulation as follows:

.. code-block:: python

    f = simulation.fields(m)
    e = f[source_list,'e']
    b = f[source_list,'b']

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._ePrimary (simpeg/electromagnetics/frequency_domain/fields.py, line 403)]
signature: def _ePrimary(self, eSolution, source_list):

Primary electric field from source

:param numpy.ndarray eSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: primary electric field as defined by the sources

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._eSecondary (simpeg/electromagnetics/frequency_domain/fields.py, line 426)]
signature: def _eSecondary(self, eSolution, source_list):

Secondary electric field is the thing we solved for

:param numpy.ndarray eSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: secondary electric field

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._eDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 437)]
signature: def _eDeriv_u(self, src, v, adjoint=False):

Partial derivative of the total electric field with respect to the
thing we solved for.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the electric field with respect
    to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._eDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 452)]
signature: def _eDeriv_m(self, src, v, adjoint=False):

Partial derivative of the total electric field with respect to the
inversion model. Here, we assume that the primary does not depend on
the model. Note that this also includes derivative contributions from
the sources.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: simpeg.utils.Zero
:return: product of the electric field derivative with respect to the
    inversion model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._bPrimary (simpeg/electromagnetics/frequency_domain/fields.py, line 469)]
signature: def _bPrimary(self, eSolution, source_list):

Primary magnetic flux density from source

:param numpy.ndarray eSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: primary magnetic flux density as defined by the sources

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._bSecondary (simpeg/electromagnetics/frequency_domain/fields.py, line 493)]
signature: def _bSecondary(self, eSolution, source_list):

Secondary magnetic flux density from eSolution

:param numpy.ndarray eSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: secondary magnetic flux density

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._bDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 518)]
signature: def _bDeriv_u(self, src, du_dm_v, adjoint=False):

Derivative of the magnetic flux density with respect to the thing we
solved for

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the magnetic flux density with
    respect to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._bDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 536)]
signature: def _bDeriv_m(self, src, v, adjoint=False):

Derivative of the magnetic flux density with respect to the inversion
model.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the magnetic flux density derivative with respect
    to the inversion model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._j (simpeg/electromagnetics/frequency_domain/fields.py, line 557)]
signature: def _j(self, eSolution, source_list):

Current density from eSolution

:param numpy.ndarray eSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: current density

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._jDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 568)]
signature: def _jDeriv_u(self, src, du_dm_v, adjoint=False):

Derivative of the current density with respect to the thing we solved
for

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the current density with respect
    to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._jDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 588)]
signature: def _jDeriv_m(self, src, v, adjoint=False):

Derivative of the current density with respect to the inversion model.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the current density derivative with respect to the
    inversion model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._h (simpeg/electromagnetics/frequency_domain/fields.py, line 614)]
signature: def _h(self, eSolution, source_list):

Magnetic field from eSolution

:param numpy.ndarray eSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: magnetic field

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._hDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 626)]
signature: def _hDeriv_u(self, src, du_dm_v, adjoint=False):

Derivative of the magnetic field with respect to the thing we solved
for

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the magnetic field with respect
    to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._hDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 652)]
signature: def _hDeriv_m(self, src, v, adjoint=False):

Derivative of the magnetic field with respect to the inversion model.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the magnetic field derivative with respect to the
    inversion model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DElectricField._charge (simpeg/electromagnetics/frequency_domain/fields.py, line 673)]
signature: def _charge(self, eSolution, source_list):

.. math::
    \int \nabla \codt \vec{e} =  \int \frac{\rho_v }{\epsillon_0}

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity (simpeg/electromagnetics/frequency_domain/fields.py, line 690)]
signature: class Fields3DMagneticFluxDensity(FieldsFDEM):

Fields class for storing 3D total magnetic flux density solutions.

This class stores the total magnetic flux density solution computed using a
:class:`.frequency_domain.Simulation3DMagneticFluxDensity`
simulation object. This class can be used to extract the following quantities:

* ``'b'``, ``'bPrimary'``, ``'bSecondary'`` and ``'h'`` on mesh faces.
* ``'e'``, ``'ePrimary'``, ``'eSecondary'`` and ``'j'`` on mesh edges.
* ``'charge'`` on mesh nodes.
* ``'charge_density'`` at cell centers.

See the example below to learn how fields can be extracted from a
``Fields3DMagneticFluxDensity`` object.

Parameters
----------
simulation : .frequency_domain.Simulation3DMagneticFluxDensity
    The FDEM simulation object associated with the fields.

Examples
--------
The ``Fields3DMagneticFluxDensity`` object stores the total magnetic flux density solution
on mesh faces. To extract the discrete electric fields and magnetic flux
densities for all sources:

.. code-block:: python

    f = simulation.fields(m)
    e = f[:, 'e']
    b = f[:, 'b']

The array ``e`` returned will have shape (`n_edges`, `n_sources`). And the array ``b``
returned will have shape (`n_faces`, `n_sources`). We can also extract the fields for
a subset of the source list used for the simulation as follows:

.. code-block:: python

    f = simulation.fields(m)
    e = f[source_list, 'e']
    b = f[source_list, 'b']

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._bPrimary (simpeg/electromagnetics/frequency_domain/fields.py, line 776)]
signature: def _bPrimary(self, bSolution, source_list):

Primary magnetic flux density from source

:param numpy.ndarray bSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: primary electric field as defined by the sources

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._bSecondary (simpeg/electromagnetics/frequency_domain/fields.py, line 792)]
signature: def _bSecondary(self, bSolution, source_list):

Secondary magnetic flux density is the thing we solved for

:param numpy.ndarray bSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: secondary magnetic flux density

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._bDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 804)]
signature: def _bDeriv_u(self, src, du_dm_v, adjoint=False):

Partial derivative of the total magnetic flux density with respect to
the thing we solved for.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the magnetic flux density with
    respect to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._bDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 819)]
signature: def _bDeriv_m(self, src, v, adjoint=False):

Partial derivative of the total magnetic flux density with respect to
the inversion model. Here, we assume that the primary does not depend
on the model. Note that this also includes derivative contributions
from the sources.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: simpeg.utils.Zero
:return: product of the magnetic flux density derivative with respect
    to the inversion model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._ePrimary (simpeg/electromagnetics/frequency_domain/fields.py, line 837)]
signature: def _ePrimary(self, bSolution, source_list):

Primary electric field from source

:param numpy.ndarray bSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: primary electric field as defined by the sources

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._eSecondary (simpeg/electromagnetics/frequency_domain/fields.py, line 855)]
signature: def _eSecondary(self, bSolution, source_list):

Secondary electric field from bSolution

:param numpy.ndarray bSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: secondary electric field

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._eDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 881)]
signature: def _eDeriv_u(self, src, du_dm_v, adjoint=False):

Derivative of the electric field with respect to the thing we solved
for

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the electric field with respect
    to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._eDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 898)]
signature: def _eDeriv_m(self, src, v, adjoint=False):

Derivative of the electric field with respect to the inversion model

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the electric field with respect
    to the model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._j (simpeg/electromagnetics/frequency_domain/fields.py, line 933)]
signature: def _j(self, bSolution, source_list):

Secondary current density from bSolution

:param numpy.ndarray bSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: primary current density

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._jDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 954)]
signature: def _jDeriv_u(self, src, du_dm_v, adjoint=False):

Partial derivative of the current density with respect to the thing we
solved for.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the current density with respect
    to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._jDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 979)]
signature: def _jDeriv_m(self, src, v, adjoint=False):

Derivative of the current density with respect to the inversion model

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the current density with respect
    to the model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._h (simpeg/electromagnetics/frequency_domain/fields.py, line 993)]
signature: def _h(self, bSolution, source_list):

Magnetic field from bSolution

:param numpy.ndarray bSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: magnetic field

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._hDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 1004)]
signature: def _hDeriv_u(self, src, du_dm_v, adjoint=False):

Partial derivative of the magnetic field with respect to the thing we
solved for.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the magnetic field with respect
    to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._hDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 1026)]
signature: def _hDeriv_m(self, src, v, adjoint=False):

Derivative of the magnetic field with respect to the inversion model

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the magnetic field with respect
    to the model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticFluxDensity._charge (simpeg/electromagnetics/frequency_domain/fields.py, line 1041)]
signature: def _charge(self, bSolution, source_list):

.. math::

    \int \nabla \codt \vec{e} =  \int \frac{\rho_v }{\epsillon_0}

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity (simpeg/electromagnetics/frequency_domain/fields.py, line 1059)]
signature: class Fields3DCurrentDensity(FieldsFDEM):

Fields class for storing 3D current density solutions.

This class stores the total current density solution computed using a
:class:`.frequency_domain.Simulation3DCurrentDensity`
simulation object. This class can be used to extract the following quantities:

* ``'j'``, ``'jPrimary'``, ``'jSecondary'`` and ``'e'`` on mesh faces.
* ``'h'``, ``'hPrimary'``, ``'hSecondary'`` and ``'b'`` on mesh edges.
* ``'charge'`` and ``'charge_density'`` at cell centers.

See the example below to learn how fields can be extracted from a
``Fields3DCurrentDensity`` object.

Parameters
----------
simulation : .frequency_domain.Simulation3DCurrentDensity
    The FDEM simulation object associated with the fields.

Examples
--------
The ``Fields3DCurrentDensity`` object stores the total current density solution
on mesh faces. To extract the discrete current density and magnetic field:

.. code-block:: python

    f = simulation.fields(m)
    j = f[:, 'j']
    h = f[:, 'h']

The array ``j`` returned will have shape (`n_faces`, `n_sources`). And the array ``h``
returned will have shape (`n_edges`, `n_sources`). We can also extract the fields for
a subset of the source list used for the simulation as follows:

.. code-block:: python

    f = simulation.fields(m)
    j = f[source_list, 'j']
    h = f[source_list, 'h']

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._jPrimary (simpeg/electromagnetics/frequency_domain/fields.py, line 1142)]
signature: def _jPrimary(self, jSolution, source_list):

Primary current density from source

:param numpy.ndarray jSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: primary current density as defined by the sources

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._jSecondary (simpeg/electromagnetics/frequency_domain/fields.py, line 1158)]
signature: def _jSecondary(self, jSolution, source_list):

Secondary current density is the thing we solved for

:param numpy.ndarray jSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: secondary current density

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._j (simpeg/electromagnetics/frequency_domain/fields.py, line 1170)]
signature: def _j(self, jSolution, source_list):

Total current density is sum of primary and secondary

:param numpy.ndarray jSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: total current density

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._jDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 1184)]
signature: def _jDeriv_u(self, src, du_dm_v, adjoint=False):

Partial derivative of the total current density with respect to the
thing we solved for.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the current density with respect
    to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._jDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 1199)]
signature: def _jDeriv_m(self, src, v, adjoint=False):

Partial derivative of the total current density with respect to the
inversion model. Here, we assume that the primary does not depend on
the model. Note that this also includes derivative contributions from
the sources.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: simpeg.utils.Zero
:return: product of the current density derivative with respect to the
    inversion model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._hPrimary (simpeg/electromagnetics/frequency_domain/fields.py, line 1216)]
signature: def _hPrimary(self, jSolution, source_list):

Primary magnetic field from source

:param numpy.ndarray hSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: primary magnetic field as defined by the sources

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._hSecondary (simpeg/electromagnetics/frequency_domain/fields.py, line 1234)]
signature: def _hSecondary(self, jSolution, source_list):

Secondary magnetic field from bSolution

:param numpy.ndarray jSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: secondary magnetic field

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._hDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 1263)]
signature: def _hDeriv_u(self, src, du_dm_v, adjoint=False):

Derivative of the magnetic field with respect to the thing we solved
for

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the magnetic field with respect
    to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._hDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 1290)]
signature: def _hDeriv_m(self, src, v, adjoint=False):

Derivative of the magnetic field with respect to the inversion model

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the magnetic field with respect
    to the model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._e (simpeg/electromagnetics/frequency_domain/fields.py, line 1348)]
signature: def _e(self, jSolution, source_list):

Electric field from jSolution

:param numpy.ndarray hSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: electric field

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._eDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 1368)]
signature: def _eDeriv_u(self, src, du_dm_v, adjoint=False):

Derivative of the electric field with respect to the thing we solved
for

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the electric field with respect
    to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._eDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 1384)]
signature: def _eDeriv_m(self, src, v, adjoint=False):

Derivative of the electric field with respect to the inversion model

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the electric field with respect
    to the model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._b (simpeg/electromagnetics/frequency_domain/fields.py, line 1404)]
signature: def _b(self, jSolution, source_list):

Secondary magnetic flux density from jSolution

:param numpy.ndarray hSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: secondary magnetic flux density

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._bDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 1416)]
signature: def _bDeriv_u(self, src, du_dm_v, adjoint=False):

Derivative of the magnetic flux density with respect to the thing we
solved for

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the magnetic flux density with
    respect to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._bDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 1442)]
signature: def _bDeriv_m(self, src, v, adjoint=False):

Derivative of the magnetic flux density with respect to the inversion
model

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the magnetic flux density with
    respect to the model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._charge (simpeg/electromagnetics/frequency_domain/fields.py, line 1468)]
signature: def _charge(self, jSolution, source_list):

.. math::

    \int \nabla \codt \vec{e} =  \int \frac{\rho_v }{\epsillon_0}

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DCurrentDensity._charge_density (simpeg/electromagnetics/frequency_domain/fields.py, line 1478)]
signature: def _charge_density(self, jSolution, source_list):

.. math::

    \frac{1}{V}\int \nabla \codt \vec{e} =
    \frac{1}{V}\int \frac{\rho_v }{\epsillon_0}

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField (simpeg/electromagnetics/frequency_domain/fields.py, line 1488)]
signature: class Fields3DMagneticField(FieldsFDEM):

Fields class for storing 3D magnetic field solutions.

This class stores the total magnetic field solution computed using a
:class:`.frequency_domain.Simulation3DMagneticField`
simulation object. This class can be used to extract the following quantities:

* ``'h'``, ``'hPrimary'``, ``'hSecondary'`` and ``'b'`` on mesh edges.
* ``'j'``, ``'jPrimary'``, ``'jSecondary'`` and ``'e'`` on mesh faces.
* ``'charge'`` and ``'charge_density'`` at cell centers.

See the example below to learn how fields can be extracted from a
``Fields3DMagneticField`` object.

Parameters
----------
simulation : .frequency_domain.Simulation3DMagneticField
    The FDEM simulation object associated with the fields.

Examples
--------
The ``Fields3DMagneticField`` object stores the total magnetic field solution
on mesh edges. To extract the discrete current density and magnetic field:

.. code-block:: python

    f = simulation.fields(m)
    j = f[:, 'j']
    h = f[:, 'h']

The array ``j`` returned will have shape (`n_faces`, `n_sources`). And the array ``h``
returned will have shape (`n_edges`, `n_sources`). We can also extract the fields for
a subset of the source list used for the simulation as follows:

.. code-block:: python

    f = simulation.fields(m)
    j = f[source_list, 'j']
    h = f[source_list, 'h']

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._hPrimary (simpeg/electromagnetics/frequency_domain/fields.py, line 1571)]
signature: def _hPrimary(self, hSolution, source_list):

Primary magnetic field from source

:param numpy.ndarray eSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: primary magnetic field as defined by the sources

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._hSecondary (simpeg/electromagnetics/frequency_domain/fields.py, line 1587)]
signature: def _hSecondary(self, hSolution, source_list):

Secondary magnetic field is the thing we solved for

:param numpy.ndarray hSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: secondary magnetic field

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._hDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 1599)]
signature: def _hDeriv_u(self, src, du_dm_v, adjoint=False):

Partial derivative of the total magnetic field with respect to the
thing we solved for.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the magnetic field with respect
    to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._hDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 1614)]
signature: def _hDeriv_m(self, src, v, adjoint=False):

Partial derivative of the total magnetic field with respect to the
    inversion model. Here, we assume that the primary does not depend
    on the model. Note that this also includes derivative contributions
    from the sources.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: simpeg.utils.Zero
:return: product of the magnetic field derivative with respect to the
    inversion model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._jPrimary (simpeg/electromagnetics/frequency_domain/fields.py, line 1631)]
signature: def _jPrimary(self, hSolution, source_list):

Primary current density from source

:param numpy.ndarray hSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: primary current density as defined by the sources

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._jSecondary (simpeg/electromagnetics/frequency_domain/fields.py, line 1649)]
signature: def _jSecondary(self, hSolution, source_list):

Secondary current density from hSolution

:param numpy.ndarray hSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: secondary current density

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._jDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 1665)]
signature: def _jDeriv_u(self, src, du_dm_v, adjoint=False):

Derivative of the current density with respect to the thing we solved
for

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the current density with respect
    to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._jDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 1683)]
signature: def _jDeriv_m(self, src, v, adjoint=False):

Derivative of the current density with respect to the inversion model.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the current density derivative with respect to the
    inversion model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._e (simpeg/electromagnetics/frequency_domain/fields.py, line 1699)]
signature: def _e(self, hSolution, source_list):

Electric field from hSolution

:param numpy.ndarray hSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: electric field

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._eDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 1711)]
signature: def _eDeriv_u(self, src, du_dm_v, adjoint=False):

Derivative of the electric field with respect to the thing we solved
for

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the electric field with respect
    to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._eDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 1727)]
signature: def _eDeriv_m(self, src, v, adjoint=False):

Derivative of the electric field with respect to the inversion model.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the electric field derivative with respect to the
    inversion model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._b (simpeg/electromagnetics/frequency_domain/fields.py, line 1752)]
signature: def _b(self, hSolution, source_list):

Magnetic flux density from hSolution

:param numpy.ndarray hSolution: field we solved for
:param list source_list: list of sources
:rtype: numpy.ndarray
:return: magnetic flux density

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._bDeriv_u (simpeg/electromagnetics/frequency_domain/fields.py, line 1764)]
signature: def _bDeriv_u(self, src, du_dm_v, adjoint=False):

Derivative of the magnetic flux density with respect to the thing we
solved for

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray du_dm_v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the derivative of the magnetic flux density with
    respect to the field we solved for with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._bDeriv_m (simpeg/electromagnetics/frequency_domain/fields.py, line 1787)]
signature: def _bDeriv_m(self, src, v, adjoint=False):

Derivative of the magnetic flux density with respect to the inversion
model.

:param simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc src: source
:param numpy.ndarray v: vector to take product with
:param bool adjoint: adjoint?
:rtype: numpy.ndarray
:return: product of the magnetic flux density derivative with respect
    to the inversion model with a vector

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._charge (simpeg/electromagnetics/frequency_domain/fields.py, line 1803)]
signature: def _charge(self, hSolution, source_list):

.. math::

    \int \nabla \codt \vec{e} =  \int \frac{\rho_v }{\epsillon_0}

[docstring: simpeg.electromagnetics.frequency_domain.fields.Fields3DMagneticField._charge_density (simpeg/electromagnetics/frequency_domain/fields.py, line 1813)]
signature: def _charge_density(self, hSolution, source_list):

.. math::

    \frac{1}{V}\int \nabla \codt \vec{e} =
    \frac{1}{V}\int \frac{\rho_v }{\epsillon_0}
