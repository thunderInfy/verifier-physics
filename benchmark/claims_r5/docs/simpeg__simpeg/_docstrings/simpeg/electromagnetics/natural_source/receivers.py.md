# Docstrings from simpeg/electromagnetics/natural_source/receivers.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.natural_source.receivers (simpeg/electromagnetics/natural_source/receivers.py, line 1)]
signature: module simpeg.electromagnetics.natural_source.receivers

Natural source EM receivers.

[docstring: simpeg.electromagnetics.natural_source.receivers.BaseNaturalSourceRx (simpeg/electromagnetics/natural_source/receivers.py, line 19)]
signature: class BaseNaturalSourceRx(BaseRx):

Base class for natural source electromagnetic receivers.

Parameters
----------
locations1, locations2 : (n_loc, n_dim) array_like
    Locations where the two fields are measured.
**kwargs
    Additional keyword arguments passed to `simpeg.BaseRx`.

[docstring: simpeg.electromagnetics.natural_source.receivers.BaseNaturalSourceRx.locations (simpeg/electromagnetics/natural_source/receivers.py, line 37)]
signature: def locations(self):

Locations of the two field measurements.

Locations where the two fields are measured for the receiver.
The name of the field is dependant upon the MT receiver, but
for common MT receivers, these would be the electric field
and magnetic field measurement locations.

Returns
-------
locations1, locations2 : (n_loc, n_dim) numpy.ndarray

[docstring: simpeg.electromagnetics.natural_source.receivers.BaseNaturalSourceRx.nD (simpeg/electromagnetics/natural_source/receivers.py, line 72)]
signature: def nD(self):

Number of data associated with the receiver object.

Returns
-------
int
    Number of data associated with the receiver object.

[docstring: simpeg.electromagnetics.natural_source.receivers.BaseNaturalSourceRx.getP (simpeg/electromagnetics/natural_source/receivers.py, line 83)]
signature: def getP(self, mesh, projected_grid, location_id=0):

Get projection matrix from mesh to specified receiver locations.

Natural source electromagnetic data may be computed from field measurements
at one or two locations. The `getP` method returns the projection matrix from
the mesh to the appropriate receiver locations. `location_id=0` is used to
project from the mesh to the set of roving receiver locations. `location_id=1`
is used when horizontal fields used to compute NSEM data are measured at a
base station.

Parameters
----------
mesh : discretize.BaseMesh
    A discretize mesh.
projected_grid : str
    Define what part of the mesh (i.e. edges, faces, centers, nodes) to
    project from. Must be one of::

        'Ex', 'edges_x'           -> x-component of field defined on x edges
        'Ey', 'edges_y'           -> y-component of field defined on y edges
        'Ez', 'edges_z'           -> z-component of field defined on z edges
        'Fx', 'faces_x'           -> x-component of field defined on x faces
        'Fy', 'faces_y'           -> y-component of field defined on y faces
        'Fz', 'faces_z'           -> z-component of field defined on z faces
        'N', 'nodes'              -> scalar field defined on nodes
        'CC', 'cell_centers'      -> scalar field defined on cell centers
        'CCVx', 'cell_centers_x'  -> x-component of vector field defined on cell centers
        'CCVy', 'cell_centers_y'  -> y-component of vector field defined on cell centers
        'CCVz', 'cell_centers_z'  -> z-component of vector field defined on cell centers

locations_id : int
    Receiver locations ID. 0 used for roving locations. 1 used for base station locations.

Returns
-------
scipy.sparse.csr_matrix
    P, the interpolation matrix.

[docstring: simpeg.electromagnetics.natural_source.receivers._ElectricAndMagneticReceiver (simpeg/electromagnetics/natural_source/receivers.py, line 131)]
signature: class _ElectricAndMagneticReceiver(BaseNaturalSourceRx):

Intermediate class for MT receivers that measure an electric and magnetic field.

[docstring: simpeg.electromagnetics.natural_source.receivers._ElectricAndMagneticReceiver.locations_e (simpeg/electromagnetics/natural_source/receivers.py, line 137)]
signature: def locations_e(self):

Electric field measurement locations

Returns
-------
numpy.ndarray
    Location where the electric field is measured for all receiver data

[docstring: simpeg.electromagnetics.natural_source.receivers._ElectricAndMagneticReceiver.locations_h (simpeg/electromagnetics/natural_source/receivers.py, line 148)]
signature: def locations_h(self):

Magnetic field measurement locations

Returns
-------
numpy.ndarray
    Location where the magnetic field is measured for all receiver data

[docstring: simpeg.electromagnetics.natural_source.receivers._BaseOrientationInvariant (simpeg/electromagnetics/natural_source/receivers.py, line 159)]
signature: class _BaseOrientationInvariant(BaseNaturalSourceRx):

Intermediate class for receivers for orientation invariant transfer functions.

[docstring: simpeg.electromagnetics.natural_source.receivers._BaseOrientationInvariant.base_type (simpeg/electromagnetics/natural_source/receivers.py, line 177)]
signature: def base_type(self):

