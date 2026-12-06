.. -----------------------------------------------------------------------------
.. SPDX-FileCopyrightText: Copyright (c) 2019-2026 Science and Technology
..                         Facilities Council
.. SPDX-License-Identifier: BSD-3-Clause
.. See the full LICENSE file in the project root for details.
.. -----------------------------------------------------------------------------

.. highlight:: fortran

.. testsetup::

    import os
    from psyclone.parse import ModuleManager

    # Define SOURCE_FILE to point to an existing gocean 1.0 file.
    SOURCE_FILE = ("../src/psyclone/tests/test_files/"
        "gocean1p0/test11_different_iterates_over_one_invoke.f90")

.. _devguide_psy_data:

PSyData API
===========
PSyclone provides transformations that will insert callbacks to
an external library at runtime. These callbacks allow third-party
libraries to access data structures at specified locations in the
code.

Introduction to PSyData Classes
-------------------------------
The PSyData API imports a user-defined data type from a PSyData
module and creates an instance of this data type for each code
region. It then adds a sequence of calls to methods in that
instance. A simplified example::

    USE psy_data_mod, ONLY: PSyDataType
    TYPE(PSyDataType), target, save :: psy_data

    CALL psy_data%PreStart("update_field_mod", "update_field_code", 1, 1)
    ...

In order to allow several different callback libraries to be used
at the same time, for example to allow in-situ visualisation at
the same time as checking that read-only values are indeed not modified,
different module names and data types must be used.

PSyData divides its application into different classes. For example,
the class "profile" is used for all profiling tools (e.g. TAU, Vernier,
DrHook, or the NVIDIA profiling tools). This class name is used as a prefix for
the module name, the ``PSyDataType`` and functions. So if a profiling application
is linked the above code will actually look like this::

    USE profile_psy_data_mod, ONLY: profile_PSyDataType
    TYPE(profile_PSyDataType), target, save :: profile_psy_data

    CALL profile_psy_data%PreStart("update_field_mod", "update_field_code", 1, 1)

.. note::
    While adding the class prefix to the name of the instance variable
    is not necessary, it helps improves the readability of the created code.

The list of valid class prefixes is specified in the configuration file. It
can be extended by the user to support additional classes::

    [DEFAULT]
    ...
    VALID_PSY_DATA_PREFIXES = profile, extract

The class prefixes supported at the moment are:

.. tabularcolumns:: |l|L|

======================= =======================================================
Class Prefix            Description
======================= =======================================================
profile                 All libraries related to profiling tools like TAU,
                        DrHook, NVIDIA's profiling tools, Vernier etc. See
                        :ref:`userguide-profiling` for details.
extract                 For libraries used for kernel data extraction. See
                        :ref:`userguide-psyke` for details.
read_only_verify        Use a checksum to verify that variables that are 
                        read-only are not modified in a subroutine.
======================= =======================================================

In the following documentation the string ``PREFIX_`` is used
to indicate the class prefix used (e.g. ``profile``).

.. note:: 
    The transformations for profiling or kernel extraction allow
    to overwrite the default-prefix (see 
    :ref:`psy_data_parameters_to_constructor`).
    This can be used to link with two different libraries of the
    same class at the same time, e.g. you could use ``drhook_profile``
    and ``nvidia_profile`` as class prefixes. However, this would also
    require that the corresponding wrapper libraries be modified to use
    this new prefix.

Full Example
------------
The following example shows the full code created by PSyclone for a
kernel extraction (excluding declarations for user data). This code
is automatically inserted by the various transformations that are
based on ``PSyDataTrans``, like ``ProfileTrans`` and
``GOCeanExtractTrans``. More details can be found in
:ref:`psy_data_transformation`. ::

    [code block removed]


#. A user defined type ``PREFIX_PSyDataType`` is imported from the module
   ``PREFIX_psy_data_mod``.
#. A static variable of type ``PREFIX_PSyDataType`` is declared.
#. ``PreStart`` is called to indicate that a new that a new instrumented code
   region is started.
#. ``PreDeclareVariable`` is called for each variable passed to the data API
   either before or after the instrumented region.
