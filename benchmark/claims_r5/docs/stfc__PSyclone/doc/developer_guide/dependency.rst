.. -----------------------------------------------------------------------------
.. SPDX-FileCopyrightText: Copyright (c) 2021-2026 Science and Technology
..                         Facilities Council
.. SPDX-License-Identifier: BSD-3-Clause
.. See the full LICENSE file in the project root for details.
.. -----------------------------------------------------------------------------

[code block removed]


Dependency Analysis Tools
#########################

PSyIR nodes provide multiple methods to reason about the dependencies
and lifetimes of the symbols used in a PSyIR tree. These are described
in :ref:`the PSyIR dependency analysis methods section<psyir_dependency_methods>`.

These methods currently use two distinct implementations, the new
:ref:`variable access API<variable_accesses>` (which also provides the
:ref:`DefinitionUseChains<defusechain>` and the
:ref:`Loop Dependency Tools<deptools>` for deeper analysis), and the older
:ref:`PSyKAl dependency analysis<old_dependency_analysis>`.
There is a certain overlap between these two methods, and it is expected that
the old PSyKAl dependency analysis will be integrated with the variable access
API in the future (see
`#1148 <https://github.com/stfc/PSyclone/issues/1148>`_).

.. _psyir_dependency_methods:

PSyIR Dependency Analysis Methods
=================================


[code block removed]

[code block removed]

[code block removed]

[docstring: src.psyclone.psyir.nodes.reference.Reference.escapes_scope (src/psyclone/psyir/nodes/reference.py, line 283)]
signature: def escapes_scope(self, scope: Node, visited_nodes: set | None=None) -> bool:

Whether the symbol lifetime continues after the given scope. For
example, given the following fortran code:

[code block removed]

'b' and 'c' if it is local, finish their value lifetime at the end
of the loop scope (it is not re-used afterwards). While for 'a' and
'c' if it is global, their value may be used later and they "escape the
scope".

:param scope: the given scope that we evaluate.
:param visited_nodes: a set of nodes already visited, this is necessary
    because the dependency chains may contain cycles. Defaults to an
    empty set.
:returns: whether the symbol lifetime continues after the given scope.


[docstring: src.psyclone.psyir.nodes.reference.Reference.enters_scope (src/psyclone/psyir/nodes/reference.py, line 352)]
signature: def enters_scope(self, scope: Node, visited_nodes: set | None=None) -> bool:

Whether the symbol lifetime starts before the given scope. For
example, given the following fortran code:

[code block removed]

'a' does not enter the scope. Even if it had a value before in the loop
scope this is reassigned to a new value. However, 'b' and 'c' values
enter the scope, because there is a path in which they take the value
the symbol had before the scope.

:param scope: the given scope that we evaluate.
:param visited_nodes: a set of nodes already visited, this is necessary
    because the dependency chains may contain cycles. Defaults to an
    empty set.
:returns: whether the symbol lifetime starts before the given scope.


[code block removed]

PSyKAl analysis methods:

[docstring: src.psyclone.psyir.nodes.node.Node.dag (src/psyclone/psyir/nodes/node.py, line 482)]
signature: def dag(self, file_name='dag', file_format='svg'):

Create a dag of this node and its children, write it to file and
return the graph object.

:param str file_name: name of the file to create.
:param str file_format: format of the file to create. (Must be one
                        recognised by Graphviz.)

:returns: the graph object or None (if 'graphviz' is not found).
:rtype: :py:class:`graphviz.Digraph` or NoneType

:raises GenerationError: if the specified file format is not
                         recognised by Graphviz.


[code block removed]

[code block removed]


.. _old_dependency_analysis:

PSyKAl Dependence Analysis
==========================

The PSyKAl Kernel objects have additional dependency considerations that
we can infer by knowing which specific parts of the provided fields they
access. This information is given by the kernel metadata. Currently, how
we use this information differs between the GOcean and LFRic DSLs.

In Gocean, CodedKern have assignments as children (automatically generated
in the instance creation) that represent the computation pattern given
the kernel metadata. We call these assignment the kernel prototype. For
instance, a kernel with the following meta_args:

