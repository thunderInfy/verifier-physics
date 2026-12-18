"""Only the matched smoke pair and a separate native cap control."""

import json
from pathlib import Path

from pilot import check_environment, node_radius, numspec_radius, prepare


def main():
    check_environment()
    cases = json.loads(Path(__file__).with_name("known-pilot.json").read_text())
    for name in ("ssprk22", "explicit_midpoint"):
        method, node = prepare(cases[name])
        raw, status = node_radius(node)
        result = numspec_radius(method)
        print(name, "NodePy", raw, status, "NumSpec", result["C"],
              "certificate", bool(result.get("certificate")),
              "witness", bool(result.get("witness")))

    _, node = prepare(cases["forward_euler"])
    for cap in (0.5, 2):
        raw, status = node_radius(node, rmax=cap)
        print("forward_euler", "rmax", cap, "NodePy", raw, status)


if __name__ == "__main__":
    main()
