# Parallel computing

Julia supports different categories of parallel programming natively:
- Asynchronous "tasks", or coroutines
- Multi-threading
- Distributed computing

Kinetic integrates the the latter two mechanism along with the CUDA-based GPU computing.
An initialization function is built in Kinetic.
[code block removed]
As the package is imported, it will report the computational resources (processors, threads and CUDA devices) that are going to be utilized.
