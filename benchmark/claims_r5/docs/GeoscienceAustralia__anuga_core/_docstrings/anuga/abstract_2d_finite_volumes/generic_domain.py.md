# Docstrings from anuga/abstract_2d_finite_volumes/generic_domain.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.abstract_2d_finite_volumes.generic_domain (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1)]
signature: module anuga.abstract_2d_finite_volumes.generic_domain

Class Domain - 2D triangular domains for finite-volume computations of
conservation laws.

This is the base class for various domain models, such as: the Advection
implementation is a simple algorithm, mainly for testing purposes, and
the standard Shallow Water Wave domain (simply known as Domain) is the
standard for realistic simulation.


Copyright 2004
Ole Nielsen, Stephen Roberts, Duncan Gray
Geoscience Australia

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain (anuga/abstract_2d_finite_volumes/generic_domain.py, line 59)]
signature: class Generic_Domain:

Generic computational Domain constructor.
    

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.__init__ (anuga/abstract_2d_finite_volumes/generic_domain.py, line 71)]
signature: def __init__(self, source=None, triangles=None, boundary=None, conserved_quantities=None, evolved_quantities=None, other_quantities=None, tagged_elements=None, geo_reference=None, use_inscribed_circle=False, mesh_filename=None, use_cache=False, verbose=False, full_send_dict=None, ghost_recv_dict=None, starttime=0.0, processor=0, numproc=1, number_of_full_nodes=None, number_of_full_triangles=None, ghost_layer_width=2):

Instantiate a generic computational Domain.

This initializes a computational domain for finite volume simulations,
setting up the mesh, quantities, and simulation parameters.

Parameters
----------
source : str or Mesh or array-like, optional
    Either a mesh filename, a Mesh object, or coordinates of mesh vertices.
    If a filename is provided, values specified for `triangles` will be
    overridden. Default is None.
triangles : array-like, optional
    Mesh connectivity array. See mesh.py for more information.
    Default is None.
boundary : dict, optional
    Boundary information. See mesh.py for more information.
    Default is None.
conserved_quantities : list of str, optional
    List of quantity names entering the conservation equations.
    Default is None.
evolved_quantities : list of str, optional
    List of all quantities that evolve during simulation.
    Default is None.
other_quantities : list of str, optional
    List of other quantity names that do not enter conservation equations.
    Default is None.
tagged_elements : dict, optional
    Dictionary mapping tags to element indices.
    Default is None.
geo_reference : GeoReference, optional
    Georeferencing information for the mesh.
    Default is None.
use_inscribed_circle : bool, optional
    Whether to use inscribed circle for mesh calculations.
    Default is False.
mesh_filename : str, optional
    Path to mesh file. Overrides source if provided.
    Default is None.
use_cache : bool, optional
    Whether to use cached mesh data.
    Default is False.
verbose : bool, optional
    Enable verbose logging output.
    Default is False.
full_send_dict : dict, optional
    Dictionary of ghost cell communication buffers for sending.
    Default is None.
ghost_recv_dict : dict, optional
    Dictionary of ghost cell communication buffers for receiving.
    Default is None.
starttime : float, optional
    Physical start time for the simulation.
    Default is 0.0.
processor : int, optional
    Processor rank in parallel computation.
    Default is 0.
numproc : int, optional
    Total number of processors in parallel computation.
    Default is 1.
number_of_full_nodes : int, optional
    Number of non-ghost nodes. Currently unused (set to None internally).
    Default is None.
number_of_full_triangles : int, optional
    Number of non-ghost triangles. Currently unused (set to None internally).
    Default is None.
ghost_layer_width : int, optional
    Width of ghost cell layer in parallel computation.
    Default is 2.

Notes
-----
- Conserved quantities must be the first entries of evolved_quantities.
- The domain initializes mesh attributes, quantity objects, and
    communication buffers for parallel computation.
- Full nodes are identified as those intersecting full (non-ghost) triangles.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain._init_mesh (anuga/abstract_2d_finite_volumes/generic_domain.py, line 193)]
signature: def _init_mesh(self, source, triangles, boundary, tagged_elements, geo_reference, use_inscribed_circle, mesh_filename, use_cache, verbose):

