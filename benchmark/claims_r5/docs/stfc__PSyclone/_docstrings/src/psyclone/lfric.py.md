# Docstrings from src/psyclone/lfric.py (Python; signature line and docstring only, code bodies not shown)

[docstring: src.psyclone.lfric (src/psyclone/lfric.py, line 1)]
signature: module src.psyclone.lfric

This module implements the PSyclone LFRic API by 1) specialising the
required base classes in parser.py (KernelType) and
adding a new class (LFRicFuncDescriptor) to capture function descriptor
metadata and 2) specialising the required base classes in psyGen.py
(PSy, Invokes, Invoke, InvokeSchedule, Loop, Kern, Inf, Arguments and
Argument). 

[docstring: src.psyclone.lfric.qr_basis_alloc_args (src/psyclone/lfric.py, line 57)]
signature: def qr_basis_alloc_args(table: SymbolTable, first_dim: DataSymbol, basis_fn: dict[str, Any]) -> list[str]:

Generate the list of dimensions required to allocate the
supplied basis/diff-basis function

:param first_dim: the variable name for the first dimension
:param basis_fn: dict holding details on the basis function
                 we want to allocate
:type basis_fn: dict containing 'shape', 'fspace' and and 'qr_var' keys
                holding the quadrature shape, FunctionSpace and name
                of the associated quadrature variable (as specified in the
                Algorithm layer), respectively
:return: list of dimensions to use to allocate array

:raises InternalError: if an unrecognised quadrature shape is encountered.
:raises NotImplementedError: if a quadrature shape other than
                             "gh_quadrature_xyoz" is supplied.

[docstring: src.psyclone.lfric.LFRicFuncDescriptor (src/psyclone/lfric.py, line 120)]
signature: class LFRicFuncDescriptor:

The LFRic API includes a function-space descriptor as
well as an argument descriptor which is not supported by the base
classes. This class captures the information specified in a
function-space descriptor. 

[docstring: src.psyclone.lfric.LFRicFuncDescriptor.function_space_name (src/psyclone/lfric.py, line 163)]
signature: def function_space_name(self):

Returns the name of the descriptors function space 

[docstring: src.psyclone.lfric.LFRicFuncDescriptor.operator_names (src/psyclone/lfric.py, line 168)]
signature: def operator_names(self):

Returns a list of operators that are associated with this
descriptors function space 

[docstring: src.psyclone.lfric.RefElementMetaData (src/psyclone/lfric.py, line 188)]
signature: class RefElementMetaData:

Class responsible for parsing reference-element metadata and storing
the properties that a kernel requires.

:param str kernel_name: name of the Kernel that the metadata is for.
:param type_declns: list of fparser1 parse tree nodes representing type                         declaration statements
:type type_declns: list of :py:class:`fparser.one.typedecl_statements.Type`

:raises ParseError: if an unrecognised reference-element property is found.
:raises ParseError: if a duplicate reference-element property is found.

[docstring: src.psyclone.lfric.RefElementMetaData.Property (src/psyclone/lfric.py, line 203)]
signature: class Property(Enum):

Enumeration of the various properties of the Reference Element
(that a kernel can request). The names of each of these corresponds to
the names that must be used in kernel metadata.

[docstring: src.psyclone.lfric.MeshProperty (src/psyclone/lfric.py, line 261)]
signature: class MeshProperty(Enum):

Enumeration of the various properties of the mesh that a kernel may
require (either named in metadata or implicitly, depending on the type
of kernel).

[docstring: src.psyclone.lfric.MeshPropertiesMetaData (src/psyclone/lfric.py, line 274)]
signature: class MeshPropertiesMetaData:

Parses any mesh-property kernel metadata and stores the properties that
a kernel requires.

:param str kernel_name: name of the kernel that the metadata is for.
:param type_declns: list of fparser1 parse tree nodes representing type                         declaration statements.
:type type_declns: list of :py:class:`fparser.one.typedecl_statements.Type`

:raises ParseError: if an unrecognised mesh property is found.
:raises ParseError: if a duplicate mesh property is found.

[docstring: src.psyclone.lfric.LFRicMeshProperties (src/psyclone/lfric.py, line 345)]
signature: class LFRicMeshProperties(LFRicCollection):

Holds all information on the the mesh properties required by either an
invoke or a kernel stub. Note that the creation of a suitable mesh
object is handled in the `LFRicMeshes` class. This class merely deals with
extracting the necessary properties from that object and providing them to
kernels.

:param node: kernel or invoke for which to manage mesh properties.
:type node: :py:class:`psyclone.domain.lfric.LFRicKern` or                 :py:class:`psyclone.domain.lfric.LFRicInvoke`

[docstring: src.psyclone.lfric.LFRicMeshProperties.kern_args (src/psyclone/lfric.py, line 403)]
signature: def kern_args(self, stub=False, var_accesses=None, kern_call_arg_list=None):

Provides the list of kernel arguments associated with the mesh
properties that the kernel requires. Optionally adds variable
access information if var_accesses is given.

:param bool stub: whether or not we are generating code for a                           kernel stub.
:param var_accesses: optional VariablesAccessMap instance to store             the information about variable accesses.
:type var_accesses:             :py:class:`psyclone.core.VariablesAccessMap`
:param kern_call_arg_list: an optional KernCallArgList instance             used to store PSyIR representation of the arguments.
:type kern_call_arg_list:             Optional[:py:class:`psyclone.domain.lfric.KernCallArgList`]

:returns: the kernel arguments associated with the mesh properties.
:rtype: list of str

:raises InternalError: if the class has been constructed for an                                invoke rather than a single kernel call.
:raises InternalError: if an unsupported mesh property is encountered.

[docstring: src.psyclone.lfric.LFRicMeshProperties.invoke_declarations (src/psyclone/lfric.py, line 507)]
signature: def invoke_declarations(self):

Creates the necessary declarations for variables needed in order to
provide mesh properties to a kernel call.

:raises InternalError: if an unsupported mesh property is found.

[docstring: src.psyclone.lfric.LFRicMeshProperties.stub_declarations (src/psyclone/lfric.py, line 539)]
signature: def stub_declarations(self):

Creates the necessary declarations for the variables needed in order
to provide properties of the mesh in a kernel stub.
Note that argument order is redefined later by ArgOrdering.

:raises InternalError: if an unsupported mesh property is encountered.

[docstring: src.psyclone.lfric.LFRicMeshProperties.initialise (src/psyclone/lfric.py, line 570)]
signature: def initialise(self, cursor: int) -> int:

Creates the PSyIR nodes for the initialisation of properties of
the mesh.

:param cursor: position where to add the next initialisation
    statements.
:returns: Updated cursor value.

:raises InternalError: if an unsupported mesh property is encountered.

[docstring: src.psyclone.lfric.LFRicReferenceElement (src/psyclone/lfric.py, line 723)]
signature: class LFRicReferenceElement(LFRicCollection):

Holds all information on the properties of the Reference Element
required by an Invoke or a Kernel stub.

:param node: Kernel or Invoke for which to manage Reference-Element                  properties.
:type node: :py:class:`psyclone.domain.lfric.LFRicKern` or                 :py:class:`psyclone.lfric.LFRicInvoke`

:raises InternalError: if an unsupported reference-element property                            is encountered.

[docstring: src.psyclone.lfric.LFRicReferenceElement.kern_args (src/psyclone/lfric.py, line 911)]
signature: def kern_args(self):

:returns: the argument list for kernel call/stub arguments.
:rtype: List[str]

[docstring: src.psyclone.lfric.LFRicReferenceElement.kern_args_symbols (src/psyclone/lfric.py, line 923)]
signature: def kern_args_symbols(self):

:returns: the argument symbol list for kernel call/stub arguments.
:rtype: List[:py:class:`psyclone.psyir.symbols.Symbol`]

[docstring: src.psyclone.lfric.LFRicReferenceElement.invoke_declarations (src/psyclone/lfric.py, line 934)]
signature: def invoke_declarations(self):

Create the necessary declarations for the variables needed in order
to provide properties of the reference element in a Kernel call.

[docstring: src.psyclone.lfric.LFRicReferenceElement.stub_declarations (src/psyclone/lfric.py, line 962)]
signature: def stub_declarations(self):

Create the necessary declarations for the variables needed in order
to provide properties of the reference element in a Kernel stub.
Note that argument order is redefined later by ArgOrdering.

[docstring: src.psyclone.lfric.LFRicReferenceElement.initialise (src/psyclone/lfric.py, line 1002)]
signature: def initialise(self, cursor: int) -> int:

Creates the PSyIR nodes representing the necessary initialisation
code for properties of the reference element.

:param cursor: position where to add the next initialisation
    statements.

:returns: Updated cursor value.

[docstring: src.psyclone.lfric.LFRicFunctionSpaces (src/psyclone/lfric.py, line 1111)]
signature: class LFRicFunctionSpaces(LFRicCollection):

Handles the declaration and initialisation of all function-space-related
quantities required by an Invoke.

:param invoke: the Invoke or Kernel object.

