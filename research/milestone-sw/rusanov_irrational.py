"""A missed one-step depth loss for a synthetic change to Rusanov viscosity."""

import json
from copy import deepcopy
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path

from physverify import schemes
from physverify.schemes import poly, replay, sw_lean, systems

from parsed_history import evaluate, point, require

SPEC = Path(__file__).resolve().parents[2] / "schemes/systems/shallow-water-rusanov.json"
PIN = "d869473fabe3c380dc7f825c39b2094978ef6b552b27e9e868376603349b228f"
C = Q(9, 10)


def inputs():
    raw = SPEC.read_bytes()
    require(sha256(raw).hexdigest() == PIN, "unexpected Rusanov spec digest")
    original = schemes.load(SPEC)
    require(original == json.loads(raw) and Q(original["claims"]["riemann"]["cfl"]) == C,
            "unexpected spec or CFL")
    variant = deepcopy(original)
    variant["name"] = "Synthetic Rusanov variant with sqrt(2*g*h) viscosity"
    rows = variant["scheme"]["numerical_flux"]
    require(len(rows) == 2, "expected depth and momentum fluxes")
    for i, row in enumerate(rows):
        for side in "LR":
            old, new = f"sqrt(g*h{side})", f"sqrt(2*g*h{side})"
            require(row.count(old) == 2, f"unexpected speed in row {i} on side {side}")
            rows[i] = rows[i].replace(old, new)

    restored = deepcopy(variant)
    restored["name"] = original["name"]
    for i, row in enumerate(rows):
        require(all(row.count(f"sqrt(2*g*h{s})") == 2 for s in "LR"), "incomplete replacement")
        restored["scheme"]["numerical_flux"][i] = row.replace("sqrt(2*g*h", "sqrt(g*h")
    require(restored == json.loads(raw), "unexpected change outside viscosity and name")
    return original, variant


def check(label, spec):
    report = schemes.check(spec)
    statuses = {r["check"]: r["status"] for r in report["checks"]}
    claim, = (r for r in report["claims"] if r["claim"] == "positive_depth_under_cfl")
    print(label)
    for key in ("depth_positivity_exact", "depth_positivity"):
        print(f"  {key} {statuses[key]}")
    print(f"  {claim['claim']} {claim['verdict']} via {', '.join(claim['decided_by'])}")
    system = systems.read(spec)
    require(system["state"] == ["h", "m"] and system["domain"] == {"h"}
            and system["params"] == {"g"} and not spec.get("params"), "unexpected system")
    return system["update"]


def stencil(depths, lam, cfl):
    pt = {"g": Q(1), "lam": lam}
    require(lam > 0 and pt["g"] > 0, "nonpositive step or gravity")
    for j, h, x in zip(systems.SLOTS, depths, cfl, strict=True):
        require(h > 0, "nonpositive input depth")
        pt["h" + j], pt["m" + j] = h, Q(0)
        # Certify the proposed physical CFL by the positive root, independently of replay.
        speed = x / lam - abs(pt["m" + j] / h)
        require(speed > 0 and speed**2 == pt["g"] * h and x <= C, f"bad CFL at {j}")
    print("state CFLs", *cfl)
    return pt


def center(spec, update, pt):
    evidence = sw_lean.settled_at(spec, pt)
    require(evidence and evidence.keys() == schemes._denominators(spec).keys(), "unsettled divisor")
    h, _ = evaluate(update, {k: point(v) for k, v in pt.items()})
    return h


def loss(spec, update, pt, k):
    h = center(spec, update, pt)
    # Enclose h0 - k*sqrt(2) by comparing rational squares.
    a = pt["h0"]
    require(k > 0 and h.hi < 0 < a and (a - h.hi)**2 < 2 * k**2 < (a - h.lo)**2,
            f"unconfirmed synthetic depth {h}")
    formula = f"{a} - {k}*sqrt(2)"
    print(f"  synthetic center {formula} in {h}")
    return formula


def grid(update, pt, formula):
    # A sum of squares can trigger the actual candidate loop only at this exact point.
    distance = poly.const(0)
    for key, value in pt.items():
        delta = poly.add(poly.var(key), poly.const(value), -1)
        distance = poly.add(distance, poly.power(delta, 2))
    probe = systems._depth_point(distance, C)
    require(probe and {k: Q(v) for k, v in probe["state"].items()} == pt, "point absent from grid")

    depth = update[0]
    normal = poly.from_expr(depth, positive=systems.STEP_N)
    search, direct = poly.evaluate(normal, pt), replay.evaluate(depth, pt)
    print(f"  grid point found by distance probe, poly.evaluate={search}, replay.evaluate={direct}")
    require(search is None and direct is None, "unexpected rational value")
    require(systems._depth_point(normal, C) is None, "unexpected depth search hit")

    # Supply the symbolic result separately. Replay stops before reading that field.
    supplied = {**probe, "h_i^{n+1}": formula}
    try:
        systems._replay_depth(depth, supplied, C)
    except replay.Failed as exc:
        require("irrational square root" in str(exc), f"unexpected replay failure {exc}")
        print(f"  supplied replay failed: {exc}")
    else:
        raise ValueError("unexpected replay success")


def main():
    original, variant = inputs()
    base = check("Shipped Rusanov", original)
    changed = check("Synthetic variant", variant)
    lam = Q(7, 24)
    pt = stencil((1, 9, 1), lam, (lam, 3 * lam, lam))
    h = center(original, base, pt)
    require(h == point(2), f"unexpected original depth {h}")
    print(f"  original center {h.lo}")
    loss(variant, changed, pt, Q(7))

    z = (C / 10, C, C / 10)
    pt = stencil(tuple(x**2 for x in z), Q(1), z)
    formula = loss(variant, changed, pt, Q(72171, 100000))
    grid(changed, pt, formula)


if __name__ == "__main__":
    main()
