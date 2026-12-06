# Docstrings from discretize/mixins/mesh_io.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.mixins.mesh_io (discretize/mixins/mesh_io.py, line 1)]
signature: module discretize.mixins.mesh_io

Module for reading and writing meshes to text files.

The text files representing meshes are often in the `UBC` format.

[docstring: discretize.mixins.mesh_io.TensorMeshIO (discretize/mixins/mesh_io.py, line 21)]
signature: class TensorMeshIO(InterfaceTensorread_vtk):

Class for managing the input/output of tensor meshes and models.

The ``TensorMeshIO`` class contains a set of class methods specifically
for the :class:`~discretize.TensorMesh` class. These include:

    - Read/write tensor meshes to file
    - Read/write models defined on tensor meshes

[docstring: discretize.mixins.mesh_io.TensorMeshIO._readUBC_3DMesh (discretize/mixins/mesh_io.py, line 33)]
signature: def _readUBC_3DMesh(cls, file_name):

Read 3D tensor mesh from UBC-GIF formatted file.

Parameters
----------
file_name : str or file name
    full path to the UBC-GIF formatted mesh file

Returns
-------
discretize.TensorMesh
    The tensor mesh

[docstring: discretize.mixins.mesh_io.TensorMeshIO._readUBC_2DMesh (discretize/mixins/mesh_io.py, line 78)]
signature: def _readUBC_2DMesh(cls, file_name):

Read 2D tensor mesh from UBC-GIF formatted file.

Parameters
----------
file_name : str or file name
    full path to the UBC-GIF formatted mesh file

Returns
-------
discretize.TensorMesh
    The tensor mesh

[docstring: discretize.mixins.mesh_io.TensorMeshIO.read_UBC (discretize/mixins/mesh_io.py, line 137)]
signature: def read_UBC(cls, file_name, directory=None):

Read 2D or 3D tensor mesh from UBC-GIF formatted file.

Parameters
----------
file_name : str or file name
    full path to the UBC-GIF formatted mesh file or just its name if directory is specified
directory : str, optional
    directory where the UBC-GIF file lives

Returns
-------
discretize.TensorMesh
    The tensor mesh

[docstring: discretize.mixins.mesh_io.TensorMeshIO._readModelUBC_2D (discretize/mixins/mesh_io.py, line 170)]
signature: def _readModelUBC_2D(mesh, file_name):

Read UBC-GIF formatted model file for 2D tensor mesh.

Parameters
----------
file_name : str or file name
    full path to the UBC-GIF formatted model file

Returns
-------
(n_cells) numpy.ndarray
    The model defined on the 2D tensor mesh

[docstring: discretize.mixins.mesh_io.TensorMeshIO._readModelUBC_3D (discretize/mixins/mesh_io.py, line 200)]
signature: def _readModelUBC_3D(mesh, file_name):

Read UBC-GIF formatted model file for 3D tensor mesh.

Parameters
----------
file_name : str or file name
    full path to the UBC-GIF formatted model file

Returns
-------
(n_cells) numpy.ndarray
    The model defined on the 3D tensor mesh

[docstring: discretize.mixins.mesh_io.TensorMeshIO.read_model_UBC (discretize/mixins/mesh_io.py, line 223)]
signature: def read_model_UBC(mesh, file_name, directory=None):

Read UBC-GIF formatted model file for 2D or 3D tensor mesh.

Parameters
----------
file_name : str or file name
    full path to the UBC-GIF formatted model file or just its name if directory is specified
directory : str, optional
    directory where the UBC-GIF file lives

Returns
-------
(n_cells) numpy.ndarray
    The model defined on the mesh

[docstring: discretize.mixins.mesh_io.TensorMeshIO.write_model_UBC (discretize/mixins/mesh_io.py, line 249)]
signature: def write_model_UBC(mesh, file_name, model, directory=None):

Write 2D or 3D tensor model to UBC-GIF formatted file.

Parameters
----------
file_name : str or file name
    full path for the output mesh file or just its name if directory is specified
model : (n_cells) numpy.ndarray
    The model to write out.
directory : str, optional
    output directory

[docstring: discretize.mixins.mesh_io.TensorMeshIO._writeUBC_3DMesh (discretize/mixins/mesh_io.py, line 285)]
signature: def _writeUBC_3DMesh(mesh, file_name, comment_lines=''):

Write 3D tensor mesh to UBC-GIF formatted file.

Parameters
----------
file_name : str or file name
    full path for the output mesh file
comment_lines : str, optional
    comment lines preceded are preceeded with '!'

[docstring: discretize.mixins.mesh_io.TensorMeshIO._writeUBC_2DMesh (discretize/mixins/mesh_io.py, line 313)]
signature: def _writeUBC_2DMesh(mesh, file_name, comment_lines=''):

