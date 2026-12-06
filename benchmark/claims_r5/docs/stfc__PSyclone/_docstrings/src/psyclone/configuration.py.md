# Docstrings from src/psyclone/configuration.py (Python; signature line and docstring only, code bodies not shown)

[docstring: src.psyclone.configuration (src/psyclone/configuration.py, line 1)]
signature: module src.psyclone.configuration

PSyclone configuration management module.

Deals with reading the config file and storing default settings.

[docstring: src.psyclone.configuration.ConfigurationError (src/psyclone/configuration.py, line 37)]
signature: class ConfigurationError(PSycloneError):

Class for all configuration-related errors.

:param str value: error message.
:param config: the Config object associated with the error.
:type config: :py:class:`psyclone.configuration.Config`.

[docstring: src.psyclone.configuration.Config (src/psyclone/configuration.py, line 54)]
signature: class Config:

Handles all configuration management. It is implemented as a singleton
using a class _instance variable and a get() function.

[docstring: src.psyclone.configuration.Config.get (src/psyclone/configuration.py, line 95)]
signature: def get(do_not_load_file=False):

Static function that if necessary creates and returns the singleton
config instance.

:param bool do_not_load_file: If set it will not load the default                config file. This is used when handling the command line so                that the user can specify the file to load.

[docstring: src.psyclone.configuration.Config.has_config_been_initialised (src/psyclone/configuration.py, line 111)]
signature: def has_config_been_initialised():

:returns: if the config class has loaded a (potential custom)             config file.

        

[docstring: src.psyclone.configuration.Config.get_repository_config_file (src/psyclone/configuration.py, line 120)]
signature: def get_repository_config_file():

This function returns the absolute path to the config file included
in the PSyclone repository. It is used by the testing framework to make
sure all tests get the same config file (see tests/config_tests for the
only exception).
:return str: Absolute path to the config file included in the                      PSyclone repository.

[docstring: src.psyclone.configuration.Config.__init__ (src/psyclone/configuration.py, line 135)]
signature: def __init__(self):

This is the basic constructor that only sets the supported APIs
and stub APIs, it does not load a config file. The Config instance
is a singleton, and as such will test that no instance already exists
and raise an exception otherwise.

:raises ConfigurationError: If a singleton instance of Config already
                            exists.

[docstring: src.psyclone.configuration.Config.load (src/psyclone/configuration.py, line 206)]
signature: def load(self, config_file: str | None=None, overwrite: str | None=None) -> None:

Loads a configuration file. The optional 'overwrite' parameter
is a space-separated string of key=value pairs which will overwrite
values in the config files (e.g.
"reproducible_reductions=true run_time_checks=true")

:param config_file: Override default configuration file to read.
:param overwrite: Optional string of key-value pairs that will
    overwrite settings in the config file.

:raises ConfigurationError: if there are errors or inconsistencies in
    the specified config file.

:raises ConfigurationError: if a user-provided overwrite string
    contains an invalid key.

[docstring: src.psyclone.configuration.Config.api_conf (src/psyclone/configuration.py, line 393)]
signature: def api_conf(self, api: str='') -> LFRicConfig | GOceanConfig:

Getter for the object holding API-specific configuration options.

:param api: Optional, the API for which configuration details are
        required. If none is specified, returns the config for the
        the current API.
:returns: object containing API-specific configuration

:raises ValueError: if api is not in the list of supported APIs.
:raises ConfigurationError: if the config file did not contain a
                            section for the requested API.

[docstring: src.psyclone.configuration.Config.find_file (src/psyclone/configuration.py, line 426)]
signature: def find_file():

Static method that searches various locations for a configuration
file. If the full path to an existing file has been provided in
the PSYCLONE_CONFIG environment variable then that is returned.
Otherwise, we search the following locations, in order:

- ${PWD}/.psyclone/
-  if inside-a-virtual-environment:
      <base-dir-of-virtual-env>/share/psyclone/
- ${HOME}/.local/share/psyclone/
- <system-install-prefix>/share/psyclone/
- <psyclone-installation-base>/share/psyclone/
- <psyclone-src-base>/config/

:returns: the fully-qualified path to the configuration file
:rtype: str

:raises ConfigurationError: if no config file is found

[docstring: src.psyclone.configuration.Config.frontend (src/psyclone/configuration.py, line 495)]
signature: def frontend(self) -> str:

:returns: the frontend used to parse the input files.

[docstring: src.psyclone.configuration.Config.frontend (src/psyclone/configuration.py, line 502)]
signature: def frontend(self, value: str) -> None:

:param value: which frontend to use to parse the input files.

:raises ConfigurationError: the provided value is not a string.
:raises ConfigurationError: the provided value is not supported.