.. code-block:: fortran

     type(go_arg), dimension(3) :: meta_args =    &
          (/ go_arg(GO_WRITE, GO_CU, GO_POINTWISE),            & ! cu
             go_arg(GO_READ,  GO_CT, GO_STENCIL(000,110,000)), & ! p
             go_arg(GO_READ,  GO_CU, GO_POINTWISE)             & ! u
           /)

and called with:

.. code-block:: fortran

    call invoke( compute_cu(cu_fld, p_fld, u_fld) )

will have the following prototype assignment as child:

.. code-block:: fortran

    cu_fld%data(i,j) = p_fld%data(i,j) + p_fld%data(i,j + 1) + u_fld%data(i,j)

This assignment will not be generated to code because the lowering method
replaces the entire CodedKern with the appropriate call. But this child is
sufficient to provide the `VariablesAccessMap` used by generic PSyIR the
necessary access information to perform the needed dependency checks.

LFric does not currently use this virtual assignments, instead it uses
information provided by the `Argument` class attached to the CodedKern to
evaluate the ordering constraints between between kernels.

The `Argument` class is used to specify the data being passed into and
out of instances of the `Kern` class, `HaloExchange` class and
`GlobalReduction` class (and their subclasses).

As an illustration consider the following invoke::

   invoke(           &
       kernel1(a,b), &
       kernel2(b,c))

where the metadata for `kernel1` specifies that the 2nd argument is
written to and the metadata for `kernel2` specifies that the 1st
argument is read.

In this case the PSyclone dependence analysis will determine that
there is a flow dependence between the second argument of `Kernel1`
and the first argument of `Kernel2` (a read after a write).

Information about arguments is aggregated to the PSyIR node level
(`kernel1` and `kernel2` in this case) and then on to the parent
`loop` node resulting in a flow dependence (a read after a write)
between a loop containing `kernel1` and a loop containing
`kernel2`. This dependence is used to ensure that a transformation is
not able to move one loop before or after the other in the PSyIR
schedule (as this would cause incorrect results).

Dependence analysis is implemented in PSyclone to support
functionality such as adding and removing halo exchanges,
parallelisation and moving nodes in a PSyIR schedule. Dependencies
between nodes in a PSyIR schedule can be viewed as a DAG using the
`dag()` method within the `Node` base class.

DataAccess Class
----------------

The `DataAccess` class is at the core of PSyclone data dependence
analysis. It takes an instance of the `Argument` class on
initialisation and provides methods to compare this instance with
other instances of the `Argument` class. The class is used to
determine 2 main things, called `overlap` and `covered`.

Overlap
+++++++

`Overlap` specifies whether accesses specified by two instances of the
`Argument` class access the same data or not. If they do access the
same data their accesses are deemed to `overlap`. The best way to
explain the meaning of `overlap` is with an example:

Consider a one dimensional array called `A` of size 4 (`A(4)`). If one
instance of the `Argument` class accessed the first two elements of
array `A` and another instance of the `Argument` class accessed the
last two elements of array `A` then they would both be accessing array
`A` but their accesses would *not* `overlap`. However, if one instance
of the `Argument` class accessed the first three elements of array `A`
and another instance of the `Argument` class accessed the last two
elements of array `A` then their accesses would `overlap` as they are
both accessing element `A(3)`.

Having explained the idea of `overlap` in its general sense, in
practice PSyclone currently assumes that *any* two instances of the
`Argument` class that access data with the same name will always
`overlap` and does no further analysis (apart from halo exchanges and
vectors, which are discussed below). The reason for this is that
nearly all accesses to data, associated with an instance of the
`Argument` class, start at index 1 and end at the number of elements,
dofs or some halo depth. The exceptions to this are halo exchanges,
which only access the halo and boundary conditions, which only access
a subset of the data. However these subset accesses are currently not
captured in metadata so PSyclone must assume subset accesses do not
exist.

