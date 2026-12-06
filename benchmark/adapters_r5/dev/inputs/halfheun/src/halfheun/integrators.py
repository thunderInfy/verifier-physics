"""Integrators."""
from .kernels import two_half_steps


class HalfStepHeun:
    """Fixed-step integrator for du/dt = rhs(t, u)."""

    def __init__(self, rhs, t0, u0, dt):
        self.rhs = rhs
        self.t = t0
        self.u = u0
        self.dt = dt

    def step(self):
        self.u = two_half_steps(self.t, self.u, self.dt, self.rhs)
        self.t = self.t + self.dt
        return self.u


def solve(rhs, u0, t0, t1, dt):
    """Integrate from t0 to t1 with HalfStepHeun; returns the list of states."""
    it = HalfStepHeun(rhs, t0, u0, dt)
    out = [u0]
    while it.t + dt <= t1:
        out.append(it.step())
    return out
