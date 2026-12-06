# Docstrings from deploy/scripts/aphros/io.py (Python; signature line and docstring only, code bodies not shown)

[docstring: deploy.scripts.aphros.io.ReadPlain (deploy/scripts/aphros/io.py, line 12)]
signature: def ReadPlain(fn):

Reads uniform grid data.
p: path

Format:
<nx> <ny> <nz>
<u[0,0,0]> <u[0,0,1]> ...

Returns:
array of shape (nx, ny, nz) or None if file not found

[docstring: deploy.scripts.aphros.io.parse_raw_xmf (deploy/scripts/aphros/io.py, line 38)]
signature: def parse_raw_xmf(xmfpath):

Returns shape and path to `.raw` file
xmfpath: path to `.xmf` metadata file

[docstring: deploy.scripts.aphros.io.read_raw (deploy/scripts/aphros/io.py, line 54)]
signature: def read_raw(xmfpath):

Returns array from scalar field in raw format.
xmfpath: path to xmf metadata file

[docstring: deploy.scripts.aphros.io.write_raw_xmf (deploy/scripts/aphros/io.py, line 64)]
signature: def write_raw_xmf(xmfpath, rawpath, count, spacing=(1, 1, 1), name='data', precision=8):

Writes XMF metadata for a `.raw` datafile.
xmfpath: path to output `.xmf` file
rawpath: path to binary `.raw` file to be linked
count: array size as (Nz, Ny, Nx)
name: name of field

[docstring: deploy.scripts.aphros.io.write_raw_with_xmf (deploy/scripts/aphros/io.py, line 139)]
signature: def write_raw_with_xmf(u, xmfpath, rawpath=None, spacing=(1, 1, 1), name='data'):

Writes binary data in raw format with XMF metadata.
u: np.ndarray to write, shape (Nz, Ny, Nx)
spacing: cell size
name: name of field

[docstring: deploy.scripts.aphros.io.read_lines_vtk (deploy/scripts/aphros/io.py, line 158)]
signature: def read_lines_vtk(path):

Returns array of lines from `sm_*.vtk` generated with `spacedim=2`
[line0_x, line0_y, line1_x, line1_y, ...]
where line0_x and line1_y are lists of coordinates

[docstring: deploy.scripts.aphros.io.walk_line (deploy/scripts/aphros/io.py, line 174)]
signature: def walk_line(edges, i, j, visited, points):

Returns line containing all adjacent segments starting from edge
`(points[i], points[j])`.

[docstring: deploy.scripts.aphros.io.read_joined_lines_vtk (deploy/scripts/aphros/io.py, line 230)]
signature: def read_joined_lines_vtk(path):

Returns array of lines from `sm_*.vtk` generated with `spacedim=2`
joining adjacent line segments.
[line0_x, line0_y, line1_x, line1_y, ...]
where line0_x and line1_y are lists of coordinates