Write 2D tensor mesh to UBC-GIF formatted file.

Parameters
----------
file_name : str or file name
    full path for the output mesh file
comment_lines : str, optional
    comment lines preceded are preceeded with '!'

[docstring: discretize.mixins.mesh_io.TensorMeshIO.write_UBC (discretize/mixins/mesh_io.py, line 378)]
signature: def write_UBC(mesh, file_name, models=None, directory=None, comment_lines=''):

Write 2D or 3D tensor mesh (and models) to UBC-GIF formatted file(s).

Parameters
----------
file_name : str or file name
    full path for the output mesh file or just its name if directory is specified
models : dict of [str, (n_cells) numpy.ndarray], optional
    The dictionary key is a string representing the model's name. Each model
    is an (n_cells) array.
directory : str, optional
    output directory
comment_lines : str, optional
    comment lines preceded are preceeded with '!'

[docstring: discretize.mixins.mesh_io.TensorMeshIO.readUBC (discretize/mixins/mesh_io.py, line 416)]
signature: def readUBC(TensorMesh, file_name, directory=''):

Read 2D or 3D tensor mesh from UBC-GIF formatted file.

*readUBC* has been deprecated and replaced by *read_UBC*
See Also
--------
read_UBC

[docstring: discretize.mixins.mesh_io.TreeMeshIO (discretize/mixins/mesh_io.py, line 440)]
signature: class TreeMeshIO(object):

Class for managing the input/output of tree meshes and models.

The ``TreeMeshIO`` class contains a set of class methods specifically
for the :class:`~discretize.TreeMesh` class. These include:

    - Read/write tree meshes to file
    - Read/write models defined on tree meshes

[docstring: discretize.mixins.mesh_io.TreeMeshIO.read_UBC (discretize/mixins/mesh_io.py, line 452)]
signature: def read_UBC(TreeMesh, file_name, directory=None):

Read 3D tree mesh (OcTree mesh) from UBC-GIF formatted file.

Parameters
----------
file_name : str or file name
    full path to the UBC-GIF formatted mesh file or just its name if directory is specified
directory : str, optional
    directory where the UBC-GIF file lives

Returns
-------
discretize.TreeMesh
    The tree mesh

[docstring: discretize.mixins.mesh_io.TreeMeshIO.read_model_UBC (discretize/mixins/mesh_io.py, line 503)]
signature: def read_model_UBC(mesh, file_name, directory=None):

Read UBC-GIF formatted file model file for 3D tree mesh (OcTree).

Parameters
----------
file_name : str or list of str
    full path to the UBC-GIF formatted model file or
    just its name if directory is specified. It can also be a list of file_names.
directory : str
    directory where the UBC-GIF file(s) lives (optional)

Returns
-------
(n_cells) numpy.ndarray or dict of [str, (n_cells) numpy.ndarray]
    The model defined on the mesh. If **file_name** is a ``dict``, it is a
    dictionary of models indexed by the file names.

[docstring: discretize.mixins.mesh_io.TreeMeshIO.write_UBC (discretize/mixins/mesh_io.py, line 539)]
signature: def write_UBC(mesh, file_name, models=None, directory=None):

Write OcTree mesh (and models) to UBC-GIF formatted files.

Parameters
----------
file_name : str
    full path for the output mesh file or just its name if directory is specified
models : dict of [str, (n_cells) numpy.ndarray], optional
    The dictionary key is a string representing the model's name.
    Each model is a 1D numpy array of size (n_cells).
directory : str, optional
    output directory (optional)

[docstring: discretize.mixins.mesh_io.TreeMeshIO.write_model_UBC (discretize/mixins/mesh_io.py, line 586)]
signature: def write_model_UBC(mesh, file_name, model, directory=None):

Write 3D tree model (OcTree) to UBC-GIF formatted file.

Parameters
----------
file_name : str
    full path for the output mesh file or just its name if directory is specified
model : (n_cells) numpy.ndarray
    model values defined for each cell
directory : str
    output directory (optional)

[docstring: discretize.mixins.mesh_io.TreeMeshIO.readUBC (discretize/mixins/mesh_io.py, line 611)]
signature: def readUBC(TreeMesh, file_name, directory=''):

Read 3D Tree mesh from UBC-GIF formatted file.

*readUBC* has been deprecated and replaced by *read_UBC*

See Also
--------
read_UBC

[docstring: discretize.mixins.mesh_io.SimplexMeshIO (discretize/mixins/mesh_io.py, line 636)]
signature: class SimplexMeshIO(InterfaceSimplexReadVTK):

Empty class for future text based IO of a SimplexMesh.
