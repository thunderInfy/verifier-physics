# Docstrings from src/psyclone/gocean1p0.py (Python; signature line and docstring only, code bodies not shown)

[docstring: src.psyclone.gocean1p0 (src/psyclone/gocean1p0.py, line 1)]
signature: module src.psyclone.gocean1p0

This module implements the PSyclone GOcean 1.0 API by specialising
the required base classes for both code generation (PSy, Invokes,
Invoke, InvokeSchedule, Loop, Kern, Arguments and KernelArgument)
and parsing (Descriptor and KernelType). It adds a
GOKernelGridArgument class to capture information on kernel arguments
that supply properties of the grid (and are generated in the PSy
layer).

[docstring: src.psyclone.gocean1p0.GOPSy (src/psyclone/gocean1p0.py, line 51)]
signature: class GOPSy(PSy):

The GOcean 1.0 specific PSy class. This creates a GOcean specific
invokes object (which controls all the required invocation calls).
Also overrides the PSy gen method so that we generate GOcean-
specific PSy module code.

:param invoke_info: An object containing the required invocation                         information for code optimisation and generation.
:type invoke_info: :py:class:`psyclone.parse.FileInfo`

[docstring: src.psyclone.gocean1p0.GOInvokes (src/psyclone/gocean1p0.py, line 80)]
signature: class GOInvokes(Invokes):

The GOcean specific invokes class. This passes the GOcean specific
invoke class to the base class so it creates the one we require.

:param alg_calls: The Invoke calls discovered in the Algorithm layer.
:type alg_calls: OrderedDict of :py:class:`psyclone.parse.InvokeCall`         objects.
:param psy: the PSy object containing this GOInvokes object.
:type psy: :py:class:`psyclone.gocean1p0.GOPSy`

[docstring: src.psyclone.gocean1p0.GOInvoke (src/psyclone/gocean1p0.py, line 123)]
signature: class GOInvoke(Invoke):

The GOcean specific invoke class. This passes the GOcean specific
schedule class to the base class so it creates the one we require.

:param alg_invocation: Node in the AST describing the invoke call.
:type alg_invocation: :py:class:`psyclone.parse.InvokeCall`
:param int idx: The position of the invoke in the list of invokes         contained in the Algorithm.
:param invokes: the Invokes object containing this GOInvoke         object.
:type invokes: :py:class:`psyclone.gocean1p0.GOInvokes`

[docstring: src.psyclone.gocean1p0.GOInvokeSchedule (src/psyclone/gocean1p0.py, line 148)]
signature: class GOInvokeSchedule(InvokeSchedule):

The GOcean specific InvokeSchedule sub-class. We call the base class
constructor and pass it factories to create GO-specific calls to both
user-supplied kernels and built-ins.

:param symbol: RoutineSymbol representing the Invoke.
:type symbol: :py:class:`psyclone.psyir.symbols.RoutineSymbol`
:param alg_calls: optional list of KernelCalls parsed from the algorithm
                  layer.
:type alg_calls: Optional[list of
                          :py:class:`psyclone.parse.algorithm.KernelCall`]
:param parent: the parent of this node in the PSyIR.
:type parent: :py:class:`psyclone.psyir.nodes.Node`

[docstring: src.psyclone.gocean1p0.GOLoop (src/psyclone/gocean1p0.py, line 175)]
signature: class GOLoop(PSyLoop):

The GOcean specific PSyLoop class. This passes the GOcean specific
single loop information to the base class so it creates the one we
require. Adds a GOcean specific setBounds method which tells the loop
what to iterate over. Need to harmonise with the topology_name method
in the LFRic API.

:param parent: optional parent node (default None).
:param variable: the loop iteration variable.
:param loop_type: loop type - must be 'inner' or 'outer'.
:param field_name: name of the field this loop iterates on.
:param field_space: space of the field this loop iterates on.
:param iteration_space: iteration space of the loop.

:raises GenerationError: if the loop is not inserted inside a             GOInvokeSchedule region.

[docstring: src.psyclone.gocean1p0.GOLoop.create (src/psyclone/gocean1p0.py, line 228)]
signature: def create(parent: Node | None, variable: Symbol, loop_type: str, field_name: str='', field_space: str='', iteration_space: str='', index_offset: str=''):

