# Docstrings from lib/devsim/python_packages/simple_physics.py (Python; signature line and docstring only, code bodies not shown)

[docstring: lib.devsim.python_packages.simple_physics.PrintCurrents (lib/devsim/python_packages/simple_physics.py, line 55)]
signature: def PrintCurrents(device, contact):

print out contact currents

[docstring: lib.devsim.python_packages.simple_physics.SetOxideParameters (lib/devsim/python_packages/simple_physics.py, line 112)]
signature: def SetOxideParameters(device, region, T):

Sets physical parameters

[docstring: lib.devsim.python_packages.simple_physics.SetSiliconParameters (lib/devsim/python_packages/simple_physics.py, line 122)]
signature: def SetSiliconParameters(device, region, T):

Sets physical parameters assuming constants

[docstring: lib.devsim.python_packages.simple_physics.CreateSiliconPotentialOnly (lib/devsim/python_packages/simple_physics.py, line 144)]
signature: def CreateSiliconPotentialOnly(device, region):

Creates the physical models for a Silicon region

[docstring: lib.devsim.python_packages.simple_physics.CreateSiliconPotentialOnlyContact (lib/devsim/python_packages/simple_physics.py, line 189)]
signature: def CreateSiliconPotentialOnlyContact(device, region, contact, is_circuit=False):

Creates the potential equation at the contact
if is_circuit is true, than use node given by GetContactBiasName

[docstring: lib.devsim.python_packages.simple_physics.CreateSiliconDriftDiffusionAtContact (lib/devsim/python_packages/simple_physics.py, line 332)]
signature: def CreateSiliconDriftDiffusionAtContact(device, region, contact, is_circuit=False):

Restrict electrons and holes to their equilibrium values
Integrates current into circuit

[docstring: lib.devsim.python_packages.simple_physics.CreateOxidePotentialOnly (lib/devsim/python_packages/simple_physics.py, line 400)]
signature: def CreateOxidePotentialOnly(device, region, update_type='default'):

Create electric field model in oxide
Creates Potential solution variable if not available

[docstring: lib.devsim.python_packages.simple_physics.CreateSiliconOxideInterface (lib/devsim/python_packages/simple_physics.py, line 426)]
signature: def CreateSiliconOxideInterface(device, interface):

continuous potential at interface

[docstring: lib.devsim.python_packages.simple_physics.CreateSiliconSiliconInterface (lib/devsim/python_packages/simple_physics.py, line 443)]
signature: def CreateSiliconSiliconInterface(device, interface):

Enforces potential, electron, and hole continuity across the interface
