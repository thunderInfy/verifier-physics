> **Running this notebook:** This notebook requires `matplotlib` for plotting and `netcdf4` to read the example dataset, in addition to xgcm's core dependencies. If you have cloned the repo, the pixi `docs` environment includes everything needed — launch Jupyter with `pixi run notebooks`. Otherwise install `xgcm`, `matplotlib`, and `netcdf4` into your environment.

# Grid Metrics
Most modern circulation models discretize the partial differential equations needed to simulate the earth system on a logically rectangular grid. This means the grid for a single time step can be represented as a 3-dimensional array of cells. Even for more complex grid geometries like [here](https://xgcm.readthedocs.io/en/latest/grid_topology/), subdomains are usually organized in this manner. A noteable exception are models with unstructured grids [example](https://en.wikipedia.org/wiki/Unstructured_grid), which currently cannot be processed with the datamodel of xarray and xgcm.

Our grid operators work on the logically rectangular grid of an ocean model, meaning that e.g. differences are evaluated on the 'neighboring' cells in either direction, but even though these cells are adjacent, cells can have different size and geometry.

In order to convert operators acting on the logically rectangular grid to physically meaningful output models need 'metrics' - information about the grid cell geometry in physical space.
In the case of a perfectly [rectangular cuboid](https://en.wikipedia.org/wiki/Cuboid), the only metrics needed would be three of the edge distances. All other distances can be reconstructed exactly. Most ocean models have however slightly distorted cells, due to the curvature of the earth. To accurately represent the volume of the cell we require more metrics. 

Each grid point has three kinds of fundamental metrics associated with it which differ in the number of described axes:

1. **Distances**: A distance is associated with a single axis (e.g. `('X',)`,`('Y',)` or `('Z',)`). Each distance describes the distance from the point to either face of the cell associated with the grid point. 
2. **Areas**: An area is associated with a pair of axes (e.g. `('X', 'Y')`, `('Y', 'Z')` and `('X', 'Z')`). Each grid point intersects three areas.
3. **Volume**: The cell volume is unique for each cell and associated with all three axes (`('X', 'Y', 'Z')`).

## Using metrics with xgcm
Once the user assigns the metrics (given as coordinates in most model output) to the `grid` object, xgcm is able to automatically select and apply these to calculate e.g. derivatives and integrals from model data. 

<div class="alert alert-info">

*Note*: xgcm does not currently check for alignment of missing values between data and metrics. The user needs to check and mask values appropriately

</div>

For mitgcm output we need to first incorporate partial cell thicknesses into new metric coordinates

To assign the metrics, the user has to provide a dictionary with keys and entries corresponding to the spatial orientation of the metrics and a list of the appropriate variable names in the dataset. 

## Grid-aware (weighted) integration

It is now possible to integrate over any grid axis. For example, we can integrate over the Z axis to compute the 
discretized version of:

$$ \int_{-H}^0 u dz$$

in one line:

This is equivalent to doing `(ds.UVEL * ds.drW).sum('Z')`, with the advantage of not having to remember the name of the appropriate metric and the matching dimension. The only thing the user needs to input is the axis to integrate over.

We can do the exact same thing on a tracer field (which is located on a different grid point) by using the exact same syntax:

It also works in two dimensions:

And finally in 3 dimensions, this time using the salinity of the tracer cell:

But wait, we did not provide a cell volume when setting up the `Grid`. What happened?

Whenever no matching metric is provided, xgcm will default to reconstruct it from the other available metrics, in this case the area and z distance of the tracer cell

## Grid-aware (weighted) average

xgcm can also calcualate the weighted average along each axis and combinations of axes. 
See for example the vertical average of salinity:

$$ \frac{\int_{-H}^0 S dz}{\int_{-H}^0 dz} $$ 

Equivalently, this can be computed with the xgcm operations:

```
(ds.SALT * ds.drF).sum('Z') / ds.drF.sum('Z')
```

See also for zonal velocity:

This works with multiple dimensions as well: 

## Cumulative integration

Using the metric-aware cumulative integration `cumint`, we can calculate the [barotropic transport streamfunction](https://xgcm.readthedocs.io/en/latest/xgcm-examples/01_mitgcm/#barotropic-transport-streamfunction) even easier and more intuitive in one line:

Here, `cumint` is performing the discretized form of:

$$ \psi = \int_{y_0}^{y} -U  dy' $$

where $U = \int_{-H}^0 u dz$, and under the hood looks like the following operation: 

```
grid.cumsum( -grid.integrate(ds.UVEL,'Z') * ds.dyG, 'Y', padding='fill')
```

Except that, once again, one does not have to remember the matching metric while using `cumint`.



## Computing derivatives

In a similar fashion to integration, xgcm uses `metrics` to compute derivatives. 
For this example we show vertical shear, i.e. the derivative of some quantity in the vertical.

At it's core, `derivative` is based on `diff`, which shifts a data array 
to a new grid point, as shown
[here](https://xgcm.readthedocs.io/en/latest/grids/#core-grid-operations-diff-interp-and-cumsum).
Because of this shifting, we need to either define new metrics which live at the right points on the grid, 
or first interpolate the desired quantities, anticipating the shift.
Here we choose the latter, and interpolate velocities and temperature onto the vertical cell faces of the grid 
cells.
The resulting quantities are in line with the vertical velocity `w`, which is shown in the vertical grid of the C 
grid [here](https://xgcm.readthedocs.io/en/latest/grids/#general-concepts).

The subscript "l" is used to denote a leftward shift on the vertical axis, following [this nomenclature](https://xgcm.readthedocs.io/en/latest/grids/#axis-positions).

As a first example, we show zonal velocity shear in the top layer, which is the finite difference version of: 

$$ \frac{\partial u}{\partial z}\Big|_{z=-25m} $$

and the underlying xgcm operations are: 

```
grid.diff( uvel_l, 'Z' ) / ds.drW
```

Which is shown to be equivalent below:

**A note on dimensions**: here we first interpolated from "Z"->"Zl" and 
the derivative operation shifted the result back from "Zl"->"Z".

For reference, the vertical profiles of horizontal average of zonal velocity 
and zonal velocity shear are shown below.

And finally, for meridional velocity and temperature in the top layer:

<div class="alert alert-info">

**Note:** The `.derivative` function performs a centered finite difference operation. 
Keep in mind that this is different from 
[finite volume differencing schemes](https://mitgcm.readthedocs.io/en/latest/algorithm/finitevol-meth.html) 
as used in many ocean models.
See [this section](https://xgcm.readthedocs.io/en/latest/xgcm-examples/01_mitgcm/#divergence) 
of documentation for some examples of how xgcm can be helpful in performing these operations.

</div>

## Metric weighted interpolation

Finally, grid metrics allow us to implement area-weighted interpolation schemes quite easily. First, however, we need to once again define new metrics in the horizontal:

Here we show temperature interpolated in the X direction: from the tracer location to where zonal velocity is located, i.e. from `t` to `u` [in the horizontal view of the C grid shown here](https://xgcm.readthedocs.io/en/latest/grids/).

This area weighted interpolation conserves tracer content in the horizontal, at least to first order 
as defined by the underlying interpolation operation. 
Note that in this example the difference between an area weighted interpolation and standard interpolation
(i.e. arithmetic mean for first order) is quite small because the underlying field is smooth.

## Updated functionality for metric handling

As of `v0.6.0 `, two new methods have been included (`set_metrics` and `interp_like`), while `get_metric` has been updated. An interactive Jupyter notebook demonstrating these features are available at this [link](https://github.com/jdldeauna/demo_notebooks_cmip6).
