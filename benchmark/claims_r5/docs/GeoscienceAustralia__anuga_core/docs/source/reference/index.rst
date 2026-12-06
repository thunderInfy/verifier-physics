.. _api_reference:

.. currentmodule:: anuga

API Reference
=============

This section documents the main classes in the ANUGA public API.  For a
complete alphabetical index of all names exported by the ``anuga`` package
see the :ref:`genindex`.

The three classes below form the foundation of every ANUGA simulation:

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Class
     - Role
   * - :class:`Domain`
     - The simulation domain — owns the mesh, quantities, operators, boundary
       conditions, and the evolve loop.  This is the central object in any
       ANUGA script.
   * - :class:`Quantity`
     - Represents a single physical field (elevation, stage, friction,
       xmomentum, ymomentum) on the mesh.  Accessed via
       ``domain.quantities['stage']`` etc.  Provides methods for setting
       values, computing integrals, interpolation, and extrapolation.
   * - :class:`Region`
     - A spatial subset of the mesh defined by a polygon or list of triangle
       indices.  Used to apply operators or set quantities over a specific
       area of the domain.


.. _api_domain:

Domain
------

The ``Domain`` class is the top-level simulation object.  A typical script:

1. Creates a ``Domain`` from a mesh (rectangular grid or unstructured mesh
   from ``create_domain_from_regions``).
2. Sets initial conditions on its ``Quantity`` objects via
   ``domain.set_quantity()``.
3. Assigns boundary conditions to named boundary tags via
   ``domain.set_boundary()``.
4. Optionally attaches operators (rainfall, culverts, inlets).
5. Calls ``domain.evolve()`` to advance the simulation in time.

.. toctree::
   :hidden:

   anuga.Domain

[docstring: anuga.shallow_water.shallow_water_domain.Domain (anuga/shallow_water/shallow_water_domain.py, line 492)]
signature: class Domain(Generic_Domain):

Object which encapulates the shallow water model


This class is a specialization of class Generic_Domain from
module generic_domain.py consisting of methods specific to the
Shallow Water Wave Equation

Shallow Water Wave Equation

.. math::

    U_t + E_x + G_y = S

where

.. math::

    U = [w, uh, vh]^T

.. math::

    E = [uh, u^2h + gh^2/2, uvh]

.. math::

    G = [vh, uvh, v^2h + gh^2/2]



S represents source terms forcing the system
(e.g. gravity, friction, wind stress, ...)

and _t, _x, _y denote the derivative with respect to t, x and y
respectively.


The quantities are

.. list-table::
    :widths: 25 25 50
    :header-rows: 1

    * - symbol
      - variable name
      - explanation
    * - x
      - x
      - horizontal distance from origin [m]
    * - y
      - y
      - vertical distance from origin [m]
    * - z
      - elevation
      - elevation of bed on which flow is modelled [m]
    * - h
      - height
      - water height above z [m]
    * - w
      - stage
      - absolute water level, w = z+h [m]
    * - u
      -
      - speed in the x direction [m/s]
    * - v
      -
      - speed in the y direction [m/s]
    * - uh
      - xmomentum
      - momentum in the x direction [m^2/s]
    * - vh
      - ymomentum
      - momentum in the y direction [m^2/s]
    * -
      -
      -
    * - eta
      -
      - mannings friction coefficient [to appear]
    * - nu
      -
      - wind stress coefficient [to appear]

The conserved quantities are w, uh, vh


:doc:`Full Domain API <anuga.Domain>`

Domain creation functions and the domain methods used throughout this guide:

[docstring: anuga.extras.rectangular_cross_domain (anuga/extras.py, line 13)]
signature: def rectangular_cross_domain(*args, **kwargs):

Create a rectangular domain.

The triangular mesh is made up of m by n uniform rectangular cells divided
into 4 triangles in a cross pattern

Parameters
----------
m : int
    Number of cells in x direction
n : int
    Number of cells in y direction
len1 : float, optional
    Length of domain in x direction (left to right) (default 1.0)
len2 : float, optional
    Length of domain in y direction (bottom to top) (default 1.0)
origin : tuple, optional
    Tuple (x, y) specifying location of lower left corner of domain
    (default (0, 0))
verbose : bool, optional
    Boolean flag to output information (default False)

Returns
-------
Domain
    Shallow water domain instance

[docstring: anuga.extras.create_domain_from_regions (anuga/extras.py, line 423)]
signature: def create_domain_from_regions(bounding_polygon, boundary_tags, maximum_triangle_area=None, interior_regions=None, interior_holes=None, hole_tags=None, poly_geo_reference=None, mesh_geo_reference=None, breaklines=None, regionPtArea=None, minimum_triangle_angle=28.0, fail_if_polygons_outside=True, use_cache=False, verbose=False, size_field=None, relax_passes=0, mesh_filename=None):

Create domain from bounding polygons and resolutions.

Parameters
----------
bounding_polygon : list of tuples
    Points in Eastings and Northings, relative to the zone stated in
    poly_geo_reference if specified. Otherwise points are just x, y
    coordinates with no particular association to any location.
boundary_tags : dict
    Symbolic tags where each key maps to a list of indices referring to
    segments associated with that tag. Omitted segments are assigned
    the default tag ''.
maximum_triangle_area : float, optional
    Maximal area per triangle for the bounding polygon, excluding the
    interior regions.
interior_regions : list of tuples, optional
    List of (polygon, resolution) tuples for each region to be separately
    refined. Polygon lines must not cross or overlap, and polygons should
    not be close to each other. Interior regions outside the bounding_polygon
    will raise an error.
interior_holes : list of polygons, optional
    Polygons for each hole. These polygons do not need to be closed, but
    their points must be specified in counter-clockwise order.
hole_tags : list of dict, optional
    List of tag segment dictionaries. Segments cannot share points.
poly_geo_reference : GeoReference, optional
    Geo-reference of the bounding polygon and interior polygons. If None,
    assume absolute coordinates.
mesh_geo_reference : GeoReference, optional
    Geo-reference of the mesh to be created. If None, one will be
    automatically generated using the lower left corner of bounding_polygon
    as the x and y values.
breaklines : list of polygons, optional
    Lines to be preserved by the triangulation algorithm (e.g., coastlines,
    walls). Polygons are not closed.
regionPtArea : list of 3-tuples, optional
    Points with maximum area for the region containing each point.
minimum_triangle_angle : float, optional
    Minimum triangle angle in degrees (default: 28.0).
fail_if_polygons_outside : bool, optional
    If True (default), raise an Exception when interior polygons fall
    outside the bounding polygon. If False, ignore and continue.
use_cache : bool, optional
    Whether to use caching (default: False).
verbose : bool, optional
    Output information (default: False).
size_field : Size_field or callable, optional
    Target triangle area as a function of position, applied as well as
    the maximum areas above: a triangle is refined if its area exceeds
    the field at its centroid. Either an :class:`anuga.Size_field`
    (see :func:`anuga.size_field_from_regions`) or a callable
    ``f(x, y) -> maximum area`` taking absolute coordinates. Unlike
    interior regions it adds no segments to the mesh. Needs meshpy.