[docstring: src.psyclone.configuration.Config.distributed_memory (src/psyclone/configuration.py, line 516)]
signature: def distributed_memory(self):

Getter for whether or not distributed memory is enabled

:returns: True if DM is enabled, False otherwise
:rtype: bool

[docstring: src.psyclone.configuration.Config.distributed_memory (src/psyclone/configuration.py, line 526)]
signature: def distributed_memory(self, dist_mem):

Setter for whether or not distributed memory support is enabled
in this configuration.

:param bool dist_mem: Whether or not dm is enabled

[docstring: src.psyclone.configuration.Config.api (src/psyclone/configuration.py, line 540)]
signature: def api(self):

Getter for the API selected by the user.

:returns: The name of the selected API.
:rtype: str

[docstring: src.psyclone.configuration.Config.api (src/psyclone/configuration.py, line 549)]
signature: def api(self, api):

Setter for the API selected by the user.

:param str api: The name of the API to use.

:raises ValueError if api is not a supported API.

[docstring: src.psyclone.configuration.Config.supported_apis (src/psyclone/configuration.py, line 562)]
signature: def supported_apis(self):

Getter for the list of APIs supported by PSyclone.

:returns: list of supported APIs
:rtype: list of str

[docstring: src.psyclone.configuration.Config.curated_api_list (src/psyclone/configuration.py, line 572)]
signature: def curated_api_list(self):

:returns: the curated list of PSyKAl DSLs supported.
:rtype: list[str]

[docstring: src.psyclone.configuration.Config.backend_checks_enabled (src/psyclone/configuration.py, line 580)]
signature: def backend_checks_enabled(self):

:returns: whether the validity checks in the PSyIR backend should be
          disabled.
:rtype: bool

[docstring: src.psyclone.configuration.Config.backend_checks_enabled (src/psyclone/configuration.py, line 589)]
signature: def backend_checks_enabled(self, value):

Setter for whether or not the PSyIR backend is to perform validation
checks.

:param bool value: whether or not to perform validation.

:raises TypeError: if `value` is not a boolean.

[docstring: src.psyclone.configuration.Config.backend_indentation_disabled (src/psyclone/configuration.py, line 605)]
signature: def backend_indentation_disabled(self) -> bool:

:returns: whether or not all indentation is disabled in the PSyIR
          backend.

[docstring: src.psyclone.configuration.Config.backend_indentation_disabled (src/psyclone/configuration.py, line 613)]
signature: def backend_indentation_disabled(self, value: bool):

Setter for whether or not all indentation is to be disabled in the
PSyIR backend.

:raises TypeError: if the supplied value is not a boolean.

[docstring: src.psyclone.configuration.Config.supported_stub_apis (src/psyclone/configuration.py, line 628)]
signature: def supported_stub_apis(self):

Getter for the list of APIs supported by the stub generator.

:returns: list of supported APIs.
:rtype: list of str

[docstring: src.psyclone.configuration.Config.reproducible_reductions (src/psyclone/configuration.py, line 638)]
signature: def reproducible_reductions(self):

Getter for whether reproducible reductions are enabled.

:returns: True if reproducible reductions are enabled, False otherwise.
:rtype: bool

[docstring: src.psyclone.configuration.Config.psyir_root_name (src/psyclone/configuration.py, line 648)]
signature: def psyir_root_name(self):

Getter for the root name to use when creating PSyIR names.

:returns: the PSyIR root name.
:rtype: str

[docstring: src.psyclone.configuration.Config.filename (src/psyclone/configuration.py, line 658)]
signature: def filename(self):

Getter for the full path and name of the configuration file used
to initialise this configuration object.

:returns: full path and name of configuration file
:rtype: str

[docstring: src.psyclone.configuration.Config.kernel_output_dir (src/psyclone/configuration.py, line 669)]
signature: def kernel_output_dir(self):

:returns: the directory to which to write transformed kernels.
:rtype: str

[docstring: src.psyclone.configuration.Config.kernel_output_dir (src/psyclone/configuration.py, line 680)]
signature: def kernel_output_dir(self, value):

Setter for kernel output directory.
:param str value: directory to which to write transformed kernels.

[docstring: src.psyclone.configuration.Config.include_paths (src/psyclone/configuration.py, line 688)]
signature: def include_paths(self):

:returns: the list of paths to search for Fortran include files.
:rtype: list of str.

[docstring: src.psyclone.configuration.Config.include_paths (src/psyclone/configuration.py, line 696)]
signature: def include_paths(self, path_list):

Sets the list of paths to search for Fortran include files.

:param path_list: list of directories to search.
:type path_list: list of str.