Create a new instance of a GOLoop with the expected children to
represent the bounds given by the loop properties.

:param parent: parent node of this GOLoop.
:param variable: the loop iteration variable.
:param loop_type: loop type - must be 'inner' or 'outer'.
:param field_name: name of the field this loop iterates on.
:param field_space: space of the field this loop iterates on.
:param iteration_space: iteration space of the loop.
:param index_offset: the grid index offset used by the kernel(s)
    within this loop.

:returns: a new GOLoop node (with appropriate child nodes).
:rtype: :py:class:`psyclone.gocean1p0.GOLoop`

[docstring: src.psyclone.gocean1p0.GOLoop.field_space (src/psyclone/gocean1p0.py, line 268)]
signature: def field_space(self):

:returns: the loop's field space (e.g. CU, CV...).
:rtype: str

[docstring: src.psyclone.gocean1p0.GOLoop.field_space (src/psyclone/gocean1p0.py, line 276)]
signature: def field_space(self, my_field_space):

Sets new value for the field_space and updates the Loop bounds,
if these exist, to match the given field_space.

:param str my_field_space: new field_space value.

:raises TypeError: if the provided field_space is not a string.
:raises ValueError: if the provided field_space is not a valid GOcean                             field_space.

[docstring: src.psyclone.gocean1p0.GOLoop.iteration_space (src/psyclone/gocean1p0.py, line 306)]
signature: def iteration_space(self):

:returns: the loop's iteration space (e.g. 'go_internal_pts',                   'go_all_pts', ...).
:rtype: str

[docstring: src.psyclone.gocean1p0.GOLoop.iteration_space (src/psyclone/gocean1p0.py, line 315)]
signature: def iteration_space(self, it_space):

Sets new value for the iteration_space and updates the Loop bounds,
if these exist, to match the given iteration_space.

:param str it_space: new iteration_space value.

:raises TypeError: if the provided it_space is not a string.

[docstring: src.psyclone.gocean1p0.GOLoop.bounds_lookup (src/psyclone/gocean1p0.py, line 339)]
signature: def bounds_lookup(self):

:returns: the GOcean loop bounds lookup table. This is a                   5-dimensional dictionary with index-offset, field-space,                   iteration-space, loop-type, and boundary-side lookup keys                   which provides information about how to construct the                   loop boundaries for a kernel with such parameters.
:rtype: dict

[docstring: src.psyclone.gocean1p0.GOLoop.independent_iterations (src/psyclone/gocean1p0.py, line 350)]
signature: def independent_iterations(self, test_all_variables=False, signatures_to_ignore=None, dep_tools=None):

This function is a GOcean-specific override of the default method
in the Loop class. It allows domain-specific rules to be applied when
determining whether or not loop iterations are independent.

:param bool test_all_variables: if True, it will test if all variable
    accesses are independent, otherwise it will stop after the first
    variable access is found that isn't.
:param signatures_to_ignore: list of signatures for which to skip
    the access checks.
:type signatures_to_ignore: Optional[
    List[:py:class:`psyclone.core.Signature`]]
:param dep_tools: an optional instance of DependencyTools so that the
    caller can access any diagnostic messages detailing why the loop
    iterations are not independent.
:type dep_tools: Optional[
    :py:class:`psyclone.psyir.tools.DependencyTools`]

:returns: True if the loop iterations are independent, False otherwise.
:rtype: bool

[docstring: src.psyclone.gocean1p0.GOLoop._halo_read_access (src/psyclone/gocean1p0.py, line 392)]
signature: def _halo_read_access(self, arg):

Determines whether the supplied argument has (or might have) its
halo data read within this loop. Returns True if it does, or if
it might and False if it definitely does not.

:param arg: an argument contained within this loop.
:type arg: :py:class:`psyclone.gocean1p0.GOKernelArgument`

:return: True if the argument reads, or might read from the                  halo and False otherwise.
:rtype: bool

[docstring: src.psyclone.gocean1p0.GOLoop.create_halo_exchanges (src/psyclone/gocean1p0.py, line 409)]
signature: def create_halo_exchanges(self):

Add halo exchanges before this loop as required by fields within
this loop. The PSyIR insertion logic is coded in the _add_halo_exchange
helper method. 