[docstring: src.psyclone.lfric.LFRicFunctionSpaces.stub_declarations (src/psyclone/lfric.py, line 1155)]
signature: def stub_declarations(self):

Add function-space-related declarations to a Kernel stub.
Note that argument order is redefined later by ArgOrdering.

[docstring: src.psyclone.lfric.LFRicFunctionSpaces.invoke_declarations (src/psyclone/lfric.py, line 1169)]
signature: def invoke_declarations(self):

Add function-space-related declarations to a PSy-layer routine.

[docstring: src.psyclone.lfric.LFRicFunctionSpaces.initialise (src/psyclone/lfric.py, line 1182)]
signature: def initialise(self, cursor: int) -> int:

Create the code that initialises function-space quantities.

:param cursor: position where to add the next initialisation
    statements.

:returns: Updated cursor value.

[docstring: src.psyclone.lfric.LFRicProxies (src/psyclone/lfric.py, line 1233)]
signature: class LFRicProxies(LFRicCollection):

Handles all proxy-related declarations and initialisation. Unlike other
sub-classes of LFRicCollection, we do not have to handle Kernel-stub
generation since Kernels know nothing about proxies.

An instance of this class is instantiated for each Invoke before the
PSy Layer is constructed. For each unique field or operator argument to
a kernel in the Invoke it:

  * Creates a DataSymbol for the corresponding proxy;
  * Creates a DataSymbol for the pointer to the data array accessed via
    the proxy. If the argument is a field vector then a DataSymbol is
    created for each component of the vector;
  * Tags that DataSymbol so that the correct symbol can always be looked
    up, irrespective of any name clashes;

Note that since the Fortran standard forbids (Note 12.34 in the
Fortran2008 standard) aliasing of effective arguments that are written to,
the set of unique kernel arguments must refer to unique memory locations
or to those that are read only.

[docstring: src.psyclone.lfric.LFRicProxies._add_symbol (src/psyclone/lfric.py, line 1301)]
signature: def _add_symbol(self, name, tag, intrinsic_type, arg, rank):

Creates a new DataSymbol representing either an LFRic field or
operator and adds it to the SymbolTable associated with this class.
The Symbol is of UnsupportedFortranType because it is a pointer
to the internal data array and the PSyIR does not support pointers. The
remainder of the type information is fully supplied in the
`partial_datatype` property of the UnsupportedFortranType.
The supplied Symbol name is assumed not to already exist in the
SymbolTable (e.g. it is obtained with the `next_available_name` method
of SymbolTable) because it is used in constructing the
UnsupportedFortranType which must be done before the Symbol is created.

:param str name: the name of the new Symbol.
:param str tag: the tag to associate with the new Symbol.
:param str intrinsic_type: whether the Symbol represents "real" or
                           "integer" data.
:param arg: the metadata description of the associated kernel argument.
:type arg: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param int rank: the rank of the array represented by the Symbol.

[docstring: src.psyclone.lfric.LFRicProxies.invoke_declarations (src/psyclone/lfric.py, line 1355)]
signature: def invoke_declarations(self):

Insert declarations of all proxy-related quantities into the PSy layer.

[docstring: src.psyclone.lfric.LFRicProxies.initialise (src/psyclone/lfric.py, line 1452)]
signature: def initialise(self, cursor: int) -> int:

Insert code into the PSy layer to initialise all necessary proxies.

:param cursor: position where to add the next initialisation
    statements.

:returns: Updated cursor value.

:raises InternalError: if a kernel argument of an unrecognised type
    is encountered.

[docstring: src.psyclone.lfric.LFRicLMAOperators (src/psyclone/lfric.py, line 1558)]
signature: class LFRicLMAOperators(LFRicCollection):

Handles all entities associated with Local-Matrix-Assembly Operators.

[docstring: src.psyclone.lfric.LFRicLMAOperators.stub_declarations (src/psyclone/lfric.py, line 1563)]
signature: def stub_declarations(self):

Declare all LMA-related quantities in a Kernel stub. Note that argument
order will be defined later by ArgOrdering.

[docstring: src.psyclone.lfric.LFRicLMAOperators.invoke_declarations (src/psyclone/lfric.py, line 1624)]
signature: def invoke_declarations(self):

Declare all LMA-related quantities in a PSy-layer routine.
Note: PSy layer in LFRic does not modify the LMA operator objects.
Hence, their Fortran intents are always "in" (the data updated in the
kernels is only pointed to from the LMA operator object and is thus
not a part of the object).

[docstring: src.psyclone.lfric.LFRicCMAOperators (src/psyclone/lfric.py, line 1643)]
signature: class LFRicCMAOperators(LFRicCollection):

Holds all information on the Column-Matrix-Assembly operators
required by an Invoke or Kernel stub.

:param node: either an Invoke schedule or a single Kernel object.
:type node: :py:class:`psyclone.lfric.LFRicSchedule` or                 :py:class:`psyclone.domain.lfric.LFRicKern`

[docstring: src.psyclone.lfric.LFRicCMAOperators.initialise (src/psyclone/lfric.py, line 1705)]
signature: def initialise(self, cursor: int) -> int:

Generates the calls to the LFRic infrastructure that look-up
the various components of each CMA operator. Adds these as
children of the supplied parent node.

:param cursor: position where to add the next initialisation
    statements.

:returns: Updated cursor value.

[docstring: src.psyclone.lfric.LFRicCMAOperators.invoke_declarations (src/psyclone/lfric.py, line 1764)]
signature: def invoke_declarations(self):

Generate the necessary PSy-layer declarations for all column-wise
operators and their associated parameters.
Note: PSy layer in LFRic does not modify the CMA operator objects.
Hence, their Fortran intents are always "in" (the data updated in the
kernels is only pointed to from the column-wise operator object and is
thus not a part of the object).

[docstring: src.psyclone.lfric.LFRicCMAOperators.stub_declarations (src/psyclone/lfric.py, line 1812)]
signature: def stub_declarations(self):

Generate all necessary declarations for CMA operators being passed to
a Kernel stub.
Note that argument order is redefined later by ArgOrdering.

[docstring: src.psyclone.lfric.LFRicMeshes (src/psyclone/lfric.py, line 1887)]
signature: class LFRicMeshes:

Holds all mesh-related information (including colour maps if
required).  If there are no inter-grid kernels then there is only
one mesh object required (when calling kernels with operates_on==domain,
colouring, doing distributed memory or querying the reference element).
However, kernels performing inter-grid operations require multiple mesh
objects as well as mesh maps and other quantities.

There are two types of inter-grid operation; the first is "prolongation"
where a field on a coarse mesh is mapped onto a fine mesh. The second
is "restriction" where a field on a fine mesh is mapped onto a coarse
mesh.

:param invoke: the Invoke for which to extract information on all                    required inter-grid operations.
:type invoke: :py:class:`psyclone.domain.lfric.LFRicInvoke`
:param unique_psy_vars: list of arguments to the PSy-layer routine.
:type unique_psy_vars: list of                       :py:class:`psyclone.lfric.LFRicKernelArgument` objects.

[docstring: src.psyclone.lfric.LFRicMeshes.symtab (src/psyclone/lfric.py, line 1977)]
signature: def symtab(self) -> SymbolTable:

:returns: associated symbol table.

[docstring: src.psyclone.lfric.LFRicMeshes._add_mesh_symbols (src/psyclone/lfric.py, line 1983)]
signature: def _add_mesh_symbols(self, mesh_tags: list[str]) -> None:

Add DataSymbols for the supplied list of mesh names and store the
corresponding list of tags.

A ContainerSymbol is created for the LFRic mesh module and a TypeSymbol
for the mesh type. If distributed memory is enabled then a DataSymbol
to hold the maximum halo depth is created for each mesh.

:param mesh_tags: tag names for every mesh object required.

[docstring: src.psyclone.lfric.LFRicMeshes.colourmap_init (src/psyclone/lfric.py, line 2033)]
signature: def colourmap_init(self):

Sets-up information on any required colourmaps. Since colouring is
applied by Transformations, this method is called as the final step
of LFRicColourTrans.apply().

[docstring: src.psyclone.lfric.LFRicMeshes.invoke_declarations (src/psyclone/lfric.py, line 2247)]
signature: def invoke_declarations(self) -> None:

Declare variables specific to mesh objects.

[docstring: src.psyclone.lfric.LFRicMeshes.initialise (src/psyclone/lfric.py, line 2268)]
signature: def initialise(self, cursor: int) -> int:

Initialise parameters specific to inter-grid kernels.

:param cursor: position where to add the next initialisation
    statements.

:returns: Updated cursor value.

[docstring: src.psyclone.lfric.LFRicMeshes.intergrid_kernels (src/psyclone/lfric.py, line 2550)]
signature: def intergrid_kernels(self):

:returns: A list of objects describing the intergrid kernels used in
    this invoke.
:rtype: list[:py:class:`psyclone.lfric.LFRicInterGrid`]

