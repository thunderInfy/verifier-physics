# Docstrings from discretize/curvilinear_mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.curvilinear_mesh (discretize/curvilinear_mesh.py, line 1)]
signature: module discretize.curvilinear_mesh

Module containing the curvilinear mesh implementation.

[docstring: discretize.curvilinear_mesh.CurvilinearMesh (discretize/curvilinear_mesh.py, line 36)]
signature: class CurvilinearMesh(DiffOperators, InnerProducts, BaseRectangularMesh, InterfaceMixins):

Curvilinear mesh class.

Curvilinear meshes are numerical grids whose cells are general quadrilaterals (2D)
or cuboid (3D); unlike tensor meshes (see :class:`~discretize.TensorMesh`) whose
cells are rectangles or rectangular prisms. That being said, the combinatorial
structure (i.e. connectivity of mesh cells) of curvilinear meshes is the same as
tensor meshes.

Parameters
----------
node_list : list of array_like
    List :class:`array_like` containing the gridded x, y (and z) node locations.

    - For a 2D curvilinear mesh, *node_list* = [X, Y] where X and Y have shape
      (``n_nodes_x``, ``n_nodes_y``)
    - For a 3D curvilinear mesh, *node_list* = [X, Y, Z] where X, Y and Z have shape
      (``n_nodes_x``, ``n_nodes_y``, ``n_nodes_z``)


Examples
--------
Using the :py:func:`~discretize.utils.example_curvilinear_grid` utility,
we provide an example of a curvilinear mesh.

>>> from discretize import CurvilinearMesh
>>> from discretize.utils import example_curvilinear_grid
>>> import matplotlib.pyplot as plt

The example grid slightly rotates the nodes in the center of the mesh,

>>> x, y = example_curvilinear_grid([10, 10], "rotate")
>>> x.shape
(11, 11)
>>> y.shape
(11, 11)
>>> curvilinear_mesh = CurvilinearMesh([x, y])
>>> curvilinear_mesh.shape_nodes
(11, 11)

>>> fig = plt.figure(figsize=(5,5))
>>> ax = fig.add_subplot(111)
>>> curvilinear_mesh.plot_grid(ax=ax)
>>> plt.show()

[docstring: discretize.curvilinear_mesh.CurvilinearMesh.node_list (discretize/curvilinear_mesh.py, line 135)]
signature: def node_list(self):

The gridded x, y (and z) node locations used to create the mesh.

Returns
-------
(dim) list of numpy.ndarray
    Gridded x, y (and z) node locations used to create the mesh.

        - *2D:* return is a list [X, Y] where X and Y have shape (n_nodes_x, n_nodes_y)
        - *3D:* return is a list [X, Y, Z] where X, Y and Z have shape (n_nodes_x, n_nodes_y, n_nodes_z)

[docstring: discretize.curvilinear_mesh.CurvilinearMesh.faces_x (discretize/curvilinear_mesh.py, line 173)]
signature: def faces_x(self):

Gridded x-face locations (staggered grid).

This property returns a numpy array of shape (n_faces_x, dim)
containing gridded locations for all x-faces in the
mesh (staggered grid). For curvilinear meshes whose structure
is minimally staggered, the x-faces are faces whose normal
vectors are primarily along the x-direction. For highly irregular
meshes however, this is not the case; see the examples below.

Returns
-------
(n_faces_x, dim) numpy.ndarray of float
    Gridded x-face locations (staggered grid)

Examples
--------
Here, we provide an example of a minimally staggered curvilinear mesh.
In this case, the x-faces have normal vectors that are
primarily along the x-direction.

>>> from discretize import CurvilinearMesh
>>> from discretize.utils import example_curvilinear_grid, mkvc
>>> from matplotlib import pyplot as plt

>>> x, y = example_curvilinear_grid([10, 10], "rotate")
>>> mesh1 = CurvilinearMesh([x, y])
>>> x_faces = mesh1.faces_x

>>> fig1 = plt.figure(figsize=(5, 5))
>>> ax1 = fig1.add_subplot(111)
>>> mesh1.plot_grid(ax=ax1)
>>> ax1.scatter(x_faces[:, 0], x_faces[:, 1], 30, 'r')
>>> ax1.legend(['Mesh', 'X-faces'], fontsize=16)
>>> plt.show()

Here, we provide an example of a highly irregular curvilinear mesh.
In this case, the x-faces are not defined by normal vectors along
a particular direction.

