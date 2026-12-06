# Docstrings from lib/devsim/python_packages/model_create.py (Python; signature line and docstring only, code bodies not shown)

[docstring: lib.devsim.python_packages.model_create.CreateSolution (lib/devsim/python_packages/model_create.py, line 22)]
signature: def CreateSolution(device, region, name):

Creates solution variables
As well as their entries on each edge

[docstring: lib.devsim.python_packages.model_create.CreateNodeModel (lib/devsim/python_packages/model_create.py, line 31)]
signature: def CreateNodeModel(device, region, model, expression):

Creates a node model

[docstring: lib.devsim.python_packages.model_create.CreateNodeModelDerivative (lib/devsim/python_packages/model_create.py, line 46)]
signature: def CreateNodeModelDerivative(device, region, model, expression, *vars):

Create a node model derivative

[docstring: lib.devsim.python_packages.model_create.CreateContactNodeModel (lib/devsim/python_packages/model_create.py, line 59)]
signature: def CreateContactNodeModel(device, contact, model, expression):

Creates a contact node model

[docstring: lib.devsim.python_packages.model_create.CreateContactNodeModelDerivative (lib/devsim/python_packages/model_create.py, line 76)]
signature: def CreateContactNodeModelDerivative(device, contact, model, expression, variable):

Creates a contact node model derivative

[docstring: lib.devsim.python_packages.model_create.CreateEdgeModel (lib/devsim/python_packages/model_create.py, line 88)]
signature: def CreateEdgeModel(device, region, model, expression):

Creates an edge model

[docstring: lib.devsim.python_packages.model_create.CreateEdgeModelDerivatives (lib/devsim/python_packages/model_create.py, line 101)]
signature: def CreateEdgeModelDerivatives(device, region, model, expression, variable):

Creates edge model derivatives

[docstring: lib.devsim.python_packages.model_create.CreateContactEdgeModel (lib/devsim/python_packages/model_create.py, line 119)]
signature: def CreateContactEdgeModel(device, contact, model, expression):

Creates a contact edge model

[docstring: lib.devsim.python_packages.model_create.CreateContactEdgeModelDerivative (lib/devsim/python_packages/model_create.py, line 136)]
signature: def CreateContactEdgeModelDerivative(device, contact, model, expression, variable):

Creates contact edge model derivatives with respect to variable on node

[docstring: lib.devsim.python_packages.model_create.CreateInterfaceModel (lib/devsim/python_packages/model_create.py, line 148)]
signature: def CreateInterfaceModel(device, interface, model, expression):

Creates a interface node model

[docstring: lib.devsim.python_packages.model_create.InEdgeModelList (lib/devsim/python_packages/model_create.py, line 183)]
signature: def InEdgeModelList(device, region, model):

Checks to see if this edge model is available on device and region

[docstring: lib.devsim.python_packages.model_create.InNodeModelList (lib/devsim/python_packages/model_create.py, line 190)]
signature: def InNodeModelList(device, region, model):

Checks to see if this node model is available on device and region

[docstring: lib.devsim.python_packages.model_create.EnsureEdgeFromNodeModelExists (lib/devsim/python_packages/model_create.py, line 197)]
signature: def EnsureEdgeFromNodeModelExists(device, region, nodemodel):

Checks if the edge models exists