[docstring: src.psyclone.lfric.LFRicInterGrid (src/psyclone/lfric.py, line 2563)]
signature: class LFRicInterGrid:

Holds information on quantities required by an inter-grid kernel.

:param fine_arg: Kernel argument on the fine mesh.
:type fine_arg: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param coarse_arg: Kernel argument on the coarse mesh.
:type coarse_arg: :py:class:`psyclone.lfric.LFRicKernelArgument`

[docstring: src.psyclone.lfric.LFRicInterGrid.set_colour_info (src/psyclone/lfric.py, line 2651)]
signature: def set_colour_info(self, colour_map: DataSymbol, ncolours: DataSymbol, last_cell: DataSymbol):

Sets the colour_map, number of colours, and last cell of a
particular colour.

:param colour_map: the colour map symbol.
:param ncolours: the number of colours.
:param last_cell: the last halo cell of a particular colour.

[docstring: src.psyclone.lfric.LFRicInterGrid.set_tilecolour_info (src/psyclone/lfric.py, line 2665)]
signature: def set_tilecolour_info(self, tilecolour_map: DataSymbol, ntilecolours: DataSymbol, last_tile: DataSymbol, last_cell_tile: DataSymbol):

Sets the tilecolour_map, number of colours of tiles, last tile
of a particular colour and last cell of a particular tile and colour.

:param tilecolour_map: the tilecolourmap symbol.
:param ntilecolours: the number of tilecolours.
:param last_tile: the last tile of a particular colour.
:param last_cell_tile: the last cell of a particular tilecolour.

[docstring: src.psyclone.lfric.LFRicInterGrid.colourmap_symbol (src/psyclone/lfric.py, line 2683)]
signature: def colourmap_symbol(self) -> DataSymbol:

:returns: the colour map symbol.

[docstring: src.psyclone.lfric.LFRicInterGrid.ncolours_var_symbol (src/psyclone/lfric.py, line 2690)]
signature: def ncolours_var_symbol(self) -> DataSymbol:

:returns: the symbol storing the number of colours.

[docstring: src.psyclone.lfric.LFRicInterGrid.last_cell_var_symbol (src/psyclone/lfric.py, line 2697)]
signature: def last_cell_var_symbol(self) -> DataSymbol:

:returns: the last halo/edge cell variable.

[docstring: src.psyclone.lfric.LFRicInterGrid.tilecolourmap_symbol (src/psyclone/lfric.py, line 2704)]
signature: def tilecolourmap_symbol(self) -> DataSymbol:

:returns: the tilecolour map symbol.

[docstring: src.psyclone.lfric.LFRicInterGrid.ntilecolours_var_symbol (src/psyclone/lfric.py, line 2711)]
signature: def ntilecolours_var_symbol(self) -> DataSymbol:

:returns: the symbol storing the number of tilecolours.

[docstring: src.psyclone.lfric.LFRicInterGrid.last_tile_var_symbol (src/psyclone/lfric.py, line 2718)]
signature: def last_tile_var_symbol(self) -> DataSymbol:

:returns: the symbol with the last tile of a given colour.

[docstring: src.psyclone.lfric.LFRicInterGrid.last_cell_tile_var_symbol (src/psyclone/lfric.py, line 2725)]
signature: def last_cell_tile_var_symbol(self) -> DataSymbol:

:returns: the last cell in the tilecolour.

[docstring: src.psyclone.lfric.BasisInfo (src/psyclone/lfric.py, line 2733)]
signature: class BasisInfo:

Holds information on a basis/differential-basis array.

[docstring: src.psyclone.lfric.LFRicBasisFunctions (src/psyclone/lfric.py, line 2744)]
signature: class LFRicBasisFunctions(LFRicCollection):

Holds all information on the basis and differential basis
functions required by an invoke or kernel call. This covers both those
required for quadrature and for evaluators.

:param node: either the schedule of an Invoke or a single Kernel object
             for which to extract information on all required
             basis/diff-basis functions.
:type node: :py:class:`psyclone.domain.lfric.LFRicInvokeSchedule` or
            :py:class:`psyclone.domain.lfric.LFRicKern`

:raises InternalError: if a call has an unrecognised evaluator shape.

[docstring: src.psyclone.lfric.LFRicBasisFunctions.basis_first_dim_value (src/psyclone/lfric.py, line 2829)]
signature: def basis_first_dim_value(function_space):

Get the size of the first dimension of a basis function.

:param function_space: the function space the basis function is for
:type function_space: :py:class:`psyclone.domain.lfric.FunctionSpace`
:return: an integer length.
:rtype: string

:raises GenerationError: if an unsupported function space is supplied                                  (e.g. ANY_SPACE_*, ANY_DISCONTINUOUS_SPACE_*)

[docstring: src.psyclone.lfric.LFRicBasisFunctions.diff_basis_first_dim_value (src/psyclone/lfric.py, line 2858)]
signature: def diff_basis_first_dim_value(function_space):

Get the size of the first dimension of an array for a
differential basis function.

:param function_space: the function space the diff-basis function                                is for.
:type function_space: :py:class:`psyclone.domain.lfric.FunctionSpace`
:return: an integer length.
:rtype: str

:raises GenerationError: if an unsupported function space is                                  supplied (e.g. ANY_SPACE_*,                                  ANY_DISCONTINUOUS_SPACE_*)

[docstring: src.psyclone.lfric.LFRicBasisFunctions._setup_basis_fns_for_call (src/psyclone/lfric.py, line 2891)]
signature: def _setup_basis_fns_for_call(self, call: LFRicKern):

Populates self._basis_fns with entries describing the basis
functions required by the supplied Call.

:param call: the kernel call for which basis functions are required.

:raises InternalError: if the supplied call is of incorrect type.
:raises InternalError: if the supplied call has an unrecognised
                       evaluator shape.

[docstring: src.psyclone.lfric.LFRicBasisFunctions.stub_declarations (src/psyclone/lfric.py, line 2958)]
signature: def stub_declarations(self):

Insert the variable declarations required by the basis functions into
the Kernel stub.
Note that argument order is redefined later by ArgOrdering.

:raises InternalError: if an unsupported quadrature shape is found.

[docstring: src.psyclone.lfric.LFRicBasisFunctions.invoke_declarations (src/psyclone/lfric.py, line 3068)]
signature: def invoke_declarations(self):

Add basis-function declarations to the PSy layer.

[docstring: src.psyclone.lfric.LFRicBasisFunctions.initialise (src/psyclone/lfric.py, line 3120)]
signature: def initialise(self, cursor: int) -> int:

Create the declarations and assignments required for the
basis-functions required by an invoke. These are added as children
of the supplied parent node in the AST.

:param cursor: position where to add the next initialisation
    statements.

:returns: Updated cursor value.

:raises InternalError: if an invalid entry is encountered in the                                self._basis_fns list.

[docstring: src.psyclone.lfric.LFRicBasisFunctions._basis_fn_declns (src/psyclone/lfric.py, line 3272)]
signature: def _basis_fn_declns(self) -> tuple[list[str], dict[str, BasisInfo]]:

Extracts all information relating to the necessary declarations
for basis-function arrays.

:returns: a 2-tuple containing a list of all unique variables used
    in dimensioning the basis arrays plus a dict mapping each of the
    basis arrays to BasisInfo holding a base name and a list of
    the array dimensions.

:raises InternalError: if neither self._invoke or self._kernel are set.
:raises InternalError: if an unrecognised type of basis function is
                       encountered.
:raises InternalError: if an unrecognised evaluator shape is
                       encountered.
:raises InternalError: if there is no name for the quadrature object
                       when generating PSy-layer code.

[docstring: src.psyclone.lfric.LFRicBasisFunctions._initialise_xyz_qr (src/psyclone/lfric.py, line 3395)]
signature: def _initialise_xyz_qr(self, cursor: int) -> int:

Add in the initialisation of variables needed for XYZ
quadrature

:param cursor: position where to add the next initialisation
    statements.

:returns: Updated cursor value.

[docstring: src.psyclone.lfric.LFRicBasisFunctions._initialise_xyoz_qr (src/psyclone/lfric.py, line 3410)]
signature: def _initialise_xyoz_qr(self, cursor):

Add in the initialisation of variables needed for XYoZ
quadrature

:param int cursor: position where to add the next initialisation
    statements.
:returns: Updated cursor value.
:rtype: int

[docstring: src.psyclone.lfric.LFRicBasisFunctions._initialise_xoyoz_qr (src/psyclone/lfric.py, line 3488)]
signature: def _initialise_xoyoz_qr(self, cursor: int) -> int:

Add in the initialisation of variables needed for XoYoZ
quadrature.

:param cursor: position where to add the next initialisation
    statements.

:returns: Updated cursor value.

[docstring: src.psyclone.lfric.LFRicBasisFunctions._initialise_face_or_edge_qr (src/psyclone/lfric.py, line 3503)]
signature: def _initialise_face_or_edge_qr(self, cursor, qr_type):

Add in the initialisation of variables needed for face or edge
quadrature.

:param int cursor: position where to add the next initialisation
    statements.