If there is a field vector associated with an instance of an
`Argument` class then all of the data in its vector indices are
assumed to be accessed when the argument is part of a `Kern` or a
`GlobalReduction`. However, in contrast, a `HaloExchange` only acts on a
single index of a field vector. Therefore there is one halo exchange
per field vector index. For example::

    InvokeSchedule[invoke='invoke_0_testkern_stencil_vector_type', dm=True]
    ... HaloExchange[field='f1', type='region', depth=1, check_dirty=True]
    ... HaloExchange[field='f1', type='region', depth=1, check_dirty=True]
    ... HaloExchange[field='f1', type='region', depth=1, check_dirty=True]
    ... Loop[type='',field_space='w0',it_space='cells', upper_bound='cell_halo(1)']
    ... ... CodedKern testkern_stencil_vector_code(f1,f2)

In the above PSyIR schedule, the field `f1` is a vector field and the
`CodedKern` `testkern\_stencil\_vector\_code` is assumed to access data in
all of the vector components. However, there is a separate `HaloExchange`
for each component. This means that halo exchanges accessing the
same field but different components do not `overlap`, but each halo
exchange does overlap with the loop node. The current implementation
of the `overlaps()` method deals with field vectors correctly.

Coverage
++++++++

The concept of `coverage` naturally follows from the discussion in the
previous section.

Again consider a one dimensional array called `A` of size 4
(`A(4)`). If one instance (that we will call the `source`) of the
`Argument` class accessed the first 3 elements of array `A`
(i.e. elements 1 to 3) and another instance of the `Argument` class
accessed the first two elements of array `A` then their accesses would
`overlap` as they are both accessing elements `A(1) and A(2)` and
elements `A(1) and A(2)` would be `covered`. However, access `A(3)`
for the `source Argument` class would not yet be `covered`. If a
subsequent instance of the `Argument` class accessed the 2nd and 3rd
elements of array `A` then all of the accesses (`A(1), A(2) and A(3)`)
would now be `covered` so the `source argument` would be deemed to be
covered.

In PSyclone the above situation occurs when a vector field is accessed
in a kernel and also requires halo exchanges e.g.::

   InvokeSchedule[invoke='invoke_0_testkern_stencil_vector_type', dm=True]
      HaloExchange[field='f1', type='region', depth=1, check_dirty=True]
      HaloExchange[field='f1', type='region', depth=1, check_dirty=True]
      HaloExchange[field='f1', type='region', depth=1, check_dirty=True]
      Loop[type='',field_space='w0',it_space='cells', upper_bound='cell_halo(1)']
         CodedKern testkern_stencil_vector_code(f1,f2)

In this case the PSyIR loop node needs to know about all 3 halo
exchanges before its access is fully `covered`. This functionality is
implemented by passing instances of the `Argument` class to the
`DataAccess` class `update_coverage()` method and testing the
access.covered property until it returns `True`.

::

   # this example is for a field vector 'f1' of size 3
   # f1_index[1,2,3] are halo exchange accesses to vector indices [1,2,3] respectively
   access = DataAccess(f1_loop)
   access.update_coverage(f1_index1)
   result = access.covered  # will be False
   access.update_coverage(f1_index2)
   result = access.covered  # will be False
   access.update_coverage(f1_index3)
   result = access.covered  # will be True
   access.reset_coverage()

Note the `reset_coverage()` method can be used to reset internal state
so the instance can be re-used (but this is not used by PSyclone at
the moment).

The way in which halo exchanges are placed means that it is not
possible for two halo exchange with the same index to depend on each
other in a schedule. As a result an exception is raised if this
situation is found.

Notice there is no concept of read or write dependencies here. Read or
write dependencies are handled by classes that make use of the
DataAccess class i.e. the `_field_write_arguments()` and
`_field_read_arguments()` methods, both of which are found in the
`Arguments` class.

.. _variable_accesses:

Variable Accesses
=================

When using PSyclone with generic Fortran code, it is not possible to
rely on pre-defined kernel information to determine dependencies
between loops. So an additional, somewhat lower-level API has been
implemented that can be used to determine variable accesses (READ,
WRITE etc.), which is based on the PSyIR information.  The only
exception to this is if a kernel is called, in which case the metadata
for the kernel declaration will be used to determine the variable
accesses for the call statement. The information about all variable
usage of a PSyIR node or a list of nodes can be gathered by creating
an object of type `psyclone.core.VariablesAccessMap`.  This class
uses a `Signature` object to keep track of the variables used.

Signature
---------

