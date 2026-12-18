"""Search for minimal periods from offsets. Print a JSON certificate."""

import json
import sys

from replay import MAX_PERIOD, offsets, parse, require


def detecting_lengths(xs, s, n):
    rest = {x % n for x in xs if x != s}
    if s % n in rest:
        return set()
    differences = {(x - y) % n for x in rest for y in rest}
    return set(range(1, n)) - differences


def discover(items):
    xs = offsets(items)
    first = {}
    misses = []
    limit = min(MAX_PERIOD, 2 * (xs[-1] - xs[0] + 1))
    for n in range(2, limit + 1):
        lengths = {}
        for s in xs:
            choices = detecting_lengths(xs, s, n)
            if choices:
                lengths[s] = min(choices)
                first.setdefault(s, [n, lengths[s]])
        if len(lengths) == len(xs):
            last = max(xs, key=lambda s: first[s][0])
            return {
                "offsets": xs,
                "H": first[last][0],
                "H_blocks": [first[s] for s in xs],
                "H_miss": last,
                "J": n,
                "J_lengths": [lengths[s] for s in xs],
                "J_misses": misses,
            }
        misses.append(next(s for s in xs if s not in lengths))
    raise ValueError(f"no sufficient single period found through {limit}")


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 2, "usage: discover.py '[offsets]'")
        proof = discover(parse(sys.argv[1].encode()))
    except (ValueError, RecursionError) as error:
        sys.exit(f"search failed: {error}")
    print(json.dumps(proof))
