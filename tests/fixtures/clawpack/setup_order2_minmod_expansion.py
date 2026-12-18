# Test fixture for physverify.solvers.clawpack.read_setup. Not imported or run by anything.
# Derived by us from the riemann_book setup named here: the parameters replaced by literals (the transonic Riemann problem q_l = -1, q_r = 1, efix=False, the upstream default); the domain [-1, 1] with N = 256 cells; `solver.order = 2` and `solver.limiters = pyclaw.limiters.tvd.minmod` (the minmod limiter, tvd.py's number 1), `solver.dt_variable = False` and `solver.dt_initial = 0.00390625` added (dt/dx = 1/2 on dx = 1/128, so dt/dx * max|u0| = 1/2 and T/dt = 40 steps at tfinal = 0.15625); everything else as upstream.
# Source: clawpack/riemann_book, revision 5b171f11fd7a3e810ee7a74a4d9f2dff01d65a6e, Burgers_approximate.ipynb,
#   code cell 10 (index in the notebook's cell list), the cell's source joined as written plus a final newline
#   https://github.com/clawpack/riemann_book/blob/5b171f11fd7a3e810ee7a74a4d9f2dff01d65a6e/Burgers_approximate.ipynb
#   sha256 of that text: ca0d9c7acb4c95e408835a4cee5a457af5a9388a455f966228605a130e9d2070
# Copyright (c) 2020, David I. Ketcheson, Randall J. LeVeque, and Mauricio J. del Razo. BSD 3-Clause License;
# the full text is in LICENSE-riemann_book in this directory.
# ---- derived text below this line (changed as said above) ----
def setup():

    from clawpack import pyclaw
    from clawpack import riemann

    rs = riemann.burgers_1D_py.burgers_1D
    solver = pyclaw.ClawSolver1D(rs)
    solver.order = 2
    solver.limiters = pyclaw.limiters.tvd.minmod
    solver.kernel_language = 'Python'
    solver.dt_variable = False
    solver.dt_initial = 0.00390625

    solver.bc_lower[0]=pyclaw.BC.extrap
    solver.bc_upper[0]=pyclaw.BC.extrap

    x = pyclaw.Dimension(-1.0,1.0,256,name='x')
    domain = pyclaw.Domain([x])
    state = pyclaw.State(domain,1)

    state.problem_data['efix'] = False

    xc = state.grid.p_centers[0]

    state.q[0 ,:] = (xc<=0)*(-1.0) + (xc>0)*1.0

    claw = pyclaw.Controller()
    claw.tfinal = 0.15625
    claw.solution = pyclaw.Solution(state,domain)
    claw.solver = solver
    claw.keep_copy = True
    claw.verbosity=0

    return claw