Construct self.mesh and expose its attributes on the domain.

Returns vertex_quantity_dict (non-empty only when loading from a mesh file).

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain._init_quantities (anuga/abstract_2d_finite_volumes/generic_domain.py, line 274)]
signature: def _init_quantities(self, conserved_quantities, evolved_quantities, other_quantities, verbose):

Set up quantity name lists, build Quantity instances, and initialise operator lists.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain._init_parallel (anuga/abstract_2d_finite_volumes/generic_domain.py, line 301)]
signature: def _init_parallel(self, full_send_dict, ghost_recv_dict, processor, numproc, ghost_layer_width, verbose):

Set up parallel communication buffers, ghost/full flags, and processor attributes.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain._init_timestepping (anuga/abstract_2d_finite_volumes/generic_domain.py, line 354)]
signature: def _init_timestepping(self, starttime, verbose):

Set up timestepping parameters, algorithm flags, and work arrays.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_epsg (anuga/abstract_2d_finite_volumes/generic_domain.py, line 518)]
signature: def get_epsg(self):

Return the EPSG code of the domain's coordinate reference system.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_epsg (anuga/abstract_2d_finite_volumes/generic_domain.py, line 522)]
signature: def set_epsg(self, epsg):

Set the EPSG code of the domain's coordinate reference system.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.reorder (anuga/abstract_2d_finite_volumes/generic_domain.py, line 532)]
signature: def reorder(self, new_order):

Reorder triangles by permutation new_order.

new_order[i] is the old triangle index that moves to position i.
Reorders mesh geometry and centroid_values for all quantities.

Intended use: sequential domain (numprocs=1), called after
distribute() and before create_riverwalls() / operator setup so
those indices are built on top of the reordered mesh.

WARNING: any triangle indices held outside the domain (e.g. gauge
point lookups, user numpy arrays keyed by triangle id) are
invalidated by this call.  Always call reorder_domain() before
computing or storing any triangle indices.

For parallel domains (numprocs > 1) distribute() already reorders
the mesh; this method updates tri_l2g and the ghost communication
dicts if they are present so that a post-distribute reorder is
technically possible, but is not normally needed.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_conserved_quantities (anuga/abstract_2d_finite_volumes/generic_domain.py, line 644)]
signature: def get_conserved_quantities(self, vol_id, vertex=None, edge=None):

Get conserved quantities at volume vol_id.

If vertex is specified use it as index for vertex values
If edge is specified use it as index for edge values
If neither are specified use centroid values
If both are specified an exeception is raised

Return value: Vector of length == number_of_conserved quantities

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_evolved_quantities (anuga/abstract_2d_finite_volumes/generic_domain.py, line 675)]
signature: def get_evolved_quantities(self, vol_id, vertex=None, edge=None):

Get evolved quantities at volume vol_id.

If vertex is specified use it as index for vertex values
If edge is specified use it as index for edge values
If neither are specified use centroid values
If both are specified an exeception is raised

Return value: Vector of length == number_of_conserved quantities

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_CFL (anuga/abstract_2d_finite_volumes/generic_domain.py, line 706)]
signature: def get_CFL(self):

get CFL

.. deprecated::
    Use :meth:`get_cfl` instead.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_cfl (anuga/abstract_2d_finite_volumes/generic_domain.py, line 717)]
signature: def get_cfl(self):

get CFL
        

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_CFL (anuga/abstract_2d_finite_volumes/generic_domain.py, line 723)]
signature: def set_CFL(self, cfl=1.0):

Set CFL parameter, warn if greater than 2.0

.. deprecated::
    Use :meth:`set_cfl` instead.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_cfl (anuga/abstract_2d_finite_volumes/generic_domain.py, line 739)]
signature: def set_cfl(self, cfl=1.0):

Set CFL parameter, warn if greater than 2.0
        

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_relative_time (anuga/abstract_2d_finite_volumes/generic_domain.py, line 749)]
signature: def set_relative_time(self, time=0.0):

Set internal relative time

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_relative_time (anuga/abstract_2d_finite_volumes/generic_domain.py, line 755)]
signature: def get_relative_time(self):

Set internal relative time

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_time (anuga/abstract_2d_finite_volumes/generic_domain.py, line 761)]
signature: def set_time(self, time=0.0):

