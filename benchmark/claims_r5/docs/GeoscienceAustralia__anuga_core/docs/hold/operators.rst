.. currentmodule:: anuga

Operators
=========


Setting Operators
~~~~~~~~~~~~~~~~~

.. autosummary::
   :toctree: generated

   Set_quantity_operator
   Set_stage_operator
   Set_elevation_operator


Inflow and Outflow Operators
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

[docstring: anuga.parallel.parallel_operator_factory.Inlet_operator (anuga/parallel/parallel_operator_factory.py, line 46)]
signature: def Inlet_operator(domain, region, Q, velocity=None, zero_velocity=False, default=0.0, tracer_concentrations=None, description=None, label=None, logging=False, master_proc=0, procs=None, verbose=False):

Inlet Operator - add water to a domain via an inlet.

:param domain: Specify domain
:param region: Apply Inlet flow over a region (which can be a Region, Polygon or line)
:param Q: function(t) or scalar discharge (m^3/s)
:param velocity: Optional [u,v] to set velocity of applied discharge
:param zero_velocity: If set to True, velocity of inlet region set to 0
:param default: If outside time domain of the Q function, use this default discharge
:param tracer_concentrations: dict of tracer name -> concentration (float or
    function of t) of the water the inlet adds; see Inlet_operator
:param description: Describe the Inlet_operator
:param label: Give Inlet_operator a label (name)
:param verbose: Provide verbose output



Example:

>>> inflow_region  = anuga.Region(domain, center=[0.0,0.0], radius=1.0)
>>> inflow = anuga.Inlet_operator(domain, inflow_region, Q = lambda t : 1 + 0.5*math.sin(t/60))

[code block removed]


Culvert and Bridge operators
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. autosummary::
   :toctree: generated

   Boyd_box_operator
   Boyd_pipe_operator
   Weir_orifice_trapezoid_operator
   Internal_boundary_operator


Other Operators
~~~~~~~~~~~~~~~~

.. autosummary::
   :toctree: generated

   
   Kinematic_viscosity_operator

   