#. ``PreEndDeclaration`` is called to indicate the end of the variable
   declarations.
#. ``ProvideVariable`` is called for each variable to be passed to the wrapper
   library before the instrumented region.
#. ``PreEnd`` is called to signal the end of all PSyData activity before the
   instrumented region.
#. Then the actual instrumented code region is entered.
#. After the instrumented region, a call to ``PostStart``
   is added to indicate that all further data output occurs after the
   instrumented region.
#. For each variable to be passed on to the wrapper library after the
   instrumented region a call to ``ProvideVariable`` is added.
#. A call to ``PostEnd`` is added once all variables have been provided.

.. note::
    Depending on the options provided to the PSyData transformation,
    some of the calls might not be created. For example, for a performance
    profiling library no variables will be declared or provided.



.. _psy_data_api:

API
---
This section describes the actual PSyData API in detail. It contains
all functions, data types and methods that need to be implemented for
a wrapper library.

The PSyData API includes two function calls that allow initialisation and
shut down of a wrapper library. These two calls must be inserted
manually into the program, and their location might depend on 
the wrapper library used - e.g. some libraries might need to be
initialised before ``MPI_Init`` is called, others might need to
be called after. Similarly the shutdown function might need to
be called before or after ``MPI_Finalize``.

 .. note::
    Not all PSyData libraries require these calls (for example,
    the NVIDIA profiling library does not need it, the data
    extraction libraries do not need it, ... ), but any PSyData
    library should include (potentially empty) subroutines in
    order to avoid linking problems. It is the responsibility
    of the user to decide if the initialisation and shutdown
    calls are unnecessary.

Similarly, the PSyData API also includes two function calls that allow
programmatic control of whether or not the underlying data-capture
mechanism is active. If this functionality is required then these
calls must be inserted manually into the program. They are intended to
be used e.g. when profiling only a part of a program's execution or
perhaps to switch on/off output of data for on-line visualisation. As
with the initialisation and shutdown subroutines, any PSyData library
should include implementations of these routines, even if they are
empty.


Init and Shutdown Functions
+++++++++++++++++++++++++++
.. method:: PREFIX_PSyDataInit()

    Initialises the wrapper library used. It takes no parameters, and must
    be called exactly once before any other PSyData-related function
    is invoked. Example::

        use profile_psy_data_mod, only : profile_PSyDataInit
        ...
        call profile_PSyDataInit()

.. method:: PREFIX_PSyDataShutdown()

    Cleanly shuts down the wrapper library used. It takes no parameters,
    and must be called exactly once. No more PSyData-related functions
    can be called after ``PSyDataShutdown`` has been executed. Example::

        use profile_psy_data_mod, only : profile_PSyDataShutdown
        ...
        call profile_PSyDataShutdown()

.. _psydata_start_stop_functions:

Start and Stop Functions
++++++++++++++++++++++++
.. method:: PREFIX_PSyDataStart()

   Currently not implemented in the kernel extraction wrapper.

   Starts or enables the PSyData library so that subsequent calls to
   the API cause data to be output. For instance, if we have a time-stepping
   application where ``timestep`` holds the value of the current time step
   then we could turn on profiling after the first 5 steps by doing::

       use profile_psy_data_mod, only: profile_PSyDataStart
       ...
       if(timestep == 6) call profile_PSyDataStart()

   (Assuming that profiling was disabled at application start by the
   runtime environment or by a call to ``profile_PSyDataStop`` - see below.)

   This routine may be called any number of times but must be after
   ``PSyDataInit()`` and before ``PSyDataShutdown()`` (if present).

.. method:: PREFIX_PSyDataStop()

   Currently not implemented in the kernel extraction wrapper.

   Stops or disables the PSyData library so that subsequent calls to
   the PSyData API have no effect. Continuing the above time-stepping
   example, we could turn off profiling after time step 10 by doing::

       use profile_psy_data_mod, only: profile_PSyDataStop
       ...
       if(timestep == 11) call profile_PSyDataStop()

   This routine may be called any number of times but must be after
   ``PSyDataInit()`` and before ``PSyDataShutdown()`` (if present).

.. _psy_data_type:

``PREFIX_PSyDataType``
++++++++++++++++++++++
The library using the PSyData API must provide a user-defined data type
called ``PREFIX_PSyDataType``. It is up to the application how this variable is
used. PSyclone will declare the variables to be static, meaning that they
can be used to accumulate data from call to call. An example of
the PSyDataType can be found in the example extraction code
(see ``lib/extract/binary/dl_esm_inf``,
``lib/extract/ascii/dl_esm_inf``,
``lib/extract/netcdf/dl_esm_inf``, or
:ref:`extraction_libraries` for
a detailed description), any of the profiling wrapper libraries
(all contained in ``lib/profiling``) or the read_only wrappers
(in ``lib/read_only``).

.. method:: PreStart(this, module_name, kernel_name, num_pre_vars, num_post_vars)

    This is the first method called when the instrumented region is
    executed. It takes 4 parameters (besides the implicit ``PREFIX_PSyDataType``
    instance):
    
    ``module_name``
      This is the name of the module in which the original Fortran source
      code is contained. Together with ``kernel_name`` it can be used to
      create a unique name for each instrumented region.

    ``kernel_name``
      The name of the kernel that is being executed.
    
    ``num_pre_vars``
      This is the number of variables that will be supplied using
      ``ProvideVar`` before the instrumented region is executed.
    
    ``num_post_vars``
      This is the number of variables that will be supplied using
      ``ProvideVar`` after the instrumented region is executed.
      The sum ``num_pre_vars+num_post_vars`` is the number of
      variable declarations that will follow.
    
    Typically the static ``PREFIX_PSyDataType`` instance can be used to store
    the module and kernel names if they are required later, or to allocate
    arrays to store variable data. This call is always created, even if
    no variables are to be provided.

.. method:: PreDeclareVariable(this, name, value)

    This method is called for each variable that will be written
    before or after the user-instrumented region. If a variable
    is written both before and after the region, the transformations will
    add two calls to ``PreDeclareVariable`` (it can be useful to
    provide a variable using a different name before and after,
    see :ref:`extraction_libraries`). If no variables are to be
    provided to the wrapper library, this call will not be created
    (and there is no need to implement this function in a wrapper
    library).
    
    ``name``
      This is the name of the variable as a string.
    
    ``value``
      This is the actual content of the variable.
    
    The same call is used for different arguments, so a generic
    interface is recommended to distinguish between
    the data types provided. The kernel extraction writer
    (see :ref:`extraction_libraries`) uses the following declaration
    (with types defined in the dl_esm_inf library)::    
    
        [code block removed]

.. method:: PreEndDeclaration(this)

    Called once all variables have been declared. This call is only
    inserted if any variables are to be provided either before or after
    the instrumented region (thus this call is not created for
    performance profiling).

.. method:: ProvideVariable(this, name, value)

    This method is called for each variable to be provided to the
    runtime library. 
    
    ``name``
      This is the name of the variable as a string.
    
    ``value``
      This is the actual content of the variable.
    
    The same method ``ProvideVariable`` is called to provide variable
    name and content before and after the user-instrumented region.
    Again it is expected that a library using the API will provide
    a generic interface to distinguish between the various possible data
    types, which will be different for each infrastructure library::
    
        generic, public :: ProvideVariable => WriteScalarInteger, &
                                              WriteScalarReal,    &
                                              WriteFieldDouble
    
.. method:: PreEnd(this)

    The method ``PreEnd`` is called after all variables have been
    provided before the instrumented region. This call is also not
    inserted if no variables are provided.


.. method:: PostStart(this)

    This is the first call after the instrumented region. It does not take
    any parameters, but the static ``PREFIX_PSyDataType`` instance can be used
    to store the name and number of variables if required. This will be
    followed by calls to ``ProvideVariable``, which is described above.
    This call is not used if no variables are provided.

.. method:: PostEnd(this)

    This method is the last call after an instrumented region. It indicates
    that all variables have been provided. It will always be created,
    even if no variables are to be provided.

    .. note::

        Only the ``PreDataStart`` call takes the module-
        and region-name as parameters. If these names are required
        by the PSyData runtime library in different calls, they must
        be stored in the ``PSyData`` object so that they are
        available when required.