Whether a 'magnetic' or 'electric' base station is used.

Returns
-------
str
    Base station type; i.e. "magnetic" or "electric"

[docstring: simpeg.electromagnetics.natural_source.receivers.Impedance (simpeg/electromagnetics/natural_source/receivers.py, line 192)]
signature: class Impedance(_ElectricAndMagneticReceiver):

Receiver class for 1D, 2D and 3D impedance data.

This class is used to simulate data types that can be derived from the impedance tensor:

.. math::
    \begin{bmatrix} Z_{xx} & Z_{xy} \\ Z_{yx} & Z_{yy} \end{bmatrix} =
    \begin{bmatrix} E_x^{(x)} & E_x^{(y)} \\ E_y^{(x)} & E_y^{(y)} \end{bmatrix} \,
    \begin{bmatrix} H_x^{(x)} & H_x^{(y)} \\ H_y^{(x)} & H_y^{(y)} \end{bmatrix}^{-1}

where superscripts :math:`(x)` and :math:`(y)` denote signals corresponding to
incident planewaves whose electric fields are polarized along the x and y-directions
respectively. Electric and magnetic fields do not need to be simulated at the same
location, so this class can be used to simulate quasi-impedance data; i.e. where
the electric fields are measured at a base station.

Note that in ``simpeg``, natural source EM data are defined according to
standard xyz coordinates; i.e. (x,y,z) is (Easting, Northing, Z +ve up).

In addition to measuring the real or imaginary component of an impedance tensor
element :math:`Z_{ij}`, the receiver object can be set to measure the
the apparent resistivity:

.. math::
    \rho_{ij} = \dfrac{| Z_{ij} \, |^2}{\mu_0 \omega}

or the phase angle:

.. math::
    \phi_{ij} = \frac{180}{\pi} \,
    \tan^{-1} \Bigg ( \dfrac{Im[Z_{ij}]}{Re[Z_{ij}]} \Bigg )

where :math:`\mu_0` is the permeability of free-space and :math:`\omega` is the
angular frequency in rad/s. The phase angle is represented in degrees and
is computed by:

Parameters
----------
locations_e : (n_loc, n_dim) array_like
    Locations where the electric fields are measured.
locations_h : (n_loc, n_dim) array_like, optional
    Locations where the magnetic fields are measured. Defaults to the same
    locations as electric field measurements, `locations_e`.
orientation : {'xx', 'xy', 'yx', 'yy'}
    Receiver orientation. Specifies whether the receiver's data correspond to
    the :math:`Z_{xx}`, :math:`Z_{xy}`, :math:`Z_{yx}` or :math:`Z_{yy}` impedance.
    The data type is specified by the `component` input argument.
component : {'real', 'imag', 'apparent_resistivity', 'phase', 'complex'}
    Data type. For the impedance element :math:`Z_{ij}` specified by the `orientation`
    input argument, the receiver can be set to compute the following:
    - 'real': Real component of the impedance (V/A)
    - 'imag': Imaginary component of the impedance (V/A)
    - 'rho': Apparent resistivity (:math:`\Omega m`)
    - 'phase': Phase angle (degrees)
    - 'complex': The complex impedance is returned. Do not use for inversion!
storeProjections : bool, optional
    Whether to cache to internal projection matrices.

[docstring: simpeg.electromagnetics.natural_source.receivers.Impedance.component (simpeg/electromagnetics/natural_source/receivers.py, line 270)]
signature: def component(self):

Data type; i.e. "real", "imag", "apparent_resistivity", "phase".

For the impedance element :math:`Z_{ij}`, the `component` property specifies
whether the data are:
- 'real': Real component of the impedance (V/A)
- 'imag': Imaginary component of the impedance (V/A)
- 'rho': Apparent resistivity (:math:`\Omega m`)
- 'phase': Phase angle (degrees)
- 'complex': Complex impedance (V/A)

Returns
-------
str
    Data type; i.e. "real", "imag", "apparent_resistivity", "phase"

[docstring: simpeg.electromagnetics.natural_source.receivers.Impedance.orientation (simpeg/electromagnetics/natural_source/receivers.py, line 314)]
signature: def orientation(self):

Receiver orientation.

Specifies whether the receiver's data correspond to
the :math:`Z_{xx}`, :math:`Z_{xy}`, :math:`Z_{yx}` or :math:`Z_{yy}` impedance.
The data type is specified by the `component` input argument.

Returns
-------
str
    Receiver orientation. One of {'xx', 'xy', 'yx', 'yy'}

[docstring: simpeg.electromagnetics.natural_source.receivers.Impedance.eval (simpeg/electromagnetics/natural_source/receivers.py, line 523)]
signature: def eval(self, src, mesh, f):

Compute receiver data from the discrete field solution.

Parameters
----------
src : .frequency_domain.sources.BaseFDEMSrc
    NSEM source.
mesh : discretize.TensorMesh
    Mesh on which the discretize solution is obtained.
f : simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM
    NSEM fields object of the source.

