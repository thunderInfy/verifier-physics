# Docstrings from discretize/mixins/vtk_mod.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.mixins.vtk_mod (discretize/mixins/vtk_mod.py, line 1)]
signature: module discretize.mixins.vtk_mod

Module for ``vtk`` interaction with ``discretize``.

This module provides a way for ``discretize`` meshes to be
converted to VTK data objects (and back when possible) if the
`VTK Python package`_ is available.
The :class:`discretize.mixins.vtk_mod.InterfaceVTK` class becomes inherrited
by all mesh objects and allows users to directly convert any given mesh by
calling that mesh's ``to_vtk()`` method
(note that this method will not be available if VTK is not available).

.. _`VTK Python package`: https://pypi.org/project/vtk/

This functionality was originally developed so that discretize could be
interoperable with PVGeo_, providing a direct interface for discretize meshes
within ParaView and other VTK powered platforms. This interoperablity allows
users to visualize their finite volume meshes and model data from discretize
along side all their other georeferenced datasets in a common rendering
environment.

.. _PVGeo: http://pvgeo.org
.. _pyvista: http://docs.pyvista.org

Another notable VTK powered software platforms is ``pyvista`` (see pyvista_ docs)
which provides a direct interface to the VTK software library through accesible
Python data structures and NumPy arrays::

    pip install pyvista

By default, the ``to_vtk()`` method will return a ``pyvista`` data object so that
users can immediately start visualizing their data in 3D.

See :ref:`pyvista_demo_ref` for an example of the types of integrated
visualizations that are possible leveraging the link between discretize, pyvista_,
and PVGeo_:

.. image:: ../images/pyvista_laguna_del_maule.png
   :target: http://pvgeo.org
   :alt: PVGeo Example Visualization

.. admonition:: Laguna del Maule Bouguer Gravity
   :class: note

    This data scene is was produced from the `Laguna del Maule Bouguer Gravity`_
    example provided by Craig Miller (see Maule volcanic field, Chile. Refer to
    Miller et al 2016 EPSL for full details.)

    The rendering below shows several data sets and a model integrated together:

    * `Point Data`: the Bouguer gravity anomalies
    * Topography Surface
    * `Inverted Model`: The model has been both sliced and thresholded for low values

.. _`Laguna del Maule Bouguer Gravity`: http://docs.simpeg.xyz/content/examples/20-published/plot_laguna_del_maule_inversion.html

[docstring: discretize.mixins.vtk_mod.load_vtk (discretize/mixins/vtk_mod.py, line 64)]
signature: def load_vtk(extra=None):

Lazy load principal VTK routines.

This is not beautiful. But if VTK is installed, but never used, it reduces
load time significantly.

[docstring: discretize.mixins.vtk_mod.assign_cell_data (discretize/mixins/vtk_mod.py, line 82)]
signature: def assign_cell_data(vtkDS, models=None):

Assign the model(s) to the VTK dataset as ``CellData``.

Parameters
----------
vtkDS : pyvista.Common
    Any given VTK data object that has cell data
models : dict of str:numpy.ndarray
    Name('s) and array('s). Match number of cells

[docstring: discretize.mixins.vtk_mod.InterfaceVTK (discretize/mixins/vtk_mod.py, line 110)]
signature: class InterfaceVTK(object):

VTK interface for ``discretize`` meshes.

Class enabling straight forward conversion between ``discretize``
meshes and their corresponding `VTK <https://vtk.org/doc/nightly/html/index.html>`__ or
`PyVista <https://docs.pyvista.org/>`__ data objects. Since ``InterfaceVTK``
is inherritted by the :class:`~discretize.base.BaseMesh` class, this
functionality can be called directly from any ``discretize`` mesh!
Currently this functionality is implemented for :class:`~discretize.CurvilinearMesh`,
:class:`~discretize.TreeMesh` and :class:`discretize.TensorMesh` classes; not
implemented for :class:`~discretize.CylindricalMesh`.

It should be noted that if your mesh is defined on a reference frame that is **not** the
traditional <X,Y,Z> system with vectors of :math:`(1,0,0)`, :math:`(0,1,0)`,
and :math:`(0,0,1)`, then the mesh in VTK will be rotated so that it is plotted
on the traditional reference frame; see examples below.

Examples
--------
The following are examples which use the VTK interface to convert
discretize meshes to VTK data objects and write to VTK formatted files.
In the first example example, a tensor mesh whose axes lie on the
traditional reference frame is converted to a
:class:`pyvista.RectilinearGrid` object.

>>> import discretize
>>> import numpy as np
>>> h1 = np.linspace(.1, .5, 3)
>>> h2 = np.linspace(.1, .5, 5)
>>> h3 = np.linspace(.1, .8, 3)
>>> mesh = discretize.TensorMesh([h1, h2, h3])

