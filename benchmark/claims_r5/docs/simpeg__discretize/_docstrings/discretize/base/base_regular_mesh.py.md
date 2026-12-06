# Docstrings from discretize/base/base_regular_mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.base.base_regular_mesh (discretize/base/base_regular_mesh.py, line 1)]
signature: module discretize.base.base_regular_mesh

Base classes for all regular shaped meshes supported in ``discretize``.

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh (discretize/base/base_regular_mesh.py, line 9)]
signature: class BaseRegularMesh(BaseMesh):

Base Regular mesh class for the ``discretize`` package.

The ``BaseRegularMesh`` class does all the basic counting and organizing
you wouldn't want to do manually. ``BaseRegularMesh`` is a class that should
always be inherited by meshes with a regular structure; e.g.
:class:`~discretize.TensorMesh`, :class:`~discretize.CylindricalMesh`,
:class:`~discretize.TreeMesh` or :class:`~discretize.CurvilinearMesh`.

Parameters
----------
shape_cells : array_like of int
    number of cells in each dimension
origin : array_like of float, optional
    origin of the bottom south west corner of the mesh, defaults to 0.
orientation : discretize.utils.Identity or array_like of float, optional
    Orientation of the three major axes of the mesh; defaults to :class:`~discretize.utils.Identity`.
    If provided, this must be an orthogonal matrix with the correct dimension.
reference_system : {'cartesian', 'cylindrical', 'spherical'}
    Can also be a shorthand version of these, e.g. {'car[t]', 'cy[l]', 'sph'}

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.origin (discretize/base/base_regular_mesh.py, line 82)]
signature: def origin(self):

Origin or 'anchor point' of the mesh.

For a mesh defined in Cartesian coordinates (e.g.
:class:`~discretize.TensorMesh`, :class:`~discretize.CylindricalMesh`,
:class:`~discretize.TreeMesh`), *origin* is the
bottom southwest corner. For a :class:`~discretize.CylindricalMesh`,
*origin* is the bottom of the axis of rotational symmetry
for the mesh (i.e. bottom of z-axis).

Returns
-------
(dim) numpy.ndarray of float
    origin location

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.shape_cells (discretize/base/base_regular_mesh.py, line 111)]
signature: def shape_cells(self):

Number of cells in each coordinate direction.

For meshes of class :class:`~discretize.TensorMesh`,
:class:`~discretize.CylindricalMesh` or :class:`~discretize.CurvilinearMesh`,
**shape_cells** returns the number of cells along each coordinate axis direction.
For mesh of class :class:`~discretize.TreeMesh`, *shape_cells* returns
the number of underlying tensor mesh cells along each coordinate direction.

Returns
-------
(dim) tuple of int
    the number of cells in each coordinate direcion

Notes
-----
Property also accessible as using the shorthand **vnC**

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.orientation (discretize/base/base_regular_mesh.py, line 132)]
signature: def orientation(self):

Rotation matrix defining mesh axes relative to Cartesian.

This property returns a rotation matrix between the local coordinate
axes of the mesh and the standard Cartesian axes. For a 3D mesh, this
would define the x, y and z axes of the mesh relative to the Easting,
Northing and elevation directions. The *orientation* property can
be used to transform locations from a local coordinate
system to a conventional Cartesian system. By default, *orientation*
is an identity matrix of shape (mesh.dim, mesh.dim).

Returns
-------
(dim, dim) numpy.ndarray of float
    Square rotation matrix defining orientation

Examples
--------
For a visual example of this, please see the figure in the
docs for :class:`~discretize.mixins.InterfaceVTK`.

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.reference_system (discretize/base/base_regular_mesh.py, line 174)]
signature: def reference_system(self):

Coordinate reference system.

The type of coordinate reference frame. Will be one of the values "cartesian",
"cylindrical", or "spherical".

Returns
-------
str {'cartesian', 'cylindrical', 'spherical'}
    The coordinate system associated with the mesh.

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.reference_system (discretize/base/base_regular_mesh.py, line 188)]
signature: def reference_system(self, value):

Check if the reference system is of a known type.

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.x0 (discretize/base/base_regular_mesh.py, line 209)]
signature: def x0(self):

Alias for the :py:attr:`~.BaseRegularMesh.origin`.

See Also
--------
origin

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.n_edges_x (discretize/base/base_regular_mesh.py, line 238)]
signature: def n_edges_x(self):

Number of x-edges in the mesh.