Returns
-------
numpy.ndarray
    Evaluated data for the receiver.

[docstring: simpeg.electromagnetics.natural_source.receivers.Impedance.evalDeriv (simpeg/electromagnetics/natural_source/receivers.py, line 550)]
signature: def evalDeriv(self, src, mesh, f, du_dm_v=None, v=None, adjoint=False):

Derivative of data with respect to the fields.

Let :math:`\mathbf{d}` represent the data corresponding the receiver object.
And let :math:`\mathbf{u}` represent the discrete numerical solution of the
fields on the mesh. Where :math:`\mathbf{P}` is a projection function that
maps from the fields to the data, i.e.:

.. math::
    \mathbf{d} = \mathbf{P}(\mathbf{u})

this method computes and returns the derivative:

.. math::
    \dfrac{\partial \mathbf{d}}{\partial \mathbf{u}} =
    \dfrac{\partial [ \mathbf{P} (\mathbf{u}) ]}{\partial \mathbf{u}}

Parameters
----------
str : .frequency_domain.sources.BaseFDEMSrc
    The NSEM source.
mesh : discretize.TensorMesh
    Mesh on which the discretize solution is obtained.
f : simpeg.electromagnetics.frequency_domain.fields.FieldsFDEM
    NSEM fields object for the source.
du_dm_v : None, optional
    Supply pre-computed derivative?
v : numpy.ndarray, optional
    Vector of size
adjoint : bool, optional
    Whether to compute the ajoint operation.

Returns
-------
numpy.ndarray
    Calculated derivative (n_data,) if `adjoint` is ``False``,
    and (n_param, 2) if `adjoint` is ``True``, for both polarizations.

[docstring: simpeg.electromagnetics.natural_source.receivers.Tipper (simpeg/electromagnetics/natural_source/receivers.py, line 597)]
signature: class Tipper(BaseNaturalSourceRx):

Receiver class for tipper data (3D problems only).

This class can be used to simulate AFMag tipper data, defined according to:

.. math::
    \begin{bmatrix} T_{zx} & T_{zy} \end{bmatrix} =
    \begin{bmatrix} H_x^{(x)} & H_y^{(x)} \\ H_x^{(y)} & H_y^{(y)} \end{bmatrix}^{-1} \,
    \begin{bmatrix} H_z^{(x)} \\ H_z^{(y)} \end{bmatrix}

where superscripts :math:`(x)` and :math:`(y)` denote signals corresponding to
incident planewaves whose electric fields are polarized along the x and y-directions
respectively. Note that in ``simpeg``, natural source EM data are defined according to
standard xyz coordinates; i.e. (x,y,z) is (Easting, Northing, Z +ve up).

The receiver class can also be used to simulate a diverse set of Tipper-like data types
when horizontal magnetic fields are measured at a remote base station. These are defined
according to:

.. math::
    \begin{bmatrix}
    T_{xx} & T_{yx} & T_{zx} \\ T_{xy} & T_{yy} & T_{zy}
    \end{bmatrix} = \begin{bmatrix}
    H_x^{(x)} & H_y^{(x)} \\ H_x^{(y)} & H_y^{(y)}
    \end{bmatrix}_b^{-1} \, \begin{bmatrix}
    H_x^{(x)} & H_y^{(x)} & H_z^{(x)} \\ H_x^{(y)} & H_y^{(y)} & H_z^{(y)}
    \end{bmatrix}_r

where subscript :math:`b` denotes the base station location and subscript
:math:`r` denotes the mobile receiver location.

Parameters
----------
locations_h : (n_loc, n_dim) array_like
    Locations where the roving magnetic fields are measured.
locations_base : (n_loc, n_dim) array_like, optional
    Locations where the base station magnetic fields are measured. Defaults to
    the same locations as the roving magnetic fields measurements,
    `locations_h`.
orientation : {'xx', 'yx', 'zx', 'zy', 'yy', 'zy'}
    Specifies the tipper element :math:`T_{ij}` corresponding to the data.
component : {'real', 'imag', 'complex'}
    Tipper data type. For the tipper element :math:`T_{ij}` specified by the `orientation`
    input argument, the receiver can be set to compute the following:
    - 'real': Real component of the tipper (unitless)
    - 'imag': Imaginary component of the tipper (unitless)
    - 'complex': The complex tipper is returned. Do not use for inversion!
storeProjections : bool, optional
    Whether to cache to internal projection matrices.

[docstring: simpeg.electromagnetics.natural_source.receivers.Tipper.locations_h (simpeg/electromagnetics/natural_source/receivers.py, line 669)]
signature: def locations_h(self):

Roving magnetic field measurement locations.

Returns
-------
numpy.ndarray
    Roving locations where the magnetic field is measured for all receiver data.

[docstring: simpeg.electromagnetics.natural_source.receivers.Tipper.locations_base (simpeg/electromagnetics/natural_source/receivers.py, line 680)]
signature: def locations_base(self):

Base station magnetic field measurement locations.

