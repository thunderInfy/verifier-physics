# Docstrings from fipy/steppers/pseudoRKQSStepper.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.steppers.pseudoRKQSStepper.PseudoRKQSStepper (fipy/steppers/pseudoRKQSStepper.py, line 8)]
signature: class PseudoRKQSStepper(Stepper):

Adaptive stepper based on the ``rkqs`` (Runge-Kutta
"quality-controlled" stepper) algorithm of Numerical Recipes in C: 2nd
Edition, Section 16.2.

Not really appropriate, since we're not doing Runge-Kutta steps
in the first place, but works OK.