>>> x, y = example_curvilinear_grid([10, 10], "sphere")
>>> mesh2 = CurvilinearMesh([x, y])
>>> x_faces = mesh2.faces_x

>>> fig2 = plt.figure(figsize=(5, 5))
>>> ax2 = fig2.add_subplot(111)
>>> mesh2.plot_grid(ax=ax2)
>>> ax2.scatter(x_faces[:, 0], x_faces[:, 1], 30, 'r')
>>> ax2.legend(['Mesh', 'X-faces'], fontsize=16)
>>> plt.show()

[docstring: discretize.curvilinear_mesh.CurvilinearMesh.faces_y (discretize/curvilinear_mesh.py, line 246)]
signature: def faces_y(self):

Gridded y-face locations (staggered grid).

This property returns a numpy array of shape (n_faces_y, dim)
containing gridded locations for all y-faces in the
mesh (staggered grid). For curvilinear meshes whose structure
is minimally staggered, the y-faces are faces whose normal
vectors are primarily along the y-direction. For highly irregular
meshes however, this is not the case; see the examples below.

Returns
-------
(n_faces_y, dim) numpy.ndarray of float
    Gridded y-face locations (staggered grid)

Examples
--------
Here, we provide an example of a minimally staggered curvilinear mesh.
In this case, the y-faces have normal vectors that are
primarily along the x-direction.

>>> from discretize import CurvilinearMesh
>>> from discretize.utils import example_curvilinear_grid, mkvc
>>> from matplotlib import pyplot as plt

>>> x, y = example_curvilinear_grid([10, 10], "rotate")
>>> mesh1 = CurvilinearMesh([x, y])
>>> y_faces = mesh1.faces_y

>>> fig1 = plt.figure(figsize=(5, 5))
>>> ax1 = fig1.add_subplot(111)
>>> mesh1.plot_grid(ax=ax1)
>>> ax1.scatter(y_faces[:, 0], y_faces[:, 1], 30, 'r')
>>> ax1.legend(['Mesh', 'Y-faces'], fontsize=16)
>>> plt.show()

Here, we provide an example of a highly irregular curvilinear mesh.
In this case, the y-faces are not defined by normal vectors along
a particular direction.

>>> x, y = example_curvilinear_grid([10, 10], "sphere")
>>> mesh2 = CurvilinearMesh([x, y])
>>> y_faces = mesh2.faces_y

>>> fig2 = plt.figure(figsize=(5, 5))
>>> ax2 = fig2.add_subplot(111)
>>> mesh2.plot_grid(ax=ax2)
>>> ax2.scatter(y_faces[:, 0], y_faces[:, 1], 30, 'r')
>>> ax2.legend(['Mesh', 'Y-faces'], fontsize=16)
>>> plt.show()

[docstring: discretize.curvilinear_mesh.CurvilinearMesh.faces_z (discretize/curvilinear_mesh.py, line 319)]
signature: def faces_z(self):

Gridded z-face locations (staggered grid).

This property returns a numpy array of shape (n_faces_z, dim)
containing gridded locations for all z-faces in the
mesh (staggered grid). For curvilinear meshes whose structure
is minimally staggered, the z-faces are faces whose normal
vectors are primarily along the z-direction. For highly irregular
meshes however, this is not the case.

Returns
-------
(n_faces_z, dim) numpy.ndarray of float
    Gridded z-face locations (staggered grid)

[docstring: discretize.curvilinear_mesh.CurvilinearMesh.edges_x (discretize/curvilinear_mesh.py, line 355)]
signature: def edges_x(self):

Gridded x-edge locations (staggered grid).

This property returns a numpy array of shape (n_edges_x, dim)
containing gridded locations for all x-edges in the
mesh (staggered grid). For curvilinear meshes whose structure
is minimally staggered, the x-edges are edges oriented
primarily along the x-direction. For highly irregular
meshes however, this is not the case; see the examples below.

Returns
-------
(n_edges_x, dim) numpy.ndarray of float
    Gridded x-edge locations (staggered grid)

Examples
--------
Here, we provide an example of a minimally staggered curvilinear mesh.
In this case, the x-edges are primarily oriented along the x-direction.

>>> from discretize import CurvilinearMesh
>>> from discretize.utils import example_curvilinear_grid, mkvc
>>> from matplotlib import pyplot as plt

>>> x, y = example_curvilinear_grid([10, 10], "rotate")
>>> mesh1 = CurvilinearMesh([x, y])
>>> x_edges = mesh1.edges_x

