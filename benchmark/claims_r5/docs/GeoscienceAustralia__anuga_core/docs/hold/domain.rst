
.. currentmodule:: anuga


Classes Associated with the Domain
===================================



[docstring: anuga.shallow_water.shallow_water_domain.Domain (anuga/shallow_water/shallow_water_domain.py, line 492)]
signature: class Domain(Generic_Domain):

Object which encapulates the shallow water model


This class is a specialization of class Generic_Domain from
module generic_domain.py consisting of methods specific to the
Shallow Water Wave Equation

Shallow Water Wave Equation

.. math::

    U_t + E_x + G_y = S

where

.. math::

    U = [w, uh, vh]^T

.. math::

    E = [uh, u^2h + gh^2/2, uvh]

.. math::

    G = [vh, uvh, v^2h + gh^2/2]



S represents source terms forcing the system
(e.g. gravity, friction, wind stress, ...)

and _t, _x, _y denote the derivative with respect to t, x and y
respectively.


The quantities are

.. list-table::
    :widths: 25 25 50
    :header-rows: 1

    * - symbol
      - variable name
      - explanation
    * - x
      - x
      - horizontal distance from origin [m]
    * - y
      - y
      - vertical distance from origin [m]
    * - z
      - elevation
      - elevation of bed on which flow is modelled [m]
    * - h
      - height
      - water height above z [m]
    * - w
      - stage
      - absolute water level, w = z+h [m]
    * - u
      -
      - speed in the x direction [m/s]
    * - v
      -
      - speed in the y direction [m/s]
    * - uh
      - xmomentum
      - momentum in the x direction [m^2/s]
    * - vh
      - ymomentum
      - momentum in the y direction [m^2/s]
    * -
      -
      -
    * - eta
      -
      - mannings friction coefficient [to appear]
    * - nu
      -
      - wind stress coefficient [to appear]

The conserved quantities are w, uh, vh

[docstring: anuga.abstract_2d_finite_volumes.quantity.Quantity (anuga/abstract_2d_finite_volumes/quantity.py, line 31)]
signature: class Quantity:

Class Quantity - Implements values at each triangular element
    

[docstring: anuga.abstract_2d_finite_volumes.region.Region (anuga/abstract_2d_finite_volumes/region.py, line 23)]
signature: class Region:

Object which defines a region within the domain

    


 