:param str qr_type: whether to generate initialisation code for                             "face" or "edge" quadrature.
:returns: Updated cursor value.
:rtype: int

:raises InternalError: if `qr_type` is not "face" or "edge".

[docstring: src.psyclone.lfric.LFRicBasisFunctions._compute_basis_fns (src/psyclone/lfric.py, line 3597)]
signature: def _compute_basis_fns(self, cursor: int) -> int:

Generates the necessary Fortran to compute the values of
any basis/diff-basis arrays required

:param cursor: position to add the next initialisation statements.

:returns: Updated cursor value.

[docstring: src.psyclone.lfric.LFRicBasisFunctions.deallocate (src/psyclone/lfric.py, line 3731)]
signature: def deallocate(self):

Add code (at the end of the Invoke Schedule) to deallocate all
basis/diff-basis function arrays.

:raises InternalError: if an unrecognised type of basis function
                       is encountered.

[docstring: src.psyclone.lfric.LFRicBoundaryConditions (src/psyclone/lfric.py, line 3772)]
signature: class LFRicBoundaryConditions(LFRicCollection):

Manages declarations and initialisation of quantities required by
kernels that need boundary condition information.

:param node: the Invoke or Kernel stub for which we are to handle                  any boundary conditions.
:type node: :py:class:`psyclone.domain.lfric.LFRicInvoke` or                 :py:class:`psyclone.domain.lfric.LFRicKern`

:raises GenerationError: if a kernel named "enforce_bc_code" is found                              but does not have an argument on ANY_SPACE_1.
:raises GenerationError: if a kernel named "enforce_operator_bc_code" is                              found but does not have exactly one argument.

[docstring: src.psyclone.lfric.LFRicBoundaryConditions.invoke_declarations (src/psyclone/lfric.py, line 3825)]
signature: def invoke_declarations(self) -> None:

Add declarations for any boundary-dofs arrays required by an Invoke.

[docstring: src.psyclone.lfric.LFRicBoundaryConditions.stub_declarations (src/psyclone/lfric.py, line 3846)]
signature: def stub_declarations(self):

Add declarations for any boundary-dofs arrays required by a kernel.
Note that argument order is redefined later by ArgOrdering.

[docstring: src.psyclone.lfric.LFRicBoundaryConditions.initialise (src/psyclone/lfric.py, line 3869)]
signature: def initialise(self, cursor):

Initialise any boundary-dofs arrays required by an Invoke.

:param int cursor: position where to add the next initialisation
    statements.
:returns: Updated cursor value.
:rtype: int

[docstring: src.psyclone.lfric._create_depth_list (src/psyclone/lfric.py, line 3895)]
signature: def _create_depth_list(halo_info_list, parent):

Halo exchanges may have more than one dependency. This method
simplifies multiple dependencies to remove duplicates and any
obvious redundancy. For example, if one dependency is for depth=1
and another for depth=2 then we do not need the former as it is
covered by the latter. Similarly, if we have a depth=extent+1 and
another for depth=extent+2 then we do not need the former as it is
covered by the latter. It also takes into account
needs_clean_outer, which indicates whether the outermost halo
needs to be clean (and therefore whether there is a dependence).

:param halo_info_list: a list containing halo access information
    derived from all read fields dependent on this halo exchange.
:type: list[:py:class:`psyclone.lfric.HaloReadAccess`]
:param parent: the parent PSyIR node of the related halo exchange.
:type parent: :py:class:`psyclone.psyir.nodes.Node`

:returns: a list containing halo depth information derived from
    the halo access information.
:rtype: list[:py:class:`psyclone.lfric.HaloDepth]`

[docstring: src.psyclone.lfric.LFRicHaloExchange (src/psyclone/lfric.py, line 3993)]
signature: class LFRicHaloExchange(HaloExchange):

LFRic-specific halo exchange class which can be added to and
manipulated in a schedule.

:param field: the field that this halo exchange will act on
:type field: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param bool check_dirty: optional argument default True indicating
    whether this halo exchange should be subject to a run-time check
    for clean/dirty halos.
:param vector_index: optional vector index (default None) to identify
    identify which index of a vector field this halo exchange is
    responsible for.
:type vector_index: int
:param parent: PSyIR parent node of this object.
:type parent: Optional[:py:class:`psyclone.psyir.nodes.Node`]

[docstring: src.psyclone.lfric.LFRicHaloExchange._compute_stencil_type (src/psyclone/lfric.py, line 4018)]
signature: def _compute_stencil_type(self):

Dynamically work out the type of stencil required for this halo
exchange as it could change as transformations are applied to
the schedule. If all stencil accesses are of the same type then we
return that stencil, otherwise we return the "region" stencil
type (as it is safe for all stencils).

:return: the type of stencil required for this halo exchange
:rtype: str

[docstring: src.psyclone.lfric.LFRicHaloExchange._compute_halo_depth (src/psyclone/lfric.py, line 4042)]
signature: def _compute_halo_depth(self):

Dynamically determine the depth of the halo for this halo exchange,
as the depth can change as transformations are applied to the
schedule.

:return: the PSyIR for the halo exchange depth.
:rtype: :py:class:`psyclone.psyir.nodes.Node`

[docstring: src.psyclone.lfric.LFRicHaloExchange._compute_halo_read_depth_info (src/psyclone/lfric.py, line 4071)]
signature: def _compute_halo_read_depth_info(self, ignore_hex_dep=False):

Take a list of `psyclone.lfric.HaloReadAccess` objects and
create an equivalent list of `psyclone.lfric.HaloDepth`
objects. Whilst doing this we simplify the
`psyclone.lfric.HaloDepth` list to remove redundant depth
information e.g. depth=1 is not required if we have a depth=2.
If the optional ignore_hex_dep argument is set to True then
any read accesses contained in halo exchange nodes are
ignored. This option can therefore be used to filter out any
halo exchange dependencies and only return non-halo exchange
dependencies if and when required.

:param bool ignore_hex_dep: if True then ignore any read             accesses contained in halo exchanges. This is an optional             argument that defaults to False.

:return: a list containing halo depth information derived from             all fields dependent on this halo exchange.
:rtype: :func:`list` of :py:class:`psyclone.lfric.HaloDepth`

[docstring: src.psyclone.lfric.LFRicHaloExchange._compute_halo_read_info (src/psyclone/lfric.py, line 4098)]
signature: def _compute_halo_read_info(self, ignore_hex_dep: bool=False) -> list[HaloReadAccess]:

Dynamically computes all halo read dependencies and returns the
required halo information (i.e. halo depth and stencil type)
in a list of HaloReadAccess objects. If the optional
ignore_hex_dep argument is set to True then any read accesses
contained in halo exchange nodes are ignored. This option can
therefore be used to filter out any halo exchange dependencies
and only return non-halo exchange dependencies if and when
required.

:param ignore_hex_dep: if True then ignore any read
    accesses contained in halo exchanges. This is an optional
    argument that defaults to False.

:return: halo information for each read dependency.

:raises InternalError: if there is more than one read
    dependency associated with a halo exchange.
:raises InternalError: if there is a read dependency
    associated with a halo exchange and it is not the last
    entry in the read dependency list.
:raises GenerationError: if there is a read dependency
    associated with an asynchronous halo exchange.
:raises InternalError: if no read dependencies are found.

[docstring: src.psyclone.lfric.LFRicHaloExchange._compute_halo_write_info (src/psyclone/lfric.py, line 4167)]
signature: def _compute_halo_write_info(self):

Determines how much of the halo has been cleaned from any previous
redundant computation.

:return: a HaloWriteAccess object containing the required
    information, or None if no dependence information is found.
:rtype: :py:class:`psyclone.lfric.HaloWriteAccess` | None

:raises GenerationError: if more than one write dependence is
    found for this halo exchange as this should not be possible.

[docstring: src.psyclone.lfric.LFRicHaloExchange.required (src/psyclone/lfric.py, line 4190)]
signature: def required(self, ignore_hex_dep=False):

Determines whether this halo exchange is definitely required
``(True, True)``, might be required ``(True, False)`` or is definitely
not required ``(False, *)``.

If the optional ignore_hex_dep argument is set to True then
any read accesses contained in halo exchange nodes are
ignored. This option can therefore be used to filter out any
halo exchange dependencies and only consider non-halo exchange
dependencies if and when required.

Whilst a halo exchange is generally only ever added if it is
required, or if it may be required, this situation can change
if redundant computation transformations are applied. The
first argument can be used to remove such halo exchanges if
required.

When the first return value is True, the second return value
can be used to see if we need to rely on the runtime
(set_dirty and set_clean calls) and therefore add a
check_dirty() call around the halo exchange or whether we
definitely know that this halo exchange is required.

This routine assumes that a stencil size provided via a
variable may take the value 0. If a variables value is
constrained to be 1, or more, then the logic for deciding
whether a halo exchange is definitely required should be
updated. Note, the routine would still be correct as is, it
would just return more unknown results than it should).

