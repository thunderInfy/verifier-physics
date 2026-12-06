# Docstrings from deploy/scripts/aphros/vtk.py (Python; signature line and docstring only, code bodies not shown)

[docstring: deploy.scripts.aphros.vtk.ReadVtkPoly (deploy/scripts/aphros/vtk.py, line 17)]
signature: def ReadVtkPoly(f, verbose=False):

Reads vtk points, polygons and fields from legacy VTK file.
f: `str` or file-like
    Path to legacy VTK file or file-like object.
Returns:
points: `numpy.ndarray`, shape (num_points, 3)
    List of points.
poly: `list` [`list` [ `int` ]], shape (num_cells, ...)
    Polygons as lists of indices in `points`.
cell_fields: `dict` [`str`, `numpy.ndarray`] , shape (num_cells,)
    Cell felds indexed by name. Each field has shape (num_cells,).

[docstring: deploy.scripts.aphros.vtk.WriteVtkPoly (deploy/scripts/aphros/vtk.py, line 161)]
signature: def WriteVtkPoly(f, points, poly, comment=''):

Writes polygons to ASCII legacy VTK file.
f: `str` or file-like
    Path to output legacy VTK file or file-like object.
points: `numpy.ndarray`, shape (num_points, 3)
    List of 3D points.
poly: `list` [`list` [ `int` ]], shape (num_cells, ...)
    Polygons as lists of indices in `points`.