[docstring: src.psyclone.gocean1p0.GOLoop._add_halo_exchange (src/psyclone/gocean1p0.py, line 435)]
signature: def _add_halo_exchange(self, halo_field):

An internal helper method to add the halo exchange call immediately
before this loop using the halo_field argument for the associated
field information.

:param halo_field: the argument requiring a halo exchange
:type halo_field: :py:class:`psyclone.gocean1p0.GOKernelArgument`

[docstring: src.psyclone.gocean1p0.GOLoop.setup_bounds (src/psyclone/gocean1p0.py, line 449)]
signature: def setup_bounds():

Populates the GOLoop._bounds_lookup dictionary. This is
used by PSyclone to look up the loop boundaries for each loop
it creates.

[docstring: src.psyclone.gocean1p0.GOLoop.add_bounds (src/psyclone/gocean1p0.py, line 529)]
signature: def add_bounds(bound_info):

Adds a new iteration space to PSyclone. An iteration space in the
gocean API is for a certain offset type and field type. It defines
the loop boundaries for the outer and inner loop. The format is a
":" separated tuple:

.. code-block::

    bound_info = offset-type:field-type:iteration-space:outer-start:
                 outer-stop:inner-start:inner-stop

Example:

.. code-block::

    bound_info = go_offset_ne:go_ct:go_all_pts:
                 {start}-1:{stop}+1:{start}:{stop}

The expressions {start} and {stop} will be replaced with the loop
indices that correspond to the inner points (i.e. non-halo or
boundary points) of the field. So the index {start}-1 is actually
on the halo / boundary.

:param str bound_info: A string that contains a ":" separated                                tuple with the iteration space definition.

:raises ValueError: if bound_info is not a string.
:raises ConfigurationError: if bound_info is not formatted correctly.

[docstring: src.psyclone.gocean1p0.GOLoop.get_custom_bound_string (src/psyclone/gocean1p0.py, line 632)]
signature: def get_custom_bound_string(self, side):

Get the string that represents a customized custom bound for this
GOLoop (provided by the add_bounds() method). It can provide the
'start' or 'stop' side of the bounds.

:param str side: 'start' or 'stop' side of the bound.

:returns: the string that represents the loop bound.
:rtype: str

:raises GenerationError: if this node can not find a field in             the Invoke to be the base of the infrastructure call.
:raises GenerationError: if no expression is known to obtain the             boundaries for a loop of this characteristics, because they             are not in the GOcean lookup table or the loop type is not             `inner` or `outer`.

[docstring: src.psyclone.gocean1p0.GOLoop._grid_property_psyir_expression (src/psyclone/gocean1p0.py, line 693)]
signature: def _grid_property_psyir_expression(self, grid_property):

Create a PSyIR reference expression using the supplied grid-property
information (which will have been read from the config file).

:param str grid_property: the property of the grid for which to             create a reference. This is the format string read from the             config file or just a simple name.

:returns: the PSyIR expression for the grid-property access.
:rtype: :py:class:`psyclone.psyir.nodes.Reference` or sub-class

[docstring: src.psyclone.gocean1p0.GOLoop.upper_bound (src/psyclone/gocean1p0.py, line 726)]
signature: def upper_bound(self):

Creates the PSyIR of the upper bound of this loop.

:returns: the PSyIR for the upper bound of this loop.
:rtype: :py:class:`psyclone.psyir.nodes.Node`

[docstring: src.psyclone.gocean1p0.GOLoop.lower_bound (src/psyclone/gocean1p0.py, line 768)]
signature: def lower_bound(self):

Returns the lower bound of this loop as a string.

:returns: root of PSyIR sub-tree describing this lower bound.
:rtype: :py:class:`psyclone.psyir.nodes.Node`

[docstring: src.psyclone.gocean1p0.GOLoop._validate_loop (src/psyclone/gocean1p0.py, line 795)]
signature: def _validate_loop(self):

Validate that the GOLoop has all necessary boundaries information
to lower to language-level PSyIR.

:raises GenerationError: if we can't find an enclosing Schedule.
:raises GenerationError: if this loop does not enclose a Kernel.
:raises GenerationError: if constant loop bounds are enabled but are                                  not supported for the current grid offset.
:raises GenerationError: if the kernels within this loop expect                                  different different grid offsets.