Set the model time (seconds).

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_time (anuga/abstract_2d_finite_volumes/generic_domain.py, line 767)]
signature: def get_time(self):

Get the absolute model time (seconds).

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_zone (anuga/abstract_2d_finite_volumes/generic_domain.py, line 773)]
signature: def set_zone(self, zone):

Set zone for domain.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_zone (anuga/abstract_2d_finite_volumes/generic_domain.py, line 778)]
signature: def get_zone(self):

get zone for domain Geo_reference

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_datetime (anuga/abstract_2d_finite_volumes/generic_domain.py, line 798)]
signature: def get_datetime(self):

Return date time of current modeltime.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_timestep (anuga/abstract_2d_finite_volumes/generic_domain.py, line 807)]
signature: def get_timestep(self):

get current timestep (seconds).

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_beta (anuga/abstract_2d_finite_volumes/generic_domain.py, line 812)]
signature: def set_beta(self, beta):

Set default beta for limiting.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_beta (anuga/abstract_2d_finite_volumes/generic_domain.py, line 820)]
signature: def get_beta(self):

Get default beta for limiting.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_centroid_transmissive_bc (anuga/abstract_2d_finite_volumes/generic_domain.py, line 825)]
signature: def set_centroid_transmissive_bc(self, flag):

Set behaviour of the transmissive boundary condition, namely
calculate the BC using the centroid value of neighbouring cell
or the calculated edge value.

Centroid value is safer.

Some of the limiters (extrapolate_second_order_and_limit_by_edge)
don't limit boundary edge values (so that linear functions are reconstructed),

In this case it is possible for a run away inflow to occur at a transmissive
boundary. In this case set centroid_transmissive_bc to True

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_centroid_transmissive_bc (anuga/abstract_2d_finite_volumes/generic_domain.py, line 840)]
signature: def get_centroid_transmissive_bc(self):

Get value of centroid_transmissive_bc flag.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_evolve_max_timestep (anuga/abstract_2d_finite_volumes/generic_domain.py, line 845)]
signature: def set_evolve_max_timestep(self, max_timestep):

Set default max_timestep for evolving.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_evolve_max_timestep (anuga/abstract_2d_finite_volumes/generic_domain.py, line 853)]
signature: def get_evolve_max_timestep(self):

Set default max_timestep for evolving.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_evolve_min_timestep (anuga/abstract_2d_finite_volumes/generic_domain.py, line 858)]
signature: def set_evolve_min_timestep(self, min_timestep):

Set default min_timestep for evolving.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_evolve_min_timestep (anuga/abstract_2d_finite_volumes/generic_domain.py, line 863)]
signature: def get_evolve_min_timestep(self):

Set default max_timestep for evolving.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_default_order (anuga/abstract_2d_finite_volumes/generic_domain.py, line 868)]
signature: def set_default_order(self, n):

Set default (spatial) order to either 1 or 2.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_using_discontinuous_elevation (anuga/abstract_2d_finite_volumes/generic_domain.py, line 877)]
signature: def set_using_discontinuous_elevation(self, flag=False):

Set flag to show whether compute flux algorithm
is allowing discontinuous elevation.

default is False

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_using_discontinuous_elevation (anuga/abstract_2d_finite_volumes/generic_domain.py, line 892)]
signature: def get_using_discontinuous_elevation(self):

Return boolean indicating whether algorithm is using dicontinuous elevation

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_multiprocessor_mode (anuga/abstract_2d_finite_volumes/generic_domain.py, line 899)]
signature: def set_multiprocessor_mode(self, multiprocessor_mode=0):

Set multiprocessor mode

1. openmp (in development)
2. cuda (in development)

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_multiprocessor_mode (anuga/abstract_2d_finite_volumes/generic_domain.py, line 912)]
signature: def get_multiprocessor_mode(self):

Get multiprocessor mode

1. openmp (in development)
2. cuda (in development)

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_using_centroid_averaging (anuga/abstract_2d_finite_volumes/generic_domain.py, line 921)]
signature: def set_using_centroid_averaging(self, flag=True):