Get a VTK data object

>>> dataset = mesh.to_vtk()

Save this mesh to a VTK file

>>> mesh.write_vtk('sample_mesh')

Here, the reference frame of the mesh is rotated. In this case, conversion
to VTK produces a :class:`pyvista.StructuredGrid` object.

>>> axis_u = (1,-1,0)
>>> axis_v = (-1,-1,0)
>>> axis_w = (0,0,1)
>>> mesh.orientation = np.array([
...    axis_u,
...    axis_v,
...    axis_w
... ])

Yield the rotated vtkStructuredGrid

>>> dataset_r = mesh.to_vtk()

or write it out to a VTK format

>>> mesh.write_vtk('sample_rotated')

The two above code snippets produced a :class:`pyvista.RectilinearGrid` and a
:class:`pyvista.StructuredGrid` respecitvely. To demonstarte the difference, we
have plotted the two datasets next to each other where the first mesh is in
green and its data axes are parrallel to the traditional cartesian reference
frame. The second, rotated mesh is shown in red and its data axes are
rotated from the traditional Cartesian reference frame as specified by the
*orientation* property.

>>> import pyvista
>>> pyvista.set_plot_theme('document')

>>> p = pyvista.BackgroundPlotter()
>>> p.add_mesh(dataset, color='green', show_edges=True)
>>> p.add_mesh(dataset_r, color='maroon', show_edges=True)
>>> p.show_grid()
>>> p.screenshot('vtk-rotated-example.png')

.. image:: ../../images/vtk-rotated-example.png

[docstring: discretize.mixins.vtk_mod.InterfaceVTK.__tree_mesh_to_vtk (discretize/mixins/vtk_mod.py, line 191)]
signature: def __tree_mesh_to_vtk(mesh, models=None):

Convert the TreeMesh to a vtk object.

Constructs a :class:`pyvista.UnstructuredGrid` object of this tree mesh and
the given models as ``cell_arrays`` of that ``pyvista`` dataset.

Parameters
----------
mesh : discretize.TreeMesh
    The tree mesh to convert to a :class:`pyvista.UnstructuredGrid`
models : dict(numpy.ndarray)
    Name('s) and array('s). Match number of cells

[docstring: discretize.mixins.vtk_mod.InterfaceVTK.__simplex_mesh_to_vtk (discretize/mixins/vtk_mod.py, line 255)]
signature: def __simplex_mesh_to_vtk(mesh, models=None):

Convert the SimplexMesh to a vtk object.

Constructs a :class:`pyvista.UnstructuredGrid` object of this simplex mesh and
the given models as ``cell_arrays`` of that ``pyvista`` dataset.

Parameters
----------
mesh : discretize.SimplexMesh
    The simplex mesh to convert to a :class:`pyvista.UnstructuredGrid`

models : dict(numpy.ndarray)
    Name('s) and array('s). Match number of cells

[docstring: discretize.mixins.vtk_mod.InterfaceVTK.__create_structured_grid (discretize/mixins/vtk_mod.py, line 299)]
signature: def __create_structured_grid(ptsMat, dims, models=None):

Build a structured grid (an internal helper).

[docstring: discretize.mixins.vtk_mod.InterfaceVTK.__get_rotated_nodes (discretize/mixins/vtk_mod.py, line 321)]
signature: def __get_rotated_nodes(mesh):

Rotate mesh nodes (a helper routine).

[docstring: discretize.mixins.vtk_mod.InterfaceVTK.__tensor_mesh_to_vtk (discretize/mixins/vtk_mod.py, line 334)]
signature: def __tensor_mesh_to_vtk(mesh, models=None):

Convert the TensorMesh to a vtk object.

Constructs a :class:`pyvista.RectilinearGrid`
(or a :class:`pyvista.StructuredGrid`) object of this tensor mesh and the
given models as ``cell_arrays`` of that grid.
If the mesh is defined on a normal cartesian system then a rectilinear
grid is generated. Otherwise, a structured grid is generated.

Parameters
----------
mesh : discretize.TensorMesh
    The tensor mesh to convert to a :class:`pyvista.RectilinearGrid`

models : dict(numpy.ndarray)
    Name('s) and array('s). Match number of cells

[docstring: discretize.mixins.vtk_mod.InterfaceVTK.__curvilinear_mesh_to_vtk (discretize/mixins/vtk_mod.py, line 382)]
signature: def __curvilinear_mesh_to_vtk(mesh, models=None):

Convert the CurvilinearMesh to a vtk object.

Constructs a :class:`pyvista.StructuredGrid` of this mesh and the given
models as ``cell_arrays`` of that object.