:param bool ignore_hex_dep: if True then ignore any read             accesses contained in halo exchanges. This is an optional             argument that defaults to False.

:returns: (x, y) where x specifies whether this halo
    exchange is (or might be) required - True, or is not
    required - False. If the first tuple item is True then the
    second argument specifies whether we definitely know that
    we need the HaloExchange - True, or are not sure - False.
:rtype: (bool, bool)

[docstring: src.psyclone.lfric.LFRicHaloExchange.node_str (src/psyclone/lfric.py, line 4347)]
signature: def node_str(self, colour=True):

Creates a text summary of this HaloExchange node.

:param bool colour: whether or not to include control codes for colour.

:returns: text summary of this node, optionally with control codes                   for colour highlighting.
:rtype: str

[docstring: src.psyclone.lfric.LFRicHaloExchange.lower_to_language_level (src/psyclone/lfric.py, line 4365)]
signature: def lower_to_language_level(self):

:returns: this node lowered to language-level PSyIR.
:rtype: :py:class:`psyclone.psyir.nodes.Node`

[docstring: src.psyclone.lfric.LFRicHaloExchangeStart (src/psyclone/lfric.py, line 4404)]
signature: class LFRicHaloExchangeStart(LFRicHaloExchange):

The start of an asynchronous halo exchange. This is similar to a
regular halo exchange except that the Fortran name of the call is
different and the routine only reads the data being transferred
(the associated field is specified as having a read access). As a
result this class is not able to determine some important
properties (such as whether the halo exchange is known to be
required or not). This is solved by finding the corresponding
asynchronous halo exchange end (a halo exchange start always has a
corresponding halo exchange end and vice versa) and calling its
methods (a halo exchange end is specified as having readwrite
access to its associated field and therefore is able to determine
the required properties).

:param field: the field that this halo exchange will act on
:type field: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param check_dirty: optional argument (default True) indicating     whether this halo exchange should be subject to a run-time check     for clean/dirty halos.
:type check_dirty: bool
:param vector_index: optional vector index (default None) to     identify which component of a vector field this halo exchange is     responsible for
:type vector_index: int
:param parent: optional PSyIRe parent node (default None) of this     object
:type parent: :py:class:`psyclone.psyir.nodes.Node`

[docstring: src.psyclone.lfric.LFRicHaloExchangeStart._compute_stencil_type (src/psyclone/lfric.py, line 4448)]
signature: def _compute_stencil_type(self):

Call the required method in the corresponding halo exchange end
object. This is done as the field in halo exchange start is
only read and the dependence analysis beneath this call
requires the field to be modified.

:return: Return the type of stencil required for this pair of         halo exchanges
:rtype: str

[docstring: src.psyclone.lfric.LFRicHaloExchangeStart._compute_halo_depth (src/psyclone/lfric.py, line 4462)]
signature: def _compute_halo_depth(self):

Call the required method in the corresponding halo exchange end
object. This is done as the field in halo exchange start is
only read and the dependence analysis beneath this call
requires the field to be modified.

:return: Return the halo exchange depth as a Fortran string
:rtype: str

[docstring: src.psyclone.lfric.LFRicHaloExchangeStart.required (src/psyclone/lfric.py, line 4475)]
signature: def required(self):

Call the required method in the corresponding halo exchange end
object. This is done as the field in halo exchange start is
only read and the dependence analysis beneath this call
requires the field to be modified.

:returns: (x, y) where x specifies whether this halo exchange                   is (or might be) required - True, or is not required                   - False. If the first tuple item is True then the second                   argument specifies whether we definitely know that we need                   the HaloExchange - True, or are not sure - False.
:rtype: (bool, bool)

[docstring: src.psyclone.lfric.LFRicHaloExchangeStart._get_hex_end (src/psyclone/lfric.py, line 4491)]
signature: def _get_hex_end(self):

An internal helper routine for this class which finds the halo
exchange end object corresponding to this halo exchange start
object or raises an exception if one is not found.

:return: The corresponding halo exchange end object
:rtype: :py:class:`psyclone.lfric.LFRicHaloExchangeEnd`
:raises GenerationError: If no matching HaloExchangeEnd is         found, or if the first matching haloexchange that is found is         not a HaloExchangeEnd

[docstring: src.psyclone.lfric.LFRicHaloExchangeEnd (src/psyclone/lfric.py, line 4527)]
signature: class LFRicHaloExchangeEnd(LFRicHaloExchange):

The end of an asynchronous halo exchange. This is similar to a
regular halo exchange except that the Fortran name of the call is
different and the routine only writes to the data being
transferred.

:param field: the field that this halo exchange will act on
:type field: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param check_dirty: optional argument (default True) indicating
    whether this halo exchange should be subject to a run-time check
    for clean/dirty halos.
:type check_dirty: bool
:param vector_index: optional vector index (default None) to
    identify which index of a vector field this halo exchange is
    responsible for.
:type vector_index: int
:param parent: PSyIR parent node (default None) of this object.
:type parent: Optional[:py:class:`psyclone.psyir.nodes.Node`]

[docstring: src.psyclone.lfric.HaloDepth (src/psyclone/lfric.py, line 4564)]
signature: class HaloDepth:

Determines how much of the halo a read to a field accesses (the
halo depth).

:param parent: the parent PSyIR node of the region containing the field
               access that is represented.
:type parent: :py:class:`psyclone.psyir.nodes.Node`

:raises TypeError: if the parent argument is not a Node.

[docstring: src.psyclone.lfric.HaloDepth.annexed_only (src/psyclone/lfric.py, line 4607)]
signature: def annexed_only(self):

:returns: True if only annexed dofs are accessed in the halo and
          False otherwise.
:rtype: bool

[docstring: src.psyclone.lfric.HaloDepth.max_depth (src/psyclone/lfric.py, line 4616)]
signature: def max_depth(self):

:returns: True if the read to the field is known to access all
          of the halo and False otherwise.
:rtype: bool

[docstring: src.psyclone.lfric.HaloDepth.max_depth_m1 (src/psyclone/lfric.py, line 4625)]
signature: def max_depth_m1(self):

Returns whether the read to the field is known to access all of the
halo except the outermost level or not.

:returns: True if the read to the field is known to access all
          of the halo except the outermost and False otherwise.
:rtype: bool

[docstring: src.psyclone.lfric.HaloDepth.var_depth (src/psyclone/lfric.py, line 4637)]
signature: def var_depth(self):

Returns the PSyIR of the expression specifying the depth of halo
access if one is provided.

:returns: PSyIR specifying the halo access depth
          if one exists, and None if not.
:rtype: :py:class:`psyclone.psyir.nodes.Statement`

[docstring: src.psyclone.lfric.HaloDepth.set_by_value (src/psyclone/lfric.py, line 4648)]
signature: def set_by_value(self, max_depth: bool, var_depth: DataNode | None, annexed_only: bool, max_depth_m1: bool):

Set halo depth information directly.

:param max_depth: True if the field accesses all of the
    halo and False otherwise
:param var_depth: PSyIR expression specifying the halo
    access depth, if one exists, and None if not
:param annexed_only: True if only the halo's annexed dofs
    are accessed and False otherwise
:param max_depth_m1: True if the field accesses all of the halo but
    does not require the outermost halo to be correct, False otherwise

[docstring: src.psyclone.lfric.HaloDepth.psyir_expression (src/psyclone/lfric.py, line 4689)]
signature: def psyir_expression(self):

:returns: the PSyIR expression representing this HaloDepth.
:rtype: :py:class:`psyclone.psyir.nodes.Node`

[docstring: src.psyclone.lfric.halo_check_arg (src/psyclone/lfric.py, line 4710)]
signature: def halo_check_arg(field: LFRicKernelArgument, access_types: list[AccessType]) -> Kern:

Support function which performs checks to ensure the first argument
is a field, that the field is contained within Kernel or Builtin
call and that the field is accessed in one of the ways specified
by the second argument. If no error is reported it returns the
call object containing this argument.

:param field: the argument object we are checking
:param access_types: List of allowed access types.

:return: the call containing the argument object

:raises GenerationError: if the first argument to this function is
    the wrong type.
:raises GenerationError: if the first argument is not accessed in one of
    the ways specified by the second argument to the function.
:raises GenerationError: if the first argument is not contained
    within a call object.

[docstring: src.psyclone.lfric.HaloWriteAccess (src/psyclone/lfric.py, line 4753)]
signature: class HaloWriteAccess(HaloDepth):

Determines how much of a field's halo is written to (the halo depth)
when a field is accessed in a particular kernel within a
particular loop nest.

:param field: the field that we are concerned with.
:param parent: the parent PSyIR node associated with the scoping region
               that contains this halo access.

[docstring: src.psyclone.lfric.HaloWriteAccess.dirty_outer (src/psyclone/lfric.py, line 4769)]
signature: def dirty_outer(self):

Returns True if the writer is continuous and accesses the halo and
False otherwise. It indicates that the outer level of halo that has
been written to is actually dirty (well to be precise it is a partial
sum).

:returns: True if the outer layer of halo that is written                   to remains dirty and False otherwise.
:rtype: bool