Set flag to use centroid averaging in output
of smoothed vertex values. This is good to ensure
that vertex stage >= vertex elevation. But can be
less accurate than vertex averaging.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_quantity_vertices_dict (anuga/abstract_2d_finite_volumes/generic_domain.py, line 940)]
signature: def set_quantity_vertices_dict(self, quantity_dict):

Set values for named quantities.
Supplied dictionary contains name/value pairs:

name:  Name of quantity
value: Compatible list, numeric array, const or function (see below)

The values will be stored in elements following their internal ordering.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_quantity (anuga/abstract_2d_finite_volumes/generic_domain.py, line 955)]
signature: def set_quantity(self, name, *args, **kwargs):

Set values for named quantity

One keyword argument is documented here:
expression = None, # Arbitrary expression

expression:
  Arbitrary expression involving quantity names

See Quantity.set_values for further documentation.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.add_quantity (anuga/abstract_2d_finite_volumes/generic_domain.py, line 979)]
signature: def add_quantity(self, name, *args, **kwargs):

Add values to a named quantity

E.g add_quantity('elevation', X)

Option are the same as in set_quantity.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.minimum_quantity (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1003)]
signature: def minimum_quantity(self, name, *args, **kwargs):

min of values to a named quantity

E.g minimum_quantity('elevation', X)

Option are the same as in set_quantity.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.maximum_quantity (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1027)]
signature: def maximum_quantity(self, name, *args, **kwargs):

max of values to a named quantity

E.g maximum_quantity('elevation', X)

Option are the same as in set_quantity.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_quantity_names (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1051)]
signature: def get_quantity_names(self):

Get a list of all the quantity names that this domain is aware of.
Any value in the result should be a valid input to get_quantity.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.get_quantity (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1058)]
signature: def get_quantity(self, name, location='vertices', indices=None):

Get pointer to quantity object.

name: Name of quantity

See methods inside the quantity object for more options

FIXME: clean input args

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.create_quantity_from_expression (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1072)]
signature: def create_quantity_from_expression(self, expression):

Create new quantity from other quantities using arbitrary expression.

Combine existing quantities in domain using expression and return
result as a new quantity.

Note, the new quantity could e.g. be used in set_quantity

Valid expressions are limited to operators defined in class Quantity

Examples creating derived quantities:
    Depth = domain.create_quantity_from_expression('stage-elevation')
    exp = '(xmomentum*xmomentum + ymomentum*ymomentum)**0.5'
    Absolute_momentum = domain.create_quantity_from_expression(exp)

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_boundary (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1093)]
signature: def set_boundary(self, boundary_map):

Associate boundary objects with tagged boundary segments.

Input: boundary_map is a dictionary of boundary objects keyed
by symbolic tags to matched against tags in the internal dictionary
self.boundary.

As result one pointer to a boundary object is stored for each vertex
in the list self.boundary_objects.
More entries may point to the same boundary object

Schematically the mapping is from two dictionaries to one list
where the index is used as pointer to the boundary_values arrays
within each quantity.

self.boundary:          (vol_id, edge_id): tag
boundary_map (input):   tag: boundary_object
----------------------------------------------
self.boundary_objects:  ((vol_id, edge_id), boundary_object)

Pre-condition:
  self.boundary has been built.

Post-condition:
  self.boundary_objects is built

If a tag from the domain doesn't appear in the input dictionary an
exception is raised.
However, if a tag is not used to the domain, no error is thrown.
FIXME: This would lead to implementation of a default boundary condition

Note: If a segment is listed in the boundary dictionary and if it is
not None, it *will* become a boundary - even if there is a neighbouring
triangle.  This would be the case for internal boundaries.

Boundary objects that are None will be skipped.

If a boundary_map has already been set (i.e. set_boundary has been
called before), the old boundary map will be updated with new values.
The new map need not define all boundary tags, and can thus change only
those that are needed.

FIXME: If set_boundary is called multiple times and if Boundary
object is changed into None, the neighbour structure will not be
restored!!!

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_tag_region (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1231)]
signature: def set_tag_region(self, *args, **kwargs):

Set quantities based on a regional tag.

It is most often called with the following parameters;
(self, tag, quantity, X, location='vertices')
tag:      the name of the regional tag used to specify the region
quantity: Name of quantity to change
X:        const or function - how the quantity is changed
location: Where values are to be stored.
    Permissible options are: vertices, centroid and unique vertices

