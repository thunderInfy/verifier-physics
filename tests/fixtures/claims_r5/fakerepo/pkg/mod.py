"""The fake stepping module."""


def advance(u, dt=0.1, *, order: int = 3) -> float:
    """Advance u by one explicit step of size dt.

    Example::

        >>> def rhs(u):
        ...     return -u  # PY_DOCSTRING_DEF_SENTINEL
    """
    def inner(v):
        """Nested docstring: never extracted (NESTED_SENTINEL)."""
        return v
    return u + dt * inner(u)  # PY_BODY_SENTINEL


class Integrator(object):
    """An integrator."""

    def step(self):
        """Take one step."""
        self.n += 1  # PY_METHOD_BODY_SENTINEL


def _undocumented():
    return 0