Parameters
----------
mesh : discretize.CurvilinearMesh
    The curvilinear mesh to convert to a :class:`pyvista.StructuredGrid`
models : dict(numpy.ndarray)
    Name('s) and array('s). Match number of cells

[docstring: discretize.mixins.vtk_mod.InterfaceVTK.__cyl_mesh_to_vtk (discretize/mixins/vtk_mod.py, line 400)]
signature: def __cyl_mesh_to_vtk(mesh, models=None):

Convert the CylindricalMesh to a vtk object.

Constructs an vtkUnstructuredGrid made of rational Bezier hexahedrons and wedges.
Wedges happen on the very internal layer about r=0, and hexes occur elsewhere.

[docstring: discretize.mixins.vtk_mod.InterfaceVTK.to_vtk (discretize/mixins/vtk_mod.py, line 581)]
signature: def to_vtk(mesh, models=None):

Convert mesh (and models) to corresponding VTK or PyVista data object.

This method converts a ``discretize`` mesh (and associated models) to its
corresponding `VTK <https://vtk.org/doc/nightly/html/index.html>`__ or
`PyVista <https://docs.pyvista.org/>`__ data object.

Parameters
----------
models : dict of [str, (n_cells) numpy.ndarray], optional
    Models are supplied as a dictionary where the keys are the model
    names. Each model is a 1D :class:`numpy.ndarray` of size (n_cells).

Returns
-------
pyvista.UnstructuredGrid, pyvista.RectilinearGrid or pyvista.StructuredGrid
    The corresponding VTK or PyVista data object for the mesh and its models

[docstring: discretize.mixins.vtk_mod.InterfaceVTK.toVTK (discretize/mixins/vtk_mod.py, line 628)]
signature: def toVTK(mesh, models=None):

Convert mesh (and models) to corresponding VTK or PyVista data object.

*toVTK* has been deprecated and replaced by *to_vtk*.

See Also
--------
to_vtk

[docstring: discretize.mixins.vtk_mod.InterfaceVTK._save_unstructured_grid (discretize/mixins/vtk_mod.py, line 645)]
signature: def _save_unstructured_grid(file_name, vtkUnstructGrid, directory=''):

Save an unstructured grid to a vtk file.

Saves a VTK unstructured grid file (vtu) for an already generated
:class:`pyvista.UnstructuredGrid` object.

Parameters
----------
file_name : str
    path to the output vtk file or just its name if directory is specified
directory : str
    directory where the UBC GIF file lives

[docstring: discretize.mixins.vtk_mod.InterfaceVTK._save_structured_grid (discretize/mixins/vtk_mod.py, line 681)]
signature: def _save_structured_grid(file_name, vtkStructGrid, directory=''):

Save a structured grid to a vtk file.

Saves a VTK structured grid file (vtk) for an already generated
:class:`pyvista.StructuredGrid` object.

Parameters
----------
file_name : str
    path to the output vtk file or just its name if directory is specified
directory : str
    directory where the UBC GIF file lives

[docstring: discretize.mixins.vtk_mod.InterfaceVTK._save_rectilinear_grid (discretize/mixins/vtk_mod.py, line 718)]
signature: def _save_rectilinear_grid(file_name, vtkRectGrid, directory=''):

Save a rectilinear grid to a vtk file.

Saves a VTK rectilinear file (vtr) ffor an already generated
:class:`pyvista.RectilinearGrid` object.

Parameters
----------
file_name : str
    path to the output vtk file or just its name if directory is specified
directory : str
    directory where the UBC GIF file lives

[docstring: discretize.mixins.vtk_mod.InterfaceVTK.write_vtk (discretize/mixins/vtk_mod.py, line 753)]
signature: def write_vtk(mesh, file_name, models=None, directory=''):

Convert mesh (and models) to corresponding VTK or PyVista data object then writes to file.

This method converts a ``discretize`` mesh (and associated models) to its
corresponding `VTK <https://vtk.org/doc/nightly/html/index.html>`__ or
`PyVista <https://docs.pyvista.org/>`__ data object, then writes to file.
The output structure will be one of: ``vtkUnstructuredGrid``,
``vtkRectilinearGrid`` or ``vtkStructuredGrid``.

Parameters
----------
file_name : str or file name
    Full path for the output file or just its name if directory is specified
models : dict of [str, (n_cells) numpy.ndarray], optional
    Models are supplied as a dictionary where the keys are the model
    names. Each model is a 1D :class:`numpy.ndarray` of size (n_cells).
directory : str, optional
    output directory

Returns
-------
str
    The output of Python's *write* function

[docstring: discretize.mixins.vtk_mod.InterfaceVTK.writeVTK (discretize/mixins/vtk_mod.py, line 790)]
signature: def writeVTK(mesh, file_name, models=None, directory=''):