A callable region class or a list of callable region classes
can also be passed into this function.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_quantities_to_be_monitored (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1264)]
signature: def set_quantities_to_be_monitored(self, q, polygon=None, time_interval=None):

Specify which quantities will be monitored for extrema.

q must be either:
  - the name of a quantity or derived quantity such as 'stage-elevation'
  - a list of quantity names
  - None

In the two first cases, the named quantities will be monitored at
each internal timestep

If q is None, monitoring will be switched off altogether.

polygon (if specified) will only monitor triangles inside polygon.
If omitted all triangles will be included.

time_interval, if specified, will restrict monitoring to time steps in
that interval. If omitted all timesteps will be included.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.timestepping_statistics (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1370)]
signature: def timestepping_statistics(self, track_speeds=False, triangle_id=None, relative_time=False, time_unit='sec', datetime=False):

Return string with time stepping statistics

Optional boolean keyword track_speeds decides whether to report
location of smallest timestep as well as a histogram and percentile
report.

Optional keyword triangle_id can be used to specify a particular
triangle rather than the one with the largest speed.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.boundary_statistics (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1570)]
signature: def boundary_statistics(self, quantities=None, tags=None):

Output statistics about boundary forcing at each timestep

Input:
  quantities: either None, a string or a list of strings naming the
              quantities to be reported
  tags:       either None, a string or a list of strings naming the
              tags to be reported

Example output:
Tag 'wall':
    stage in [2, 5.5]
    xmomentum in []
    ymomentum in []
Tag 'ocean'

If quantities are specified only report on those. Otherwise take all
conserved quantities.
If tags are specified only report on those, otherwise take all tags.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.update_extrema (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1643)]
signature: def update_extrema(self):

Update extrema if requested by set_quantities_to_be_monitored.
This data is used for reporting e.g. by running
print domain.quantity_statistics()
and may also stored in output files (see data_manager in shallow_water)

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.quantity_statistics (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1693)]
signature: def quantity_statistics(self, precision='%.4f'):

Return string with statistics about quantities for
printing or logging

Quantities reported are specified through method

   set_quantities_to_be_monitored

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_name (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1766)]
signature: def set_name(self, name=None, timestamp=False):

Assign a name to this simulation.

This will be used to identify the output sww file.
Without parameters the name will be derived from the script file,
ie run_simulation.py -> output_run_simulation.sww

:param str name: name of simulation,
    and in particular the base name of the sww output file
:param bool timestamp: add a timestamp to the simulation name

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.dump_triangulation (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1831)]
signature: def dump_triangulation(self, filename='domain.png'):

Get vertex coordinates, partition full and ghost triangles
based on self.tri_full_flag

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.evolve (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1877)]
signature: def evolve(self, yieldstep=None, finaltime=None, duration=None, skip_initial_step=False):

Evolve model through time starting from self.starttime.

yieldstep: Interval between yields where results are stored,
           statistics written and domain inspected or
           possibly modified. If omitted the internal predefined
           max timestep is used.
           Internally, smaller timesteps may be taken.

duration: Duration of simulation

finaltime: Time where simulation should end. This is currently
relative time.  So it's the same as duration.

If both duration and finaltime are given an exception is thrown.

skip_initial_step: Boolean flag that decides whether the first
yield step is skipped or not. This is useful for example to avoid
duplicate steps when multiple evolve processes are dove tailed.

Evolve is implemented as a generator and is to be called as such, e.g.

for t in domain.evolve(yieldstep, finaltime):
    <Do something with domain and t>

All times are given in seconds

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain._evolve_base (anuga/abstract_2d_finite_volumes/generic_domain.py, line 1919)]
signature: def _evolve_base(self, yieldstep=None, finaltime=None, duration=None, skip_initial_step=False):

Evolve model through time starting from self.starttime.

yieldstep: Interval between yields where results are stored,
           statistics written and domain inspected or
           possibly modified. If omitted the internal predefined
           max timestep is used.
           Internally, smaller timesteps may be taken.

duration: Duration of simulation

finaltime: Time where simulation should end. This is currently
relative time.  So it's the same as duration.