This property returns the number of edges that
are parallel to the x-axis; i.e. x-edges.

Returns
-------
int
    Number of x-edges in the mesh

Notes
-----
Property also accessible as using the shorthand **nEx**

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.n_edges_y (discretize/base/base_regular_mesh.py, line 256)]
signature: def n_edges_y(self):

Number of y-edges in the mesh.

This property returns the number of edges that
are parallel to the y-axis; i.e. y-edges.

Returns
-------
int
    Number of y-edges in the mesh

Notes
-----
Property also accessible as using the shorthand **nEy**

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.n_edges_z (discretize/base/base_regular_mesh.py, line 276)]
signature: def n_edges_z(self):

Number of z-edges in the mesh.

This property returns the number of edges that
are parallel to the z-axis; i.e. z-edges.

Returns
-------
int
    Number of z-edges in the mesh

Notes
-----
Property also accessible as using the shorthand **nEz**

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.n_edges_per_direction (discretize/base/base_regular_mesh.py, line 296)]
signature: def n_edges_per_direction(self):

The number of edges in each direction.

This property returns a tuple with the number of edges
in each axis direction of the mesh. For a 3D mesh,
*n_edges_per_direction* would return a tuple of the form
(nEx, nEy, nEz). Thus the length of the
tuple depends on the dimension of the mesh.

Returns
-------
(dim) tuple of int
    Number of edges in each direction

Notes
-----
Property also accessible as using the shorthand **vnE**

Examples
--------
>>> import discretize
>>> import matplotlib.pyplot as plt
>>> import numpy as np
>>> M = discretize.TensorMesh([np.ones(n) for n in [2,3]])
>>> M.plot_grid(edges=True)
>>> plt.show()

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.n_faces_x (discretize/base/base_regular_mesh.py, line 338)]
signature: def n_faces_x(self):

Number of x-faces in the mesh.

This property returns the number of faces whose normal
vector is parallel to the x-axis; i.e. x-faces.

Returns
-------
int
    Number of x-faces in the mesh

Notes
-----
Property also accessible as using the shorthand **nFx**

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.n_faces_y (discretize/base/base_regular_mesh.py, line 356)]
signature: def n_faces_y(self):

Number of y-faces in the mesh.

This property returns the number of faces whose normal
vector is parallel to the y-axis; i.e. y-faces.

Returns
-------
int
    Number of y-faces in the mesh

Notes
-----
Property also accessible as using the shorthand **nFy**

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.n_faces_z (discretize/base/base_regular_mesh.py, line 376)]
signature: def n_faces_z(self):

Number of z-faces in the mesh.

This property returns the number of faces whose normal
vector is parallel to the z-axis; i.e. z-faces.

Returns
-------
int
    Number of z-faces in the mesh

Notes
-----
Property also accessible as using the shorthand **nFz**

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.n_faces_per_direction (discretize/base/base_regular_mesh.py, line 396)]
signature: def n_faces_per_direction(self):

The number of faces in each axis direction.

This property returns a tuple with the number of faces
in each axis direction of the mesh. For a 3D mesh,
*n_faces_per_direction* would return a tuple of the form
(nFx, nFy, nFz). Thus the length of the
tuple depends on the dimension of the mesh.

Returns
-------
(dim) tuple of int
    Number of faces in each axis direction

Notes
-----
Property also accessible as using the shorthand **vnF**

Examples
--------
>>> import discretize
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> M = discretize.TensorMesh([np.ones(n) for n in [2,3]])
>>> M.plot_grid(faces=True)
>>> plt.show()

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.reference_is_rotated (discretize/base/base_regular_mesh.py, line 488)]
signature: def reference_is_rotated(self):

Indicate whether mesh uses standard coordinate axes.

The standard basis vectors defining the x, y, and z axes of
a mesh are :math:`(1,0,0)`, :math:`(0,1,0)` and :math:`(0,0,1)`,
respectively. However, the :py:attr:`~BaseRegularMesh.orientation` property
can be used to define rotated coordinate axes for our mesh.

The *reference_is_rotated* property determines
whether the mesh is using standard coordinate axes.
If the coordinate axes are standard, *mesh.orientation* is
the identity matrix and *reference_is_rotated* returns a value of *False*.
Otherwise, *reference_is_rotated* returns a value of *True*.