[docstring: src.psyclone.lfric.HaloWriteAccess.clean_depth (src/psyclone/lfric.py, line 4783)]
signature: def clean_depth(self):

Returns the depth to which this halo is clean following the write.

:returns: PSyIR for the expression for the clean halo depth or None.
:rtype: :py:class:`psyclone.psyir.nodes.Node` | NoneType

[docstring: src.psyclone.lfric.HaloWriteAccess._compute_from_field (src/psyclone/lfric.py, line 4821)]
signature: def _compute_from_field(self, field: LFRicKernelArgument):

Internal method to compute what parts of a field's halo are written
to in a certain kernel and loop. The information computed is the depth
of access and validity of the data after writing. The depth of access
can be the maximum halo depth or a specified (literal or variable)
depth and the outer halo layer that is written to may be dirty or
clean.

:param field: the field that we are concerned with.

[docstring: src.psyclone.lfric.HaloReadAccess (src/psyclone/lfric.py, line 4874)]
signature: class HaloReadAccess(HaloDepth):

Determines how much of a field's halo is read (the halo depth) and
additionally the access pattern (the stencil) when a field is
accessed in a particular kernel within a particular loop nest.

:param field: the field for which we want information.
:type field: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param parent: the node where this HaloDepth belongs.
:type parent: :py:class:`psyclone.psyir.node.Node`

[docstring: src.psyclone.lfric.HaloReadAccess.needs_clean_outer (src/psyclone/lfric.py, line 4893)]
signature: def needs_clean_outer(self):

Returns False if the reader has a gh_inc access and accesses the
halo. Otherwise returns True.  Indicates that the outer level
of halo that has been read does not need to be clean (although
any annexed dofs do).

:return: Returns False if the outer layer of halo that is read         does not need to be clean and True otherwise.
:rtype: bool

[docstring: src.psyclone.lfric.HaloReadAccess.stencil_type (src/psyclone/lfric.py, line 4907)]
signature: def stencil_type(self):

Returns the type of stencil access used by the field(s) in the halo
if one exists. If redundant computation (accessing the full
halo) is combined with a stencil access (potentially accessing
a subset of the halo) then the access is assumed to be full
access (region) for all depths.

:returns: the type of stencil access used or None if there is no                   stencil.
:rtype: str

[docstring: src.psyclone.lfric.HaloReadAccess._compute_from_field (src/psyclone/lfric.py, line 4921)]
signature: def _compute_from_field(self, field: LFRicKernelArgument):

Internal method to compute which parts of a field's halo are read
in a certain kernel and loop. The information computed is the
depth of access and the access pattern. The depth of access
can be the maximum halo depth or a PSyIR expression specifying the
depth. The access pattern will only be specified if the kernel code
performs a stencil access on the field.

For a standard kernel that has been transformed to perform redundant
computation and has a field argument with a stencil access, the depth
of that field's halo that is read is computed as the *sum* of the
depth of the redundant computation and the stencil size. However, for
the special case of a Kernel which *must* iterate into the halo region
(has an ``OPERATES_ON`` of ``HALO_CELL_COLUMN`` or
``OWNED_AND_HALO_CELL_COLUMN``) to a depth ``ndepth``, say, then the
depth of the halo that is read is currently computed as the *maximum*
of ``ndepth`` and the stencil size. This is because, computing the sum
of ``ndepth`` and the stencil size results in a halo depth that is
greater than the maximum allowed. In this particular case, the stencil
accesses are 'parallel' to the halo and therefore this workaround is
valid. TODO #2781 - this case should be handled by adding support for
a new type of stencil rather than this ad-hoc fix.

:param field: the field that we are concerned with

:raises GenerationError: if an unsupported name for a loop
    upper-bound is found.
:raises GenerationError: if a Kernel with a stencil access performs
    redundant computation out to the maximum halo depth.

[docstring: src.psyclone.lfric.FSDescriptor (src/psyclone/lfric.py, line 5098)]
signature: class FSDescriptor:

Provides information about a particular function space used by
a meta-funcs entry in the kernel metadata. 

[docstring: src.psyclone.lfric.FSDescriptor.requires_basis (src/psyclone/lfric.py, line 5106)]
signature: def requires_basis(self):

Returns True if a basis function is associated with this
function space, otherwise it returns False. 

[docstring: src.psyclone.lfric.FSDescriptor.requires_diff_basis (src/psyclone/lfric.py, line 5112)]
signature: def requires_diff_basis(self):

Returns True if a differential basis function is
associated with this function space, otherwise it returns
False. 

[docstring: src.psyclone.lfric.FSDescriptor.fs_name (src/psyclone/lfric.py, line 5119)]
signature: def fs_name(self):

Returns the raw metadata value of this function space. 

[docstring: src.psyclone.lfric.FSDescriptors (src/psyclone/lfric.py, line 5124)]
signature: class FSDescriptors:

Contains a collection of FSDescriptor objects and methods
that provide information across these objects. We have one
FSDescriptor for each meta-funcs entry in the kernel
metadata.
# TODO #274 this should actually be named something like
BasisFuncDescriptors as it holds information describing the
basis/diff-basis functions required by a kernel.

:param descriptors: list of objects describing the basis/diff-basis                         functions required by a kernel, as obtained from                         metadata.
:type descriptors: list of :py:class:`psyclone.LFRicFuncDescriptor`.

[docstring: src.psyclone.lfric.FSDescriptors.exists (src/psyclone/lfric.py, line 5146)]
signature: def exists(self, fspace):

Return True if a descriptor with the specified function
space exists, otherwise return False. 

[docstring: src.psyclone.lfric.FSDescriptors.get_descriptor (src/psyclone/lfric.py, line 5157)]
signature: def get_descriptor(self, fspace):

Return the descriptor with the specified function space
name. If it does not exist raise an error.

[docstring: src.psyclone.lfric.FSDescriptors.descriptors (src/psyclone/lfric.py, line 5168)]
signature: def descriptors(self):

:return: the list of Descriptors, one for each of the meta-funcs
         entries in the kernel metadata.
:rtype: List of :py:class:`psyclone.lfric.FSDescriptor`

[docstring: src.psyclone.lfric.check_args (src/psyclone/lfric.py, line 5177)]
signature: def check_args(call, parent_call):

Checks that the kernel arguments provided via the invoke call are
consistent with the information expected, as specified by the
kernel metadata.

:param call: the object produced by the parser that describes the
             kernel call to be checked.
:type call: :py:class:`psyclone.parse.algorithm.KernelCall`
:param parent_call: the kernel-call object.
:type parent_call: :py:class:`psyclone.domain.lfric.LFRicKern`

:raises: GenerationError if the kernel arguments in the Algorithm layer
         do not match up with the kernel metadata.

[docstring: src.psyclone.lfric.LFRicArgStencil (src/psyclone/lfric.py, line 5233)]
signature: class LFRicArgStencil:

Provides stencil information about an LFRic kernel argument.
LFRicArgStencil can provide the extent, algorithm argument for the extent,
and the direction argument of a stencil or set any of these properties.

:param name:            the name of the stencil.
:param extent:          the extent of the stencil if it is known. It will
                        be known if it is specified in the metadata.
:param extent_arg:      the algorithm argument associated with the extent
                        value if extent was not found in the metadata.
:param direction_arg:   the direction argument associated with the
                        direction of the stencil if the direction of the
                        stencil is not known.

[docstring: src.psyclone.lfric.LFRicKernelArguments (src/psyclone/lfric.py, line 5254)]
signature: class LFRicKernelArguments(Arguments):

Provides information about LFRic kernel call arguments
collectively, as specified by the kernel argument metadata.

:param call: the kernel metadata for which to extract argument info.
:param parent_call: the kernel-call object.
:param check: whether to check for consistency between the
    kernel metadata and the algorithm layer. Defaults to True.

:raises GenerationError: if the kernel metadata specifies stencil extent.

[docstring: src.psyclone.lfric.LFRicKernelArguments.get_arg_on_space_name (src/psyclone/lfric.py, line 5374)]
signature: def get_arg_on_space_name(self, func_space_name):

Returns the first argument (field or operator) found that is on
the named function space, as specified in the kernel metadata. Also
returns the associated FunctionSpace object.

:param str func_space_name: Name of the function space (as specified                                     in kernel metadata) for which to                                     find an argument.
:return: the first kernel argument that is on the named function                  space and the associated FunctionSpace object.
:rtype: (:py:class:`psyclone.lfric.LFRicKernelArgument`,
         :py:class:`psyclone.domain.lfric.FunctionSpace`)
:raises: FieldNotFoundError if no field or operator argument is found                  for the named function space.

[docstring: src.psyclone.lfric.LFRicKernelArguments.get_arg_on_space (src/psyclone/lfric.py, line 5399)]
signature: def get_arg_on_space(self, func_space):

Returns the first argument (field or operator) found that is on
the specified function space. The mangled name of the supplied
function space is used for comparison.

