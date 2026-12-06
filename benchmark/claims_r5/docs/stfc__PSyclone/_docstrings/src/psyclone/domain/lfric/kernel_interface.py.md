# Docstrings from src/psyclone/domain/lfric/kernel_interface.py (Python; signature line and docstring only, code bodies not shown)

[docstring: src.psyclone.domain.lfric.kernel_interface (src/psyclone/domain/lfric/kernel_interface.py, line 1)]
signature: module src.psyclone.domain.lfric.kernel_interface

This module creates the expected arguments for an LFRic coded
kernel based on the kernel metadata.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface (src/psyclone/domain/lfric/kernel_interface.py, line 27)]
signature: class KernelInterface(ArgOrdering):

Create the kernel arguments for the supplied kernel as specified by
the associated kernel metadata and the kernel ordering rules
encoded in the ArgOrdering base class as method callbacks.

A PSyIR symbol table is created containing appropriate LFRic PSyIR
symbols to specify the arguments. If an argument is an array with
one or more dimension sizes specified by another argument, then
the associated array symbol is created so that it references the
appropriate symbol.

Related arguments - e.g. a field has an associated dofmap - are
not directly connected, they must be inferred from the function
space names. It is not yet clear whether this would be useful or
not.

TODO #928: This class should replace the current kernel stub generation
code when all of its methods are implemented.

:param kern: the kernel for which to create arguments.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.generate (src/psyclone/domain/lfric/kernel_interface.py, line 84)]
signature: def generate(self, var_accesses: VariablesAccessMap | None=None):

Call the generate base class then add the argument list as it can't
be appended as we go along.

:param var_accesses: an unused optional argument that stores
    information about variable accesses.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.cell_position (src/psyclone/domain/lfric/kernel_interface.py, line 115)]
signature: def cell_position(self, var_accesses: VariablesAccessMap | None=None) -> None:

Create an LFRic cell-position object and add it to the symbol table
and argument list.

:param var_accesses: an unused optional argument that stores
    information about variable accesses.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.mesh_height (src/psyclone/domain/lfric/kernel_interface.py, line 130)]
signature: def mesh_height(self, var_accesses: VariablesAccessMap | None=None) -> None:

Create LFRic mesh height (nlayers) objects and add to the
symbol table and argument list.

:param var_accesses: an unused optional argument that stores
    information about variable accesses.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.field_ndata (src/psyclone/domain/lfric/kernel_interface.py, line 159)]
signature: def field_ndata(self, var_accesses: VariablesAccessMap | None=None) -> None:

Add any distinct values of ndata (number of data values per dof)
required by field arguments to the argument list. Also add these
accesses to `var_accesses` if supplied.

:param var_accesses: an unused optional argument for interface
                     consistency.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface._mesh_ncell2d (src/psyclone/domain/lfric/kernel_interface.py, line 178)]
signature: def _mesh_ncell2d(self, var_accesses=None):

Not implemented.

:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: as this method is not implemented.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface._mesh_ncell2d_no_halos (src/psyclone/domain/lfric/kernel_interface.py, line 191)]
signature: def _mesh_ncell2d_no_halos(self, var_accesses=None):

Not implemented.

:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: as this method is not implemented.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.cell_map (src/psyclone/domain/lfric/kernel_interface.py, line 205)]
signature: def cell_map(self, var_accesses=None):

Not implemented.

:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: as this method is not implemented.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.field_vector (src/psyclone/domain/lfric/kernel_interface.py, line 218)]
signature: def field_vector(self, argvect, var_accesses=None):

Create LFRic field vector arguments and add them to the symbol
table and argument list. Also declare the associated "undf"
symbol if it has not already been declared so that it can be
used to dimension the field vector arguments.

:param argvect: the field vector to add.
:type argvect: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: if the datatype of the vector             field is not supported.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.field (src/psyclone/domain/lfric/kernel_interface.py, line 259)]
signature: def field(self, arg, var_accesses=None):

Create an LFRic field argument and add it to the symbol table and
argument list. Also declare the associated "undf" symbol if it
has not already been declared so that it can be used to
dimension the field argument.