relax_passes : int, optional
    If positive, follow the triangulation with up to this many passes of
    worst-cell relaxation, which moves the vertices of the smallest
    cells to enlarge them and so lengthen the timestep (default: 0).
    The vertices you give stay where they are; a point the generator
    added part-way along a straight segment (a hole's side, a
    breakline) may slide along it, so the segment keeps its shape.
    See :meth:`anuga.pmesh.mesh.Pmesh.relax_worst_cells`.
mesh_filename : str, optional
    If given, also write the mesh the domain is built on to this file
    (``.msh`` or ``.tsh``), to look at or to reuse with
    :func:`anuga.create_domain_from_file`. The domain is built in
    memory either way. With ``use_cache=True`` the file is written only
    when the mesh is generated, not when the domain comes from the cache.

Returns
-------
Domain
    A shallow water domain instance.

Notes
-----
Interior regions should be fully nested, as overlaps may cause unintended
resolutions.

[docstring: anuga.extras.create_domain_from_dem (anuga/extras.py, line 273)]
signature: def create_domain_from_dem(dem, maximum_triangle_area, bounding_polygon=None, boundary_tags=None, streams=None, floodplain=None, regions=None, interior_holes=None, relax_passes=30, pits=None, pit_outlets=None, pit_max_depth=None, pit_where=None, verbose=False, mesh_filename=None, **kwargs):

Create a domain meshed and elevated from a DEM.

The mesh is sized from the DEM's flow paths, as in
:func:`anuga.create_pmesh_from_dem`: fine along the streams (or streets
and overland flow paths) and over the floors of their valleys, coarse
elsewhere. Each triangle's elevation is then the mean of the DEM over
it, set at the centroids.

Parameters
----------
dem : str or (x, y, Z)
    A DEM file (.asc, .grd, .dem or .tif) or a raster tuple
    ``(x, y, Z)``; see :mod:`anuga.pmesh.dem_mesh`.
maximum_triangle_area : float
    Target area away from all streams, floodplains and regions.
bounding_polygon : list of points, optional
    Outline of the domain. Default: the DEM's extent, tagged
    ``bottom``, ``right``, ``top`` and ``left``.
boundary_tags : dict, optional
    As for :func:`create_domain_from_regions`.
streams : list of (drainage_area, area), optional
    Cells that at least ``drainage_area`` drains through (in the DEM's
    units squared) get triangles of at most ``area``.
floodplain : list of (height, drainage_area, area), optional
    Cells within ``height`` above the stream they drain to, where it
    drains at least ``drainage_area``, get triangles of at most
    ``area``.
regions : list of (polygon, area), optional
    Further polygons to refine, without adding their segments.
interior_holes : list of polygons, optional
    Holes in the mesh (buildings, say); water is routed around them.
relax_passes : int, optional
    Passes of worst-cell relaxation after meshing. Default 30.
pits : None, 'fill' or 'breach', optional
    Remove the pits the mesh makes of the DEM with
    :func:`anuga.remove_mesh_pits`. Default None: keep the elevation as
    sampled.
pit_outlets : list of str, optional
    Boundary tags where water leaves; needed with ``pits``.
pit_max_depth : float, optional
    Deepest cut a breach may make before it fills instead.
pit_where : boolean array or callable, optional
    Cells whose elevation pit removal may change, or a function of the
    domain returning them. Default all.
verbose : bool, optional
mesh_filename : str, optional
    If given, also write the mesh the domain is built on to this file
    (``.msh`` or ``.tsh``). The file holds the mesh only, not the
    elevation.
**kwargs :
    Passed on to :func:`anuga.create_pmesh_from_dem` (``grade``,
    ``band``, ``size_field``, ``breaklines``, ``hole_tags``,
    ``minimum_triangle_angle``, ``poly_geo_reference``, ...).

Returns
-------
Domain
    With its elevation set. ``domain.pit_stats`` holds the result of
    pit removal, if any.

Examples
--------
>>> domain = anuga.create_domain_from_dem(
...     'topography.asc', maximum_triangle_area=20.0,
...     streams=[(5000.0, 1.0), (500.0, 4.0)], interior_holes=houses)

[docstring: anuga.pmesh.dem_mesh.create_pmesh_from_dem (anuga/pmesh/dem_mesh.py, line 284)]
signature: def create_pmesh_from_dem(dem, maximum_triangle_area, bounding_polygon=None, boundary_tags=None, streams=None, floodplain=None, regions=None, interior_holes=None, grade=0.5, band=1.5, size_field=None, relax_passes=30, poly_geo_reference=None, verbose=False, **kwargs):

Create a Pmesh sized from the flow paths of a DEM.

Builds a size field with :func:`size_field_from_dem` and meshes with
:func:`create_pmesh_from_regions`. The elevation is not set: see
``anuga.create_domain_from_dem``.

Parameters
----------
dem : str or (x, y, Z)
    The DEM; see the module docstring.
maximum_triangle_area : float
    Target area away from all streams, floodplains and regions.
bounding_polygon : list of points, optional
    Outline of the mesh. Default: the rectangle of the DEM's cell
    centres, with ``boundary_tags`` (if not given) ``bottom``,
    ``right``, ``top`` and ``left``.
boundary_tags : dict, optional
    As for :func:`create_pmesh_from_regions`.
streams, floodplain, regions, grade, band :
    As for :func:`size_field_from_dem`.
interior_holes : list of polygons, optional
    Holes in the mesh (buildings, say); water is routed around them.
size_field : Size_field or callable, optional
    A further size field; the finer of it and the DEM's wins.
relax_passes : int, optional
    Passes of worst-cell relaxation after meshing. Default 30.
poly_geo_reference : Geo_reference, optional
    Geo reference of the polygons. If None they are absolute, like the
    DEM.
verbose : bool, optional
**kwargs :
    Passed on to :func:`create_pmesh_from_regions`: for example
    ``breaklines``, ``hole_tags``, ``interior_regions``,
    ``minimum_triangle_angle``, ``mesh_geo_reference`` or ``filename``.

Returns
-------
Pmesh
    Its size field is ``pmesh.size_field``, with the D8 drainage area as
    ``pmesh.size_field.drainage_area``.

[docstring: anuga.pmesh.size_field.size_field_from_regions (anuga/pmesh/size_field.py, line 207)]
signature: def size_field_from_regions(bounding_polygon, regions, maximum_triangle_area, grade=0.5, cellsize=None, poly_geo_reference=None, max_cells=20000000):

Build a graded :class:`Size_field` from polygons and resolutions.

Takes the same ``(polygon, maximum area)`` list as ``interior_regions``,
but the polygons only say where the mesh should be fine: none of their
segments enter the mesh. They may therefore touch, overlap, have sharp
corners or reach outside the bounding polygon. Where they overlap, the
finest one wins.