Returns
-------
numpy.ndarray
    Base station locations where the horizontal magnetic fields are measured.

[docstring: simpeg.electromagnetics.natural_source.receivers.Tipper.component (simpeg/electromagnetics/natural_source/receivers.py, line 691)]
signature: def component(self):

Tipper data type; i.e. "real", "imag".

For the tipper element :math:`T_{ij}`, the `component` property specifies
whether the data are:
- 'real': Real component of the tipper (unitless)
- 'imag': Imaginary component of the tipper (unitless)
- 'complex': Complex tipper (unitless)

Returns
-------
str
    Tipper data type; i.e. "real", "imag", "complex"

[docstring: simpeg.electromagnetics.natural_source.receivers.Tipper.orientation (simpeg/electromagnetics/natural_source/receivers.py, line 720)]
signature: def orientation(self):

Specifies the tipper element :math:`T_{ij}` corresponding to the data.

Returns
-------
str
    Specifies the tipper element :math:`T_{ij}` corresponding to the data.
    One of {'xx', 'yx', 'zx', 'zy', 'yy', 'zy'}.

[docstring: simpeg.electromagnetics.natural_source.receivers.Admittance (simpeg/electromagnetics/natural_source/receivers.py, line 901)]
signature: class Admittance(_ElectricAndMagneticReceiver):

Receiver class for data types derived from the 3D admittance tensor.

This class is used to simulate data types that can be derived from the admittance tensor:

.. math::
    \begin{bmatrix}
    Y_{xx} & Y_{xy} \\ Y_{yx} & Y_{yy} \\ Y_{zx} & Y_{zy}
    \end{bmatrix} = \begin{bmatrix}
    H_x^{(x)} & H_x^{(y)} \\ H_y^{(x)} & H_y^{(y)} \\ H_z^{(x)} & H_z^{(y)}
    \end{bmatrix}_{\, r} \; \begin{bmatrix}
    E_x^{(x)} & E_x^{(y)} \\ E_y^{(x)} & E_y^{(y)}
    \end{bmatrix}_b^{-1}

where superscripts :math:`(x)` and :math:`(y)` denote signals corresponding to
incident planewaves whose electric fields are polarized along the x and y-directions
respectively. Note that in simpeg, natural source EM data are defined according to
standard xyz coordinates; i.e. (x,y,z) is (Easting, Northing, Z +ve up).

Parameters
----------
locations_e : (n_loc, n_dim) array_like
    Locations where the electric fields are measured.
locations_h : (n_loc, n_dim) array_like, optional
    Locations where the magnetic fields are measured. Defaults to the same
    locations as electric field measurements, `locations_e`.
orientation : {'xx', 'xy', 'yx', 'yy', 'zx', 'zy'}
    Admittance receiver orientation. Specifies the admittance tensor element
    :math:`Y_{ij}` corresponding to the data. The data type is specified by
    the `component` input argument.
component : {'real', 'imag', 'complex'}
    Admittance data type. For the admittance element :math:`Y_{ij}` specified by the
    `orientation` input argument, the receiver can be set to compute the following:
    - 'real': Real component of the admittance (A/V)
    - 'imag': Imaginary component of the admittance (A/V)
    - 'complex': The complex admittance is returned. Do not use for inversion!
storeProjections : bool, optional
    Whether to cache to internal projection matrices.

[docstring: simpeg.electromagnetics.natural_source.receivers.Admittance.orientation (simpeg/electromagnetics/natural_source/receivers.py, line 960)]
signature: def orientation(self):

Receiver orientation.

Specifies whether the receiver's data correspond to
the :math:`Y_{xx}`, :math:`Y_{xy}`, :math:`Y_{yx}`, :math:`Y_{yy}`,
:math:`Y_{zx}`, or :math:`Y_{zy}` admittance.

Returns
-------
str
    Receiver orientation. One of {'xx', 'xy', 'yx', 'yy', 'zx', 'zy'}

[docstring: simpeg.electromagnetics.natural_source.receivers.Admittance.component (simpeg/electromagnetics/natural_source/receivers.py, line 981)]
signature: def component(self):

Admittance data type.

For the admittance element :math:`Y_{ij}`, the `component` property specifies
whether the data are:
- 'real': Real component of the admittance (A/V)
- 'imag': Imaginary component of the admittance (A/V)
- 'complex': Complex admittance (A/V)

Returns
-------
str
    Data type; i.e. "real", "imag".

[docstring: simpeg.electromagnetics.natural_source.receivers._eval_root_gram_determinant (simpeg/electromagnetics/natural_source/receivers.py, line 1170)]
signature: def _eval_root_gram_determinant(receiver, src, mesh, f):

Evaluate the square root of the determinant of the Gram matrix.

The definition of the datum is provided in the documentation for the
``RootGramDeterminant`` receiver class.

Parameters
----------
receiver : simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    An NSEM receiver.
src : simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc
    An NSEM source.
mesh : discretize.base.BaseMesh
    Mesh on which the forward problem is discretized.