If both duration and finaltime are given an exception is thrown.

skip_initial_step: Boolean flag that decides whether the first
yield step is skipped or not. This is useful for example to avoid
duplicate steps when multiple evolve processes are dove tailed.

Evolve is implemented as a generator and is to be called as such, e.g.

for t in domain.evolve(yieldstep, finaltime):
    <Do something with domain and t>

All times are given in seconds

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.evolve_one_euler_step (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2127)]
signature: def evolve_one_euler_step(self, yieldstep, finaltime):

One Euler Time Step
Q^{n+1} = E(h) Q^n

Does not assume that centroid values have been extrapolated to
vertices and edges

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.evolve_one_rk2_step (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2179)]
signature: def evolve_one_rk2_step(self, yieldstep, finaltime):

One 2nd order RK timestep
Q^{n+1} = 0.5 Q^n + 0.5 E(h)^2 Q^n

Does not assume that centroid values have been extrapolated to
vertices and edges

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.evolve_one_rk3_step (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2258)]
signature: def evolve_one_rk3_step(self, yieldstep, finaltime):

One 3rd order RK timestep
Q^(1) = 3/4 Q^n + 1/4 E(h)^2 Q^n  (at time t^n + h/2)
Q^{n+1} = 1/3 Q^n + 2/3 E(h) Q^(1) (at time t^{n+1})

Does not assume that centroid values have been extrapolated to
vertices and edges

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.evolve_one_ader2_step (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2383)]
signature: def evolve_one_ader2_step(self, yieldstep, finaltime):

One ADER-2 timestep using a local Cauchy-Kovalewski predictor.

Q^{n+1} = Q^n + dt * R(Q^{n+1/2})

Subclasses with access to the C predictor should override this.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.evolve_to_end (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2395)]
signature: def evolve_to_end(self, finaltime=1.0):

Iterate evolve all the way to the end.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.conserved_values_to_evolved_values (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2418)]
signature: def conserved_values_to_evolved_values(self, q_cons, q_evol):

Needs to be overridden by Domain subclass
        

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.update_boundary_old (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2431)]
signature: def update_boundary_old(self):

Go through list of boundary objects and update boundary values
for all conserved quantities on boundary.
It is assumed that the ordering of conserved quantities is
consistent between the domain and the boundary object, i.e.
the jth element of vector q must correspond to the jth conserved
quantity in domain.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.update_boundary_old_2 (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2467)]
signature: def update_boundary_old_2(self):

Go through list of boundary objects and update boundary values
for all conserved quantities on boundary.
It is assumed that the ordering of conserved quantities is
consistent between the domain and the boundary object, i.e.
the jth element of vector q must correspond to the jth conserved
quantity in domain.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.update_boundary (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2505)]
signature: def update_boundary(self):

Go through list of boundary objects and update boundary values
for all conserved quantities on boundary.
It is assumed that the ordering of conserved quantities is
consistent between the domain and the boundary object, i.e.
the jth element of vector q must correspond to the jth conserved
quantity in domain.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.set_fixed_flux_timestep (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2551)]
signature: def set_fixed_flux_timestep(self, flux_timestep=None):

Disable variable timestepping and manually set a fixed flux_timestep

:param flux_timestep: [float, None] Either set fixed flux_flux_timestep or
                      disable with value None

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.update_timestep (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2568)]
signature: def update_timestep(self, yieldstep, finaltime):

Calculate the next timestep to take
        

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain._time_remaining_until (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2631)]
signature: def _time_remaining_until(self, target_time):

Return non-negative relative time remaining until target_time.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain._clip_timestep_to_output_times (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2639)]
signature: def _clip_timestep_to_output_times(self, timestep, yieldstep, finaltime):

Limit timestep so evolve lands on yield/final boundaries.

A small roundoff overshoot can make ``target - relative_time`` negative
even though the evolve loop is about to yield.  Clamp those stale
deadlines to zero instead of returning a negative timestep.

Use the explicitly tracked ``relative_yieldtime`` when available.
Computing the next yield boundary with ``relative_time % yieldstep`` is
floating-point fragile and can leave a tiny remainder that drives the
maximum timestep toward zero.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain._get_max_timestep_to_output_times (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2666)]
signature: def _get_max_timestep_to_output_times(self, yieldstep, finaltime):