The target edge length ``h_k`` of each region holds inside it and grows
away from it at ``grade`` metres per metre,

    h(x) = min( h_max,  min over regions k of  h_k + grade*dist(x, k) )

with ``h_max`` the edge length of ``maximum_triangle_area``. Edge lengths
are those of the equilateral triangle of the given area.

Parameters
----------
bounding_polygon : list of points
    Outline of the domain; the raster covers its bounding box.
regions : list of (polygon, maximum area) tuples
    Regions to refine, as for ``interior_regions``.
maximum_triangle_area : float
    Target area away from all regions.
grade : float, optional
    Growth of the target edge length per unit distance from a region.
    Smaller is smoother and costs more triangles. 0 gives an ungraded
    field, stepping at the region outlines, which is not recommended
    (see :class:`Size_field`). Default 0.5.
cellsize : float, optional
    Raster cell size. Defaults to the smallest target edge length,
    enlarged if needed to keep the raster under ``max_cells`` cells.
poly_geo_reference : Geo_reference, optional
    Geo reference of the polygons. If None they are absolute.
max_cells : int, optional
    Limit on the raster size when ``cellsize`` is not given.

Returns
-------
Size_field

[docstring: anuga.pmesh.dem_mesh.size_field_from_dem (anuga/pmesh/dem_mesh.py, line 166)]
signature: def size_field_from_dem(dem, maximum_triangle_area, streams=None, floodplain=None, regions=None, bounding_polygon=None, interior_holes=None, grade=0.5, band=1.5, poly_geo_reference=None, verbose=False):

Build a graded :class:`Size_field` from the flow paths of a DEM.

The DEM is routed by D8 within ``bounding_polygon`` and around
``interior_holes``, and the mesh is made fine where water collects:

- ``streams``: cells that at least ``drainage_area`` drains through get
  triangles of at most ``area``, held for ``band`` triangle edges either
  side, so that the path is a few triangles wide.
- ``floodplain``: cells no more than ``height`` above the stream they
  drain to, where that stream drains at least ``drainage_area``, get
  triangles of at most ``area``.

Elsewhere the target is ``maximum_triangle_area``. As in
:func:`size_field_from_regions`, the target edge grows away from each
class at ``grade`` per unit distance, and the finest target wins.

Parameters
----------
dem : str or (x, y, Z)
    The DEM; see the module docstring. Its cells set the raster of the
    size field.
maximum_triangle_area : float
    Target area away from all streams, floodplains and regions.
streams : list of (drainage_area, area), optional
    Drainage areas are in the DEM's units squared (m^2 for a DEM in
    metres). Big streams usually want small triangles, so the list
    typically runs from large drainage areas and small triangles to
    small drainage areas and larger ones.
floodplain : list of (height, drainage_area, area), optional
    Height above the stream, in the DEM's elevation units.
regions : list of (polygon, area), optional
    Polygons to refine as well, as for
    :func:`size_field_from_regions`: none of their segments enter the
    mesh. Use these for what the DEM cannot show, such as a town or a
    structure.
bounding_polygon : list of points, optional
    Water leaves the DEM across this polygon. Default: the DEM's edge.
interior_holes : list of polygons, optional
    Water flows around these (buildings, say), and they are not refined
    themselves.
grade : float, optional
    Growth of the target edge per unit distance. Default 0.5.
band : float, optional
    A stream's target holds for this many of its target edge lengths
    either side of the flow path. Default 1.5.
poly_geo_reference : Geo_reference, optional
    Geo reference of the polygons. If None they are absolute, like the
    DEM.
verbose : bool, optional
    Print the length of each stream class and the area of each
    floodplain class.

Returns
-------
Size_field
    It also has the D8 drainage area as ``drainage_area``, a raster
    tuple as returned by :func:`drainage_area_from_dem`.

[docstring: anuga.pmesh.dem_mesh.drainage_area_from_dem (anuga/pmesh/dem_mesh.py, line 145)]
signature: def drainage_area_from_dem(dem, bounding_polygon=None, interior_holes=None, poly_geo_reference=None):

Area draining through each cell of a DEM, by D8 routing.

Depressions are filled first, so that every cell drains. Water leaves
the DEM across its edge, at nodata and outside ``bounding_polygon``, and
flows around ``interior_holes``.

Returns a raster tuple ``(x, y, A)``, with ``A[i, j]`` the area (in the
DEM's units squared) draining through the cell at ``(x[i], y[j])``,
itself included, and 0 where nothing is routed.

[docstring: anuga.pmesh.dem_mesh.remove_mesh_pits (anuga/pmesh/dem_mesh.py, line 425)]
signature: def remove_mesh_pits(domain, outlets, method='fill', max_depth=None, where=None, epsilon=0.001, verbose=False):

Remove pits from a domain's elevation, on its cell-neighbour graph.

A pit is a cell, or a group of cells, from which no path of falling
cells leads to an outlet: on a coarse mesh, often where averaging the
DEM over a cell filled the gully it drained by. Such a pit holds rain
for good. A priority flood from the outlets finds them all.

``method='fill'`` raises each pit to its spill level (Barnes et al.
2014). ``method='breach'`` instead lowers the cells along each pit's
lowest way out until it drains (Lindsay 2016); a pit whose breach would
cut deeper than ``max_depth``, or cut a cell outside ``where``, is
filled instead. Breaching keeps the pit's own bed, and usually changes
the volume held by the terrain less.

Only cells in ``where`` are changed. A large cell that averages away a
gully is a pit to remove; a small one is usually a real depression
that should keep its water, so restrict ``where`` to the coarse cells
when the mesh resolves the depressions that matter.

The domain's elevation is set at the centroids (flat within each
triangle).

Parameters
----------
domain : Domain
outlets : list of str or array of int
    Boundary tags where water leaves (the cells on those boundary
    segments), or the cell ids themselves.
method : 'fill' or 'breach'
max_depth : float, optional
    Deepest cut a breach may make. Default no limit.
where : boolean array, optional
    Cells that may change. Default all.
epsilon : float, optional
    Fall from cell to cell along a filled or breached path.
verbose : bool, optional

Returns
-------
dict
    ``raised`` and ``lowered`` (numbers of cells), ``volume_raised``
    and ``volume_lowered``, and ``pits_left`` (cells in ``where``, other
    than outlets, still lower than all their neighbours).

[docstring: anuga.pmesh.size_field.Size_field (anuga/pmesh/size_field.py, line 48)]
signature: class Size_field:

A raster of target (maximum) triangle area.

Parameters
----------
area : 2D array
    ``area[row, col]`` is the maximum triangle area in the cell whose
    lower left corner is ``(xllcorner + col*cellsize,
    yllcorner + row*cellsize)``. Row 0 is the SOUTH edge. Values must be
    positive.
xllcorner, yllcorner : float
    Absolute coordinates of the lower left corner of the raster.
