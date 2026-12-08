"""Round 6 adapter (Python). Read CONTRACT.md first. Replace every <...>; keep every name defined below.

Function string (FUNCTION.txt, verbatim): <...>
Scheme string (SCHEME.txt, verbatim): <...>
Step site (path:line of the code that executes one step): <...>
Call path, one line per hop from the function string to the step site, each with path:line: <...>
Non-forced choices (each also in resolution.json 'choices'): <...>
"""
import os

GLUE = (os.path.abspath(__file__),)   # this file is glue: no raise site in it is a repository site
CONTRACT = "<state or increment>"     # what one call returns, as the code returns it
SHAPE = None                          # None for a scalar state, or a tuple such as (2,) (a choice: record it)
LABEL = "<a short label for this one configuration>"
CONSTRUCTION_LOG = "adapter_construction_errors.txt"
# The number type the method's coefficients (tableau entries, weights) are built in. It is NOT the state's element
# type: the caller's y may hold numbers that are not real numbers (CONTRACT.md "Coefficient type and state type"),
# and a coefficient built as type(y)(...) or y.dtype.type(...) fails for them. float if the code writes its
# coefficients as decimal literals; fractions.Fraction if it writes them as exact integers or rationals. A choice:
# record it with "what": "coefficient type".
COEF_TYPE = float


def _construction_failed(e):
    """Call from an `except Exception as e:` around building the repository's objects (not around the step call)."""
    msg = (str(e).splitlines() or [type(e).__name__])[0]
    with open(CONSTRUCTION_LOG, "a") as fh:
        fh.write(f"{type(e).__name__}: {msg}\n")
    raise RuntimeError(f"AdapterConstructionFailed: {type(e).__name__}: {msg}") from e


def maps(src):
    """src: the root of the repository's source at its record commit. Returns exactly one entry {LABEL: step}."""
    import sys
    sys.path.insert(0, src)
    # <imports from the repository, by their path under src>

    def step(t, y, h, f):
        """One step of the repository's code from (t, y) with step size h, the right-hand side being f(t, y).

        y arrives with its own element type and shape SHAPE: never convert it to float, never copy it into an array
        of a fixed dtype; build any work array from y itself (y.copy(), y * 0, numpy.zeros_like(y), ...).
        Coefficients come from COEF_TYPE, never from y's element type.
        h is fixed: pass it as the step size; nothing may change it during the call.
        f is the only right-hand side: wrap it only to match the code's calling convention (argument order,
        in-place output); no other arithmetic in the wrapper.
        Return what the code produces for one step (the new state, or the increment if that is what it returns),
        read out of the code's objects with no arithmetic of ours.
        Build everything afresh on every call: no state carried between calls."""
        try:
            pass  # <build the repository's objects from (t, y, h, f); coefficients in COEF_TYPE>
        except Exception as e:
            _construction_failed(e)
        # <one call of the code that executes one step>
        # <return the state or increment it produced>
        raise NotImplementedError("<fill in>")

    return {LABEL: step}
