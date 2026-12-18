"""Replay the supplied R3 stencil on four spellings of the parsed Roe flux."""

import json
from copy import deepcopy
from fractions import Fraction as Q
from hashlib import sha256

from parsed_history import PINS, SPECS, evaluate, point, require
from physverify import schemes
from physverify.expr import variables
from physverify.schemes import replay, sw_lean, systems

ROOT = "sqrt(g*(hL + hR)/2)"
QUOTIENT = "(sqrt(g*(hL + hR))/sqrt(2))"
R3 = {k: Q(v) for k, v in sw_lean.R3.items()}
ENV = {k: point(v) for k, v in R3.items()}
CLAIM = "positive_depth_under_cfl"


def load_roe():
    filename, digest = PINS["Roe"]
    path = SPECS / filename
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, "unexpected Roe SHA-256")
    spec = schemes.load(path)
    require(spec == json.loads(raw), "loaded spec differs from pinned content")
    return spec


def rewrite(original, rows):
    spec = deepcopy(original)
    flux = spec["scheme"]["numerical_flux"]
    for i, count in enumerate((6, 8)):
        if i in rows:
            flux[i] = flux[i].replace(ROOT, QUOTIENT)
        expected = (0, count) if i in rows else (count, 0)
        require((flux[i].count(ROOT), flux[i].count(QUOTIENT)) == expected,
                f"wrong root counts in flux row {i}")
    return spec


def check_inputs(bound):
    g, lam = R3["g"], R3["lam"]
    require(g > 0 and lam > 0, "expected positive gravity and step ratio")
    require(systems.SLOTS == ("m1", "0", "p1"), "unexpected stencil")
    for i, slot in enumerate(systems.SLOTS):
        h, m = R3["h" + slot], R3["m" + slot]
        require(h > 0, f"nonpositive depth in cell {i}")
        # sqrt(g*h) <= room, including the exact tie at the center.
        room = bound / lam - abs(m / h)
        require(room >= 0 and g * h <= room**2, f"state CFL exceeded in cell {i}")


def divisor_evidence(spec):
    common = {k: ENV[k] for k in ("g", "lam")}
    cells = [{k: ENV[k + slot] for k in ("h", "m")} for slot in systems.SLOTS]
    faces = [{"hL": a["h"], "mL": a["m"], "hR": b["h"], "mR": b["m"]}
             for a, b in zip(cells, cells[1:])]
    sites = {f"cell {i}": common | cell for i, cell in enumerate(cells)}
    sites.update({f"face {i}": common | face for i, face in enumerate(faces)})
    # A cell or face must bind every name. Parameter-only divisors fit all five.
    evidence = {}
    for text, d in schemes._denominators(spec).items():
        names = variables(d)
        values = {}
        for site, env in sites.items():
            if names <= env.keys():
                value, = evaluate((d,), env)
                require(value.hi < 0 or value.lo > 0, f"possible zero in {text} at {site}")
                values[site] = value
        require(values, f"no matching site for {text}")
        evidence[text] = values
    require(evidence, "missing Roe divisors")
    return evidence


def replay_r3(spec):
    system = systems.read(spec)
    require(system["state"] == ["h", "m"] and system["domain"] == {"h"}
            and system["params"] == {"g"} and not spec.get("params"), "unexpected system")
    check_inputs(Q(spec["claims"]["riemann"]["cfl"]))
    evidence = divisor_evidence(spec)
    h, m = evaluate(system["update"], ENV)
    require(h.hi < 0, "depth upper bound is nonnegative")
    return h, m, evidence


def rational_depth(spec):
    return replay.evaluate(systems.read(spec)["update"][0], R3)


def observe(name, spec):
    """Report the installed checker without requiring it to stay inconclusive."""
    depth = rational_depth(spec)
    settled = sw_lean.settled_at(spec, R3)
    direct = sw_lean.depth_positivity_exact(spec)
    report = schemes.check(spec, riemann_grids=(10, 20))
    exact, = (r for r in report["checks"] if r["check"] == "depth_positivity_exact")
    named, = (r for r in report["claims"] if r["claim"] == CLAIM)
    count = None if settled is None else len(settled)
    print(f"{name}  depth={depth} settled_at={count} direct={direct['status']} "
          f"public={exact['status']} {CLAIM}={named['verdict']}")


def reject(spec, reason):
    try:
        replay_r3(spec)
    except ValueError as error:
        require(str(error) == reason, f"unexpected rejection {error}")
        print("Rejected as expected", reason)
        return
    raise ValueError(f"missed rejection for {reason}")


def controls(original, reference):
    singular = deepcopy(original)
    singular["scheme"]["numerical_flux"][1] += " + 1/(hL-49)"
    require(rational_depth(singular) == reference, "momentum control changed depth")
    reject(singular, "possible zero in hL - 49 at face 0")

    unknown = deepcopy(original)
    unknown["scheme"]["numerical_flux"][1] += " + 1/other"
    reject(unknown, "no matching site for other")

    # All divisors still pass here. Evaluating momentum must catch the bad root.
    nonreal = deepcopy(original)
    nonreal["scheme"]["numerical_flux"][1] += " + sqrt(hL-50)"
    reject(nonreal, "possibly negative radicand")

    tighter = deepcopy(original)
    tighter["claims"]["riemann"]["cfl"] = "188/189"
    reject(tighter, "state CFL exceeded in cell 1")

    stationary = deepcopy(original)
    stationary["scheme"]["numerical_flux"][0] = "0"
    require(rational_depth(stationary) == R3["h0"], "unexpected stationary depth")
    reject(stationary, "depth upper bound is nonnegative")


def main():
    original = load_roe()
    reference = rational_depth(original)
    require(reference == Q(-121, 400), "unexpected original rational depth")
    cases = {"neither": (), "depth": (0,), "momentum": (1,), "both": (0, 1)}
    print("R3 interval replay against original depth", reference)
    for name, rows in cases.items():
        h, m, evidence = replay_r3(rewrite(original, rows))
        require(h.lo <= reference <= h.hi, f"{name} excludes the original depth")
        print(f"{name}   h {h}   m {m}")
        for text, values in evidence.items():
            bounds = [f"{site}={v.lo if v.lo == v.hi else v}" for site, v in values.items()]
            print(" ", text, *bounds, sep="  ")
    controls(original, reference)

    print("Checker observations on this checkout")
    for name, rows in cases.items():
        observe(name, rewrite(original, rows))


if __name__ == "__main__":
    main()
