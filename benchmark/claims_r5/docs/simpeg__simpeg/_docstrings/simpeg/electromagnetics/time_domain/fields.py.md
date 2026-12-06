# Docstrings from simpeg/electromagnetics/time_domain/fields.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.time_domain.fields.FieldsTDEM (simpeg/electromagnetics/time_domain/fields.py, line 8)]
signature: class FieldsTDEM(TimeFields):

Base class for storing TDEM fields.

TDEM fields classes are used to store the discrete solution of the fields for a
corresponding TDEM simulation; see :class:`.time_domain.BaseTDEMSimulation`.
Only one field type (e.g. ``'e'``, ``'j'``, ``'h'``, ``'b'``) is stored, but certain field types
can be rapidly computed and returned on the fly. The field type that is stored and the
field types that can be returned depend on the formulation used by the associated simulation class.
Once a field object has been created, the individual fields can be accessed; see the example below.

Parameters
----------
simulation : .time_domain.BaseTDEMSimulation
    The TDEM simulation object used to compute the discrete field solution.

Examples
--------
We want to access the fields for a discrete solution with :math:`\mathbf{e}` discretized
to edges and :math:`\mathbf{b}` discretized to faces. To extract the fields for all sources
and all time steps:

.. code-block:: python

    f = simulation.fields(m)
    e = f[:, 'e', :]
    b = f[:, 'b', :]

The array ``e`` returned will have shape (`n_edges`, `n_sources`, `n_steps`).
And the array ``b`` returned will have shape (`n_faces`, `n_sources`, `n_steps`).
We can also extract the fields for
a subset of the source list used for the simulation and/or a subset of the time steps as follows:

.. code-block:: python

    f = simulation.fields(m)
    e = f[source_list, 'e', t_inds]
    b = f[source_list, 'b', t_inds]

[docstring: simpeg.electromagnetics.time_domain.fields.FieldsTDEM._GLoc (simpeg/electromagnetics/time_domain/fields.py, line 52)]
signature: def _GLoc(self, fieldType):

Grid location of the fieldType

[docstring: simpeg.electromagnetics.time_domain.fields.FieldsDerivativesEB (simpeg/electromagnetics/time_domain/fields.py, line 105)]
signature: class FieldsDerivativesEB(FieldsTDEM):

Field class for stashing derivatives for EB formulations.

Parameters
----------
simulation : .time_domain.BaseTDEMSimulation
    The TDEM simulation object associated with the fields.

[docstring: simpeg.electromagnetics.time_domain.fields.FieldsDerivativesHJ (simpeg/electromagnetics/time_domain/fields.py, line 127)]
signature: class FieldsDerivativesHJ(FieldsTDEM):

Field class for stashing derivatives for HJ formulations.

Parameters
----------
simulation : .time_domain.BaseTDEMSimulation
    The TDEM simulation object associated with the fields.

[docstring: simpeg.electromagnetics.time_domain.fields.Fields3DMagneticFluxDensity (simpeg/electromagnetics/time_domain/fields.py, line 149)]
signature: class Fields3DMagneticFluxDensity(FieldsTDEM):

Fields class for storing 3D total magnetic flux density solutions.

This class stores the total magnetic flux density solution computed using a
:class:`.time_domain.Simulation3DMagneticFluxDensity`
simulation object. This class can be used to extract the following quantities:

* ``'b'``, ``'h'``, ``'dbdt'`` and ``'dhdt'`` on mesh faces.
* ``'e'`` and ``'j'`` on mesh edges.

See the example below to learn how fields can be extracted from a
``Fields3DMagneticFluxDensity`` object.

Parameters
----------
simulation : .time_domain.Simulation3DMagneticFluxDensity
    The TDEM simulation object associated with the fields.

Examples
--------
The ``Fields3DMagneticFluxDensity`` object stores the total magnetic flux density solution
on mesh faces. To extract the discrete electric fields and magnetic flux
densities for all sources and time-steps:

.. code-block:: python

    f = simulation.fields(m)
    e = f[:, 'e', :]
    b = f[:, 'b', :]

The array ``e`` returned will have shape (`n_edges`, `n_sources`, `n_steps`).
And the array ``b`` returned will have shape (`n_faces`, `n_sources`, `n_steps`).
We can also extract the fields for a subset of the sources and time-steps as follows:

.. code-block:: python

    f = simulation.fields(m)
    e = f[source_list, 'e', t_inds]
    b = f[source_list, 'b', t_inds]

[docstring: simpeg.electromagnetics.time_domain.fields.Fields3DElectricField (simpeg/electromagnetics/time_domain/fields.py, line 348)]
signature: class Fields3DElectricField(FieldsTDEM):

