"""Offline, untimed translation checks and separate original reproduction."""
import json
import sys

sys.path.insert(0, "/src")

from importlib.metadata import distributions
from unittest.mock import patch

import adapter
import pilot

ROOT = adapter.ROOT


def versions():
    pins = (ROOT / "wheels.txt").read_text().splitlines()
    expected = dict(line.split()[0].split("==") for line in pins)
    env = {p.name.lower().replace("_", "-"): p.version for p in distributions()}
    if env != expected or sys.version_info[:3] != (3, 12, 3):
        raise RuntimeError("version mismatch", env, sys.version_info)


def translation(ex):
    checks, load, replay = adapter.imports("numspec")
    expr = checks.update(load(ROOT / "schemes/burgers-lax-friedrichs.json"))
    synth, _, concrete = ex.Compare_lax_friedrichs(ex.burgers_package)
    for mode in "dirichlet", "periodic":
        for u in pilot.STATES:
            expected = pilot.step(u, mode == "periodic")
            actual = concrete(list(map(float, u)), 1, 1., 2., [mode])[1]
            if list(map(pilot.Q, actual)) != expected:
                raise ValueError("concrete translation")
            if adapter.num_step(replay, expr, u, mode) != expected:
                raise ValueError("scalar translation")
        # Nonconstant dyadic boxes with asymmetric endpoints distinguish
        # wrap, copies, L/R order and the signs of both flux terms.
        mid = [0., 0.5, 0., -0.25, 1.]
        initial = [ex.getMixedAffine(x-1/16, x+1/16) for x in mid]
        got = adapter.bounds(synth(initial, 1, 1., 2., [mode]))
        adapter.validate_rows(got, len(mid), mode, False, steps=1)
        for j in 0, 1:
            corner = [pilot.Q(x) + (2*j-1)*pilot.Q(1, 16) for x in mid]
            if [p[j] for p in got[1]] != pilot.step(corner, mode == "periodic"):
                raise ValueError("synthesized translation", mode)


def smoke(ex):
    original = ex.Compare_lax_friedrichs
    prefix = []

    def capture(package):
        synth, naive, concrete = original(package)

        def record(*args):
            raw = synth(*args)
            prefix.extend(adapter.bounds(raw[:6]))
            return raw

        return record, naive, concrete

    with patch.object(ex, "Compare_lax_friedrichs", capture):
        pilot.smoke(ROOT)
    for side in "phocus", "numspec":
        result = adapter.batch(side, "dirichlet", lambda phase: None,
                               {"J": [1, [["-1/16", "7/8"]]]})
        json.dumps(result, default=str, allow_nan=False)
        if side == "phocus" and result["rows"] != prefix:
            raise ValueError("Dirichlet prefix mismatch")
        expected = "numeric" if side == "phocus" else "inclusion"
        if result["answers"] != {"J": {"status": expected}}:
            raise ValueError("J mismatch")
    print("Exact stored prefix parity and both J checks passed")


if __name__ == "__main__":
    versions()
    experiment = adapter.imports("phocus")
    translation(experiment)
    print("Versions and both synthetic boundary paths passed")
    if sys.argv[1:] == ["smoke"]:
        smoke(experiment)