A signature can be thought of as a tuple that consists of the variable name
and structure members used in an access - called components. For example,
an access like
`a(1)%b(k)%c(i,j)` would be stored with a signature `(a, b, c)`, giving
three components `a`, `b`, and `c`.
A simple variable such as `a` is stored as a one-element tuple `(a, )`, having
a single component.

[docstring: src.psyclone.core.signature.Signature (src/psyclone/core/signature.py, line 14)]
signature: class Signature:

Given a variable access of the form ``a(i,j)%b(k,l)%c``, the signature
of this access is the tuple ``(a,b,c)``. For a simple scalar variable
``a`` the signature would just be ``(a,)``.
The signature is the key used in `VariablesAccessMap`. In order to make
sure two different signature objects containing the same variable
can be used as a key, this class implements `__hash__` and other special
functions.
The constructor also supports appending an existing signature to this
new signature using the `sub_sig` argument. This is used in
StructureReference to assemble the overall signature of a structure
access.

:param variable: the variable that is accessed.
:type variable: str or tuple of str or list of str

:param sub_sig: a signature that is to be added to this new signature.
:type sub_sig: :py:class:`psyclone.core.Signature`


AccessType
----------

An individual access to a ``Signature`` is described by an instance of the
``AccessType`` enumeration:

[docstring: src.psyclone.core.access_type.AccessType (src/psyclone/core/access_type.py, line 15)]
signature: class AccessType(Enum):

A simple enum-class for the various valid access types.
    


VariablesAccessMap
-------------------

The `VariablesAccessMap` class is used to store information about all
accesses in a region of code. To collect access information, call any
Node `reference_accesses()` method for the code region of interest.
It will return the accesses for the PSyIR in a dictionary of
kind `VariablesAccessMap`.

[code block removed]

[docstring: src.psyclone.core.variables_access_map.VariablesAccessMap (src/psyclone/core/variables_access_map.py, line 21)]
signature: class VariablesAccessMap(dict):

This dictionary stores `AccessSequence` instances indexed by
their signature.


This class collects information for each variable used in the tree
starting with the given node. Use the `update()` method to
combine two `VariablesAccessMap` objects into one. It is up to the user to
keep track of which statements (PSyIR nodes) a given `VariablesAccessMap`
instance is holding information about. If the PSyIR tree is modified the
`VariablesAccessMap` maps become invalid, so it is not recommended to
store them.


AccessSequence
--------------
The values of the `VariablesAccessMap` map are `AccessSequence`, which contain
the sequence of accesses to a given variable. When a new variable is detected
when adding access information to a `VariablesAccessMap` instance via the
`add_access()` method, a new instance of `AccessSequence` is added,
which in turn stores all accesses to the specified variable.

[docstring: src.psyclone.core.access_sequence.AccessSequence (src/psyclone/core/access_sequence.py, line 141)]
signature: class AccessSequence(list):

This class stores a list with all accesses to one variable.

:param signature: signature of the variable.
:type signature: :py:class:`psyclone.core.Signature`


AccessInfo
----------
The class `AccessSequence` is an ordered list of `psyclone.core.AccessInfo`
instances to store all accesses to a single variable. A new instance of
`AccessInfo` is appended to the list whenever `add_access()` is called.

[docstring: src.psyclone.core.access_sequence.AccessInfo (src/psyclone/core/access_sequence.py, line 22)]
signature: class AccessInfo:

This class stores information about an access to a variable (the node
where it happens and the type of access, and the index accessed if
available).

:param access: the access type.
:param node: Node in PSyIR in which the access happens, can also
    be a DataSymbol.


Access Examples
---------------

Below we show a simple example of how to use this API. This is from the
`psyclone.psyir.nodes.OMPParallelDirective`, and it is used to
determine a list of all the scalar variables that must be declared as
thread-private. Note that this code does not handle the usage of
`first-private` declarations.

..
    The testsetup provides the access information to
        [code block removed]
       [code block removed]
    It should therefore report that 'i' and 'j' should be private
    variables, 'k' is not initialised and therefore assumed to be public.

[code block removed]

.. testoutput::
    :hide:

    Private variable i
    Private variable j