Fields class for storing 3D total electric field solutions.

This class stores the total electric field solution computed using a
:class:`.time_domain.Simulation3DElectricField`
simulation object. This class can be used to extract the following quantities:

* ``'e'`` and ``'j'`` on mesh edges.
* ``'b'``, ``'dbdt'`` and ``'dhdt'`` on mesh faces.

See the example below to learn how fields can be extracted from a
``Fields3DElectricField`` object.

Parameters
----------
simulation : .time_domain.Simulation3DElectricField
    The TDEM simulation object associated with the fields.

Examples
--------
The ``Fields3DElectricField`` object stores the total electric field solution
on mesh edges. To extract the discrete electric fields and db/dt
for all sources and time-steps:

.. code-block:: python

    f = simulation.fields(m)
    e = f[:, 'e', :]
    dbdt = f[:, 'dbdt', :]

The array ``e`` returned will have shape (`n_edges`, `n_sources`, `n_steps`).
And the array ``dbdt`` returned will have shape (`n_faces`, `n_sources`, `n_steps`).
We can also extract the fields for a subset of the sources and time-steps as follows:

.. code-block:: python

    f = simulation.fields(m)
    e = f[source_list, 'e', t_inds]
    dbdt = f[source_list, 'dbdt', t_inds]

[docstring: simpeg.electromagnetics.time_domain.fields.Fields3DElectricField._b (simpeg/electromagnetics/time_domain/fields.py, line 442)]
signature: def _b(self, eSolution, source_list, tInd):

Integrate _db_dt using rectangles

[docstring: simpeg.electromagnetics.time_domain.fields.Fields3DMagneticField (simpeg/electromagnetics/time_domain/fields.py, line 509)]
signature: class Fields3DMagneticField(FieldsTDEM):

Fields class for storing 3D total magnetic field solutions.

This class stores the total magnetic field solution computed using a
:class:`.time_domain.Simulation3DElectricField`
simulation object. This class can be used to extract the following quantities:

* ``'h'``, ``'b'``, ``'dbdt'`` and ``'dbdt'`` on mesh edges.
* ``'j'`` and ``'e'`` on mesh faces.
* ``'charge'`` at cell centers.

See the example below to learn how fields can be extracted from a
``Fields3DMagneticField`` object.

Parameters
----------
simulation : .time_domain.Simulation3DMagneticField
    The TDEM simulation object associated with the fields.

Examples
--------
The ``Fields3DMagneticField`` object stores the total magnetic field solution
on mesh edges. To extract the discrete magnetic fields and current density
for all sources and time-steps:

.. code-block:: python

    f = simulation.fields(m)
    h = f[:, 'h', :]
    j = f[:, 'j', :]

The array ``h`` returned will have shape (`n_edges`, `n_sources`, `n_steps`).
And the array ``j`` returned will have shape (`n_faces`, `n_sources`, `n_steps`).
We can also extract the fields for a subset of the sources and time-steps as follows:

.. code-block:: python

    f = simulation.fields(m)
    h = f[source_list, 'e', t_inds]
    j = f[source_list, 'j', t_inds]

[docstring: simpeg.electromagnetics.time_domain.fields.Fields3DCurrentDensity (simpeg/electromagnetics/time_domain/fields.py, line 719)]
signature: class Fields3DCurrentDensity(FieldsTDEM):

Fields class for storing 3D current density solutions.

This class stores the total current density solution computed using a
:class:`.time_domain.Simulation3DCurrentDensity`
simulation object. This class can be used to extract the following quantities:

* ``'j'`` and ``'e'`` on mesh faces.
* ``'dbdt'`` and ``'dhdt'`` on mesh edges.
* ``'charge'`` and ``'charge_density'`` at cell centers.

See the example below to learn how fields can be extracted from a
``Fields3DCurrentDensity`` object.

Parameters
----------
simulation : .time_domain.Simulation3DCurrentDensity
    The TDEM simulation object associated with the fields.

Examples
--------
The ``Fields3DCurrentDensity`` object stores the total current density solution
on mesh faces. To extract the discrete current densities and magnetic fields
for all sources and time-steps:

.. code-block:: python

    f = simulation.fields(m)
    j = f[:, 'j', :]
    h = f[:, 'h', :]

The array ``j`` returned will have shape (`n_faces`, `n_sources`, `n_steps`).
And the array ``h`` returned will have shape (`n_edges`, `n_sources`, `n_steps`).
We can also extract the fields for a subset of the sources and time-steps as follows:

.. code-block:: python

    f = simulation.fields(m)
    j = f[source_list, 'j', t_inds]
    h = f[source_list, 'h', t_inds]