cellsize : float
    Edge length of a (square) raster cell.

Notes
-----
A point outside the raster takes the value of the nearest cell.

The field is evaluated only at triangle centroids, so it should vary
smoothly: if it jumps from coarse to fine over a short distance, a large
triangle whose centroid lies on the coarse side can straddle the fine
part unrefined. :func:`size_field_from_regions` grades its field for
this reason.



Quantity
--------

``Quantity`` objects are created automatically by the ``Domain`` and are
not usually instantiated directly.  They are accessed via
``domain.quantities``:

.. code-block:: python

   elev = domain.quantities['elevation']
   print(elev.centroid_values)     # values at triangle centroids
   print(elev.vertex_values)       # values at triangle vertices
   print(elev.get_integral())      # integral over the domain

Each quantity allocates only the arrays it needs via the ``qty_type``
parameter (``'evolved'``, ``'centroid_only'``, ``'edge_diagnostic'``,
or ``'coordinate'``).  Gradient and phi arrays are lazy for all types.
See :ref:`quantity-memory-layout` for details.

.. toctree::
   :hidden:

   anuga.Quantity

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity (anuga/abstract_2d_finite_volumes/quantity.py, line 31)]
signature: class Quantity:

Class Quantity - Implements values at each triangular element
    


:doc:`Full Quantity API <anuga.Quantity>`


Region
------

A ``Region`` identifies a spatial subset of the mesh.  It is typically
created by passing a polygon to an operator, or directly with
``anuga.Region(domain, polygon=...)`` -- a region may also be given as a
centre and radius, a line, or explicit triangle indices.  It provides the
list of triangle indices that fall inside it.  Operators use regions to
apply forcing (rainfall, extraction) only over a defined area.

.. code-block:: python

   import anuga

   polygon = [[0, 0], [5, 0], [5, 5], [0, 5]]
   region = anuga.Region(domain, polygon=polygon)
   print(region.get_indices())    # triangle IDs inside the polygon

[docstring: anuga.abstract_2d_finite_volumes.region.Region (anuga/abstract_2d_finite_volumes/region.py, line 23)]
signature: class Region:

Object which defines a region within the domain

    



Geo_reference
-------------

``Geo_reference`` records the coordinate reference system (CRS) and local
origin of an ANUGA domain.  It supports WGS84 UTM zones (auto-computed EPSG),
national grids such as RD New (EPSG:28992) or British National Grid
(EPSG:27700), and arbitrary local systems for wavetank simulations.

.. code-block:: python

   geo_ref = anuga.Geo_reference(zone=55, hemisphere='southern',
                                 xllcorner=363000.0, yllcorner=8132000.0)
   geo_ref.epsg          # 32755  (auto-computed)
   geo_ref.is_located()  # True

   # Or supply EPSG directly (zone and hemisphere inferred for UTM codes):
   geo_ref = anuga.Geo_reference(epsg=32755, xllcorner=363000.0, yllcorner=8132000.0)

   # National grids work too:
   geo_ref = anuga.Geo_reference(epsg=28992)   # Netherlands RD New

See :doc:`../setup_anuga_script/coordinate_reference` for full usage guidance.

.. _api_geo_reference:

[docstring: anuga.coordinate_transforms.geo_reference.Geo_reference (anuga/coordinate_transforms/geo_reference.py, line 44)]
signature: class Geo_reference:

Coordinate reference system for an ANUGA domain.

Attributes
----------
zone : int
    UTM zone (1–60), or -1 (DEFAULT_ZONE) for non-UTM / arbitrary origin
    (e.g. a wave-tank simulation).
hemisphere : str
    ``'southern'``, ``'northern'``, or ``'undefined'``.
xllcorner : float
    X coordinate (easting) of the local origin relative to the UTM grid.
yllcorner : float
    Y coordinate (northing) of the local origin relative to the UTM grid.
datum : str
    Geodetic datum (default ``'wgs84'``).
projection : str
    Map projection (default ``'UTM'``).
units : str
    Units of measurement (default ``'m'``).
false_easting : int
    False easting offset (500 000 m for WGS84 UTM).
false_northing : int
    False northing offset (10 000 000 m southern, 0 m northern).
epsg : int or None
    EPSG code for the coordinate reference system.  For WGS84 UTM this is
    auto-computed from *zone* and *hemisphere* (32600 + zone for northern,
    32700 + zone for southern).  Returns ``None`` when the zone is
    DEFAULT_ZONE or the CRS cannot be determined.



.. _api_boundaries:

Boundary conditions
-------------------

The boundary classes assigned to named domain edges via
``domain.set_boundary()``. See
:doc:`../setup_anuga_script/boundaries` for a description of each and when to
use it; the full API of each class is below.

.. currentmodule:: anuga

[docstring: anuga.shallow_water.boundaries.Reflective_boundary (anuga/shallow_water/boundaries.py, line 58)]
signature: class Reflective_boundary(Boundary):

Reflective boundary condition.

Returns the same conserved quantities as the neighbour volume edge but
with the normal momentum component negated, so the net mass flux through
the boundary is zero (wall / no-slip analogue for the shallow-water
equations).

Parameters
----------
domain : anuga.Domain
    The domain to which this boundary is attached.

Examples
--------
>>> import anuga
>>> domain = anuga.rectangular_cross_domain(10, 10)
>>> Br = anuga.Reflective_boundary(domain)
>>> domain.set_boundary({'left': Br, 'right': Br, 'top': Br, 'bottom': Br})

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Dirichlet_boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 200)]
signature: class Dirichlet_boundary(Boundary):

Dirichlet boundary returns constant values for the
conserved quantities

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.Time_boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 302)]
signature: class Time_boundary(Boundary):

Time dependent boundary returns values for the
conserved quantities as a function of time.
Must specify domain to get access to model time and a function of t
which must return conserved quantities as a function time.

Example:
  B = Time_boundary(domain,
                    function=lambda t: [(60<t<3660)*2, 0, 0])

  This will produce a boundary condition with is a 2m high square wave
  starting 60 seconds into the simulation and lasting one hour.
  Momentum applied will be 0 at all times.

[docstring: anuga.shallow_water.boundaries.Transmissive_n_momentum_zero_t_momentum_set_stage_boundary (anuga/shallow_water/boundaries.py, line 337)]
signature: class Transmissive_n_momentum_zero_t_momentum_set_stage_boundary(Boundary):

Transmissive normal momentum, zero tangential momentum, prescribed stage.

Returns the same momentum component normal to the boundary as the
neighbour volume edge.  The tangential momentum component is zeroed.
Stage is set by a caller-supplied function of time. Where the set stage
leaves the edge shallower than the interior, the normal momentum is
scaled by the depth ratio, so the boundary carries the interior velocity.

Parameters
----------
domain : anuga.Domain
    The domain to which this boundary is attached.
function : callable
    A function ``f(t)`` returning the stage at time *t*.
default_boundary : float, optional
    Stage value returned when model time exceeds the range of
    *function*.  Default is ``0.0``.