>>> fig1 = plt.figure(figsize=(5, 5))
>>> ax1 = fig1.add_subplot(111)
>>> mesh1.plot_grid(ax=ax1)
>>> ax1.scatter(x_edges[:, 0], x_edges[:, 1], 30, 'r')
>>> ax1.legend(['Mesh', 'X-edges'], fontsize=16)
>>> plt.show()

Here, we provide an example of a highly irregular curvilinear mesh.
In this case, the x-edges are not aligned primarily along
a particular direction.

>>> x, y = example_curvilinear_grid([10, 10], "sphere")
>>> mesh2 = CurvilinearMesh([x, y])
>>> x_edges = mesh2.edges_x

>>> fig2 = plt.figure(figsize=(5, 5))
>>> ax2 = fig2.add_subplot(111)
>>> mesh2.plot_grid(ax=ax2)
>>> ax2.scatter(x_edges[:, 0], x_edges[:, 1], 30, 'r')
>>> ax2.legend(['Mesh', 'X-edges'], fontsize=16)
>>> plt.show()

[docstring: discretize.curvilinear_mesh.CurvilinearMesh.edges_y (discretize/curvilinear_mesh.py, line 416)]
signature: def edges_y(self):

Gridded y-edge locations (staggered grid).

This property returns a numpy array of shape (n_edges_y, dim)
containing gridded locations for all y-edges in the
mesh (staggered grid). For curvilinear meshes whose structure
is minimally staggered, the y-edges are edges oriented
primarily along the y-direction. For highly irregular
meshes however, this is not the case; see the examples below.

Returns
-------
(n_edges_y, dim) numpy.ndarray of float
    Gridded y-edge locations (staggered grid)

Examples
--------
Here, we provide an example of a minimally staggered curvilinear mesh.
In this case, the y-edges are primarily oriented along the y-direction.

>>> from discretize import CurvilinearMesh
>>> from discretize.utils import example_curvilinear_grid, mkvc
>>> from matplotlib import pyplot as plt

>>> x, y = example_curvilinear_grid([10, 10], "rotate")
>>> mesh1 = CurvilinearMesh([x, y])
>>> y_edges = mesh1.edges_y

>>> fig1 = plt.figure(figsize=(5, 5))
>>> ax1 = fig1.add_subplot(111)
>>> mesh1.plot_grid(ax=ax1)
>>> ax1.scatter(y_edges[:, 0], y_edges[:, 1], 30, 'r')
>>> ax1.legend(['Mesh', 'Y-edges'], fontsize=16)
>>> plt.show()

Here, we provide an example of a highly irregular curvilinear mesh.
In this case, the y-edges are not aligned primarily along
a particular direction.

>>> x, y = example_curvilinear_grid([10, 10], "sphere")
>>> mesh2 = CurvilinearMesh([x, y])
>>> y_edges = mesh2.edges_y

>>> fig2 = plt.figure(figsize=(5, 5))
>>> ax2 = fig2.add_subplot(111)
>>> mesh2.plot_grid(ax=ax2)
>>> ax2.scatter(y_edges[:, 0], y_edges[:, 1], 30, 'r')
>>> ax2.legend(['Mesh', 'X-edges'], fontsize=16)
>>> plt.show()

[docstring: discretize.curvilinear_mesh.CurvilinearMesh.edges_z (discretize/curvilinear_mesh.py, line 477)]
signature: def edges_z(self):

Gridded z-edge locations (staggered grid).

This property returns a numpy array of shape (n_edges_z, dim)
containing gridded locations for all z-edges in the
mesh (staggered grid). For curvilinear meshes whose structure
is minimally staggered, the z-edges are faces whose normal
vectors are primarily along the z-direction. For highly irregular
meshes however, this is not the case.

Returns
-------
(n_edges_z, dim) numpy.ndarray of float
    Gridded z-edge locations (staggered grid)

[docstring: discretize.curvilinear_mesh.CurvilinearMesh._get_edge_surf_int_proj_mats (discretize/curvilinear_mesh.py, line 747)]
signature: def _get_edge_surf_int_proj_mats(self, only_boundary=False, with_area=True):

Return the projection operators for integrating edges on each face.

Parameters
----------
only_boundary : bool, optional
    Whether to only operate on the boundary faces or not.
with_area : bool, optional
    Whether to include the face area.

Returns
-------
list of (3 * n_faces, n_edges) scipy.sparse.csr_matrix