:param func_space: The function space for which to find an argument.
:type func_space: :py:class:`psyclone.domain.lfric.FunctionSpace`
:return: the first kernel argument that is on the supplied function
         space
:rtype: :py:class:`psyclone.lfric.LFRicKernelArgument`
:raises: FieldNotFoundError if no field or operator argument is found
         for the specified function space.

[docstring: src.psyclone.lfric.LFRicKernelArguments.has_operator (src/psyclone/lfric.py, line 5424)]
signature: def has_operator(self, op_type=None):

Returns true if at least one of the arguments is an operator
of type op_type (either gh_operator [LMA] or gh_columnwise_operator
[CMA]). If op_type is None then searches for *any* valid operator
type. 

[docstring: src.psyclone.lfric.LFRicKernelArguments.unique_fss (src/psyclone/lfric.py, line 5445)]
signature: def unique_fss(self):

Returns a unique list of function space objects used by the
arguments of this kernel 

[docstring: src.psyclone.lfric.LFRicKernelArguments.unique_fs_names (src/psyclone/lfric.py, line 5451)]
signature: def unique_fs_names(self):

Return the list of unique function space names used by the
arguments of this kernel. The names are unmangled (i.e. as
specified in the kernel metadata) 

[docstring: src.psyclone.lfric.LFRicKernelArguments.first_field_or_operator (src/psyclone/lfric.py, line 5458)]
signature: def first_field_or_operator(self):

:returns: the first field or operator argument in the list.
:rtype: :py:class:`psyclone.lfric.LFRicKernelArgument`

:raises InternalError: if no field or operator argument is found.

[docstring: src.psyclone.lfric.LFRicKernelArguments.iteration_space_arg (src/psyclone/lfric.py, line 5475)]
signature: def iteration_space_arg(self):

Returns an argument we can use to dereference the iteration
space. This can be a field or operator that is modified or
alternatively a field that is read if one or more scalars
are modified. If a kernel writes to more than one argument then
that requiring the largest iteration space is selected.

:return: Kernel argument from which to obtain iteration space
:rtype: :py:class:`psyclone.lfric.LFRicKernelArgument`

[docstring: src.psyclone.lfric.LFRicKernelArguments.psyir_expressions (src/psyclone/lfric.py, line 5545)]
signature: def psyir_expressions(self):

:returns: the PSyIR expressions representing this Argument list.
:rtype: list of :py:class:`psyclone.psyir.nodes.Node`

[docstring: src.psyclone.lfric.LFRicKernelArguments.acc_args (src/psyclone/lfric.py, line 5556)]
signature: def acc_args(self):

:returns: the list of quantities that must be available on an                   OpenACC device before the associated kernel can be launched.
:rtype: list of str

[docstring: src.psyclone.lfric.LFRicKernelArguments.scalars (src/psyclone/lfric.py, line 5568)]
signature: def scalars(self):

Provides the list of names of scalar arguments required by the
kernel associated with this Arguments object. If there are none
then the returned list is empty.

:returns: A list of the names of scalar arguments in this object.
:rtype: list of str

[docstring: src.psyclone.lfric.LFRicKernelArgument (src/psyclone/lfric.py, line 5583)]
signature: class LFRicKernelArgument(KernelArgument):

This class provides information about individual LFRic kernel call
arguments as specified by the kernel argument metadata and the
kernel invocation in the Algorithm layer.

:param kernel_args: object encapsulating all arguments to the
                    kernel call.
:param arg_meta_data: information obtained from the metadata for
                      this kernel argument.
:param arg_info: information on how this argument is specified in
                 the Algorithm layer.
:param call: the kernel object with which this argument is associated.
:param check: whether to check for consistency between the
    kernel metadata and the algorithm layer. Defaults to True.

:raises InternalError: for an unsupported metadata in the argument
                       descriptor data type.

[docstring: src.psyclone.lfric.LFRicKernelArgument._ensure_unique_name (src/psyclone/lfric.py, line 5681)]
signature: def _ensure_unique_name(cls, name: str) -> str:

Given the proposed argument name, returns a new name that will be
unique in the final PSy routine.

:param name: the proposed name of a kernel argument.

:returns: a new name for the kernel argument.

[docstring: src.psyclone.lfric.LFRicKernelArgument.generate_method_call (src/psyclone/lfric.py, line 5700)]
signature: def generate_method_call(self, method, function_space=None):

Generate a PSyIR call to the given method of this object.

:param str method: name of the method to generate a call to.
:param Optional[str] function_space: name of the function space.

:returns: the generated call.
:rtype: :py:class:`psyclone.psyir.nodes.Call`

[docstring: src.psyclone.lfric.LFRicKernelArgument.generate_accessor (src/psyclone/lfric.py, line 5726)]
signature: def generate_accessor(self, function_space=None):

Generate a Reference accessing this object's data.

:param Optional[str] function_space: name of the function space.

:returns: the generated Reference.
:rtype: :py:class:`psyclone.psyir.nodes.Reference`

[docstring: src.psyclone.lfric.LFRicKernelArgument.ref_name (src/psyclone/lfric.py, line 5749)]
signature: def ref_name(self, function_space=None):

Returns the name used to dereference this type of argument (depends
on whether it is a field or operator and, if the latter, whether it
is the to- or from-space that is specified).

:param function_space: the function space of this argument
:type function_space: :py:class:`psyclone.domain.lfric.FunctionSpace`

:returns: the name used to dereference this argument.
:rtype: str

:raises GenerationError: if the supplied function space is not one                                  of the function spaces associated with                                  this argument.
:raises GenerationError: if the supplied function space is not being                                  returned by either 'function_space_from' or                                  'function_space_to'.
:raises GenerationError: if the argument type is not supported.

[docstring: src.psyclone.lfric.LFRicKernelArgument._init_data_type_properties (src/psyclone/lfric.py, line 5809)]
signature: def _init_data_type_properties(self, arg_info, check=True):

Set up kernel argument information from LFRicConstants: precision,
data type, proxy data type and module name. This is currently
supported for scalar, field and operator arguments.

:param arg_info: information on how this argument is specified             in the Algorithm layer.
:type arg_info: :py:class:`psyclone.parse.algorithm.Arg`
:param bool check: whether to use the algorithm             information. Optional argument that defaults to True.

[docstring: src.psyclone.lfric.LFRicKernelArgument._init_scalar_properties (src/psyclone/lfric.py, line 5850)]
signature: def _init_scalar_properties(self, alg_datatype, alg_precision, check=True):

Set up the properties of this scalar using algorithm datatype
information if it is available.

:param alg_datatype: the datatype of this argument as             specified in the algorithm layer or None if it is not             known.
:type alg_datatype: str or NoneType
:param alg_precision: the precision of this argument as             specified in the algorithm layer or None if it is not             known.
:type alg_precision: str or NoneType
:param bool check: whether to use the algorithm             information. Optional argument that defaults to True.

:raises InternalError: if the intrinsic type of the scalar is             not supported.
:raises GenerationError: if the datatype specified in the             algorithm layer is inconsistent with the kernel metadata.
:raises GenerationError: if the datatype for a gh_scalar             could not be found in the algorithm layer.
:raises NotImplementedError: if the scalar is a reduction and             its intrinsic type is not real.
:raises GenerationError: if the scalar is a reduction and is             not declared with default precision.

[docstring: src.psyclone.lfric.LFRicKernelArgument._init_field_properties (src/psyclone/lfric.py, line 5932)]
signature: def _init_field_properties(self, alg_datatype: str | None, check: bool=True) -> None:

Set up the properties of this field using algorithm datatype
information if it is available.

:param alg_datatype: the datatype of this argument as
    specified in the algorithm layer or None if it is not known.
:param check: whether to use the algorithm
    information. Optional argument that defaults to True.

:raises GenerationError: if the datatype for a gh_field
    could not be found in the algorithm layer.
:raises GenerationError: if the datatype specified in the
    algorithm layer is inconsistent with the kernel metadata.
:raises InternalError: if the intrinsic type of the field is
    not supported (i.e. is not real or integer).

[docstring: src.psyclone.lfric.LFRicKernelArgument._init_operator_properties (src/psyclone/lfric.py, line 5995)]
signature: def _init_operator_properties(self, alg_datatype: str | None, check: bool=True) -> None:

Set up the properties of this operator using algorithm datatype
information if it is available.

:param alg_datatype: the datatype of this argument as specified in
    the algorithm layer or None if it is not known.
:param check: whether to use the algorithm information. Optional
    argument that defaults to True.

:raises GenerationError: if the datatype for a gh_operator
    could not be found in the algorithm layer (and check is
    True).
:raises GenerationError: if the datatype specified in the
    algorithm layer is inconsistent with the kernel metadata.
:raises InternalError: if this argument is not an operator.

[docstring: src.psyclone.lfric.LFRicKernelArgument.is_scalar (src/psyclone/lfric.py, line 6062)]
signature: def is_scalar(self):

:returns: True if this kernel argument represents a scalar,                   False otherwise.
:rtype: bool