Convert mesh (and models) to corresponding VTK or PyVista data object then writes to file.

*writeVTK* has been deprecated and replaced by *write_vtk*

See Also
--------
write_vtk

[docstring: discretize.mixins.vtk_mod.InterfaceTensorread_vtk (discretize/mixins/vtk_mod.py, line 809)]
signature: class InterfaceTensorread_vtk(object):

Mixin class for converting vtk to TensorMesh.

This class provides convenient methods for converting VTK Rectilinear Grid
files/objects to :class:`~discretize.TensorMesh` objects.

[docstring: discretize.mixins.vtk_mod.InterfaceTensorread_vtk.vtk_to_tensor_mesh (discretize/mixins/vtk_mod.py, line 817)]
signature: def vtk_to_tensor_mesh(TensorMesh, vtrGrid):

Convert vtk object to a TensorMesh.

Convert ``vtkRectilinearGrid`` or :class:`~pyvista.RectilinearGrid` object
to a :class:`~discretize.TensorMesh` object.

Parameters
----------
vtuGrid : ``vtkRectilinearGrid`` or :class:`~pyvista.RectilinearGrid`
    A VTK or PyVista rectilinear grid object

Returns
-------
discretize.TensorMesh
    A discretize tensor mesh

[docstring: discretize.mixins.vtk_mod.InterfaceTensorread_vtk.read_vtk (discretize/mixins/vtk_mod.py, line 869)]
signature: def read_vtk(TensorMesh, file_name, directory=''):

Read VTK rectilinear file (vtr or xml) and return a discretize tensor mesh (and models).

This method reads a VTK rectilinear file (vtr or xml format) and returns
a tuple containing the :class:`~discretize.TensorMesh` as well as a dictionary
containing any models. The keys in the model dictionary correspond to the file
names of the models.

Parameters
----------
file_name : str
    full path to the VTK rectilinear file (vtr or xml) containing the mesh (and
    models) or just the file name if the directory is specified.
directory : str, optional
    directory where the file lives

Returns
-------
mesh : discretize.TensorMesh
    The tensor mesh object.
model_dict : dict of [str, (n_cells) numpy.ndarray]
    A dictionary containing the models. The keys correspond to the names of the
    models.

[docstring: discretize.mixins.vtk_mod.InterfaceTensorread_vtk.readVTK (discretize/mixins/vtk_mod.py, line 903)]
signature: def readVTK(TensorMesh, file_name, directory=''):

Read VTK rectilinear file (vtr or xml) and return a discretize tensor mesh (and models).

*readVTK* has been deprecated and replaced by *read_vtk*

See Also
--------
read_vtk

[docstring: discretize.mixins.vtk_mod.InterfaceSimplexReadVTK (discretize/mixins/vtk_mod.py, line 922)]
signature: class InterfaceSimplexReadVTK:

Mixin class for converting vtk to SimplexMesh.

This class provides convenient methods for converting VTK Unstructured Grid
files/objects to :class:`~discretize.SimplexMesh` objects.

[docstring: discretize.mixins.vtk_mod.InterfaceSimplexReadVTK.vtk_to_simplex_mesh (discretize/mixins/vtk_mod.py, line 930)]
signature: def vtk_to_simplex_mesh(SimplexMesh, vtuGrid):

Convert an unstructured grid of simplices to a SimplexMesh.

Convert ``vtkUnstructuredGrid`` or :class:`~pyvista.UnstructuredGrid` object
to a :class:`~discretize.SimplexMesh` object.

Parameters
----------
vtrGrid : ``vtkUnstructuredGrid`` or :class:`~pyvista.UnstructuredGrid`
    A VTK or PyVista unstructured grid object

Returns
-------
discretize.SimplexMesh
    A discretize tensor mesh

[docstring: discretize.mixins.vtk_mod.InterfaceSimplexReadVTK.read_vtk (discretize/mixins/vtk_mod.py, line 981)]
signature: def read_vtk(SimplexMesh, file_name, directory=''):

Read VTK unstructured file (vtu or xml) and return a discretize simplex mesh (and models).

This method reads a VTK unstructured file (vtu or xml format) and returns
the :class:`~discretize.SimplexMesh` as well as a dictionary containing any
models. The keys in the model dictionary correspond to the file names of the
models.

Parameters
----------
file_name : str
    full path to the VTK unstructured file (vtr or xml) containing the mesh (and
    models) or just the file name if the directory is specified.
directory : str, optional
    directory where the file lives

Returns
-------
mesh : discretize.SimplexMesh
    The tensor mesh object.
model_dict : dict of [str, (n_cells) numpy.ndarray]
    A dictionary containing the models. The keys correspond to the names of the
    models.
