.. currentmodule:: anuga

.. _rainfall-operators:

Rainfall Operators
==================

ANUGA provides several classes for applying rainfall to a simulation domain.
All rainfall operators inherit from :class:`~anuga.operators.rate_operators.Rate_operator`
and are GPU-compatible — they precompute centroid rates during initialisation so
that only a fast array lookup occurs each yield step, with no file I/O during
the evolve loop.

Simple scalar or callable rainfall
-----------------------------------

For uniform or time-varying rainfall use :class:`Rate_operator` directly:

[code block removed]


Raster time-series rainfall
-----------------------------

:class:`Raster_rate_operator` drives rainfall from a
:class:`~anuga.rain.raster_time_slice_data.Raster_time_slice_data` instance
(for example a :class:`~anuga.rain.calibrated_radar_rain.Calibrated_radar_rain`
object loaded from BoM radar NetCDF files).

During ``__init__`` the operator extracts the raster values at **all** domain
centroids for **every** time slice and stores the result as a cache array.
This precomputation means each ``__call__`` involves only an index lookup
and, when the time slice advances, a single :meth:`~Rate_operator.set_rate`
call using a ``centroid_array`` rate type, which the GPU backend handles
natively.

.. code-block:: python

   import anuga
   from anuga.rain import Calibrated_radar_rain, Raster_rate_operator

   # Load BoM radar grids covering the simulation period
   radar = Calibrated_radar_rain(
       radar_dir='/data/bom_radar',
       start_time='20230101_0600',
       final_time='20230101_1800',
   )

   domain = anuga.create_domain_from_regions(...)

   # time_offset aligns raster epoch times with domain t=0
   rain = Raster_rate_operator(domain, radar,
                               time_offset=radar.start_time)

   for t in domain.evolve(yieldstep=rain.time_step, finaltime=43200.0):
       domain.print_timestepping_statistics()


ARR 2016 design-storm rainfall
--------------------------------

The :class:`ARR_rate_operator` combines:

* **Spatial depth** — a per-centroid array of total event depths (mm) derived
  from ARR IFD grid data (:class:`Arr_grd`).
* **Temporal pattern** — a :class:`Single_pattern` from the ARR 2016 temporal
  patterns zip archive.

Like :class:`Raster_rate_operator`, all rate arrays are precomputed at
initialisation.

Loading ARR data
~~~~~~~~~~~~~~~~

**Hub file** — download from the `ARR Data Hub`_ and parse with
:class:`Arr_hub_rain` to get the temporal pattern code for your site:

.. code-block:: python

   from anuga.rain import Arr_hub_rain

   hub = Arr_hub_rain('site_hub_export.txt')
   print(hub.Tpat_code)   # e.g. 'ECsouth' for East Coast South
   print(hub.Loc_Lat, hub.Loc_Lon)

**IFD grid** — download the IFD zip files from the `ARR IFD Data Server`_
(:doc:`../appendices/arr_design_rainfall` shows how) and open the grid for a
specific duration and AEP:

.. code-block:: python

   from anuga.rain import Arr_ifd_rain

   ifd = Arr_ifd_rain('/data/arr_ifd', Lat=-33.0, Lon=151.3)
   grd = ifd.open_grd(Dur=60, aep_percent=1.0)  # 60-min, 1% AEP

   # Extract depths at domain centroid coordinates
   # (centroids are in projected metres — convert to lat/lon first)
   import anuga
   from anuga.coordinate_transforms.redfearn import epsg_to_ll

   domain = anuga.create_domain_from_regions(...)
   xy = domain.get_centroid_coordinates(absolute=True)
   lats, lons = epsg_to_ll(xy[:, 0], xy[:, 1], domain.get_epsg())
   depth_array = grd.get_rain_at_points(lons, lats)  # mm

A point outside the grid raises ``ValueError``. A point on a NODATA cell gives
NaN and a warning, and :class:`ARR_rate_operator` rejects NaN on the cells it
acts on.

**Temporal patterns** — load the patterns zip and pick one pattern:

.. code-block:: python

   from anuga.rain import ARR_point_rainfall_patterns, Single_pattern

   prp = ARR_point_rainfall_patterns('EC_Patterns.zip', hub.Tpat_code)

   # Pattern index 1–720. The depth comes from depth_array: Ev_dep only scales
   # pattern.Rplot and pattern.plot(), and has no effect on ARR_rate_operator.
   pattern = Single_pattern(prp, index=1)

Running the simulation
~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   from anuga.rain import ARR_rate_operator

   # ifd_duration warns if the IFD grid and the pattern have different durations
   rain = ARR_rate_operator(domain, depth_array, pattern, ifd_duration=grd.dur)

   finaltime = pattern.Ev_dur * 60 + 6 * 3600   # the storm, then 6 hours to drain
   for t in domain.evolve(yieldstep=rain.time_step, finaltime=finaltime):
       domain.print_timestepping_statistics()

The operator switches rate arrays only at pattern time-step boundaries
(every ``pattern.Tstep`` minutes), so the GPU execution path sees a
``centroid_array`` rate with no CPU overhead between those transitions.
Outside the pattern, before its start and after its end, the rate is
``default_rate`` (0 by default). The same applies to
:class:`Raster_rate_operator` outside the time span of its data.

A timestep that starts before a switch applies the old rate for the whole step,
so end each ``yieldstep`` on a change for an exact total depth. ``rain.time_step``
is the time between changes in seconds; use it or a whole fraction of it.
See :doc:`../appendices/arr_design_rainfall` for more on choosing it.

ANUGA does not apply the areal reduction factors or losses that
:class:`Arr_hub_rain` reads from the hub file: adjust ``depth_array`` yourself.

API summary
-----------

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


.. _ARR Data Hub: https://data.arr-software.org/
.. _ARR IFD Data Server: https://www.bom.gov.au/water/designRainfalls/revised-ifd/