Examples
--------
>>> import anuga
>>> domain = anuga.rectangular_cross_domain(10, 10)
>>> BC = anuga.Transmissive_n_momentum_zero_t_momentum_set_stage_boundary(
...     domain, lambda t: 0.5)
>>> domain.set_boundary({'left': BC, 'right': BC, 'top': BC, 'bottom': BC})

[docstring: anuga.shallow_water.boundaries.Flather_external_stage_zero_velocity_boundary (anuga/shallow_water/boundaries.py, line 1219)]
signature: class Flather_external_stage_zero_velocity_boundary(Boundary):

Weakly-reflecting open boundary using a Flather-type characteristic approach.

Sets the exterior stage via a function of time and assumes zero exterior
velocity.  Interior values are taken from the domain.  The boundary
conserved quantities are then computed from characteristic-like variables,
making this boundary weakly reflecting — outgoing waves leave with minimal
spurious reflection while incoming wave forcing is prescribed.

The approach is similar (but not identical) to that described on page 239
of:

.. code-block:: bibtex

    @Article{blayo05,
      title   = {Revisiting open boundary conditions from the point of
                 view of characteristic variables},
      author  = {Blayo, E. and Debreu, L.},
      journal = {Ocean Modelling},
      year    = {2005},
      volume  = {9},
      pages   = {231--252},
    }

Algorithm
---------
1. The exterior stage is set from *function(t)*; exterior velocity is zero;
   interior stage and velocity are taken from the domain edge values.
2. Characteristic-like variables are computed depending on whether flow is
   incoming or outgoing (see Blayo & Debreu 2005).
3. The boundary conserved quantities (stage, x-momentum, y-momentum) are
   recovered from these characteristic variables.

Parameters
----------
domain : anuga.Domain
    The domain to which this boundary is attached.
function : callable
    A function ``f(t)`` returning the exterior stage at model time *t*.
    Typically a :func:`~anuga.file_function` time series.
default_boundary : float, optional
    Stage value returned when model time exceeds the range of *function*
    (e.g. when a file-function time series ends).  ``0.0`` corresponds to
    ambient sea level / no wave forcing.  Default ``0.0``.

Examples
--------
>>> import anuga
>>> domain = anuga.rectangular_cross_domain(10, 10)
>>> Bf = anuga.Flather_external_stage_zero_velocity_boundary(
...     domain, lambda t: 0.1, default_boundary=0.0)
>>> domain.set_boundary({'left': Bf, 'right': Bf, 'top': Bf, 'bottom': Bf})

[docstring: anuga.abstract_2d_finite_volumes.generic_boundary_conditions.File_boundary (anuga/abstract_2d_finite_volumes/generic_boundary_conditions.py, line 527)]
signature: class File_boundary(Boundary):

The File_boundary reads values for the conserved
quantities from an sww NetCDF file, and returns interpolated values
at the midpoints of each associated boundary segment.
Time dependency is interpolated linearly.

Assumes that file contains a time series and possibly
also spatial info. See docstring for File_function in util.py
for details about admissible file formats

File boundary must read and interpolate from *smoothed* version
as stored in sww and cannot work with the discontinuous triangles.

Example:
Bf = File_boundary('source_file.sww', domain)


Note that the resulting solution history is not exactly the same as if
the models were coupled as there is no feedback into the source model.

Optional keyword argument default_boundary must be either None or
an instance of class descending from class Boundary.
This will be used in case model time exceeds that available in the
underlying data.

[docstring: anuga.shallow_water.boundaries.Field_boundary (anuga/shallow_water/boundaries.py, line 1094)]
signature: class Field_boundary(Boundary):

Boundary condition driven by an SWW field file with optional stage offset.

Reads stage, x-momentum and y-momentum time series from an SWW file and
applies them as a boundary condition, linearly interpolating in time.
An optional *mean_stage* offset can be added to the stage values, which
avoids regenerating the SWW file when running at different tide levels.

This is a thin wrapper around :class:`File_boundary`; the only difference
is the *mean_stage* offset capability.

Parameters
----------
filename : str
    Path to the SWW file containing stage and momentum time series.
domain : anuga.Domain
    The domain to which this boundary is attached.
mean_stage : float, optional
    Constant offset added to the stage read from the file.  Useful for
    running at different tidal datums without recreating the SWW file.
    Default ``0.0``.
time_thinning : int, optional
    Read every *time_thinning*-th time step from the file.  Larger values
    speed up model setup at the cost of temporal resolution.  Default
    ``1`` (all steps).
time_limit : float or None, optional
    Stop reading the file after this time (seconds).  ``None`` means
    read to the end.
boundary_polygon : list or None, optional
    Clip the SWW points to this polygon.  ``None`` means use all points.
default_boundary : float or None, optional
    Stage returned when model time exceeds the file's time range.
    ``None`` raises an exception on out-of-range.
use_cache : bool, optional
    Cache the interpolated field function.  Default ``False``.
verbose : bool, optional
    Emit progress messages.  Default ``False``.

Examples
--------
>>> import anuga
>>> domain = anuga.rectangular_cross_domain(10, 10)
>>> Bf = anuga.Field_boundary('boundary.sww', domain, mean_stage=0.5)
>>> domain.set_boundary({'left': Bf, 'right': Bf, 'top': Bf, 'bottom': Bf})

[docstring: anuga.shallow_water.boundaries.Absorbing_wave_boundary (anuga/shallow_water/boundaries.py, line 1478)]
signature: class Absorbing_wave_boundary(Boundary):

Active-absorption open boundary with prescribed incoming wave.

Simultaneously prescribes an incoming wave and absorbs outgoing
(reflected) waves by setting the ghost-cell stage to::

    stage_ghost = 2 * wave(t) - stage_interior

so that the boundary face always sees exactly ``wave(t)`` regardless
of what is propagating back from inside the domain.  The ghost normal
momentum is set to ``ghost_depth × interior_velocity`` (velocity-
preserving transmissive): this keeps the ghost velocity bounded when
ghost depth is small (e.g. after bed-clamping) and gives the correct
incoming-wave energy flux.  Zero ghost momentum would halve the
incoming wave amplitude.  Tangential momentum is zeroed.  When the
ghost cell is dry (bed-clamped to zero depth), both momentum components
are set to zero to avoid a pathological dry-ghost state in the Riemann
solver.

This is the numerical equivalent of an *active-absorption wavemaker* used
in physical wave-tank experiments: the paddle continuously adjusts to
cancel any reflected wave arriving at the boundary while still generating
the desired incoming signal.

.. note::
    Absorption efficiency depends on the phase of the standing-wave cycle.
    At a standing-wave antinode (``u ≈ 0`` at the boundary) the net
    momentum flux is zero and energy drains slowly over multiple wave
    periods.  For highly reflective short-domain problems (e.g. the
    Okushiri benchmark) this is still preferable to a pure Flather
    condition, which can exhibit 2× stage amplification at the boundary
    gauge.

