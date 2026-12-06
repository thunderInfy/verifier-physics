# Docstrings from example/gas/sod_from_scratch_warp.py (Python; signature line and docstring only, code bodies not shown)

[docstring: example.gas.sod_from_scratch_warp (example/gas/sod_from_scratch_warp.py, line 1)]
signature: module example.gas.sod_from_scratch_warp

Sod shock tube for the 1D reduced BGK equation, rewritten with NVIDIA Warp.
This follows the structure of sod_from_scratch.jl and the NumPy translation sod_from_scratch.py.

The main difference is data layout. A list of small Python objects is not a good
GPU data structure, so each field is stored as one contiguous Warp array:

  ctr.w     : shape nx*3      flattened as w[i*3 + k]
  ctr.prim  : shape nx*3      flattened as prim[i*3 + k]
  ctr.h,b   : shape nx*nu     flattened as h[i*nu + j]
  face.fw   : shape (nx+1)*3  flattened as fw[i*3 + k]
  face.fh,fb: shape (nx+1)*nu flattened as fh[i*nu + j]

Run as a script:
  python sod_from_scratch_warp.py

Optional script arguments:
  python sod_from_scratch_warp.py --device cuda
  python sod_from_scratch_warp.py --device cpu

Run in a Jupyter notebook or VSCode cell:
  x, sol, ks, ctr, face = run_sod(device="cuda", nx=200, nu=72, show=True)
  x, sol, ks, ctr, face = run_sod(device="cpu", nx=200, nu=72, show=True)

[docstring: example.gas.sod_from_scratch_warp.run_sod (example/gas/sod_from_scratch_warp.py, line 544)]
signature: def run_sod(device: str='cuda', nx: int=200, nu: int=72, cfl: float=0.5, max_time: float=0.2, x0: float=0.0, x1: float=1.0, u0: float=-5.0, u1: float=5.0, kn: float=0.0001, show: bool=True, return_state: bool=True):

Run the Sod example without using argparse.

This is the preferred entry point for Jupyter notebooks and VSCode cells.

Example
-------
x, sol, ks, ctr, face = run_sod(device="cuda", nx=200, nu=72, show=True)

Returns
-------
If return_state=True:
    x, sol, ks, ctr, face
otherwise:
    x, sol
where sol[:, 0], sol[:, 1], and 0.5*sol[:,0]/sol[:,2] are density,
velocity, and pressure, respectively.