:raises ValueError: if `path_list` is not a list-like object.
:raises ConfigurationError: if any of the paths in the list do                                     not exist.

[docstring: src.psyclone.configuration.Config.valid_psy_data_prefixes (src/psyclone/configuration.py, line 719)]
signature: def valid_psy_data_prefixes(self):

:returns: The list of all valid class prefixes.
:rtype: list of str

[docstring: src.psyclone.configuration.Config.ocl_devices_per_node (src/psyclone/configuration.py, line 725)]
signature: def ocl_devices_per_node(self):

:returns: The number of OpenCL devices per node.
:rtype: int

[docstring: src.psyclone.configuration.Config.fortran_standard (src/psyclone/configuration.py, line 731)]
signature: def fortran_standard(self) -> str:

:returns: The Fortran standard to be used by fparser.
        

[docstring: src.psyclone.configuration.Config.get_default_keys (src/psyclone/configuration.py, line 736)]
signature: def get_default_keys(self):

Returns all keys from the default section.
:returns list: List of all keys of the default section as strings.

[docstring: src.psyclone.configuration.Config.get_constants (src/psyclone/configuration.py, line 742)]
signature: def get_constants(self):

:returns: the constants instance of the current API.
:rtype: :py:class:`psyclone.domain.lfric.LFRicConstants` |
    :py:class:`psyclone.domain.gocean.GOceanConstants`

[docstring: src.psyclone.configuration.Config.backend_intrinsic_named_kwargs (src/psyclone/configuration.py, line 750)]
signature: def backend_intrinsic_named_kwargs(self) -> bool:

:returns: whether the output of intrinsic named arguments is
          enabled for required intrinsic arguments.

[docstring: src.psyclone.configuration.Config.backend_intrinsic_named_kwargs (src/psyclone/configuration.py, line 758)]
signature: def backend_intrinsic_named_kwargs(self, output_kwargs: bool) -> None:

Setter for whether the backend should output required argument names
on IntrinsicCalls.

:param output_kwargs: whether to output required argument names.

[docstring: src.psyclone.configuration.BaseConfig (src/psyclone/configuration.py, line 773)]
signature: class BaseConfig:

A base class for functions that each API-specific class must provide.

:param section: :py:class:`configparser.SectionProxy`

[docstring: src.psyclone.configuration.BaseConfig.create_dict_from_list (src/psyclone/configuration.py, line 787)]
signature: def create_dict_from_list(input_list):

Takes a list of strings each with the format: key:value and creates
a dictionary with the key,value pairs. Any leading or trailing
white space is removed.

:param input_list: the input list.
:type input_list: list of str

:returns: a dictionary with the key,value pairs from the input list.
:rtype: dict[str, Any]

:raises ConfigurationError: if any entry in the input list
        does not contain a ":".

[docstring: src.psyclone.configuration.BaseConfig.get_precision_map_dict (src/psyclone/configuration.py, line 815)]
signature: def get_precision_map_dict(section):

Extracts the precision map values from the psyclone.cfg file
and converts them to a dictionary with integer values.

:returns: The precision maps to be used by this API.
:rtype: dict[str, int]

[docstring: src.psyclone.configuration.BaseConfig.get_constants (src/psyclone/configuration.py, line 841)]
signature: def get_constants(self):

:returns: an object containing all constants for the API.
:rtype: :py:class:`psyclone.domain.lfric.LFRicConstants` |
    :py:class:`psyclone.domain.gocean.GOceanConstants`

[docstring: src.psyclone.configuration.LFRicConfig (src/psyclone/configuration.py, line 849)]
signature: class LFRicConfig(BaseConfig):

LFRic-specific Config sub-class. Holds configuration options
specific to the LFRic API.

:param config: the 'parent' Config object.
:type config: :py:class:`psyclone.configuration.Config`
:param section: the entry for the '[lfric]' section of                     the configuration file, as produced by ConfigParser.
:type section: :py:class:`configparser.SectionProxy`

:raises ConfigurationError: for a missing mandatory configuration option.
:raises ConfigurationError: for an invalid option for the redundant                                 computation over annexed dofs.
:raises ConfigurationError: for an invalid run_time_checks flag.
:raises ConfigurationError: if argument datatypes in the 'default_kind'                                 mapping do not match the supported datatypes.
:raises ConfigurationError: for an invalid argument kind.
:raises ConfigurationError: for an invalid value type of NUM_ANY_SPACE.
:raises ConfigurationError: if the supplied number of ANY_SPACE                                 function spaces is less than or equal to 0.
:raises ConfigurationError: for an invalid value type of                                 NUM_ANY_DISCONTINUOUS_SPACE.
:raises ConfigurationError: if the supplied number of                                 ANY_DISCONTINUOUS_SPACE function                                 spaces is less than or equal to 0.