Returns
-------
bool
    *False* is the mesh uses the standard coordinate axes and *True* otherwise.

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.rotation_matrix (discretize/base/base_regular_mesh.py, line 510)]
signature: def rotation_matrix(self):

Alias for :py:attr:`~.BaseRegularMesh.orientation`.

See Also
--------
orientation

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.axis_u (discretize/base/base_regular_mesh.py, line 520)]
signature: def axis_u(self):

Orientation of the first axis.

.. deprecated:: 0.7.0
  `axis_u` will be removed in discretize 1.0.0. This functionality was replaced
  by the :py:attr:`~.BaseRegularMesh.orientation`.

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.axis_v (discretize/base/base_regular_mesh.py, line 540)]
signature: def axis_v(self):

Orientation of the second axis.

.. deprecated:: 0.7.0
  `axis_v` will be removed in discretize 1.0.0. This functionality was replaced
  by the :py:attr:`~.BaseRegularMesh.orientation`.

[docstring: discretize.base.base_regular_mesh.BaseRegularMesh.axis_w (discretize/base/base_regular_mesh.py, line 560)]
signature: def axis_w(self):

Orientation of the third axis.

.. deprecated:: 0.7.0
  `axis_w` will be removed in discretize 1.0.0. This functionality was replaced
  by the :py:attr:`~.BaseRegularMesh.orientation`.

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh (discretize/base/base_regular_mesh.py, line 580)]
signature: class BaseRectangularMesh(BaseRegularMesh):

Base rectangular mesh class for the ``discretize`` package.

The ``BaseRectangularMesh`` class acts as an extension of the
:class:`~discretize.base.BaseRegularMesh` classes with a regular structure.

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.shape_nodes (discretize/base/base_regular_mesh.py, line 601)]
signature: def shape_nodes(self):

The number of nodes along each axis direction.

This property returns a tuple containing the number of nodes along
each axis direction. The length of the tuple is equal to the
dimension of the mesh; i.e. 1, 2 or 3.

Returns
-------
(dim) tuple of int
    Number of nodes along each axis direction

Notes
-----
Property also accessible as using the shorthand **vnN**

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.shape_edges_x (discretize/base/base_regular_mesh.py, line 620)]
signature: def shape_edges_x(self):

Number of x-edges along each axis direction.

This property returns a tuple containing the number of x-edges
along each axis direction. The length of the tuple is equal to the
dimension of the mesh; i.e. 1, 2 or 3.

Returns
-------
(dim) tuple of int
    Number of x-edges along each axis direction

    - *1D mesh:* `(n_cells_x)`
    - *2D mesh:* `(n_cells_x, n_nodes_y)`
    - *3D mesh:* `(n_cells_x, n_nodes_y, n_nodes_z)`

Notes
-----
Property also accessible as using the shorthand **vnEx**

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.shape_edges_y (discretize/base/base_regular_mesh.py, line 643)]
signature: def shape_edges_y(self):

Number of y-edges along each axis direction.

This property returns a tuple containing the number of y-edges
along each axis direction. If `dim` is 1, there are no y-edges.

Returns
-------
None or (dim) tuple of int
    Number of y-edges along each axis direction

    - *1D mesh: None*
    - *2D mesh:* `(n_nodes_x, n_cells_y)`
    - *3D mesh:* `(n_nodes_x, n_cells_y, n_nodes_z)`

Notes
-----
Property also accessible as using the shorthand **vnEy**

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.shape_edges_z (discretize/base/base_regular_mesh.py, line 669)]
signature: def shape_edges_z(self):

Number of z-edges along each axis direction.

This property returns a tuple containing the number of z-edges
along each axis direction. There are only z-edges if `dim` is 3.

Returns
-------
None or (dim) tuple of int
    Number of z-edges along each axis direction.

    - *1D mesh: None*
    - *2D mesh: None*
    - *3D mesh:* `(n_nodes_x, n_nodes_y, n_cells_z)`

Notes
-----
Property also accessible as using the shorthand **vnEz**

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.shape_faces_x (discretize/base/base_regular_mesh.py, line 693)]
signature: def shape_faces_x(self):

Number of x-faces along each axis direction.

This property returns a tuple containing the number of x-faces
along each axis direction.

Returns
-------
(dim) tuple of int
    Number of x-faces along each axis direction

    - *1D mesh:* `(n_nodes_x)`
    - *2D mesh:* `(n_nodes_x, n_cells_y)`
    - *3D mesh:* `(n_nodes_x, n_cells_y, n_cells_z)`