Parameters
----------
domain : anuga.Domain
    The domain to which this boundary is attached.
function : callable
    A function ``f(t)`` returning the prescribed stage at model time *t*.
    Typically a :func:`~anuga.file_function` time series.
default_boundary : float, optional
    Stage returned when model time exceeds the range of *function*.
    Defaults to ``0.0``.

Examples
--------
>>> import anuga
>>> domain = anuga.rectangular_cross_domain(10, 10)
>>> Ba = anuga.Absorbing_wave_boundary(domain, lambda t: 0.1 * (t < 5))
>>> domain.set_boundary({'left': Ba, 'right': Ba, 'top': Ba, 'bottom': Ba})

[docstring: anuga.shallow_water.boundaries.Characteristic_wave_boundary (anuga/shallow_water/boundaries.py, line 1665)]
signature: class Characteristic_wave_boundary(Boundary):

Nonlinear characteristic open boundary with prescribed incoming wave.

Prescribes the incoming Riemann invariant from a wave perturbation and
extrapolates the outgoing Riemann invariant from the interior, solving
the characteristic equations exactly (no linearisation).

The ghost state is derived from::

    c_ghost     = (v_n_int + 2*c_int - 2*c0 + 4*c_wave) / 4
    v_n_ghost   = c0 - 2*c_wave + v_n_int/2 + c_int
    h_ghost     = c_ghost**2 / g
    stage_ghost = h_ghost + bed

where *c0* = sqrt(g*h0) is the background wave speed (computed from
``background_stage`` at each cell), *c_wave* = sqrt(g*h_wave) is the
prescribed wave speed, and *v_n* is the outward-normal velocity.

The wave function returns a **perturbation** from ``background_stage``
(not an absolute stage).  This is important: the background depth h0
= ``background_stage`` − bed is used to set the incoming Riemann
invariant assuming no outgoing wave at the exterior.

Compared to :class:`Absorbing_wave_boundary`:

* Better for large-amplitude waves (η ~ h) where linearisation error
  in the Flather form is significant.
* The face stage is not guaranteed to equal wave(t) exactly; the
  characteristic condition controls energy transport rather than
  stage directly.
* For small-amplitude waves (η ≪ h) both classes give similar results.

Parameters
----------
domain : anuga.Domain
    The domain to which this boundary is attached.
function : callable
    ``f(t)`` returning the stage *perturbation* at time *t*.
background_stage : float, optional
    Still-water stage around which the perturbation is measured.
    Defaults to ``0.0`` (sea level).
default_boundary : float, optional
    Perturbation returned when model time is out of range.  Default ``0.0``.



.. _api_operators:

Operators
---------

Operators modify domain quantities each timestep (rainfall/extraction, inlets,
culverts, setting quantities, viscosity). See
:doc:`../setup_anuga_script/operators` for categories and usage; the full API of
each is below.

.. currentmodule:: anuga

[code block removed]
[docstring: anuga.parallel.parallel_operator_factory.Inlet_operator (anuga/parallel/parallel_operator_factory.py, line 46)]
signature: def Inlet_operator(domain, region, Q, velocity=None, zero_velocity=False, default=0.0, tracer_concentrations=None, description=None, label=None, logging=False, master_proc=0, procs=None, verbose=False):

Inlet Operator - add water to a domain via an inlet.

:param domain: Specify domain
:param region: Apply Inlet flow over a region (which can be a Region, Polygon or line)
:param Q: function(t) or scalar discharge (m^3/s)
:param velocity: Optional [u,v] to set velocity of applied discharge
:param zero_velocity: If set to True, velocity of inlet region set to 0
:param default: If outside time domain of the Q function, use this default discharge
:param tracer_concentrations: dict of tracer name -> concentration (float or
    function of t) of the water the inlet adds; see Inlet_operator
:param description: Describe the Inlet_operator
:param label: Give Inlet_operator a label (name)
:param verbose: Provide verbose output



Example:

>>> inflow_region  = anuga.Region(domain, center=[0.0,0.0], radius=1.0)
>>> inflow = anuga.Inlet_operator(domain, inflow_region, Q = lambda t : 1 + 0.5*math.sin(t/60))

[docstring: anuga.operators.set_quantity_operator.Set_quantity_operator (anuga/operators/set_quantity_operator.py, line 21)]
signature: class Set_quantity_operator(Operator, Set_quantity):

Set the elevation in a region (careful to maintain continuitiy of elevation)

indices: None == all triangles, Empty list [] no triangles

elevation can be a function of time.

[docstring: anuga.operators.set_stage_operator.Set_stage_operator (anuga/operators/set_stage_operator.py, line 24)]
signature: class Set_stage_operator(Operator, Set_stage):

Set the stage over a region, enforcing stage >= elevation.

[code block removed]
[docstring: anuga.structures.boyd_box_operator.Boyd_box_operator (anuga/structures/boyd_box_operator.py, line 11)]
signature: class Boyd_box_operator(anuga.Structure_operator):

Culvert flow - transfer water from one rectangular box to another.
Sets up the geometry of problem

This is the base class for culverts. Inherit from this class (and overwrite
compute_discharge method for specific subclasses)

Input: minimum arguments
     domain,
     losses (scalar, list or dictionary of losses),
     width  (= height if height not given)

[docstring: anuga.structures.boyd_pipe_operator.Boyd_pipe_operator (anuga/structures/boyd_pipe_operator.py, line 64)]
signature: class Boyd_pipe_operator(anuga.Structure_operator):

Culvert flow - transfer water from one location to another via a circular pipe culvert.
Sets up the geometry of problem

This is the base class for culverts. Inherit from this class (and overwrite
compute_discharge method for specific subclasses)

Input: Two points, pipe_size (diameter),
mannings_rougness,

[docstring: anuga.structures.weir_orifice_trapezoid_operator.Weir_orifice_trapezoid_operator (anuga/structures/weir_orifice_trapezoid_operator.py, line 11)]
signature: class Weir_orifice_trapezoid_operator(anuga.Structure_operator):

Culvert flow - transfer water from one trapezoidal section to another.
Sets up the geometry of problem

This is the base class for culverts. Inherit from this class (and overwrite
compute_discharge method for specific subclasses)

Input: minimum arguments
     domain,
     losses (scalar, list or dictionary of losses),
     width  (= height if height not given)

[docstring: anuga.structures.internal_boundary_operator.Internal_boundary_operator (anuga/structures/internal_boundary_operator.py, line 15)]
signature: class Internal_boundary_operator(anuga.Structure_operator):

Internal boundary operator driven by a user-supplied discharge function.

The ``internal_boundary_function`` must accept 2 input arguments ``(hw, tw)``
and return ``Q``:

- ``hw`` is the stage (or energy) at ``enquiry_point[0]``
- ``tw`` is the stage (or energy) at ``enquiry_point[1]``
- if flow is from ``hw`` to ``tw``, ``Q`` should be positive, otherwise
  negative

