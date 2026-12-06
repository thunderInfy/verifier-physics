# Docstrings from discretize/mixins/mpl_mod.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.mixins.mpl_mod (discretize/mixins/mpl_mod.py, line 1)]
signature: module discretize.mixins.mpl_mod

Module for ``matplotlib`` interaction with ``discretize``.

[docstring: discretize.mixins.mpl_mod.load_matplotlib (discretize/mixins/mpl_mod.py, line 11)]
signature: def load_matplotlib():

Lazy load principal matplotlib routines.

This is not beautiful. But if matplotlib is installed, but never used, it
reduces load time significantly.

[docstring: discretize.mixins.mpl_mod.InterfaceMPL (discretize/mixins/mpl_mod.py, line 23)]
signature: class InterfaceMPL(object):

Class for plotting ``discretize`` meshes with matplotlib.

This interface adds three plotting methods to all ``discretize`` meshes.
:py:attr:`~InterfaceMPL.plot_grid` will plot gridded points for 2D and 3D meshes.
:py:attr:`~InterfaceMPL.plot_image` is used for plotting models, scalars and vectors
defined on a given mesh. And :py:attr:`~InterfaceMPL.plot_slice` is used for plotting
models, scalars and vectors on a 2D slice through a 3D mesh.

[docstring: discretize.mixins.mpl_mod.InterfaceMPL.plot_grid (discretize/mixins/mpl_mod.py, line 33)]
signature: def plot_grid(self, ax=None, nodes=False, faces=False, centers=False, edges=False, lines=True, show_it=False, **kwargs):

Plot the grid for nodal, cell-centered and staggered grids.

For 2D and 3D meshes, this method plots the mesh grid. Additionally,
the user can choose to denote edge, face, node and cell center locations.
This function is built upon the ``matplotlib.pyplot.plot`` function
and will accept associated keyword arguments.

Parameters
----------
ax : matplotlib.axes.Axes or None, optional
    The axes to draw on. *None* produces a new axes.
nodes, faces, centers, edges, lines : bool, optional
    Whether to plot the corresponding item
show_it : bool, optional
    whether to call plt.show()
color : Color or str, optional
    If lines=True, defines the color of the grid lines.
linewidth : float, optional
    If lines=True, defines the thickness of the grid lines.

Returns
-------
matplotlib.axes.Axes
    Axes handle for the plot

Other Parameters
----------------
edges_x, edges_y, edges_z, faces_x, faces_y, faces_z : bool, optional
    When plotting a ``TreeMesh``, these are also options to plot the
    individual component items.
cell_line : bool, optional
    When plotting a ``TreeMesh``, you can also plot a line through the
    cell centers in order.
slice : {'both', 'theta', 'z'}
    When plotting a ``CylindricalMesh``, which dimension to slice over.

Notes
-----
Excess arguments are passed on to `plot`

Examples
--------
Plotting a 2D TensorMesh grid

>>> from matplotlib import pyplot as plt
>>> import discretize
>>> import numpy as np
>>> h1 = np.linspace(.1, .5, 3)
>>> h2 = np.linspace(.1, .5, 5)
>>> mesh = discretize.TensorMesh([h1, h2])
>>> mesh.plot_grid(nodes=True, faces=True, centers=True, lines=True)
>>> plt.show()

Plotting a 3D TensorMesh grid

>>> from matplotlib import pyplot as plt
>>> import discretize
>>> import numpy as np
>>> h1 = np.linspace(.1, .5, 3)
>>> h2 = np.linspace(.1, .5, 5)
>>> h3 = np.linspace(.1, .5, 3)
>>> mesh = discretize.TensorMesh([h1, h2, h3])
>>> mesh.plot_grid(nodes=True, faces=True, centers=True, lines=True)
>>> plt.show()

Plotting a 2D CurvilinearMesh

>>> from matplotlib import pyplot as plt
>>> import discretize
>>> X, Y = discretize.utils.example_curvilinear_grid([10, 10], 'rotate')
>>> M = discretize.CurvilinearMesh([X, Y])
>>> M.plot_grid()
>>> plt.show()

Plotting a 3D CurvilinearMesh

>>> from matplotlib import pyplot as plt
>>> import discretize
>>> X, Y, Z = discretize.utils.example_curvilinear_grid([5, 5, 5], 'rotate')
>>> M = discretize.CurvilinearMesh([X, Y, Z])
>>> M.plot_grid()
>>> plt.show()

Plotting a 2D TreeMesh

>>> from matplotlib import pyplot as plt
>>> import discretize
>>> M = discretize.TreeMesh([32, 32])
>>> M.insert_cells([[0.25, 0.25]], [4])
>>> M.plot_grid()
>>> plt.show()

Plotting a 3D TreeMesh

