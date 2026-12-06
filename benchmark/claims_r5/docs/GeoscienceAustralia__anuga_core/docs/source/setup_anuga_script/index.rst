.. currentmodule:: anuga



Writing an ANUGA script
=======================


.. only:: html

.. toctree::
   :maxdepth: 1

   domain
   conventions
   flow_algorithms
   coordinate_reference
   initial_conditions
   boundaries
   operators
   rainfall
   riverwalls
   vegetation
   tracers
   sediment
   evolve

.. seealso::

   :ref:`advanced_script`
      Flow algorithm selection, checkpointing, and logging.
   
.. only:: html


The common way to run an ANUGA model is to use a script. This script will setup the
model. Running the script will build the model, evolve the model and concurrently 
save the results.

Setting up an ANUGA model involves five basic steps:

1. Define the computational domain

2. Set the initial conditions

3. Define the boundary conditions

4. Specify the operators

5. Evolve the model

A simple example of an ANUGA script is shown below:


[code block removed]

This script sets up a simple rectangular domain with a sloping bed, 
reflective boundaries and a rainfall operator. The model is then 
evolved for 10 seconds of simulation time, with the state of the model
being saved every 1 second.