::

    [code block removed]

``smoothing_timescale > 0`` can be used to make ``Q`` vary more slowly.

[docstring: anuga.operators.kinematic_viscosity_operator.Kinematic_viscosity_operator (anuga/operators/kinematic_viscosity_operator.py, line 18)]
signature: class Kinematic_viscosity_operator(Operator):

Class for setting up structures and matrices for kinematic viscosity differential
operator using centroid values.


As an anuga operator, when the __call__ method is called one step of the parabolic
step is applied. In particular the x and y velocities are updated using

du/dt = div( d grad u )
dv/dt = div( d grad v )

where d is the diffusivity: the water depth h by default
(diffusivity='height'), or a constant or quantity given by the
diffusivity argument. The velocities, not the momenta, are diffused, so
where the depth varies this form does not conserve momentum.

With form='momentum' the operator solves the momentum-conserving form

d(hu)/dt = div( nu h grad u )
d(hv)/dt = div( nu h grad v )

where nu is the eddy viscosity given by the diffusivity argument (a
number, a Quantity or a quantity name, not 'height'). An edge between a
wet and a dry cell carries no stress, so total momentum changes only
through the domain boundary. In either form a Reflective boundary is a
free-slip wall and carries no stress either; other boundaries prescribe
the velocity at the edge.

Either form is solved implicitly, one step per call:

A_i m_i u_i - dt sum_edges a_e (u_j - u_i) l_e / d_e = A_i m_i u_i^old

with A_i the triangle area, m_i = 1 (velocity form) or h_i (momentum
form), a_e the mean of the diffusivity (or of nu h) across the edge, l_e
its length and d_e the distance between the centroids. The matrix is
symmetric and positive definite. Each momentum then changes by
h (u - u^old).

With scheme='explicit' (form='momentum' and a constant nu only) the
momentum form is instead advanced by forward Euler, with the edge depth
taken as the harmonic mean 2 h_i h_j / (h_i + h_j). There is no linear
solve: one pass over the edges, which runs on the GPU in unified mode.
The step is stable while 2 nu dt sum_e (l_e / d_e) / A_i <= 1 for every
cell; the operator splits a longer timestep into equal sub-steps that
meet it. At the timesteps the flow solver takes nu dt / dx^2 is usually
far below this, so one step is enough.

For a physical eddy viscosity use form='momentum', scheme='explicit'
with nu in m^2/s: it is the form the depth-averaged equations give,
conserves momentum, and runs on the GPU. The velocity form, the
default, is a smoother: it diffuses velocity rather than momentum,
which creates momentum where the depth varies. Not passing form gives
a FutureWarning, as the default may change; pass form='velocity' to
keep it.



.. _api_rainfall_data:

Rainfall data
-------------

Operators that apply rainfall from radar or design data, and the classes that read
that data. See :doc:`../setup_anuga_script/rainfall` for usage and
:doc:`../appendices/arr_design_rainfall` for getting the ARR data.

.. currentmodule:: anuga

[docstring: anuga.rain.raster_rate_operator.Raster_rate_operator (anuga/rain/raster_rate_operator.py, line 48)]
signature: class Raster_rate_operator(_Precomputed_rate_operator):

Rate_operator backed by a :class:`~anuga.rain.Raster_time_slice_data`.

The raster data is interpolated to all domain centroids once during
:meth:`__init__`; after that each call only performs an array index
lookup and, when the time slice changes, a :meth:`~Rate_operator.set_rate`
call that keeps the ``centroid_array`` rate type required by the GPU path.

Parameters
----------
domain : anuga Domain
raster_data : Raster_time_slice_data
    Object whose ``times`` (s), ``time_step`` (s), ``x``, ``y``, and
    ``data_slices`` attributes describe the gridded rain data.
    Data slices are assumed to be in *metres per time_step* (SI).
    Slice *i* covers ``times[i]`` to ``times[i] + time_step``.
time_offset : float, optional
    Offset added to ``domain.get_time()`` before looking up the raster
    time array.  Use this when raster times are absolute epoch seconds
    and the domain starts at 0.
factor : float or callable, optional
    Multiplicative factor applied to all rates (passed to Rate_operator).
polygon, region, indices, center, radius : optional
    Spatial restriction arguments passed to Rate_operator.
default_rate : float or callable(t), optional
    Rate (m/s) outside the time span of the data.  Default 0.
description, label, logging, verbose : optional

Attributes
----------
time_step : float
    Time (s) between changes of rate, ``raster_data.time_step``. Use it, or a
    whole fraction of it, as the ``yieldstep`` of
    :meth:`~anuga.Domain.evolve` to deliver the exact depth.

[docstring: anuga.rain.raster_rate_operator.ARR_rate_operator (anuga/rain/raster_rate_operator.py, line 130)]
signature: class ARR_rate_operator(_Precomputed_rate_operator):

Rate_operator driven by ARR 2016 spatial depth and temporal pattern.

The per-centroid rates for every pattern time step are precomputed
at :meth:`__init__`.  During the run only an array lookup occurs each
yield step, which keeps the GPU execution path free of file I/O.

Parameters
----------
domain : anuga Domain
depth_array : array-like, shape (n_elements,)
    Total event depth (mm) at each domain centroid.  Typically obtained
    from :meth:`~anuga.rain.Arr_grd.get_rain_at_points` called with the
    centroid longitudes and latitudes.  Values on the cells the operator
    acts on must be finite and non-negative.
pattern : Single_pattern
    Temporal rainfall pattern.  ``pattern.Tplot`` (minutes) gives the
    time axis and ``pattern.Rplot`` (mm) gives the incremental depth
    delivered in each ``Tstep``-minute interval.
factor : float or callable, optional
polygon, region, indices, center, radius : optional
    Spatial restriction arguments passed to Rate_operator.
default_rate : float or callable(t), optional
    Rate (m/s) before the pattern starts and after it ends.  Default 0.
description, label, logging, verbose : optional
ifd_duration : int, optional
    Duration (minutes) of the IFD grid behind ``depth_array``, for example
    ``grd.dur``.  A warning is given if it differs from ``pattern.Ev_dur``.

Attributes
----------
time_step : float
    Time (s) between changes of rate, ``pattern.Tstep`` in seconds. Use it, or
    a whole fraction of it, as the ``yieldstep`` of
    :meth:`~anuga.Domain.evolve` to deliver the exact depth.

Notes
-----
The rate at centroid *c* during pattern step *i* is

.. math::

    r_{c,i} = \frac{D_c \cdot R_i}{E_{\text{dep}} \cdot \Delta t \cdot 1000}
    \quad (\text{m s}^{-1})

where :math:`D_c` is ``depth_array[c]`` (mm), :math:`R_i` is
``pattern.Rplot[i]`` (mm), :math:`E_{\text{dep}}` is ``pattern.Ev_dep``
(mm), and :math:`\Delta t` is ``pattern.Tstep`` in seconds.