f : simpeg.electromagnetics.frequency_domain.fields.FieldFDEM
    The NSEM fields.

[docstring: simpeg.electromagnetics.natural_source.receivers._eval_root_gram_determinant_deriv (simpeg/electromagnetics/natural_source/receivers.py, line 1224)]
signature: def _eval_root_gram_determinant_deriv(receiver, src, mesh, f, du_dm_v=None, v=None, adjoint=False, scale=1.0):

Evaluate the derivative for the square root of the determinant of the Gram matrix.

The definition of the datum is provided in the documentation for the
``RootGramDeterminant`` receiver class.

Parameters
----------
receiver : simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    An NSEM receiver.
src : simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc
    An NSEM source.
mesh : discretize.base.BaseMesh
    Mesh on which the forward problem is discretized.
f : simpeg.electromagnetics.frequency_domain.fields.FieldFDEM
    The NSEM fields.
du_dm_v : numpy.ndarray
    The derivative of the fields on the mesh with respect to the model,
    times a vector.
v : numpy.ndarray, optional
    The vector which being multiplied.
adjoint : bool
    If ``True``, return the ajoint.
scale : float, optional
    Apply scaling constant to derivative within the function.

[docstring: simpeg.electromagnetics.natural_source.receivers._eval_cross_product_amplitude (simpeg/electromagnetics/natural_source/receivers.py, line 1438)]
signature: def _eval_cross_product_amplitude(receiver, src, mesh, f):

Evaluate the cross product amplitude.

The definition of the datum is provided in the documentation for the
``CrossProductAmplitude`` receiver class.

Parameters
----------
receiver : simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    An NSEM receiver.
src : simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc
    An NSEM source.
mesh : discretize.base.BaseMesh
    Mesh on which the forward problem is discretized.
f : simpeg.electromagnetics.frequency_domain.fields.FieldFDEM
    The NSEM fields.

[docstring: simpeg.electromagnetics.natural_source.receivers._eval_cross_product_amplitude_deriv (simpeg/electromagnetics/natural_source/receivers.py, line 1486)]
signature: def _eval_cross_product_amplitude_deriv(receiver, src, mesh, f, du_dm_v=None, v=None, adjoint=False, scale=1.0):

Evaluate the derivative for the amplitude of the cross product.

The definition of the datum is provided in the documentation for the
``CrossProductAmplitude`` receiver class.

Parameters
----------
receiver : simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    An NSEM receiver.
src : simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc
    An NSEM source.
mesh : discretize.base.BaseMesh
    Mesh on which the forward problem is discretized.
f : simpeg.electromagnetics.frequency_domain.fields.FieldFDEM
    The NSEM fields.
du_dm_v : numpy.ndarray
    The derivative of the fields on the mesh with respect to the model,
    times a vector.
v : numpy.ndarray, optional
    The vector which being multiplied.
adjoint : bool
    If ``True``, return the ajoint.
scale : float, optional
    Apply scaling constant to derivative within the function.

[docstring: simpeg.electromagnetics.natural_source.receivers._eval_horizontal_determinant (simpeg/electromagnetics/natural_source/receivers.py, line 1663)]
signature: def _eval_horizontal_determinant(receiver, src, mesh, f):

Evaluate the determinant of the horizontal transfer functions.

The definition of the datum is provided in the documentation for the
``HorizontalDeterminant`` receiver class.

Parameters
----------
receiver : simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    An NSEM receiver.
src : simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc
    An NSEM source.
mesh : discretize.base.BaseMesh
    Mesh on which the forward problem is discretized.
f : simpeg.electromagnetics.frequency_domain.fields.FieldFDEM
    The NSEM fields.

[docstring: simpeg.electromagnetics.natural_source.receivers._eval_horizontal_determinant_deriv (simpeg/electromagnetics/natural_source/receivers.py, line 1708)]
signature: def _eval_horizontal_determinant_deriv(receiver, src, mesh, f, du_dm_v=None, v=None, adjoint=False, scale=1.0):

Evaluate the derivative for the horizontal determinant transfer function.

The definition of the datum is provided in the documentation for the
``HorizontalDeterminant`` receiver class.

Parameters
----------
receiver : simpeg.electromagnetics.frequency_domain.receivers.BaseRx
    An NSEM receiver.
src : simpeg.electromagnetics.frequency_domain.sources.BaseFDEMSrc
    An NSEM source.
mesh : discretize.base.BaseMesh
    Mesh on which the forward problem is discretized.
f : simpeg.electromagnetics.frequency_domain.fields.FieldFDEM
    The NSEM fields.
du_dm_v : numpy.ndarray
    The derivative of the fields on the mesh with respect to the model,
    times a vector.
v : numpy.ndarray, optional
    The vector which being multiplied.
adjoint : bool
    If ``True``, return the ajoint.
scale : float, optional
    Apply scaling constant to derivative within the function.

[docstring: simpeg.electromagnetics.natural_source.receivers.RootGramDeterminant (simpeg/electromagnetics/natural_source/receivers.py, line 1835)]
signature: class RootGramDeterminant(_BaseOrientationInvariant):