The next, hypothetical example shows how the `VariablesAccessMap` class
can be used iteratively. Assume that you have a function
`can_be_parallelised` that determines
if the given variable accesses can be parallelised, and the aim is to
determine the largest consecutive block of statements that can be
executed in parallel. The accesses of one statement at a time are added
until we find accesses that would prevent parallelisation:

..
    The testsetup provides two statements, and a dummy function
    'can_be_parallelised', which always returns True. It should
    therefore report 2 parallelisable statements.

[code block removed]

.. testoutput::
    :hide:

    The first 3 statements can be parallelised.


.. note:: There is a certain overlap in the dependency analysis code
          and the variable access API. More work on unifying those two
          approaches will be undertaken in the future. Also, when calling
          `reference_accesses()` for an LFRic or GOcean kernel, the
          variable access mode for parameters is taken
          from the kernel metadata, not from the actual kernel source 
          code.

.. _deptools:

Loop Dependency Tools
=====================

PSyclone contains a class that builds upon the data-dependency functionality
to provide useful tools for dependency analysis. It especially provides
messages for the user to indicate why parallelisation was not possible. It
uses `SymPy` internally to compare expressions symbolically.

[docstring: src.psyclone.psyir.tools.dependency_tools.DependencyTools (src/psyclone/psyir/tools/dependency_tools.py, line 117)]
signature: class DependencyTools:

This class provides some useful dependency tools, allowing a user to
overwrite/modify functions depending on the application. It includes
a messaging system where functions can store messages that might be
useful for the user to see.

:param loop_types_to_parallelise: A list of loop types that will be
    considered for parallelisation. An example loop type might be
    'lat', indicating that only loops over latitudes should be
    parallelised. The actually supported list of loop types is
    specified in the PSyclone config file. This can be used to
    exclude for example 1-dimensional loops.
:type loop_types_to_parallelise: Optional[List[str]]

:raises TypeError: if an invalid loop type is specified.



.. note:: PSyclone provides :ref_guide:`ReplaceInductionVariableTrans psyclone.psyir.transformations.replace_induction_variables_trans.html#psyclone.psyir.transformations.replace_induction_variables_trans.ReplaceInductionVariablesTrans`,
          a transformation that can be very useful to improve the ability of
          the dependency analysis to provide useful information. It is
          recommended to run this transformation on a copy of the tree, since
          the transformation might prevent other optimisations. For example,
          it will set the values of removed variables at the end of the loop,
          which can prevent loop fusion etc to work as expected.

An example of how to use this class is shown below. (Note that this is just
for demonstration purposes: in reality the `validate` method of `OMPLoopTrans`
will also use the dependence analysis to check that the transformation is
safe.) It takes a list of statements
(i.e. nodes in the PSyIR), and adds 'OMP DO' directives around loops that
can be parallelised:

..
    The setup passes a single (not-nested) loop as `loop_statements`.

[code block removed]

.. testoutput::
    :hide:

    Error: The write access to 'a(i,i)' in 'a(i,i) = j + k' and the read access to 'a(i + 1,i + 1)' in 'a(i,i) = a(i + 1,i + 1)' are dependent and cannot be parallelised. Variable: 'a'.

.. _defusechain:

DefinitionUseChain
==================
PSyclone also provides a DefinitionUseChain class, which can search for forward
and backward dependencies for a given Reference inside a region of code. This
implementation differs from the DependencyTools as it is control-flow aware, so
can find many dependencies for a single Reference in a given Routine or scope.

This is primarily used to implement the `Reference.next_accesses` and
`Reference.previous_accesses` functions, but can be used directly as follows:

.. code::

    chain = DefinitionUseChain(reference)
    accesses = chain.find_forward_accesses()
    # accesses contains Nodes that are dependent on reference
    accesses[0].....

By default the dependencies will be searched for in the containing Routine.

Limitations
-----------
At the moment the DefinitionUseChain assumes that any control flow could not be taken, i.e.
any code inside a Loop or If statement is not guaranteed to occur. These dependencies
will be found, but will not limit further searching into the tree.
Additionally, GOTO statements are not supported and if found, will throw an Exception.

Also, the DefinitionUseChain does reference the whole Loop when there is a dependency
to the loop variable (because we didn't have it on the tree before). This will be
fixed by #3486.