Notes
-----
Property also accessible as using the shorthand **vnFx**

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.shape_faces_y (discretize/base/base_regular_mesh.py, line 715)]
signature: def shape_faces_y(self):

Number of y-faces along each axis direction.

This property returns a tuple containing the number of y-faces
along each axis direction. If `dim` is 1, there are no y-edges.

Returns
-------
None or (dim) tuple of int
    Number of y-faces along each axis direction

    - *1D mesh: None*
    - *2D mesh:* `(n_cells_x, n_nodes_y)`
    - *3D mesh:* `(n_cells_x, n_nodes_y, n_cells_z)`

Notes
-----
Property also accessible as using the shorthand **vnFy**

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.shape_faces_z (discretize/base/base_regular_mesh.py, line 741)]
signature: def shape_faces_z(self):

Number of z-faces along each axis direction.

This property returns a tuple containing the number of z-faces
along each axis direction. There are only z-faces if `dim` is 3.

Returns
-------
None or (dim) tuple of int
    Number of z-faces along each axis direction.

        - *1D mesh: None*
        - *2D mesh: None*
        - *3D mesh:* (n_cells_x, n_cells_y, n_nodes_z)

Notes
-----
Property also accessible as using the shorthand **vnFz**

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.reshape (discretize/base/base_regular_mesh.py, line 817)]
signature: def reshape(self, x, x_type='cell_centers', out_type='cell_centers', return_format='V', **kwargs):

Reshape tensor quantities.

**Reshape** is a quick command that will do its best to reshape discrete
quantities living on meshes than inherit the :class:`discretize.base_mesh.RectangularMesh`
class. For example, you may have a 1D array defining a vector on mesh faces, and you would
like to extract the x-component and reshaped it to a 3D matrix.

Parameters
----------
x : numpy.ndarray or list of numpy.ndarray
    The input quantity. , ndarray (tensor) or a list
x_type : {'CC', 'N', 'F', 'Fx', 'Fy', 'Fz', 'E', 'Ex', 'Ey', 'Ez'}
    Defines the locations on the mesh where input parameter *x* lives.
out_type : str
    Defines the output quantity. Choice depends on your input for *x_type*:

    - *x_type* = 'CC' ---> *out_type* = 'CC'
    - *x_type* = 'N' ---> *out_type* = 'N'
    - *x_type* = 'F' ---> *out_type* = {'F', 'Fx', 'Fy', 'Fz'}
    - *x_type* = 'E' ---> *out_type* = {'E', 'Ex', 'Ey', 'Ez'}
return_format : str
    The dimensions of quantity being returned

    - *V:* return a vector (1D array) or a list of vectors
    - *M:* return matrix (nD array) or a list of matrices

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.nCx (discretize/base/base_regular_mesh.py, line 1006)]
signature: def nCx(self):

Number of cells in the x direction.

`nCx` will be removed in discretize 1.0.0, it is replaced by
`mesh.shape_cells[0]` to reduce namespace clutter.

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.nCy (discretize/base/base_regular_mesh.py, line 1018)]
signature: def nCy(self):

Number of cells in the y direction.

`nCy` will be removed in discretize 1.0.0, it is replaced by
`mesh.shape_cells[1]` to reduce namespace clutter.

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.nCz (discretize/base/base_regular_mesh.py, line 1030)]
signature: def nCz(self):

Number of cells in the z direction.

`nCz` will be removed in discretize 1.0.0, it is replaced by
`mesh.shape_cells[2]` to reduce namespace clutter.

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.nNx (discretize/base/base_regular_mesh.py, line 1042)]
signature: def nNx(self):

Number of nodes in the x-direction.

`nNx` will be removed in discretize 1.0.0, it is replaced by
`mesh.shape_nodes[0]` to reduce namespace clutter.

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.nNy (discretize/base/base_regular_mesh.py, line 1054)]
signature: def nNy(self):

Number of nodes in the y-direction.

`nNy` will be removed in discretize 1.0.0, it is replaced by
`mesh.shape_nodes[1]` to reduce namespace clutter.

[docstring: discretize.base.base_regular_mesh.BaseRectangularMesh.nNz (discretize/base/base_regular_mesh.py, line 1066)]
signature: def nNz(self):

Number of nodes in the z-direction.

`nNz` will be removed in discretize 1.0.0, it is replaced by
`mesh.shape_nodes[2]` to reduce namespace clutter.