``pattern.Rplot`` is itself scaled by ``Ev_dep``, so ``Ev_dep`` cancels:
the depth comes from ``depth_array`` alone and any positive ``Ev_dep``
gives the same rates.

[docstring: anuga.rain.arr_ifd_rain.Arr_ifd_rain (anuga/rain/arr_ifd_rain.py, line 31)]
signature: class Arr_ifd_rain:

Scan a directory of ARR 2016 IFD zip files and expose grid data.

Parameters
----------
IFD_DIR : str
    Directory containing the zip files from the Bureau of Meteorology's
    design rainfall system, under any name. Zip files without grids in them
    are ignored.
Lat : float
    Latitude of the point of interest (degrees, negative = south).
Lon : float
    Longitude of the point of interest (degrees).
debug : int, optional
    Verbosity level (0 = quiet).

[docstring: anuga.rain.arr_ifd_rain.Arr_grd (anuga/rain/arr_ifd_rain.py, line 150)]
signature: class Arr_grd:

One ARR 2016 IFD rainfall depth grid (ASCII raster inside a zip).

Parameters
----------
Dur : str or int
    Duration label (minutes).
Frq : str or int
    AEP label, the AEP in percent times 1000. See
    :meth:`Arr_ifd_rain.open_grd`.
file_in_zip : str
    Path of the ``.asc`` file inside the zip archive.
zip_name : str
    Path to the outer zip archive.
IFD_DIR : str
    Parent directory (kept for reference).
debug : int, optional
    Verbosity level.

[docstring: anuga.rain.arr_hub_rain.Arr_hub_rain (anuga/rain/arr_hub_rain.py, line 25)]
signature: class Arr_hub_rain:

Parse metadata from an ARR 2016 hub export text file.

Parameters
----------
hub_filename : str
    Path to the ARR hub ``.txt`` export file.

Notes
-----
The areal reduction factors (``ARF_a`` to ``ARF_i``) and losses (``ARR_IL``,
``ARR_CL``) are stored as strings, as read from the file.  Nothing in ANUGA
applies them: adjust the depths passed to
:class:`~anuga.rain.ARR_rate_operator` yourself. ``ARR_IL`` and ``ARR_CL`` come
from the file's ``[LOSSES]`` section, which the hub labels as superseded where
it has newer values.

[docstring: anuga.rain.arr_hub_rain.ARR_point_rainfall_patterns (anuga/rain/arr_hub_rain.py, line 83)]
signature: class ARR_point_rainfall_patterns:

Load ARR 2016 temporal rainfall patterns from a zip archive.

Parameters
----------
pattern_zip_file : str
    Path to the zip file containing ``<Tpat_code>_AllStats.csv`` and
    ``<Tpat_code>_Increments.csv``.
Tpat_code : str
    Temporal pattern code (from :class:`Arr_hub_rain`).

[docstring: anuga.rain.arr_hub_rain.Single_pattern (anuga/rain/arr_hub_rain.py, line 121)]
signature: class Single_pattern:

One temporal rainfall pattern (hyetograph) from ARR 2016 data.

Parameters
----------
prp : ARR_point_rainfall_patterns
    Pattern data container.
index : int
    Row index in the patterns data (1–720).
Ev_dep : float
    Total event depth (mm) used to scale the pattern increments in
    ``Rplot``.  It cancels in :class:`~anuga.rain.ARR_rate_operator`, which
    takes its depths from ``depth_array``.



.. _api_logging:

Logging
-------

Configuring ANUGA's log output. See
:doc:`../setup_anuga_script/logging` for usage.

.. currentmodule:: anuga

[docstring: anuga.utilities.log.set_logfile (anuga/utilities/log.py, line 395)]
signature: def set_logfile(path, console_level=DefaultConsoleLogLevel, file_level=DefaultFileLogLevel, verbose_to_screen=False):

Enable logging to *path*, tee-ing all print() output as well.

After this call:

- *path* is truncated: each run starts a fresh log rather than
  appending to the previous run's.
- file descriptor 1 is tee'd, so print() *and* output from the C
  extensions go to both the terminal and *path*.
- log.info() writes to both terminal and file.
- log.verbose() / log.debug() write to the file only (unless
  verbose_to_screen=True).
- The previous log file (if any) is closed.

Parameters
----------
path : str
    File path for the log file.
console_level : int
    Logging level for console output (default INFO).
    log.verbose() and log.debug() are below this threshold and go
    to the file only.
file_level : int
    Logging level for file output (default DEBUG — everything).
verbose_to_screen : bool
    If True, lower the console threshold to DEBUG so that
    log.verbose() output also appears on the terminal.  Useful
    when debugging without needing a clean screen.

[docstring: anuga.utilities.log.TeeStream (anuga/utilities/log.py, line 47)]
signature: class TeeStream:

Tee sys.stdout to a file: every write goes to both terminal and file.

Usage:
    sys.stdout = TeeStream('run.log')
    # From now on, print() and sys.stdout.write() go to both places.
    sys.stdout.close()   # when done (optional)

[docstring: anuga.utilities.log.file_only (anuga/utilities/log.py, line 327)]
signature: def file_only():

Context manager: send all print() output to the log file only.

Terminal output is suppressed for the duration of the block.
Requires set_logfile() to have been called first; if no logfile
is active, output is suppressed entirely.

Typical use — capture verbose internal output without cluttering
the terminal::

    with log.file_only():
        anuga.create_pmesh_from_regions(..., verbose=True, ...)

[docstring: anuga.utilities.log.verbose (anuga/utilities/log.py, line 593)]
signature: def verbose(msg=''):

Log a verbose/internal message — goes to file only (not screen).

Use this instead of print() inside ANUGA code that has a verbose flag.
Output appears on screen only when set_logfile(..., verbose_to_screen=True).

[docstring: anuga.utilities.log.info (anuga/utilities/log.py, line 605)]
signature: def info(msg=''):

Log an INFO-level message (terminal and file).

[docstring: anuga.utilities.log.warning (anuga/utilities/log.py, line 609)]
signature: def warning(msg=''):

Log a WARNING-level message (terminal and file).

[docstring: anuga.utilities.log.debug (anuga/utilities/log.py, line 601)]
signature: def debug(msg=''):

Log a DEBUG-level message (file only by default).

[docstring: anuga.utilities.log.critical (anuga/utilities/log.py, line 617)]
signature: def critical(msg=''):

Log a CRITICAL-level message (terminal and file).



File format reference
---------------------

Reference documentation for all file formats read and written by ANUGA —
SWW, STS, TMS, mesh files (TSH/MSH), DEM formats, and point data.

.. toctree::
   :hidden:

   file_formats

:doc:`File format reference <file_formats>`


Validation test suite
---------------------

Description of the validation tests in ``validation_tests/``, how to run
them, and what physical benchmarks they cover.

.. toctree::
   :hidden:

   validation

:doc:`Validation test suite <validation>`