:param arg: the field to add.
:type arg: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: if the datatype of the field is             not supported.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.stencil_unknown_extent (src/psyclone/domain/lfric/kernel_interface.py, line 298)]
signature: def stencil_unknown_extent(self, arg, var_accesses=None):

Not implemented.

:param arg: the kernel argument with which the stencil is associated.
:type arg: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: as this method is not implemented.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.stencil_unknown_direction (src/psyclone/domain/lfric/kernel_interface.py, line 314)]
signature: def stencil_unknown_direction(self, arg, var_accesses=None):

Not implemented.

:param arg: the kernel argument with which the stencil is associated.
:type arg: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: as this method is not implemented.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.stencil (src/psyclone/domain/lfric/kernel_interface.py, line 330)]
signature: def stencil(self, arg, var_accesses=None):

Not implemented.

:param arg: the kernel argument with which the stencil is associated.
:type arg: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: as this method is not implemented.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.operator (src/psyclone/domain/lfric/kernel_interface.py, line 345)]
signature: def operator(self, arg, var_accesses=None):

Create an LFRic operator argument and an ncells argument and add
them to the symbol table and argument list. Also declare the
associated 'fs_from', 'fs_to' symbols if they have not already
been declared so that they can be used to dimension the
operator symbol (as well as ncells).

:param arg: the operator to add.
:type arg: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param var_accesses: an unused optional argument that stores
    information about variable accesses.
:type var_accesses: :py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: if the datatype of the field is
    not supported.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.cma_operator (src/psyclone/domain/lfric/kernel_interface.py, line 393)]
signature: def cma_operator(self, arg, var_accesses=None):

Not implemented.

:param arg: the CMA operator argument.
:type arg: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: as this method is not implemented.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.scalar (src/psyclone/domain/lfric/kernel_interface.py, line 408)]
signature: def scalar(self, scalar_arg, var_accesses=None):

Create an LFRic scalar argument and add it to the symbol table and
argument list.

:param scalar_arg: the scalar to add.
:type scalar_arg: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: if the datatype of the scalar is             not supported.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.fs_common (src/psyclone/domain/lfric/kernel_interface.py, line 441)]
signature: def fs_common(self, function_space, var_accesses=None):

Create any arguments that are common to a particular function
space. At this time the only common argument is the number of
degrees of freedom. Create the associated LFRic symbol, and
add it to the symbol table and argument list.

:param function_space: the function space for any common arguments.
:type function_space: :py:class:`psyclone.domain.lfric.FunctionSpace`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.fs_intergrid (src/psyclone/domain/lfric/kernel_interface.py, line 462)]
signature: def fs_intergrid(self, function_space, var_accesses=None):

Not implemented.

:param arg: the CMA operator argument.
:type arg: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: as this method is not implemented.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.fs_compulsory_field (src/psyclone/domain/lfric/kernel_interface.py, line 477)]
signature: def fs_compulsory_field(self, function_space, var_accesses=None):

Create any arguments that are compulsory for a field on a
particular function space. At this time the compulsory
arguments are the unique number of degrees of freedom and the
dofmap. Create the associated LFRic symbol, and add it to the
symbol table and argument list. Also declare the number of
degrees of freedom and add to the symbol table if one has not
yet been added.

:param function_space: the function space for any compulsory arguments.
:type function_space: :py:class:`psyclone.domain.lfric.FunctionSpace`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.banded_dofmap (src/psyclone/domain/lfric/kernel_interface.py, line 513)]
signature: def banded_dofmap(self, function_space, var_accesses=None):

Not implemented.

:param function_space: the function space for this dofmap.
:type function_space: :py:class:`psyclone.domain.lfric.FunctionSpace`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: as this method is not implemented.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.indirection_dofmap (src/psyclone/domain/lfric/kernel_interface.py, line 528)]
signature: def indirection_dofmap(self, function_space, operator=None, var_accesses=None):

Not implemented.

:param function_space: the function space for this dofmap.
:type function_space: :py:class:`psyclone.domain.lfric.FunctionSpace`
:param operator: the CMA operator.
:type operator: :py:class:`psyclone.lfric.LFRicKernelArgument`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: as this method is not implemented.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.basis (src/psyclone/domain/lfric/kernel_interface.py, line 547)]
signature: def basis(self, function_space, var_accesses=None):