.. _psy_data_transformation:

``PSyDataTrans``
----------------
Any transformation that uses the PSyData API works
by inserting a special node into the PSyclone tree representation
of the program. Only at program creation time is the
actual code created that implements the API. The
``PSyDataTrans`` transformation contained in
``psyir/transformations/psy_data_trans.py`` is the base
class for other transformations like profiling and
kernel data extraction. All derived transformations
mostly add specific validations, and provide
parameters to ``PSyDataTrans``, including the class
of the node to insert. After passing validation,
``PSyDataTrans`` creates an instance of the class
requested, and inserts it into the tree.

[docstring: src.psyclone.psyir.transformations.psy_data_trans.PSyDataTrans (src/psyclone/psyir/transformations/psy_data_trans.py, line 24)]
signature: class PSyDataTrans(RegionTrans):

Create a PSyData region around a list of statements. For
example:

>>> from psyclone.parse.algorithm import parse
>>> from psyclone.parse.utils import ParseError
>>> from psyclone.psyGen import PSyFactory
>>> api = "gocean"

>>> from psyclone.tests.utilities import get_psylayer_schedule
>>> filename = "test11_different_iterates_over_one_invoke.f90"
>>> schedule = get_psylayer_schedule(filename, api="gocean")
>>> from psyclone.psyir.transformations import PSyDataTrans
>>> data_trans = PSyDataTrans()
>>>
>>> # Enclose all children within a single PSyData region
>>> data_trans.apply(schedule.children)
>>> # Uncomment the following line to see a text view of the schedule
>>> # print(schedule.view())
>>> # Or to use custom region name:
>>> data_trans.apply(schedule.children,
...                  {"region_name": ("module","region")})

:param node_class: The Node class of which an instance will be inserted         into the tree (defaults to PSyDataNode).
:type node_class: :py:class:`psyclone.psyir.nodes.ExtractNode`


``PSyDataNode``
----------------
This is the base class for any node that is being inserted
into PSyclone's program tree to use the PSyData API.
The derived classes will typically control the behaviour
of ``PSyDataNode`` by providing additional parameters.

[docstring: src.psyclone.psyir.nodes.psy_data_node.PSyDataNode (src/psyclone/psyir/nodes/psy_data_node.py, line 35)]
signature: class PSyDataNode(Statement):

This class can be inserted into a schedule to instrument a set of nodes.
Instrument means that calls to an external library using the PSyData API
will be inserted before and after the child nodes, which will give that
library access to fields and the fact that a region is executed. This
can be used, for example, to add performance profiling calls, in-situ
visualisation of data, or for writing fields to a file (e.g. for creating
test cases, or using driver to run a certain kernel only). The node
allows specification of a class string which is used as a prefix for
the PSyData module name (prefix_psy_data_mod) and for the PSyDataType
(prefix_PSyDataType).

:param ast: reference into the fparser2 parse tree corresponding to
    this node.
:type ast: sub-class of :py:class:`fparser.two.Fortran2003.Base`
:param children: the PSyIR nodes that are children of this node. These
    will be made children of the child Schedule of this PSyDataNode.
:type children: list[:py:class:`psyclone.psyir.nodes.Node`]
:param parent: the parent of this node in the PSyIR tree.
:type parent: :py:class:`psyclone.psyir.nodes.Node`
:param prefix: a prefix to use for the PSyData module name
    (``prefix_psy_data_mod``) and the PSyDataType
    (``prefix_PSyDataType``) - a "_" will be added automatically.
    It defaults to the class prefix ("" for PSyDataNode), giving
    ``psy_data_mod``, and the data type ``PSyDataType``.
:param region_name: an optional name to
    use for this PSyDataNode, provided as a 2-tuple containing a
    module name followed by a local name. The pair of strings should
    uniquely identify a region unless aggregate information is required
    (and is supported by the runtime library).

:raises InternalError: if a prefix is specified that is not listed in the
    configuration file.


