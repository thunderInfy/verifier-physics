# Docstrings from fipy/solvers/trilinos/comms/parallelEpetraCommWrapper.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.trilinos.comms.parallelEpetraCommWrapper.ParallelEpetraCommWrapper (fipy/solvers/trilinos/comms/parallelEpetraCommWrapper.py, line 8)]
signature: class ParallelEpetraCommWrapper(EpetraCommWrapper):

MPI Communicator wrapper

Encapsulates capabilities needed for both Epetra and mpi4py.

[docstring: fipy.solvers.trilinos.comms.parallelEpetraCommWrapper.ParallelEpetraCommWrapper.allgather (fipy/solvers/trilinos/comms/parallelEpetraCommWrapper.py, line 36)]
signature: def allgather(self, obj):

mpi4py `allgather`

Communicates copies of each `sendobj` to every rank in the comm, creating
a rank-dimensional list of `sendobj` objects.

>>> m4count = self.mpi4py_comm.allgather(self.mpi4py_comm.Get_rank())
>>> for i in range(self.mpi4py_comm.Get_size()):
...     assert m4count[i] == i

[docstring: fipy.solvers.trilinos.comms.parallelEpetraCommWrapper.ParallelEpetraCommWrapper.MaxAll (fipy/solvers/trilinos/comms/parallelEpetraCommWrapper.py, line 49)]
signature: def MaxAll(self, obj):

return max across all processes
        

[docstring: fipy.solvers.trilinos.comms.parallelEpetraCommWrapper.ParallelEpetraCommWrapper.MinAll (fipy/solvers/trilinos/comms/parallelEpetraCommWrapper.py, line 54)]
signature: def MinAll(self, obj):

return min across all processes
        