[docstring: src.psyclone.lfric.LFRicKernelArgument.is_scalar_array (src/psyclone/lfric.py, line 6072)]
signature: def is_scalar_array(self) -> bool:

:returns: True if this kernel argument represents a
          ScalarArray, False otherwise.

[docstring: src.psyclone.lfric.LFRicKernelArgument.is_field (src/psyclone/lfric.py, line 6081)]
signature: def is_field(self):

:returns: True if this kernel argument represents a field,                   False otherwise.
:rtype: bool

[docstring: src.psyclone.lfric.LFRicKernelArgument.is_operator (src/psyclone/lfric.py, line 6091)]
signature: def is_operator(self):

:returns: True if this kernel argument represents an operator,                   False otherwise.
:rtype: bool

[docstring: src.psyclone.lfric.LFRicKernelArgument.descriptor (src/psyclone/lfric.py, line 6101)]
signature: def descriptor(self):

:returns: a descriptor object which contains Kernel metadata                   about this argument.
:rtype: :py:class:`psyclone.domain.lfric.LFRicArgDescriptor`

[docstring: src.psyclone.lfric.LFRicKernelArgument.argument_type (src/psyclone/lfric.py, line 6110)]
signature: def argument_type(self):

:returns: the API type of this argument, as specified in                   the metadata.
:rtype: str

[docstring: src.psyclone.lfric.LFRicKernelArgument.intrinsic_type (src/psyclone/lfric.py, line 6119)]
signature: def intrinsic_type(self):

:returns: the intrinsic Fortran type of this argument for scalars                   or of the argument's data for fields and operators.
:rtype: str

[docstring: src.psyclone.lfric.LFRicKernelArgument.mesh (src/psyclone/lfric.py, line 6128)]
signature: def mesh(self):

:returns: mesh associated with argument ('GH_FINE' or 'GH_COARSE').
:rtype: str

[docstring: src.psyclone.lfric.LFRicKernelArgument.vector_size (src/psyclone/lfric.py, line 6136)]
signature: def vector_size(self):

:returns: the vector size of this argument as specified in                   the Kernel metadata.
:rtype: str

[docstring: src.psyclone.lfric.LFRicKernelArgument.name_indexed (src/psyclone/lfric.py, line 6145)]
signature: def name_indexed(self) -> str:

:returns: the name for this argument with an additional index
          which accesses the first element for a vector argument.

[docstring: src.psyclone.lfric.LFRicKernelArgument.nlayers (src/psyclone/lfric.py, line 6156)]
signature: def nlayers(self) -> str | None:

:returns: the number of vertical layers of this (field/operator)
    argument, as specified in the Kernel metadata. Default is None
    in which case the value is the same as that of the first
    field/operator argument.

[docstring: src.psyclone.lfric.LFRicKernelArgument.ndata (src/psyclone/lfric.py, line 6167)]
signature: def ndata(self) -> str:

:returns: the number of data values per dof of this (field/operator)
    argument, as specified in the Kernel metadata. The default
    value is "1".

[docstring: src.psyclone.lfric.LFRicKernelArgument.psyir_expression (src/psyclone/lfric.py, line 6176)]
signature: def psyir_expression(self):

Looks up or creates a reference to a suitable Symbol for this kernel
argument. If the argument is a scalar that has been provided as a
literal (in the Algorithm layer) then the PSyIR of the expression
is returned.

:returns: the PSyIR for this kernel argument.
:rtype: :py:class:`psyclone.psyir.nodes.Node`

:raises InternalError: if this argument is a literal but we fail to                                construct PSyIR that is consistent with this.
:raises NotImplementedError: if this argument is not a literal, scalar
                             or field.

[docstring: src.psyclone.lfric.LFRicKernelArgument.declaration_name (src/psyclone/lfric.py, line 6235)]
signature: def declaration_name(self):

:returns: the name for this argument with the array dimensions                   added if required.
:rtype: str

[docstring: src.psyclone.lfric.LFRicKernelArgument.proxy_name (src/psyclone/lfric.py, line 6246)]
signature: def proxy_name(self):

:returns: the proxy name for this argument.
:rtype: str

[docstring: src.psyclone.lfric.LFRicKernelArgument.proxy_name_indexed (src/psyclone/lfric.py, line 6254)]
signature: def proxy_name_indexed(self):

:returns: the proxy name for this argument with an additional                   index which accesses the first element for a vector                   argument.
:rtype: str

[docstring: src.psyclone.lfric.LFRicKernelArgument.proxy_declaration_name (src/psyclone/lfric.py, line 6266)]
signature: def proxy_declaration_name(self):

:returns: the proxy name for this argument with the array                   dimensions added if required.
:rtype: str

[docstring: src.psyclone.lfric.LFRicKernelArgument.proxy_data_type (src/psyclone/lfric.py, line 6277)]
signature: def proxy_data_type(self) -> str | None:

:returns: the type of this argument's proxy (if it exists) as
          defined in LFRic infrastructure.

[docstring: src.psyclone.lfric.LFRicKernelArgument.function_space (src/psyclone/lfric.py, line 6285)]
signature: def function_space(self) -> FunctionSpace:

Returns the expected finite element function space for a kernel
argument as specified by the kernel argument metadata: a single
function space for a field and function_space_from for an operator.

:returns: function space for this argument.

[docstring: src.psyclone.lfric.LFRicKernelArgument.function_space_to (src/psyclone/lfric.py, line 6299)]
signature: def function_space_to(self) -> FunctionSpace:

:returns: the 'to' function space of an operator.

[docstring: src.psyclone.lfric.LFRicKernelArgument.function_space_from (src/psyclone/lfric.py, line 6306)]
signature: def function_space_from(self) -> FunctionSpace:

:returns: the 'from' function space of an operator.

[docstring: src.psyclone.lfric.LFRicKernelArgument.function_spaces (src/psyclone/lfric.py, line 6313)]
signature: def function_spaces(self) -> list[FunctionSpace]:

Returns the expected finite element function space for a kernel
argument as specified by the kernel argument metadata: a single
function space for a field and a list containing
function_space_to and function_space_from for an operator.

:returns: function space(s) for this argument.

[docstring: src.psyclone.lfric.LFRicKernelArgument.function_space_names (src/psyclone/lfric.py, line 6326)]
signature: def function_space_names(self):

Returns a list of the names of the function spaces associated
with this argument. We have more than one function space when
dealing with operators.

:returns: list of function space names for this argument.
:rtype: list of str

[docstring: src.psyclone.lfric.LFRicKernelArgument.intent (src/psyclone/lfric.py, line 6343)]
signature: def intent(self):

Returns the Fortran intent of this argument as defined by the
valid access types for this API

:returns: the expected Fortran intent for this argument as                   specified by the kernel argument metadata
:rtype: str

[docstring: src.psyclone.lfric.LFRicKernelArgument.discontinuous (src/psyclone/lfric.py, line 6367)]
signature: def discontinuous(self):

Returns True if this argument is known to be on a discontinuous
function space including any_discontinuous_space, otherwise
returns False.

:returns: whether the argument is discontinuous.
:rtype: bool

[docstring: src.psyclone.lfric.LFRicKernelArgument.stencil (src/psyclone/lfric.py, line 6389)]
signature: def stencil(self):

:returns: stencil information for this argument if it exists.
:rtype: :py:class:`psyclone.lfric.LFRicArgStencil`

[docstring: src.psyclone.lfric.LFRicKernelArgument.stencil (src/psyclone/lfric.py, line 6397)]
signature: def stencil(self, value):

Sets stencil information for this kernel argument.

:param value: stencil information for this argument.
:type value: :py:class:`psyclone.lfric.LFRicArgStencil`

[docstring: src.psyclone.lfric.LFRicKernelArgument.infer_datatype (src/psyclone/lfric.py, line 6407)]
signature: def infer_datatype(self, proxy: bool=False) -> DataType:

Infer the datatype of this kernel argument in the PSy layer using
the LFRic API rules. If any LFRic infrastructure modules are required
but are not already present then suitable ContainerSymbols are added
to the outermost symbol table. Similarly, DataTypeSymbols are added for
any required LFRic derived types that are not already in the symbol
table.

TODO #1258 - ultimately this routine should not have to create any
DataTypeSymbols as that should already have been done.

:param proxy: whether or not we want the type of the proxy
    object for this kernel argument. Defaults to False (i.e.
    return the type rather than the proxy type).

:returns: the datatype of this argument.

:raises NotImplementedError: if an unsupported argument type is found.

[docstring: src.psyclone.lfric.LFRicACCEnterDataDirective (src/psyclone/lfric.py, line 6516)]
signature: class LFRicACCEnterDataDirective(ACCEnterDataDirective):

Sub-classes ACCEnterDataDirective to provide an API-specific implementation
of data_on_device().

[docstring: src.psyclone.lfric.LFRicACCEnterDataDirective.data_on_device (src/psyclone/lfric.py, line 6523)]
signature: def data_on_device(self, _):

Provide a hook to be able to add information about data being on a
device (or not). This is currently not used in LFRic.