Orientation invariant transfer function using the root Gram matrix determinant.

Receiver class for simulating a data that are invariant to sensor orientation
for either an electric or magnetic base station. The datum is based on taking
the amplitude of the determinant of Gram matrix for transfer functions
derived from three-component airborne magnetic fields. For a magnetic base
station the quantity is unitless. For an electric base station, the units
are :math:`A^2/V^2`.
See the *Notes* section for a formal definition of the datum.

Parameters
----------
locations_h : (n_loc, n_dim) array_like
    Locations where the roving magnetic fields are measured.
locations_base : (n_loc, n_dim) array_like, optional
    Locations where the base station magnetic fields are measured. Defaults to
    the same locations as the roving magnetic fields measurements,
    `locations_h`.
base_type : {'magnetic', 'electric'}, optional
    Whether magnetic or electric fields are measured at the base station.
    For magnetic fields, the quantity is unitless. For electric fields,
    the quantity has units A/V.
storeProjections : bool, optional
    Whether to cache to internal projection matrices.

Notes
-----

Magnetic base station
~~~~~~~~~~~~~~~~~~~~~
Consider an acquisition system that measures 3-component magnetic fields
in the air and magnetic fields at a base station. The fundamental set of
transfer functions (i.e. tippers) that can be generated from these
measurements is given by:

.. math::

    \begin{bmatrix}
    T_{xx} & T_{yx} & T_{zx} \\
    T_{xy} & T_{yy} & T_{zy}
    \end{bmatrix}
    =
    \begin{bmatrix}
    H_x^{(x)} & H_y^{(x)}
    \\ H_x^{(y)} & H_y^{(y)}
    \end{bmatrix}_b^{-1}
    \,
    \begin{bmatrix}
    H_x^{(x)} & H_y^{(x)} & H_z^{(x)} \\
    H_x^{(y)} & H_y^{(y)} & H_z^{(y)}
    \end{bmatrix}_r

where subscript :math:`b` denotes the base station location and subscript
:math:`r` denotes the mobile receiver location.

For this system, the orientation invariant transfer function is defined as:

.. math::

    \widehat{\mathbf{T}} = \bigg (
    \frac{\det (\mathbf{H_r H_r^\dagger}) }{\det (\mathbf{H_b H_b^\dagger})}
    \bigg )^{1/2}

where :math:`\dagger` denotes the Hermitian.


Electric base station
~~~~~~~~~~~~~~~~~~~~~
Now consider an acquisition system that measures 3-component magnetic fields
in the air and electric fields at a base station. The fundamental set of
transfer functions (i.e. admittances) that can be generated from these
measurements is given by:

.. math::

    \begin{bmatrix}
    Y_{xx} & Y_{yx} & Y_{zx} \\
    Y_{xy} & Y_{yy} & Y_{zy}
    \end{bmatrix}
    =
    \begin{bmatrix}
    E_x^{(x)} & E_y^{(x)} \\
    E_x^{(y)} & E_y^{(y)}
    \end{bmatrix}_b^{-1}
    \,
    \begin{bmatrix}
    H_x^{(x)} & H_y^{(x)} & H_z^{(x)} \\
    H_x^{(y)} & H_y^{(y)} & H_z^{(y)}
    \end{bmatrix}_r

For this system, the orientation invariant transfer function is defined as:

.. math::

    \widehat{\mathbf{Y}} = \bigg (
    \frac{\det (\mathbf{H_r H_r^\dagger}) }{\det (\mathbf{E_b E_b^\dagger})}
    \bigg )^{1/2}

[docstring: simpeg.electromagnetics.natural_source.receivers.RootGramDeterminant.locations_h (simpeg/electromagnetics/natural_source/receivers.py, line 1955)]
signature: def locations_h(self):

Roving magnetic field measurement locations.

Returns
-------
numpy.ndarray
    Roving locations where the magnetic field is measured for all receiver data.

[docstring: simpeg.electromagnetics.natural_source.receivers.RootGramDeterminant.locations_base (simpeg/electromagnetics/natural_source/receivers.py, line 1966)]
signature: def locations_base(self):

Base station magnetic field measurement locations.

Returns
-------
numpy.ndarray
    Base station locations where the horizontal magnetic fields are measured.

[docstring: simpeg.electromagnetics.natural_source.receivers.CrossProductAmplitude (simpeg/electromagnetics/natural_source/receivers.py, line 1989)]
signature: class CrossProductAmplitude(RootGramDeterminant):

Orientation invariant transfer function from the cross-product amplitude.

Receiver class for simulating a data that are invariant to sensor orientation
for either an electric or magnetic base station. The datum is based on taking
the amplitude of the determinant of the cross-product of transfer functions
derived from three-component airborne magnetic fields. For a magnetic base
station the quantity is unitless. For an electric base station, the units
are :math:`A^2/V^2`.
See the *Notes* section for a formal definition of the datum.