>>> from matplotlib import pyplot as plt
>>> import discretize
>>> M = discretize.TreeMesh([32, 32, 32])
>>> M.insert_cells([[0.3, 0.75, 0.22]], [4])
>>> M.plot_grid()
>>> plt.show()

[docstring: discretize.mixins.mpl_mod.InterfaceMPL.plot_image (discretize/mixins/mpl_mod.py, line 203)]
signature: def plot_image(self, v, v_type='CC', grid=False, view='real', ax=None, clim=None, show_it=False, pcolor_opts=None, stream_opts=None, grid_opts=None, range_x=None, range_y=None, sample_grid=None, stream_thickness=None, stream_threshold=None, **kwargs):

Plot quantities defined on a given mesh.

This method is primarily used to plot models, scalar quantities and vector
quantities defined on 2D meshes. For 3D :class:`discretize.TensorMesh` however,
this method will plot the quantity for every slice of the 3D mesh.

Parameters
----------
v : numpy.ndarray
    Gridded values being plotted. The length of the array depends on the quantity being
    plotted; e.g. if the quantity is a scalar value defined on mesh nodes, the
    length must be equal to the number of mesh nodes.
v_type : {'CC','CCV', 'N', 'F', 'Fx', 'Fy', 'Fz', 'E', 'Ex', 'Ey', 'Ez'}
    Defines the input parameter *v*.
view : {'real', 'imag', 'abs', 'vec'}
    For complex scalar quantities, options are included to image the real, imaginary or
    absolute value. For vector quantities, *view* must be set to 'vec'.
ax : matplotlib.axes.Axes, optional
    The axes to draw on. *None* produces a new Axes.
clim : tuple of float, optional
    length 2 tuple of (vmin, vmax) for the color limits
range_x, range_y : tuple of float, optional
    length 2 tuple of (min, max) for the bounds of the plot axes.
pcolor_opts : dict, optional
    Arguments passed on to ``pcolormesh``
grid : bool, optional
    Whether to plot the edges of the mesh cells.
grid_opts : dict, optional
    If ``grid`` is true, arguments passed on to ``plot`` for grid
sample_grid : tuple of numpy.ndarray, optional
    If ``view`` == 'vec', mesh cell widths (hx, hy) to interpolate onto for vector plotting
stream_opts : dict, optional
    If ``view`` == 'vec', arguments passed on to ``streamplot``
stream_thickness : float, optional
    If ``view`` == 'vec', linewidth for ``streamplot``
stream_threshold : float, optional
    If ``view`` == 'vec', only plots vectors with magnitude above this threshold
show_it : bool, optional
    Whether to call plt.show()
numbering : bool, optional
    For 3D :class:`~discretize.TensorMesh` only, show the numbering of the slices
annotation_color : Color or str, optional
    For 3D :class:`~discretize.TensorMesh` only, color of the annotation

Examples
--------
2D ``TensorMesh`` plotting

>>> from matplotlib import pyplot as plt
>>> import discretize
>>> import numpy as np
>>> M = discretize.TensorMesh([20, 20])
>>> v = np.sin(M.gridCC[:, 0]*2*np.pi)*np.sin(M.gridCC[:, 1]*2*np.pi)
>>> M.plot_image(v)
>>> plt.show()

3D ``TensorMesh`` plotting

>>> import discretize
>>> import numpy as np
>>> M = discretize.TensorMesh([20, 20, 20])
>>> v = np.sin(M.gridCC[:, 0]*2*np.pi)*np.sin(M.gridCC[:, 1]*2*np.pi)*np.sin(M.gridCC[:, 2]*2*np.pi)
>>> M.plot_image(v, annotation_color='k')
>>> plt.show()

[docstring: discretize.mixins.mpl_mod.InterfaceMPL.plot_slice (discretize/mixins/mpl_mod.py, line 404)]
signature: def plot_slice(self, v, v_type='CC', normal='Z', ind=None, slice_loc=None, grid=False, view='real', ax=None, clim=None, show_it=False, pcolor_opts=None, stream_opts=None, grid_opts=None, range_x=None, range_y=None, sample_grid=None, stream_threshold=None, stream_thickness=None, **kwargs):

Plot a slice of fields on the given 3D mesh.

Parameters
----------
v : numpy.ndarray
    values to plot
v_type : {'CC','CCV', 'N', 'F', 'Fx', 'Fy', 'Fz', 'E', 'Ex', 'Ey', 'Ez'}, or tuple of these options
    Where the values of v are defined.
normal : {'Z', 'X', 'Y'}
    Normal direction of slicing plane.
ind : None, optional
    index along dimension of slice. Defaults to the center index.
slice_loc : None, optional
    Value along dimension of slice. Defaults to the center of the mesh.
view : {'real', 'imag', 'abs', 'vec'}
    How to view the array.