Return max step allowed before the next evolve output boundary.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.compute_forcing_terms (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2673)]
signature: def compute_forcing_terms(self):

If there are any forcing functions driving the system
they should be defined in Domain subclass and appended to
the list self.forcing_terms

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.update_conserved_quantities (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2685)]
signature: def update_conserved_quantities(self):

Update vectors of conserved quantities using previously
computed fluxes and specified forcing functions.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.update_ghosts (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2704)]
signature: def update_ghosts(self, quantities=None):

We must send the information from the full cells and
receive the information for the ghost cells
We have a list with ghosts expecting updates

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.update_other_quantities (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2728)]
signature: def update_other_quantities(self):

There may be a need to calculates some of the other quantities
based on the new values of conserved quantities

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.distribute_to_vertices_and_edges (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2734)]
signature: def distribute_to_vertices_and_edges(self):

Extrapolate conserved quantities from centroid to
vertices and edge-midpoints for each volume

Default implementation is straight first order,
i.e. constant values throughout each element and
no reference to non-conserved quantities.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain._prepare_yield (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2752)]
signature: def _prepare_yield(self):

Make the domain's values readable before evolve() yields.

The default extrapolates the centroid values to the vertices and
edges. A domain whose readers mostly need only the centroids may
instead mark the vertex and edge values stale, leaving the work to
:meth:`_refresh_host_values` on the first read.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain._refresh_host_values (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2762)]
signature: def _refresh_host_values(self):

Bring stale vertex and edge values up to date with the centroids.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.centroid_norm (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2767)]
signature: def centroid_norm(self, quantity, normfunc):

Calculate the norm of the centroid values of a specific quantity,
using normfunc.

normfunc should take a list to a float.

common normfuncs are provided in the module utilities.norms

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.memory_stats (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2782)]
signature: def memory_stats(self):

Return a string showing current process RSS memory usage.

Returns
-------
str
    e.g. ``'mem=342MB'`` or ``'mem=1.50GB'``.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.print_memory_stats (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2793)]
signature: def print_memory_stats(self):

Print current process RSS memory usage to stdout.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.quantity_memory_stats (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2797)]
signature: def quantity_memory_stats(self):

Return a detailed breakdown of memory used by all quantities.

Returns
-------
str
    Multi-line table showing per-quantity array allocations in kB.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.print_quantity_memory_stats (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2808)]
signature: def print_quantity_memory_stats(self):

Print a detailed breakdown of memory used by all quantities.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.domain_memory_stats (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2812)]
signature: def domain_memory_stats(self):

Return a breakdown of memory used by the domain and its quantities.

Returns
-------
str
    Multi-line table grouping numpy arrays by category plus RSS.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.print_domain_memory_stats (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2823)]
signature: def print_domain_memory_stats(self):

Print a breakdown of memory used by the domain and its quantities.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.domain_struct_stats (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2827)]
signature: def domain_struct_stats(self):

Return a breakdown of the C domain struct and GPU domain struct.

Returns
-------
str
    Multi-line diagnostic string for C/GPU struct sizes.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.print_domain_struct_stats (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2838)]
signature: def print_domain_struct_stats(self):

Print a breakdown of the C domain struct and GPU domain struct.

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.save_mesh_to_file (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2842)]
signature: def save_mesh_to_file(self, filename):

Save the mesh geometry to a TSH or MSH file.

Delegates to :meth:`Mesh.save_to_file`.  Writes vertices, triangles
(with neighbour links and region tags), and boundary segments.

Parameters
----------
filename : str
    Output path.  Must end in ``.tsh`` (ASCII) or ``.msh`` (NetCDF).

Examples
--------
>>> domain.save_mesh_to_file('my_mesh.tsh')
>>> domain.save_mesh_to_file('my_mesh.msh')

[docstring: anuga.abstract_2d_finite_volumes.generic_domain.Generic_Domain.save_mesh_to_tsh (anuga/abstract_2d_finite_volumes/generic_domain.py, line 2860)]
signature: def save_mesh_to_tsh(self, filename):

Deprecated — use :meth:`save_mesh_to_file` instead.