[docstring: src.psyclone.gocean1p0.GOBuiltInCallFactory (src/psyclone/gocean1p0.py, line 834)]
signature: class GOBuiltInCallFactory:

A GOcean-specific built-in call factory. No built-ins
are supported in GOcean at the moment. 

[docstring: src.psyclone.gocean1p0.GOBuiltInCallFactory.create (src/psyclone/gocean1p0.py, line 839)]
signature: def create():

Placeholder to create a GOocean-specific built-in call.
This will require us to create a doubly-nested loop and then create
the body of the particular built-in operation. 

[docstring: src.psyclone.gocean1p0.GOKernCallFactory (src/psyclone/gocean1p0.py, line 848)]
signature: class GOKernCallFactory:

A GOcean-specific kernel-call factory. A standard kernel call in
GOcean consists of a doubly-nested loop (over i and j) and a call to
the user-supplied kernel routine. 

[docstring: src.psyclone.gocean1p0.GOKernCallFactory.create (src/psyclone/gocean1p0.py, line 853)]
signature: def create(call, parent=None):

Create a new instance of a call to a GO kernel. Includes the
looping structure as well as the call to the kernel itself.

:param parent: node where the kernel call structure will be inserted.
:type parent: :py:class:`psyclone.psyir.nodes.Node`

:returns: new PSyIR tree representing the kernel call loop.
:rtype: :py:class:`psyclone.gocean1p0.GOLoop`

[docstring: src.psyclone.gocean1p0.GOKern (src/psyclone/gocean1p0.py, line 920)]
signature: class GOKern(CodedKern):

Stores information about GOcean Kernels as specified by the Kernel
metadata. Uses this information to generate appropriate PSy layer
code for the Kernel instance.

:param call: information on the way in which this kernel is called
    from the Algorithm layer.
:param inner_symbol: symbol to access the inner data dimension.
:param outer_symbol: symbol to access the outer data dimension.
:param parent: optional node where the kernel call will be inserted.

[docstring: src.psyclone.gocean1p0.GOKern._validate_child (src/psyclone/gocean1p0.py, line 956)]
signature: def _validate_child(position: int, child: Node) -> bool:

:param position: the position to be validated.
:param child: a child to be validated.

:return: whether the given child and position are valid for this node.

[docstring: src.psyclone.gocean1p0.GOKern.prototype_from_metadata (src/psyclone/gocean1p0.py, line 966)]
signature: def prototype_from_metadata(self, inner_symbol: Symbol, outer_symbol: Symbol) -> list[Assignment]:

Inspect the kernel metadata and produce a prototype of the
computation pattern that this kernel uses (e.g. using the defined
stencil accessors)

:param inner_symbol:
:param outer_sybmol:

:returns: a list of Assignments representing the kernel computation.

[docstring: src.psyclone.gocean1p0.GOKern.index_offset (src/psyclone/gocean1p0.py, line 1074)]
signature: def index_offset(self):

The grid index-offset convention that this kernel expects 

[docstring: src.psyclone.gocean1p0.GOKern.get_callees (src/psyclone/gocean1p0.py, line 1078)]
signature: def get_callees(self):

Obtains and returns the PSyIR Schedule representing the kernel code.

For consistency with LFRic kernels (which may be polymorphic), this
method actually returns a list comprising just one Schedule.

:returns: a schedule representing the GOcean kernel code.
:rtype: list[:py:class:`psyclone.gocean1p0.GOKernelSchedule`]

:raises GenerationError: if there is a problem raising the language-
                         level PSyIR of this kernel to GOcean PSyIR.

[docstring: src.psyclone.gocean1p0.GOKernelArguments (src/psyclone/gocean1p0.py, line 1118)]
signature: class GOKernelArguments(Arguments):

Provides information about GOcean kernel-call arguments
collectively, as specified by the kernel argument metadata. This
class ensures that initialisation is performed correctly. It also
overrides the iteration_space_arg method to supply a
GOcean-specific dictionary for the mapping of argument-access
types.