Parameters
----------
locations_h : (n_loc, n_dim) array_like
    Locations where the roving magnetic fields are measured.
locations_base : (n_loc, n_dim) array_like, optional
    Locations where the base station magnetic fields are measured. Defaults to
    the same locations as the roving magnetic fields measurements,
    `locations_h`.
base_type : {'magnetic', 'electric'}, optional
    Whether magnetic or electric fields are measured at the base station.
    For magnetic fields, the quantity is unitless. For electric fields,
    the quantity has units A/V.
storeProjections : bool, optional
    Whether to cache to internal projection matrices.

Notes
-----

Magnetic base station
~~~~~~~~~~~~~~~~~~~~~
Consider an acquisition system that measures 3-component magnetic fields
in the air and magnetic fields at a base station. The fundamental set of
transfer functions (i.e. tippers) that can be generated from these
measurements is given by:

.. math::

    \begin{bmatrix}
    T_{xx} & T_{yx} & T_{zx} \\
    T_{xy} & T_{yy} & T_{zy}
    \end{bmatrix}
    =
    \begin{bmatrix}
    H_x^{(x)} & H_y^{(x)} \\
    H_x^{(y)} & H_y^{(y)}
    \end{bmatrix}_b^{-1}
    \,
    \begin{bmatrix}
    H_x^{(x)} & H_y^{(x)} & H_z^{(x)} \\
    H_x^{(y)} & H_y^{(y)} & H_z^{(y)}
    \end{bmatrix}_r

where subscript :math:`b` denotes the base station location and subscript
:math:`r` denotes the mobile receiver location.

For this system, the orientation invariant transfer function is defined as:

.. math::

    | \mathbf{T} | = \bigg (
    p_x p_x^\ast + p_y p_y^\ast + p_z p_z^\ast
    \bigg )^{1/2}

where :math:`\ast` denotes the complex conjugate and

.. math::

    \begin{split}
    p_x &= T_{yx}T_{zy} - T_{zx}T_{yy}\\
    p_y &= T_{zx}T_{xy} - T_{xx}T_{zy}\\
    p_z &= T_{xx}T_{yy} - T_{yx}T_{xy}
    \end{split}

Electric base station
~~~~~~~~~~~~~~~~~~~~~
Now consider an acquisition system that measures 3-component magnetic fields
in the air and electric fields at a base station. The fundamental set of
transfer functions (i.e. admittances) that can be generated from these
measurements is given by:

.. math::
    \begin{bmatrix}
    Y_{xx} & Y_{yx} & Y_{zx} \\
    Y_{xy} & Y_{yy} & Y_{zy}
    \end{bmatrix}
    =
    \begin{bmatrix}
    E_x^{(x)} & E_y^{(x)} \\
    E_x^{(y)} & E_y^{(y)}
    \end{bmatrix}_b^{-1}
    \,
    \begin{bmatrix}
    H_x^{(x)} & H_y^{(x)} & H_z^{(x)} \\
    H_x^{(y)} & H_y^{(y)} & H_z^{(y)}
    \end{bmatrix}_r

For this system, the orientation invariant transfer function is defined as:

.. math::
    | \mathbf{Y} | = \bigg (
    q_x q_x^\ast + q_y q_y^\ast + q_z q_z^\ast
    \bigg )^{1/2}

where :math:`\ast` denotes the complex conjugate and

.. math::
    \begin{split}
    p_x &= Y_{yx}Y_{zy} - Y_{zx}Y_{yy}\\
    p_y &= Y_{zx}Y_{xy} - Y_{xx}Y_{zy}\\
    p_z &= Y_{xx}Y_{yy} - Y_{yx}Y_{xy}
    \end{split}

[docstring: simpeg.electromagnetics.natural_source.receivers.HorizontalDeterminant (simpeg/electromagnetics/natural_source/receivers.py, line 2132)]
signature: class HorizontalDeterminant(RootGramDeterminant):

Determinant of the horizontal transfer functions.

Receiver class for simulating a data that are invariant to airborne sensor
orientation about the tow cable for either an electric or magnetic base station.
The datum is derived by taking the determinant of the horizontal transfer
functions. For a magnetic base station the quantity is unitless. For an electric
base station, the units are :math:`A^2/V^2`.
See the *Notes* section for a formal definition of the datum.

Parameters
----------
locations_h : (n_loc, n_dim) array_like
    Locations where the roving magnetic fields are measured.
locations_base : (n_loc, n_dim) array_like, optional
    Locations where the base station magnetic fields are measured. Defaults to
    the same locations as the roving magnetic fields measurements,
    `locations_h`.
base_type : {'magnetic', 'electric'}, optional
    Whether magnetic or electric fields are measured at the base station.
    For magnetic fields, the quantity is unitless. For electric fields,
    the quantity has units $A^2/V^2$.
component : {'real', 'imag'}, optional
    Define the receiver to measure the real or imaginary component:
    - 'real': Real component
    - 'imag': Imaginary component
storeProjections : bool, optional
    Whether to cache to internal projection matrices.

Notes
-----