[docstring: src.psyclone.configuration.LFRicConfig.compute_annexed_dofs (src/psyclone/configuration.py, line 1012)]
signature: def compute_annexed_dofs(self):

Getter for whether or not we perform redundant computation over
annexed dofs.

:returns: true if we are to do redundant computation.
:rtype: bool

[docstring: src.psyclone.configuration.LFRicConfig.run_time_checks (src/psyclone/configuration.py, line 1024)]
signature: def run_time_checks(self):

Getter for whether or not we generate run-time checks in the code.

:returns: true if we are generating run-time checks
:rtype: bool

[docstring: src.psyclone.configuration.LFRicConfig.supported_fortran_datatypes (src/psyclone/configuration.py, line 1035)]
signature: def supported_fortran_datatypes(self):

Getter for the supported Fortran argument datatypes in LFRic.

:returns: supported Fortran datatypes for LFRic arguments.
:rtype: list of str

[docstring: src.psyclone.configuration.LFRicConfig.default_kind (src/psyclone/configuration.py, line 1046)]
signature: def default_kind(self):

Getter for default kind (precision) for real, integer and logical
datatypes in LFRic.

:returns: the default kinds for main datatypes in LFRic.
:rtype: dict of str

[docstring: src.psyclone.configuration.LFRicConfig.precision_map (src/psyclone/configuration.py, line 1058)]
signature: def precision_map(self):

Getter for precision map values for supported fortran datatypes
in LFRic. (Precision in bytes indexed by the name of the LFRic
kind parameter).

:returns: the precision map values for main datatypes in LFRic.
:rtype: dict[str, int]

[docstring: src.psyclone.configuration.LFRicConfig.num_any_space (src/psyclone/configuration.py, line 1071)]
signature: def num_any_space(self):

:returns: the number of ANY_SPACE function spaces in LFRic.
:rtype: int

[docstring: src.psyclone.configuration.LFRicConfig.num_any_discontinuous_space (src/psyclone/configuration.py, line 1080)]
signature: def num_any_discontinuous_space(self):

:returns: the number of ANY_DISCONTINUOUS_SPACE function                   spaces in LFRic.
:rtype: int

[docstring: src.psyclone.configuration.LFRicConfig.get_constants (src/psyclone/configuration.py, line 1089)]
signature: def get_constants(self):

:returns: an object containing all constants for the API.
:rtype: :py:class:`psyclone.domain.lfric.LFRicConstants`

[docstring: src.psyclone.configuration.GOceanConfig (src/psyclone/configuration.py, line 1101)]
signature: class GOceanConfig(BaseConfig):

Gocean1.0-specific Config sub-class. Holds configuration options
specific to the GOcean 1.0 API.

:param config: The 'parent' Config object.
:type config: :py:class:`psyclone.configuration.Config`
:param section: The entry for the gocean section of                     the configuration file, as produced by ConfigParser.
:type section:  :py:class:`configparser.SectionProxy`

[docstring: src.psyclone.configuration.GOceanConfig.make_property (src/psyclone/configuration.py, line 1204)]
signature: def make_property(dereference_format, type_name, intrinsic_type):

Creates a property (based on namedtuple) for a given Fortran
code to access a grid property, and the type.

:param str dereference_format: The Fortran code to access a property             given a field name (which will be used to replace a {0} in the             string. E.g. "{0}%whole%xstop").
:param str type_name: The type of the grid property, must be             'scalar' or 'array'.
:param str intrinsic_type: The intrinsic type of the grid property,             must be 'integer' or 'real'.

:returns: a namedtuple for a grid property given the Fortran
    statement to access it and the type.

:raises InternalError: if type_name is not 'scalar' or 'array'
:raises InternalError: if intrinsic_type is not 'integer' or 'real'

[docstring: src.psyclone.configuration.GOceanConfig.grid_properties (src/psyclone/configuration.py, line 1235)]
signature: def grid_properties(self):

:returns: the dict containing the grid properties.
:rtype: a dict with values of             namedtuple("Property","fortran type intrinsic_type") instances.

[docstring: src.psyclone.configuration.GOceanConfig.debug_mode (src/psyclone/configuration.py, line 1244)]
signature: def debug_mode(self):

:returns: whether we are generating additional debug code.
:rtype: bool

[docstring: src.psyclone.configuration.GOceanConfig.get_constants (src/psyclone/configuration.py, line 1253)]
signature: def get_constants(self):

:returns: an object containing all constants for GOcean.
:rtype: :py:class:`psyclone.domain.gocean.GOceanConstants`