:param call: the kernel meta-data for which to extract argument info.
:type call: :py:class:`psyclone.parse.KernelCall`
:param parent_call: the kernel-call object.
:type parent_call: :py:class:`psyclone.gocean1p0.GOKern`
:param bool check: whether to check for consistency between the         kernel metadata and the algorithm layer. Defaults to         True. Currently does nothing in this API.

[docstring: src.psyclone.gocean1p0.GOKernelArguments.psyir_expressions (src/psyclone/gocean1p0.py, line 1156)]
signature: def psyir_expressions(self):

:returns: the PSyIR expressions representing this Argument list.
:rtype: list of :py:class:`psyclone.psyir.nodes.Node`

[docstring: src.psyclone.gocean1p0.GOKernelArguments.find_grid_access (src/psyclone/gocean1p0.py, line 1168)]
signature: def find_grid_access(self):

Determine the best kernel argument from which to get properties of
the grid. For this, an argument must be a field (i.e. not
a scalar) and must be supplied by the algorithm layer
(i.e. not a grid property). If possible it should also be
a field that is read-only as otherwise compilers can get
confused about data dependencies and refuse to SIMD
vectorise.
:returns: the argument object from which to get grid properties.
:rtype: :py:class:`psyclone.gocean1p0.GOKernelArgument` or None

[docstring: src.psyclone.gocean1p0.GOKernelArguments.acc_args (src/psyclone/gocean1p0.py, line 1191)]
signature: def acc_args(self):

Provide the list of references (both objects and arrays) that must
be present on an OpenACC device before the kernel associated with
this Arguments object may be launched.

:returns: list of (Fortran) quantities
:rtype: list of str

[docstring: src.psyclone.gocean1p0.GOKernelArguments.fields (src/psyclone/gocean1p0.py, line 1229)]
signature: def fields(self):

Provides the list of names of field objects that are required by
the kernel associated with this Arguments object.

:returns: List of names of (Fortran) field objects.
:rtype: list of str

[docstring: src.psyclone.gocean1p0.GOKernelArguments.scalars (src/psyclone/gocean1p0.py, line 1241)]
signature: def scalars(self):

Provides the list of names of scalar arguments required by the
kernel associated with this Arguments object. If there are none
then the returned list is empty.

:returns: A list of the names of scalar arguments in this object.
:rtype: list of str

[docstring: src.psyclone.gocean1p0.GOKernelArguments.append (src/psyclone/gocean1p0.py, line 1253)]
signature: def append(self, name, argument_type):

Create and append a GOKernelArgument to the Argument list.

:param str name: name of the appended argument.
:param str argument_type: type of the appended argument.

:raises TypeError: if the given name is not a string.

[docstring: src.psyclone.gocean1p0.GOKernelArgument (src/psyclone/gocean1p0.py, line 1280)]
signature: class GOKernelArgument(KernelArgument):

Provides information about individual GOcean kernel call arguments
as specified by the kernel argument metadata. 

[docstring: src.psyclone.gocean1p0.GOKernelArgument.psyir_expression (src/psyclone/gocean1p0.py, line 1292)]
signature: def psyir_expression(self):

:returns: the PSyIR expression represented by this Argument.
:rtype: :py:class:`psyclone.psyir.nodes.Node`

:raises InternalError: if this Argument type is not "field" or                                "scalar".

[docstring: src.psyclone.gocean1p0.GOKernelArgument.infer_datatype (src/psyclone/gocean1p0.py, line 1328)]
signature: def infer_datatype(self):

Infer the datatype of this argument using the API rules.

:returns: the datatype of this argument.
:rtype: :py:class::`psyclone.psyir.symbols.DataType`

:raises InternalError: if this Argument type is not "field" or                                "scalar".
:raises InternalError: if this argument is scalar but its space                                property is not 'go_r_scalar' or 'go_i_scalar'.

[docstring: src.psyclone.gocean1p0.GOKernelArgument.intrinsic_type (src/psyclone/gocean1p0.py, line 1395)]
signature: def intrinsic_type(self):

:returns: the intrinsic type of this argument. If it's not a scalar             integer or real it will return an empty string.
:rtype: str

[docstring: src.psyclone.gocean1p0.GOKernelArgument.argument_type (src/psyclone/gocean1p0.py, line 1410)]
signature: def argument_type(self):