Create an LFRic basis function argument and add it to the symbol
table and argument list.

:param function_space: the function space for this basis function.
:type function_space: :py:class:`psyclone.domain.lfric.FunctionSpace`
:param var_accesses: an unused optional argument that stores
    information about variable accesses.
:type var_accesses: :py:class:`psyclone.core.VariablesAccessMap`

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.diff_basis (src/psyclone/domain/lfric/kernel_interface.py, line 566)]
signature: def diff_basis(self, function_space, var_accesses=None):

Create an LFRic differential basis function argument and add it to
the symbol table and argument list.

:param function_space: the function space for this             differential basis function.
:type function_space: :py:class:`psyclone.domain.lfric.FunctionSpace`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.field_bcs_kernel (src/psyclone/domain/lfric/kernel_interface.py, line 587)]
signature: def field_bcs_kernel(self, function_space, var_accesses=None):

Create the boundary-dofs mask argument required for the
enforce_bc_code kernel. Adds it to the symbol table and the argument
list.

:param function_space: the function space for this boundary condition.
:type function_space: :py:class:`psyclone.domain.lfric.FunctionSpace`
:param var_accesses: an unused optional argument that stores
    information about variable accesses.
:type var_accesses: :py:class:`psyclone.core.VariablesAccessMap`

:raises InternalError: if the kernel does not have a single field as
                       argument.
:raises InternalError: if the field argument is not on the
                       'ANY_SPACE_1' function space.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.operator_bcs_kernel (src/psyclone/domain/lfric/kernel_interface.py, line 637)]
signature: def operator_bcs_kernel(self, function_space, var_accesses=None):

Not implemented.

:param function_space: the function space for this bcs kernel
:type function_space: :py:class:`psyclone.domain.lfric.FunctionSpace`
:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises NotImplementedError: as this method is not implemented.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.ref_element_properties (src/psyclone/domain/lfric/kernel_interface.py, line 653)]
signature: def ref_element_properties(self, var_accesses=None):

Properties associated with the reference element

:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.mesh_properties (src/psyclone/domain/lfric/kernel_interface.py, line 664)]
signature: def mesh_properties(self, var_accesses=None):

Properties associated with the mesh

:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface.quad_rule (src/psyclone/domain/lfric/kernel_interface.py, line 675)]
signature: def quad_rule(self, var_accesses=None):

Create LFRic arguments associated with the required quadrature, if
they do not already exist, and add them to the symbol table
and argument list. The arguments depend on the type of
quadrature requested.

:param var_accesses: an unused optional argument that stores             information about variable accesses.
:type var_accesses: :            py:class:`psyclone.core.VariablesAccessMap`

:raises InternalError: if an unsupported quadrature shape is             found.

[docstring: src.psyclone.domain.lfric.kernel_interface.KernelInterface._create_basis (src/psyclone/domain/lfric/kernel_interface.py, line 744)]
signature: def _create_basis(self, function_space, mapping, basis_name_func, first_dim_value_func):

Internal utility to create an LFRic basis or differential basis
function argument specific to the particular quadrature that
is being used and add it to the symbol table and argument
list. Also declare the associated "ndf" symbol and any
quadrature-specific symbols if they have not already been
declared so that they can be used to dimension the basis or
differential basis symbol.

This utility function is used to avoid code replication as the
structure of a basis function is very similar to the structure
of a differential basis function.

:param function_space: the function space that this basis or             differential basis function is on.
:type function_space: :py:class:`psyclone.domain.lfric.FunctionSpace`
:param dict mapping: a mapping from quadrature type to basis             or differential basis class name.
:param method basis_name_func: a method that returns the name             of the basis or differential basis function for the             current function space.
:param function first_dim_value_func: a function that returns             the size of the first dimension of the basis or             differential basis function for the current function             space.

:raises NotImplementedError: if an evaluator shape is found             that is not a quadrature shape (currently just             'gh_evaluator').
:raises InternalError: if the supplied evaluator shape is not             recognised.
