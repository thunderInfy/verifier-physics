# Docstrings from adflow/mphys/mphys_adflow.py (Python; signature line and docstring only, code bodies not shown)

[docstring: adflow.mphys.mphys_adflow.print_func_call (adflow/mphys/mphys_adflow.py, line 27)]
signature: def print_func_call(component):

Prints the name of the class and function being. Useful for debugging when you want to see what order OpenMDAO
is calling things in.

To use, simply add "print_func_call(self)" to the beginning of any function you want to track the calling of. When
that function is called you'll get a printout that looks something like this:

===============================================
Calling ADflowForces.compute for cruise problem
===============================================

[docstring: adflow.mphys.mphys_adflow.set_vol_coords (adflow/mphys/mphys_adflow.py, line 51)]
signature: def set_vol_coords(solver, inputs):

Set the volume coordinates from the inputs vector.

Because setting the volume coordinates requires recomputing some intermediate values, this function only sets the
volume coordinates from the input vector if they are different from the coordinates already set in the solver.

Parameters
----------
solver : ADflow instance
    ADflow solver object to set the states of.
inputs : OpenMDAO inputs vector
    inputs vector, presumably containing an "adflow_vol_coords" entry.

Returns
-------
bool
    True on all procs if the coordinates were updated on any proc, False otherwise.

[docstring: adflow.mphys.mphys_adflow.set_surf_coords (adflow/mphys/mphys_adflow.py, line 85)]
signature: def set_surf_coords(solver, inputs):

Set the surface coordinates from the inputs vector.

Because setting the surface coordinates requires recomputing some intermediate values, this function only sets the
surface coordinates from the input vector if they are different from the coordinates already set in the solver.

Parameters
----------
solver : ADflow instance
    ADflow solver object to set the states of.
inputs : OpenMDAO inputs vector
    inputs vector, presumably containing an "x_aero" entry.

Returns
-------
bool
    True on all procs if the coordinates were updated on any proc, False otherwise.

[docstring: adflow.mphys.mphys_adflow.set_states (adflow/mphys/mphys_adflow.py, line 130)]
signature: def set_states(solver, outputs):

Set the states of the solver from the outputs vector.

Parameters
----------
solver : ADflow instance
    ADflow solver object to set the states of.
outputs : OpenMDAO outputs vector
    Outputs vector, presumably containing an "adflow_states" entry.

Returns
-------
bool
    True on all procs if the states were updated on any proc, False otherwise.

[docstring: adflow.mphys.mphys_adflow.setAeroProblem (adflow/mphys/mphys_adflow.py, line 159)]
signature: def setAeroProblem(solver, ap, ap_vars, inputs=None, outputs=None, print_dict=True):

Generic function to update the data in an ADflow solver object using the data passed in by OpenMDAO.

This function should be called at the start of any method that computes something using ADflow. It will update the
aeroproblem, the aero problem design variables, the surface or volume coordinates, depending on which values are
supplied in the OpenMDAO inputs and outputs vectors.

Parameters
----------
solver : ADflow instance
    ADflow solver object to update.
ap : AeroProblem instance
    The aeroproblem to set
ap_vars : list[str]
    The list of variables for this aeroproblem, currently this is stored in self.ap_vars in all ADflow MPhys
    components
inputs : OpenMDAO inputs vector
    inputs vector, by default None
outputs : OpenMDAO outputs vector
    outputs vector, by default None
print_dict : bool, optional
    _description_, by default True

Returns
-------
bool
    True if any data in the solver was updated, False otherwise. This is useful for determining if things like the
    residual need to be recomputed.

[docstring: adflow.mphys.mphys_adflow.ADflowMesh (adflow/mphys/mphys_adflow.py, line 227)]
signature: class ADflowMesh(ExplicitComponent):

Component to get the partitioned initial surface mesh coordinates

[docstring: adflow.mphys.mphys_adflow.ADflowMesh._getTriangulatedMeshSurface (adflow/mphys/mphys_adflow.py, line 274)]
signature: def _getTriangulatedMeshSurface(self, groupName=None, includeZipper=True, **kwargs):

This function returns a trianguled verision of the surface
mesh on all processors. The intent is to use this for doing
constraints in DVConstraints.

Returns
-------
surf : list
   List of points and vectors describing the surface. This may
   be passed directly to DVConstraint setSurface() function.

[docstring: adflow.mphys.mphys_adflow.ADflowWarper (adflow/mphys/mphys_adflow.py, line 358)]
signature: class ADflowWarper(ExplicitComponent):

OpenMDAO component that wraps the warping.

[docstring: adflow.mphys.mphys_adflow.ADflowSolver (adflow/mphys/mphys_adflow.py, line 422)]
signature: class ADflowSolver(ImplicitComponent):

OpenMDAO component that wraps the ADflow flow solver

[docstring: adflow.mphys.mphys_adflow.ADflowForces (adflow/mphys/mphys_adflow.py, line 721)]
signature: class ADflowForces(ExplicitComponent):

OpenMDAO component that wraps force integration

[docstring: adflow.mphys.mphys_adflow.AdflowHeatTransfer (adflow/mphys/mphys_adflow.py, line 817)]
signature: class AdflowHeatTransfer(ExplicitComponent):

OpenMDAO component that wraps heat transfer integration

[docstring: adflow.mphys.mphys_adflow.ADflowBuilder.__init__ (adflow/mphys/mphys_adflow.py, line 1339)]
signature: def __init__(self, options, mesh_options=None, scenario='aerodynamic', mesh_type='USMesh', restart_failed_analysis=False, err_on_convergence_fail=False, balance_group=None, user_family_groups=None, write_solution=True, res_ref=None):

Create an ADflow MPhys builder

Parameters
----------
options : dict
    ADflow options
mesh_options : dict, optional
    idwarp options, by default None
scenario : str, optional
    Scenario type to configure the groups, by default "aerodynamic"
mesh_type : str, optional
    mesh type option. "USMesh" or  "MultiUSMesh", by default "USMesh"
restart_failed_analysis : bool, optional
    Whether to retry after failed analysis, by default False
err_on_convergence_fail : bool, optional
    Whether to raise an analysis error if the solver stalls, by default False
balance_group : OpenMDAO Group or Component, optional
    Optional OpenMDAO group or component that is added inside the ADflowGroup after the internal components needed by ADflow. This can be used to define implicit relationships that depend on the aerodynamic functions and that need to be converged by varying inputs to ADflow.
user_family_groups : dict, optional
    Dictonary of {group: surfs} to add, by default None
write_solution : bool, optional
    Whether to automatically write solution files at the end of each (coupled) solution, by default True
res_ref : float, optional
    Reference residual value used for OpenMDAO's residual scaling, by default None

[docstring: adflow.mphys.mphys_adflow.ADflowBuilder.get_tagged_indices (adflow/mphys/mphys_adflow.py, line 1545)]
signature: def get_tagged_indices(self, tags):

Method that returns grid IDs for a list of body/boundary tags.

Parameters
----------
tags : list[str]
    List of surface tags to get grid IDs for. If tags is -1, then all grid IDs are returned.

Returns
-------
grid_ids : list[int]
    list of grid IDs that correspond to given body/boundary tags