Magnetic base station
~~~~~~~~~~~~~~~~~~~~~
Consider an acquisition system that measures 3-component magnetic fields
in the air and magnetic fields at a base station. The fundamental set of
transfer functions (i.e. tippers) that can be generated from these
measurements is given by:

.. math::

    \begin{bmatrix}
    T_{xx} & T_{yx} & T_{zx} \\
    T_{xy} & T_{yy} & T_{zy}
    \end{bmatrix}
    =
    \begin{bmatrix}
    H_x^{(x)} & H_y^{(x)} \\
    H_x^{(y)} & H_y^{(y)}
    \end{bmatrix}_b^{-1}
    \,
    \begin{bmatrix}
    H_x^{(x)} & H_y^{(x)} & H_z^{(x)} \\
    H_x^{(y)} & H_y^{(y)} & H_z^{(y)}
    \end{bmatrix}_r

where subscript :math:`b` denotes the base station location and subscript
:math:`r` denotes the mobile receiver location.

For this system, the horizontal determinant transfer function is defined as:

.. math::

    \det(T_H) = T_{xx}T_{yy} - T_{yx}T_{xy}

Electric base station
~~~~~~~~~~~~~~~~~~~~~
Now consider an acquisition system that measures 3-component magnetic fields
in the air and electric fields at a base station. The fundamental set of
transfer functions (i.e. admittances) that can be generated from these
measurements is given by:

.. math::

    \begin{bmatrix}
    Y_{xx} & Y_{yx} & Y_{zx} \\
    Y_{xy} & Y_{yy} & Y_{zy}
    \end{bmatrix}
    =
    \begin{bmatrix}
    E_x^{(x)} & E_y^{(x)} \\
    E_x^{(y)} & E_y^{(y)}
    \end{bmatrix}_b^{-1}
    \,
    \begin{bmatrix}
    H_x^{(x)} & H_y^{(x)} & H_z^{(x)} \\
    H_x^{(y)} & H_y^{(y)} & H_z^{(y)}
    \end{bmatrix}_r

For this system, the horizontal determinant transfer function is defined as:

.. math::

    \det(Y_H) = Y_{xx}Y_{yy} - Y_{yx}Y_{xy}

[docstring: simpeg.electromagnetics.natural_source.receivers.HorizontalDeterminant.component (simpeg/electromagnetics/natural_source/receivers.py, line 2248)]
signature: def component(self):

Data type; i.e. "real", "imag", "amp".

The `component` property specifies
whether the data are:
- 'real': Real component
- 'imag': Imaginary component
- 'amp': Amplitude

Returns
-------
str
    Data type; i.e. "real", "imag", "amp".

[docstring: simpeg.electromagnetics.natural_source.receivers.ApparentConductivity (simpeg/electromagnetics/natural_source/receivers.py, line 2299)]
signature: class ApparentConductivity(_ElectricAndMagneticReceiver):

Receiver class for simulating apparent conductivity data (3D problems only).

This class is used to simulate an apparent conductivity datum, in S/m.

.. warning:: Breaking change

    From SimPEG v0.26.0 onward, a new set of formulae have been adopted to
    compute apparent conductivities. These more accurately reflect how apparent
    conductivities can be computed from NSEM fields.

Parameters
----------
locations_e : (n_loc, n_dim) array_like
    Locations where the electric fields are measured.
locations_h : (n_loc, n_dim) array_like, optional
    Locations where the magnetic fields are measured. Defaults to the same
    locations as electric field measurements, `locations_e`.
formula : {"root_gram_determinant", "cross_product_amplitude", "horizontal_determinant"}
    The formula used to generate the appparent conductivity datum.
storeProjections : bool, optional
    Whether to cache to internal projection matrices.

[docstring: simpeg.electromagnetics.natural_source.receivers.ApparentConductivity.formula (simpeg/electromagnetics/natural_source/receivers.py, line 2343)]
signature: def formula(self):

Equation used to generate the apparent conductivity datum.

The `formula` property specifies
whether the data are derived using:
- 'root_gram_determinant': Root Gram determinant of the admittance matrix
- 'cross_product_amplitude': Cross product amplitude of the admittance matrix
- 'horizontal_determinant': Determinant of the horizontal admittances

Returns
-------
str
    Data type; i.e. "root_gram_determinant", "cross_product_amplitude", or
    "horizontal_determinant".

[docstring: simpeg.electromagnetics.natural_source.receivers.PointNaturalSource (simpeg/electromagnetics/natural_source/receivers.py, line 2405)]
signature: class PointNaturalSource(Impedance):

.. warning::
    This class was removed in SimPEG v0.24.0.
    Please use :class:`.natural_source.receivers.Impedance`.

[docstring: simpeg.electromagnetics.natural_source.receivers.Point3DTipper (simpeg/electromagnetics/natural_source/receivers.py, line 2414)]
signature: class Point3DTipper(Tipper):

.. warning::
    This class was removed in SimPEG v0.24.0.
    Please use :class:`.natural_source.receivers.Tipper`.