Return the type of this kernel argument - whether it is a field,
a scalar or a grid_property (to be supplied by the PSy layer).
If it has no type it defaults to scalar.

:returns: the type of the argument.
:rtype: str

[docstring: src.psyclone.gocean1p0.GOKernelArgument.function_space (src/psyclone/gocean1p0.py, line 1425)]
signature: def function_space(self):

Returns the expected finite difference space for this
argument as specified by the kernel argument metadata.

[docstring: src.psyclone.gocean1p0.GOKernelArgument.is_scalar (src/psyclone/gocean1p0.py, line 1431)]
signature: def is_scalar(self):

:return: whether this variable is a scalar variable or not.
:rtype: bool

[docstring: src.psyclone.gocean1p0.GOKernelGridArgument (src/psyclone/gocean1p0.py, line 1437)]
signature: class GOKernelGridArgument(Argument):

Describes arguments that supply grid properties to a kernel.
These arguments are provided by the PSy layer rather than in
the Algorithm layer.

:param arg: the meta-data entry describing the required grid property.
:type arg: :py:class:`psyclone.gocean1p0.GO1p0Descriptor`
:param kernel_call: the kernel call node that this Argument belongs to.
:type kernel_call: :py:class:`psyclone.gocean1p0.GOKern`

:raises GenerationError: if the grid property is not recognised.

[docstring: src.psyclone.gocean1p0.GOKernelGridArgument.name (src/psyclone/gocean1p0.py, line 1480)]
signature: def name(self):

Returns the Fortran name of the grid property, which is used
in error messages etc.

[docstring: src.psyclone.gocean1p0.GOKernelGridArgument.psyir_expression (src/psyclone/gocean1p0.py, line 1485)]
signature: def psyir_expression(self):

:returns: the PSyIR expression represented by this Argument.
:rtype: :py:class:`psyclone.psyir.nodes.Node`

[docstring: src.psyclone.gocean1p0.GOKernelGridArgument.dereference (src/psyclone/gocean1p0.py, line 1502)]
signature: def dereference(self, fld_name):

Returns a Fortran string to dereference a grid property of the
specified field. It queries the current config file settings for
getting the proper dereference string, which is a format string
where {0} represents the field name.

:param str fld_name: The name of the field which is used to             dereference a grid property.

:returns: the dereference string required to access a grid property
    in a dl_esm field (e.g. "subdomain%internal%xstart"). The name
    must contains a "{0}" which is replaced by the field name.
:rtype: str

[docstring: src.psyclone.gocean1p0.GOKernelGridArgument.argument_type (src/psyclone/gocean1p0.py, line 1520)]
signature: def argument_type(self):

The type of this argument. We have this for compatibility with
GOKernelArgument objects since, for this class, it will always be
"grid_property". 

[docstring: src.psyclone.gocean1p0.GOKernelGridArgument.intrinsic_type (src/psyclone/gocean1p0.py, line 1527)]
signature: def intrinsic_type(self):

:returns: the intrinsic_type of this argument.
:rtype: str

[docstring: src.psyclone.gocean1p0.GOKernelGridArgument.is_scalar (src/psyclone/gocean1p0.py, line 1537)]
signature: def is_scalar(self):

:returns: if this variable is a scalar variable or not.
:rtype: bool

[docstring: src.psyclone.gocean1p0.GOKernelGridArgument.text (src/psyclone/gocean1p0.py, line 1548)]
signature: def text(self):

The raw text used to pass data from the algorithm layer
for this argument. Grid properties are not passed from the
algorithm layer so None is returned.

[docstring: src.psyclone.gocean1p0.GOKernelGridArgument.forward_dependence (src/psyclone/gocean1p0.py, line 1554)]
signature: def forward_dependence(self):

A grid-property argument is read-only and supplied by the
PSy layer so has no dependencies

:returns: None to indicate no dependencies
:rtype: NoneType

[docstring: src.psyclone.gocean1p0.GOKernelGridArgument.backward_dependence (src/psyclone/gocean1p0.py, line 1564)]
signature: def backward_dependence(self):

A grid-property argument is read-only and supplied by the
PSy layer so has no dependencies

:returns: None to indicate no dependencies
:rtype: NoneType

