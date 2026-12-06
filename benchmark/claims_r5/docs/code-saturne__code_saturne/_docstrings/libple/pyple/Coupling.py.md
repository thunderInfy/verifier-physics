# Docstrings from libple/pyple/Coupling.py (Python; signature line and docstring only, code bodies not shown)

[docstring: libple.pyple.Coupling.name_to_id (libple/pyple/Coupling.py, line 36)]
signature: def name_to_id(Comm, name):

Return the id of the app with name "name" within the communicator.

[docstring: libple.pyple.Coupling.finalize (libple/pyple/Coupling.py, line 47)]
signature: def finalize():

Finalize usage of the Coupling module.

[docstring: libple.pyple.Coupling.ple_mpi_set (libple/pyple/Coupling.py, line 59)]
signature: class ple_mpi_set(object):

Python class which allows a manipulation of a ple_coupling_mpi_set_t.
This class also contains methods which correspond to the different
PLE functions which call upon a ple_coupling_mpi_set.

[docstring: libple.pyple.Coupling.ple_mpi_set.__init__ (libple/pyple/Coupling.py, line 68)]
signature: def __init__(self, sync_flags, app_type, app_name, base_comm, app_comm):

Initialization function

[docstring: libple.pyple.Coupling.ple_mpi_set.get_info (libple/pyple/Coupling.py, line 88)]
signature: def get_info(self, app_id):

Return app information under the form of a dictionnary.

[docstring: libple.pyple.Coupling.ple_mpi_set.get_n_apps (libple/pyple/Coupling.py, line 97)]
signature: def get_n_apps(self):

Return the number of apps in the MPI set

[docstring: libple.pyple.Coupling.ple_mpi_set.get_app_id (libple/pyple/Coupling.py, line 106)]
signature: def get_app_id(self):

Return the app id of the code making the call

[docstring: libple.pyple.Coupling.ple_mpi_set.synchronize (libple/pyple/Coupling.py, line 115)]
signature: def synchronize(self, sync_flags, time_step):

Synchronize the different codes in the MPI set.
Flag choices are available in Coupling.PLE_FLAGS dictionnary

[docstring: libple.pyple.Coupling.ple_mpi_set.get_status (libple/pyple/Coupling.py, line 125)]
signature: def get_status(self):

Return a list of status' for all applications within the set

[docstring: libple.pyple.Coupling.ple_mpi_set.get_timesteps (libple/pyple/Coupling.py, line 134)]
signature: def get_timesteps(self):

Return a list containing the time steps of all applications after a
call to synchronize.

[docstring: libple.pyple.Coupling.ple_mpi_set.dump (libple/pyple/Coupling.py, line 144)]
signature: def dump(self):

Dump MPI set information to stdout.