ax : matplotlib.axes.Axes, optional
    The axes to draw on. None produces a new Axes. Must be None if ``v_type`` is a tuple.
clim : tuple of float, optional
    length 2 tuple of (vmin, vmax) for the color limits
range_x, range_y : tuple of float, optional
    length 2 tuple of (min, max) for the bounds of the plot axes.
pcolor_opts : dict, optional
    Arguments passed on to ``pcolormesh``
grid : bool, optional
    Whether to plot the edges of the mesh cells.
grid_opts : dict, optional
    If ``grid`` is true, arguments passed on to ``plot`` for the edges
sample_grid : tuple of numpy.ndarray, optional
    If ``view`` == 'vec', mesh cell widths (hx, hy) to interpolate onto for vector plotting
stream_opts : dict, optional
    If ``view`` == 'vec', arguments passed on to ``streamplot``
stream_thickness : float, optional
    If ``view`` == 'vec', linewidth for ``streamplot``
stream_threshold : float, optional
    If ``view`` == 'vec', only plots vectors with magnitude above this threshold
show_it : bool, optional
    Whether to call plt.show()

Examples
--------
Plot a slice of a 3D `TensorMesh` solution to a Laplace's equaiton.

First build the mesh:

>>> from matplotlib import pyplot as plt
>>> import discretize
>>> from scipy.sparse.linalg import spsolve
>>> hx = [(5, 2, -1.3), (2, 4), (5, 2, 1.3)]
>>> hy = [(2, 2, -1.3), (2, 6), (2, 2, 1.3)]
>>> hz = [(2, 2, -1.3), (2, 6), (2, 2, 1.3)]
>>> M = discretize.TensorMesh([hx, hy, hz])

then build the necessary parts of the PDE:

>>> q = np.zeros(M.vnC)
>>> q[[4, 4], [4, 4], [2, 6]]=[-1, 1]
>>> q = discretize.utils.mkvc(q)
>>> A = M.face_divergence * M.cell_gradient
>>> b = spsolve(A, q)

and finaly, plot the vector values of the result, which are defined on faces

>>> M.plot_slice(M.cell_gradient*b, 'F', view='vec', grid=True, pcolor_opts={'alpha':0.8})
>>> plt.show()