[docstring: src.psyclone.gocean1p0.GOStencil (src/psyclone/gocean1p0.py, line 1575)]
signature: class GOStencil:

GOcean 1.0 stencil information for a kernel argument as obtained by
parsing the kernel meta-data. The expected structure of the
metadata and its meaning is provided in the description of the
load method

[docstring: src.psyclone.gocean1p0.GOStencil.__init__ (src/psyclone/gocean1p0.py, line 1583)]
signature: def __init__(self):

Set up any internal variables. 

[docstring: src.psyclone.gocean1p0.GOStencil.load (src/psyclone/gocean1p0.py, line 1591)]
signature: def load(self, stencil_info, kernel_name):

Take parsed stencil metadata information, check it is valid and
store it in a convenient form. The kernel_name argument is
only used to provide the location if there is an error.

The stencil information should either be a name which
indicates a particular type of stencil or in the form
stencil(xxx,yyy,zzz) which explicitly specifies a stencil
shape where xxx, yyy and zzz are triplets of integers
indicating whether there is a stencil access in a particular
direction and the depth of that access. For example:

go_stencil(010,  !   N
           212,  !  W E
           010)  !   S

indicates that there is a stencil access of depth 1 in the
"North" and "South" directions and stencil access of depth 2
in the "East" and "West" directions. The value at the centre
of the stencil will not be used by PSyclone but can be 0 or 1
and indicates whether the local field value is accessed.

The convention is for the associated arrays to be
2-dimensional. If we denote the first dimension as "i" and the
second dimension as "j" then the following directions are
assumed:


> j
> ^
> |
> |
> ---->i

For example a stencil access like:

a(i,j) + a(i+1,j) + a(i,j-1)

would be stored as:

go_stencil(000,
           011,
           010)

:param stencil_info: contains the appropriate part of the parser AST
:type stencil_info: :py:class:`psyclone.expression.FunctionVar`
:param string kernel_name: the name of the kernel from where this                                    stencil information came from.

:raises ParseError: if the supplied stencil information is invalid.

[docstring: src.psyclone.gocean1p0.GOStencil._check_init (src/psyclone/gocean1p0.py, line 1737)]
signature: def _check_init(self):

Internal method which checks that the stencil information has been
loaded.

:raises GenerationError: if the GOStencil object has not been
initialised i.e. the load() method has not been called

[docstring: src.psyclone.gocean1p0.GOStencil.has_stencil (src/psyclone/gocean1p0.py, line 1751)]
signature: def has_stencil(self):

Specifies whether this argument has stencil information or not. The
only case when this is False is when the stencil information
specifies 'pointwise' as this indicates that there is no
stencil access.

:returns: True if this argument has stencil information and False                   if not.
:rtype: bool

[docstring: src.psyclone.gocean1p0.GOStencil.name (src/psyclone/gocean1p0.py, line 1766)]
signature: def name(self):

Provides the stencil name if one is provided

:returns: the name of the type of stencil if this is provided                   and 'None' if not.
:rtype: str

[docstring: src.psyclone.gocean1p0.GOStencil.depth (src/psyclone/gocean1p0.py, line 1777)]
signature: def depth(self, index0, index1):

Provides the depth of the stencil in the 8 possible stencil
directions in a 2d regular grid (see the description in the
load class for more information). Values must be between -1
and 1 as they are considered to be relative to the centre of
the stencil For example:

stencil(234,
        915,
        876)

returns

depth(-1,0) = 9
depth(1,1) = 4

:param int index0: the relative stencil offset for the first                            index of the associated array. This value                            must be between -1 and 1.
:param int index1: the relative stencil offset for the second                            index of the associated array. This value                            must be between -1 and 1

:returns: the depth of the stencil in the specified direction.
:rtype: int

:raises GenerationError: if the indices are out-of-bounds.

[docstring: src.psyclone.gocean1p0.GO1p0Descriptor (src/psyclone/gocean1p0.py, line 1815)]
signature: class GO1p0Descriptor(Descriptor):

Description of a GOcean 1.0 kernel argument, as obtained by
parsing the kernel metadata.

