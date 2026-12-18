"""Check a certificate on stdin against the JSON offset array in argv[1]."""

import json
import sys

MAX_PERIOD = 128
MAX_OFFSETS = 64
MAX_BYTES = 65536
MAX_ABS = 10**128 - 1


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON field")
    return obj


def invalid_number(token):
    raise ValueError("expected JSON integers")


def parse(data):
    require(len(data) <= MAX_BYTES, "input too long")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_float=invalid_number, parse_constant=invalid_number)


def array(items, size, name):
    require(type(items) is list and len(items) == size, f"bad {name} array")


def integer(value, low, high, name):
    require(type(value) is int and low <= value <= high, f"invalid {name}")


def offsets(items):
    require(type(items) is list and 2 <= len(items) <= MAX_OFFSETS, "bad offset count")
    for x in items:
        integer(x, -MAX_ABS, MAX_ABS, "offset")
    require(len(set(items)) == len(items), "duplicate offset")
    return sorted(items)


def block(n, d):
    return [int(1 <= j <= d) for j in range(n)]


def check_upper(xs, s, n, d):
    """Check coefficients of a subset sum of forward differences, one column at a time."""
    integer(d, 1, n - 1, "block length")
    u = block(n, d)
    cells = {(-x) % n for x in xs if x != s}
    for x in xs:
        coefficient = sum(u[(j + 1 + x) % n] - u[(j + x) % n] for j in cells)
        require(coefficient <= 0 if x == s else coefficient == 1,
                f"block ({n},{d}) does not certify offset {s}")


def scaled_tv(stencil, n, d):
    """Run one periodic step with integer numerators, then take cyclic TV."""
    u = block(n, d)
    v = [sum(a * u[(j + x) % n] for x, a in stencil) for j in range(n)]
    return sum(abs(v[(j + 1) % n] - v[j]) for j in range(n))


def check_lower(xs, s, periods, j, lengths):
    require(type(s) is int and s in xs, "invalid counterweight offset")
    stencil = [(x, -1 if x == s else 2) for x in xs]
    bound = 2 * (2 * len(xs) - 3)
    for n in periods:
        for d in range(1, n):
            require(scaled_tv(stencil, n, d) <= bound,
                    f"counterweight at {s} fails ({n},{d})")
    require(scaled_tv(stencil, j, lengths[xs.index(s)]) > bound,
            f"no TV increase witnessed for counterweight at {s}")


def replay(expected, proof):
    xs = offsets(expected)
    fields = {"offsets", "H", "H_blocks", "H_miss", "J", "J_lengths", "J_misses"}
    require(type(proof) is dict and set(proof) == fields, "bad certificate fields")
    require(offsets(proof["offsets"]) == xs == proof["offsets"], "offset mismatch")
    h, j = proof["H"], proof["J"]
    integer(h, 2, MAX_PERIOD, "H")
    integer(j, h, MAX_PERIOD, "J")
    blocks, lengths, misses = proof["H_blocks"], proof["J_lengths"], proof["J_misses"]
    array(blocks, len(xs), "H_blocks")
    array(lengths, len(xs), "J_lengths")
    array(misses, j - 2, "J_misses")
    for s, pair, d in zip(xs, blocks, lengths):
        array(pair, 2, "block")
        integer(pair[0], 2, h, "block period")
        check_upper(xs, s, *pair)
        check_upper(xs, s, j, d)
    check_lower(xs, proof["H_miss"], range(2, h), j, lengths)
    for n, s in enumerate(misses, 2):
        check_lower(xs, s, [n], j, lengths)
    return h, j


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 2, "usage: replay.py '[offsets]' < proof.json")
        expected = parse(sys.argv[1].encode())
        h, j = replay(expected, parse(sys.stdin.buffer.read(MAX_BYTES + 1)))
    except (ValueError, RecursionError, OSError) as error:
        sys.exit(f"rejected: {error}")
    print(f"verified H={h} J={j}")