There are two ways of passing options to the
``PSyDataNode``. The first one is used to pass
parameters from the user's transformation script to the constructor
of the node inserted, the second for passing parameters
from a derived node to the ``PSyDataNode`` base class.

.. _psy_data_parameters_to_constructor:

Passing Parameters From the User to the Node Constructor
++++++++++++++++++++++++++++++++++++++++++++++++++++++++
Parameters can be passed as keyword arguments to the transformation's
``apply`` method (see :ref:`transformations_application`). For example,
``trans.apply(nodes, region_name=("my_module", "my_region"))`` overrides
the automatically generated region name. ``PSyDataTrans`` validates these
parameters and passes the node-construction arguments to the node factory.

The ``PSyDataNode`` constructor and ``create`` factory accept the following
keyword arguments. The node stores their values as instance attributes
for use at code creation time (PSyIR lowering). Direct node calls must use
keyword arguments, for example
``PSyDataNode(prefix="profile", region_name=("my_module", "my_region"))``.

.. table::
    :widths: 2,10

    =============== =========================================
    Parameter Name  Description
    =============== =========================================
    region_name     Overwrites the region name
                    used by the ``PSyDataNode``. It must
                    be a pair of strings: the first one being
                    the name of the module, the second the
                    name of the region. The names are used
                    e.g. by the ``ProfileNode`` to define
                    a unique region name for a profiled
                    code region, or by ``ExtractNode``
                    to define the file name for the output
                    data- and driver-files.
    prefix          A prefix to be used for the module name,
                    the user-defined data type and the
                    variables declared for the API.
    =============== =========================================


Passing Parameter From a Derived Node to the ``PSyDataNode``
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
The ``PSyDataNode.lower_to_language_level`` function accepts keyword
arguments that derived nodes use to control code creation. This function
is called internally during lowering. A derived node can pass its variable
lists directly, for example::

    return super().lower_to_language_level(
        pre_var_list=read_write_info.read_list,
        post_var_list=read_write_info.write_list)

The following keyword arguments are supported:

================ =========================================
Parameter Name   Description
================ =========================================
pre_var_list     A list of the variable names to be
                 extracted before the instrumented region.
post_var_list    A list of variable names to be extracted
                 after the instrumented region.
pre_var_postfix  An optional postfix that will be appended
                 to each variable name in the
                 ``pre_var_list``.
post_var_postfix An optional postfix that will be appended
                 to each variable name in the
                 ``post_var_list``.
================ =========================================

If there is no variable to be provided by the PSyData API (i.e both
``pre_variable_list`` and ``post_variable_list`` are empty), then the
``PSyDataNode`` will only create a call to ``PreStart`` and
``PostEnd``. This is utilised by the profiling node to make the profiling
API libraries (see :ref:`userguide-profiling`) independent of the infrastructure
library (since a call to ``ProvideVariable`` can contain API-specific
variable types). It also reduces the number of calls required before
and after the instrumented region which can affect overall
performance and precision of any measurements; see :ref:`userguide-profiling`
for more details.

The kernel extraction node ``ExtractNode`` uses the dependency
module to determine which variables are input- and output-parameters,
and provides these two lists to the ````lower_to_language_level``()`` function
of its base class, a ``PSyDataNode`` node. It also uses the ``post_var_postfix``
option as described under ``lower_to_language_level``()`` above (see also
:ref:`extraction_libraries`).

.. _psydata_base_class:

PSyData Base Class
-------------------
PSyclone provides a base class for all PSyData wrapper libraries. The
base class is independent of the API, but it can provide implementations for
scalars and arrays for all native Fortran types that are required by the
API-specific implementation. The base class does not have to be used, but it
provides useful functionality:

Verbosity:
    It will check the ``PSYDATA_VERBOSE`` environment flag. If it exists, it
    must have a value of either 0 (no messages), 1 (some messages, typically
    only ``PSyDataStart`` and ``PSyDataEnd``), or 2 (detailed messages,
    depending on wrapper library). All other values will result in a warning
    message being printed (and verbosity will be disabled). The verbosity level
    is available as ``this%verbosity``.

Module- and Region-Name Handling:
    The module stores the module name in ``this%module_name``, and the region
    name as ``this%region_name``.

