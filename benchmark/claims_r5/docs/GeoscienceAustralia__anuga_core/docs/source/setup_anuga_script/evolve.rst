.. _evolve:

.. currentmodule:: anuga

Setting up the Evolve loop
==========================

Running an ANUGA model involves five basic steps:

* Creating a domain
* Setting up the initial conditions
* Setting up the boundary conditions
* Setting up any operators and structures (rainfall, culverts, etc.)
* Evolving the model

Here we describe the last step, how to run (evolve) the model for a specified amount of time. 

Evolving the Model
------------------

In addition to evolving the model, it would be good to be able to interact with the evolving model. This 
is all provided by the :meth:`evolve <Domain.evolve>` method 
of the :doc:`Domain <../setup_anuga_script/domain>` object. 

Suppose we have created and set up a Domain by completing the first 4 basic steps.
For example here is such a setup for a domain object called `domain`:

>>> domain = anuga.rectangular_cross_domain(10,5)
>>> domain.set_quantity('elevation', function = lambda x,y : x/10)
>>> domain.set_quantity('stage', expression = "elevation + 0.2" )
>>> Br = anuga.Reflective_boundary(domain)
>>> domain.set_boundary({'left' : Br, 'right' : Br, 'top' : Br, 'bottom' : Br})


To evolve the model we would use the domain's evolve method, using the following 
code:

[code block removed]

This will run the model from `time=0` to the `finaltime = 10.0`. The method will `yield` 
to the for loop every `yieldstep = 1`. By default the state 
of the simulation will be saved to a file (by default named `domain.sww`) 
every `yieldstep`, in this case every 1 second of simulation time. 

As the `evolve` construct provides a `for` loop (via the python `yield` construct) it is possible
to include extra code within the loop. A typical `evolve` loop can provide some printed feedback
using the :meth:`print_timestepping_statistics <anuga.Domain.print_timestepping_statistics>` method, i.e.,

[code block removed]

During the evolution the yieldsteps are fixed but to maintain stability of the simulation, the 
underlying computation uses inner evolve timesteps which are generally much smaller than the yieldstep. 
The number of these inner evolve timesteps are reported as steps and the
range of the sizes of these evolve timesteps are reported as the delta t. 

Duration instead of finaltime
-----------------------------

It can also be convenient to evolve for a specific `duration`. In this case we replace the `finaltime`
argument with `duration`. I.e. let us continue the evolution for 7 seconds with yieldstep now
set to 2 seconds.

[code block removed]



Outputstep
----------


Sometimes it is necessary to interact with the evolution using a small 
`yieldstep` (such as controlling a hydraulic structure). In this case the `sww` file stored 
at each yieldstep can become prohibitively large. 

Instead you can save the state every `outputstep` time interval, while still 
interacting every `yieldstep` interval. 

For instance. let us continue the evolution, but now with a smaller yieldstep 
of 0.5 seconds, but with output to  `domain.sww` every 2 seconds.

[code block removed]


Typical situations could be `yieldstep = 1.0` and `outputstep=300`. 
In this case the `sww` file will be 300 times smaller than just using `yieldstep` for 
output. 

Start Time
----------

By default the evolution starts at time 0.0. To set another start time, simply use 
:meth:`set_starttime <anuga.Domain.set_starttime>` 
before the evolve loop, i.e.

>>> domain.set_starttime(-3600*24)

to set the start time one day in the past (from ANUGA's zero time). This can be used to allow 
the model to "burn in" before starting the evolution proper. 

Start times with DateTime and Timezones
---------------------------------------

To work with dates, times and timezones we can use the python module `datetime`.
to setup a date and time (and timezone) associated with ANUGA's starttime time. 


Once again let's suppose we have setup a domain via:

>>> import anuga
>>> from datetime import datetime
>>> domain = anuga.rectangular_cross_domain(10,5)
>>> domain.set_quantity('elevation', function = lambda x,y : x/10)
>>> domain.set_quantity('stage', expression = "elevation + 0.2" )
>>> Br = anuga.Reflective_boundary(domain)
>>> domain.set_boundary({'left' : Br, 'right' : Br, 'top' : Br, 'bottom' : Br})

By default ANUGA uses a UTC as the default timezone for the domain. 
We can change it via :meth:`set_timezone <anuga.Domain.set_timezone>` 

>>> domain.set_timezone('Australia/Sydney')

A list of timezones names can be found on `Wikipedia <https://en.wikipedia.org/wiki/List_of_tz_database_time_zones>`_.

Suppose we want to start the model at 18:45 on the 21st July 2021. Use the `datetime` module 
to setup this date, and the set the start time, as follows:

>>> from datetime import datetime
>>> starttime = datetime(2021, 7, 21, 18, 45)
>>> domain.set_starttime(starttime)

Suppose we want to evolve until 19:00 on the 21st July 2021. Use `datetime` to setup
this `finaltime`:

>>> finaltime = datetime(2021, 7, 21, 19, 0)

And now evolve the model. Note the use of the `datetime = True` argument for the 
:meth:`print_timestepping_statisitics <Domain.print_timestepping_statistics>` procedure.

[code block removed]


Default zero time
-----------------

We use unix timestamp as our underlying absolute time. So `time = 0` actually corresponds to Jan 1st 1970 UTC. 

For instance going back to an earlier example which uses the default timezone (UTC) and 0 start time.

(Compare the output with `datetime = True` and `datetime = False` in the 
:meth:`print_timestepping_statistics <anuga.Domain.print_timestepping_statistics>` procedure.)

[code block removed]


Note that the date is 1st Jan 1970, starting at time 0:00, incrementing by 1 sec and
the UTC offset is +0000 (ie the timezone is UTC).


Stability and blow-ups
----------------------

ANUGA chooses the inner timestep automatically to satisfy the CFL stability
condition, so a healthy run shows a roughly steady ``delta t`` and a similar
number of ``steps`` per yieldstep (as in the examples above). Watch for these
warning signs:

* **``delta t`` collapsing** toward zero (with ``steps`` per yieldstep climbing) —
  the solver is being forced into ever-smaller steps, usually by a very shallow
  fast flow, a steep or rough bed, or a bad initial condition.
* **``nan`` or ``inf`` appearing** in the output, or the run stalling — a blow-up.

Common causes are an initial ``stage`` set below ``elevation`` over part of the
domain, an over-steep boundary forcing, too little friction, or a mesh too
coarse for the flow. To localise *where and when* trouble starts, call
:meth:`~Domain.diagnose_timestep` from inside the evolve loop — it reports the
cells driving the smallest timestep and scans for ``nan``/``inf``:

[code block removed]

See :doc:`../troubleshooting` for the full list of symptoms and fixes.