:param str kernel_name: the name of the kernel metadata type                             that contains this metadata.
:param kernel_arg: the relevant part of the parser's AST.
:type kernel_arg: :py:class:`psyclone.expression.FunctionVar`
:param int metadata_index: the position of this argument in the list of                                arguments specified in the metadata.

:raises ParseError: if a kernel argument has an invalid grid-point type.
:raises ParseError: for an unrecognised grid property.
:raises ParseError: for an invalid number of arguments.
:raises ParseError: for an invalid access argument.

[docstring: src.psyclone.gocean1p0.GO1p0Descriptor.grid_prop (src/psyclone/gocean1p0.py, line 1910)]
signature: def grid_prop(self):

:returns: the name of the grid-property that this argument is to                   supply to the kernel.
:rtype: str

[docstring: src.psyclone.gocean1p0.GOKernelType1p0 (src/psyclone/gocean1p0.py, line 1920)]
signature: class GOKernelType1p0(KernelType):

Description of a kernel including the grid index-offset it
expects and the region of the grid that it expects to
operate upon 

[docstring: src.psyclone.gocean1p0.GOKernelType1p0.nargs (src/psyclone/gocean1p0.py, line 1997)]
signature: def nargs(self):

Count and return the number of arguments that this kernel
expects the Algorithm layer to provide 

[docstring: src.psyclone.gocean1p0.GOKernelType1p0.index_offset (src/psyclone/gocean1p0.py, line 2007)]
signature: def index_offset(self):

Return the grid index-offset that this kernel expects 

[docstring: src.psyclone.gocean1p0.GOACCEnterDataDirective (src/psyclone/gocean1p0.py, line 2012)]
signature: class GOACCEnterDataDirective(ACCEnterDataDirective):

Sub-classes ACCEnterDataDirective to provide the dl_esm_inf infrastructure-
specific interfaces to flag and update when data is on a device.

[docstring: src.psyclone.gocean1p0.GOACCEnterDataDirective._read_from_device_routine (src/psyclone/gocean1p0.py, line 2019)]
signature: def _read_from_device_routine(self):

Return the symbol of the routine that reads data from the OpenACC
device, if it doesn't exist create the Routine and the Symbol.

:returns: the symbol representing the read_from_device routine.
:rtype: :py:class:`psyclone.psyir.symbols.symbol`

:raises GenerationError: if this class is lowered from a location where
    a Routine can not be inserted.

[docstring: src.psyclone.gocean1p0.GOACCEnterDataDirective.lower_to_language_level (src/psyclone/gocean1p0.py, line 2075)]
signature: def lower_to_language_level(self):

In-place replacement of DSL or high-level concepts into generic PSyIR
constructs. In addition to calling this method in the base class, the
GOACCEnterDataDirective sets up the 'data_on_device' flag for
each of the fields accessed.

:returns: the lowered version of this node.
:rtype: :py:class:`psyclone.psyir.node.Node`

[docstring: src.psyclone.gocean1p0.GOKernelSchedule (src/psyclone/gocean1p0.py, line 2115)]
signature: class GOKernelSchedule(KernelSchedule):

Sub-classes KernelSchedule to provide a GOcean-specific implementation.

:param str name: Kernel subroutine name

[docstring: src.psyclone.gocean1p0.GOHaloExchange (src/psyclone/gocean1p0.py, line 2125)]
signature: class GOHaloExchange(HaloExchange):

GOcean specific halo exchange class which can be added to and
manipulated in a schedule.

:param field: the field that this halo exchange will act on.
:type field: :py:class:`psyclone.gocean1p0.GOKernelArgument`
:param bool check_dirty: optional argument default False (contrary to         its generic class - revisit in #856) indicating whether this halo         exchange should be subject to a run-time check for clean/dirty halos.
:param parent: optional PSyIR parent node (default None) of this object.
:type parent: :py:class:`psyclone.psyir.nodes.Node`

[docstring: src.psyclone.gocean1p0.GOHaloExchange.lower_to_language_level (src/psyclone/gocean1p0.py, line 2144)]
signature: def lower_to_language_level(self):

In-place replacement of DSL or high-level concepts into generic
PSyIR constructs. A GOHaloExchange is replaced by a call to the
appropriate library method.

:returns: the lowered version of this node.
:rtype: :py:class:`psyclone.psyir.node.Node`