Variable Index:
    It automatically sets ``this%next_var_index`` to 1 in ``PSyDataPreStart``
    ``PSyDataPreEndDeclaration`` and ``PostStart``. This variable will also
    be increased by one for each call to a Declare- or Provide-subroutine.
    It can be used to provide a reproducible index for declaring and
    providing a variable (and it also counts the number of declared variables,
    which can be used in e.g. ``PSyDataPreEndDeclaration`` to allocate arrays).

Start/Stop Handling:
    The base class maintains a module variable ``is_enabled``. This is set
    to true at startup, and gets enabled and disabled by calling the module
    functions ``PREFIX_PSyDataStart()`` and ``PREFIX_PSyDataStop()``
    (see :ref:`psydata_start_stop_functions`).
    It is up to the derived classes to actually use this setting. Of
    course it is also possible to ignore ``is_enabled`` and use a different
    mechanism. For example, the NVIDIA profiling wrapper library calls corresponding
    start and stop functions in the NVIDIA profiler.

Jinja Support:
    The base class is creating using the template language Jinja. It is
    therefore easy to automatically create the base functions for the
    argument types actually required by the wrapper library. See
    :ref:`jinja` for details.


.. _jinja:

Jinja Support in the Base Class
+++++++++++++++++++++++++++++++
Code written for a PSyData library is often very repetitive. For example, an
implementation of ``PreDeclareVariable`` must be provided for each data type.
For LFRic that can easily result in over 10 very similar subroutines (4 basic
types integer, logical, 4- and 8-byte reals; and 4- and 8-byte arrays of one to
four dimensions). In order to simplify the creation of these subroutines the
templating language Jinja is being used. Jinja creates code based on an template,
which makes it possible to maintain just one template implementation of a subroutine,
from which the various Fortran-type specific implementation will be generated.

Jinja is used in the generic base class ``PSyDataBase``, and the base class for all
``ReadOnly`` libraries. It is not required that any library using one of these base
classes itself uses Jinja. For example, the ReadOnly library for
dl_esm_inf does not use Jinja (except for processing the base class templates
of course), while the ReadOnly library for LFRic does. In case of dl_esm_inf,
there were only 5 data types that need to be supported, so it was easy to just
list these 5 functions in a generic interface. LFRic on the other hand uses
many more Fortran basic types, so it uses Jinja to create the code that declares
the generic interfaces. The additional advantage is that if new data types are
required by LFRic (e.g. if 5-dimensional arrays are used), there will be no code
change required (except for declaring the new types in the Makefile).

The PSyData base class ``PSyDataBaseType`` is contained in ``lib/psy_data_base.jinja``.
It is processed with the script ``process.py``, which will print the processed
file to stdout. The ``Makefile`` will automatically create the file
``psy_data_base.f90`` from the Jinja template and compile it. If you use the
base class in a wrapper library, you have to process the template in your library
directory with additional parameters to specify the required types and the prefix.
Besides the name of the template file to process the ``process.py`` script
takes the following parameters:

-types:
    A comma-separated list of Fortran basic types (no spaces allowed).
    The following type names are supported:

    ``real``:
        32-bit floating point value
    ``double``:
        64-bit floating point value
    ``int``:
        32-bit integer value
    ``long``:
        64-bit integer value
    ``logical``:
        32-bit logical value
    ``char``:
        A default string value

    Default value is ``real,double,int``.

-dims:
    A comma-separated list of dimensions (no spaces allowed). Default
    value is ``1,2,3,4``.

-prefix:
    The prefix to use for the PSyData type and functions. Default is
    empty (i.e. no prefix). If you specify a prefix, you have to
    add the ``_`` between the prefix and name explicitly.

-generic-declare:
    If this flag is specified, the processed template will also
    declare a generic subroutine with all ``declareXXX`` functions
    (see :ref:`generic_interfaces` for details).  

-generic-provide:
    If this flag is specified, the processed template will also
    declare a generic subroutine with all ``provideXXX`` functions
    (see :ref:`generic_interfaces` for details).

.. _generic_interfaces:

Details About Generic Interfaces
[code block removed]