We can use the `slice_loc kwarg to tell `plot_slice` where to slice the mesh.
Let's create a mesh with a random model and plot slice of it. The `slice_loc`
kwarg automatically determines the indices for slicing the mesh along a plane with
the given normal.

>>> M = discretize.TensorMesh([32, 32, 32])
>>> v = discretize.utils.random_model(M.vnC, random_seed=789).reshape(-1, order='F')
>>> x_slice, y_slice, z_slice = 0.75, 0.25, 0.9
>>> plt.figure(figsize=(7.5, 3))
>>> ax = plt.subplot(131)
>>> M.plot_slice(v, normal='X', slice_loc=x_slice, ax=ax)
>>> ax = plt.subplot(132)
>>> M.plot_slice(v, normal='Y', slice_loc=y_slice, ax=ax)
>>> ax = plt.subplot(133)
>>> M.plot_slice(v, normal='Z', slice_loc=z_slice, ax=ax)
>>> plt.tight_layout()
>>> plt.show()

This also works for `TreeMesh`. We create a mesh here that is refined within three
boxes, along with a base level of refinement.

>>> TM = discretize.TreeMesh([32, 32, 32])
>>> TM.refine(3, finalize=False)
>>> BSW = [[0.25, 0.25, 0.25], [0.15, 0.15, 0.15], [0.1, 0.1, 0.1]]
>>> TNE = [[0.75, 0.75, 0.75], [0.85, 0.85, 0.85], [0.9, 0.9, 0.9]]
>>> levels = [6, 5, 4]
>>> TM.refine_box(BSW, TNE, levels)
>>> v_TM = discretize.utils.volume_average(M, TM, v)
>>> plt.figure(figsize=(7.5, 3))
>>> ax = plt.subplot(131)
>>> TM.plot_slice(v_TM, normal='X', slice_loc=x_slice, ax=ax)
>>> ax = plt.subplot(132)
>>> TM.plot_slice(v_TM, normal='Y', slice_loc=y_slice, ax=ax)
>>> ax = plt.subplot(133)
>>> TM.plot_slice(v_TM, normal='Z', slice_loc=z_slice, ax=ax)
>>> plt.tight_layout()
>>> plt.show()

[docstring: discretize.mixins.mpl_mod.InterfaceMPL.plot_3d_slicer (discretize/mixins/mpl_mod.py, line 705)]
signature: def plot_3d_slicer(self, v, xslice=None, yslice=None, zslice=None, v_type='CC', view='real', axis='xy', transparent=None, clim=None, xlim=None, ylim=None, zlim=None, aspect='auto', grid=(2, 2, 1), pcolor_opts=None, fig=None, **kwargs):

Plot slices of a 3D volume, interactively (scroll wheel).

If called from a notebook, make sure to set

    %matplotlib notebook

See the class `discretize.View.Slicer` for more information.

It returns nothing. However, if you need the different figure handles
you can get it via

  `fig = plt.gcf()`

and subsequently its children via

  `fig.get_children()`

and recursively deeper, e.g.,

  `fig.get_children()[0].get_children()`.

One can also provide an existing figure instance, which can be useful
for interactive widgets in Notebooks. The provided figure is cleared
first.

[docstring: discretize.mixins.mpl_mod.Slicer (discretize/mixins/mpl_mod.py, line 2323)]
signature: class Slicer(object):

Plot slices of a 3D volume, interactively (scroll wheel).

If called from a notebook, make sure to set

    %matplotlib notebook


Parameters
----------
v : (n_cells) numpy.ndarray
    Data array
xslice, yslice, zslice : float, optional
    Initial slice locations (in meter);
    defaults to the middle of the volume.
v_type: {'CC', 'Fx', 'Fy', 'Fz', 'Ex', 'Ey', 'Ez'}
    Type of visualization.
view : {'real', 'imag', 'abs'}
    Which component to show.
axis : {'xy', 'yx'}
    'xy': horizontal axis is x, vertical axis is y. Reversed otherwise.
transparent : 'slider' or list of float or pairs of float, optional
    Values to be removed. E.g. air, water.
    If single value, only exact matches are removed. Pairs are treated as
    ranges. E.g. [0.3, [1, 4], [-np.infty, -10]] removes all values equal
    to 0.3, all values between 1 and 4, and all values smaller than -10.
    If 'slider' is provided it will plot an interactive slider to choose
    the shown range.
clim : None or list of [min, max]
    For `pcolormesh` (`vmin`, `vmax`). Note: if you use a `norm` (e.g.,
    `LogNorm`) then `vmin`/`vmax` have to be provided in the norm.
xlim, ylim, zlim : None or list of [min, max]
    Axis limits.
aspect : 'auto', 'equal', or num
    Aspect ratio of subplots. Defaults to 'auto'.

    A list of two values can be provided. The first will be for the
    XY-plot, the second for the XZ- and YZ-plots, e.g. ['equal', 2] to have
    the vertical dimension exaggerated by a factor of 2.

    WARNING: For anything else than 'auto', unexpected things might happen
             when zooming, and the subplot-arrangement won't look pretty.
grid : (3) list of int
    Number of cells occupied by x, y, and z dimension on plt.subplot2grid.
pcolor_opts : dictionary
    Passed to `pcolormesh`.

Examples
--------
The straight forward usage for the Slicer is through, e.g., a
`TensorMesh`-mesh, by accessing its `mesh.plot_3d_slicer`.

If you, however, call this class directly, you have first to initiate a
figure, and afterwards connect it:

>>> fig = plt.figure()

Then you have to get the tracker from the Slicer

>>> tracker = discretize.View.Slicer(mesh, Lpout)

Finally you have to connect the tracker to the figure

>>> fig.canvas.mpl_connect('scroll_event', tracker.onscroll)
>>> plt.show()

[docstring: discretize.mixins.mpl_mod.Slicer.__init__ (discretize/mixins/mpl_mod.py, line 2391)]
signature: def __init__(self, mesh, v, xslice=None, yslice=None, zslice=None, v_type='CC', view='real', axis='xy', transparent=None, clim=None, xlim=None, ylim=None, zlim=None, aspect='auto', grid=(2, 2, 1), pcolor_opts=None, **kwargs):

Initialize interactive figure.

[docstring: discretize.mixins.mpl_mod.Slicer.onscroll (discretize/mixins/mpl_mod.py, line 2672)]
signature: def onscroll(self, event):

Update index and data when scrolling.

[docstring: discretize.mixins.mpl_mod.Slicer.update_xy (discretize/mixins/mpl_mod.py, line 2701)]
signature: def update_xy(self):

Update plot for change in Z-index.

[docstring: discretize.mixins.mpl_mod.Slicer.update_xz (discretize/mixins/mpl_mod.py, line 2725)]
signature: def update_xz(self):

Update plot for change in Y-index.

[docstring: discretize.mixins.mpl_mod.Slicer.update_zy (discretize/mixins/mpl_mod.py, line 2751)]
signature: def update_zy(self):

Update plot for change in X-index.

[docstring: discretize.mixins.mpl_mod.Slicer._clear_elements (discretize/mixins/mpl_mod.py, line 2777)]
signature: def _clear_elements(self, names):

Remove elements from list <names> from plot if they exists.
