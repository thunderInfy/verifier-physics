"""Are two records of the judge the same, field by field?

    python same_records.py BEFORE.json AFTER.json      compares them; exit 1 if anything differs
    python same_records.py --control RECORD.json       changes one field at a time and shows that it is reported

Everything is compared: verdicts, reasons, witnesses with their bits, counts, what was proved on which path, and the order of the
entries. Left out are only the keys in TIMES, which hold seconds or megabytes, and the names of temporary folders. Keys are
matched as a whole: "stopped at time limit" is a result and is compared.
"""
import copy
import json
import math
import re
import sys

TIMES = {"seconds", "cpu_seconds", "slowest", "peak_memory_mb", "swap"}      # swap: how much of it the machine uses
HEAD = {"judge_commit"}             # at the top of the record only: the commit, which differs by intent
FOLDER = re.compile(r"/tmp/tmp[a-z0-9_]{8}(/tmp[a-z0-9_]{8})?")


def differences(a, b, place=(), count=None):
    """[(place, before, after)]; count: a list with one number, to which the compared values are added."""
    if type(a) is type(b) is dict:
        out = [] if list(a) == list(b) or set(a) != set(b) else [(place, f"keys in the order {list(a)}", f"{list(b)}")]
        for k in dict.fromkeys([*a, *b]):
            if k in TIMES or (not place and k in HEAD):
                continue
            if k not in a or k not in b:
                out.append((place + (k,), a.get(k, "(absent)"), b.get(k, "(absent)")))
            else:
                out += differences(a[k], b[k], place + (k,), count)
        return out
    if type(a) is type(b) is list and len(a) == len(b):
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in differences(x, y, place + (i,), count)]
    if count:
        count[0] += 1
    return [] if repr(a) == repr(b) else [(place, a, b)]        # repr: NaN is itself, 1 is not 1.0, -0.0 is not 0.0


def read(path):
    with open(path) as f:
        return json.loads(FOLDER.sub("/tmp/T", f.read()))


def leaves(x, place=()):
    """Every compared value of a record with its place."""
    if isinstance(x, (dict, list)) and x:
        for k, y in x.items() if isinstance(x, dict) else enumerate(x):
            if not (k in TIMES or (not place and k in HEAD)):
                yield from leaves(y, place + (k,))
    else:
        yield place, x


def other(x):
    """x with the least change: the last bit of a float, the last character of a text, 1 more, or not."""
    if isinstance(x, bool) or x is None or x in ({}, []):
        return not x
    if isinstance(x, str):
        return x[:-1] + ("0" if x[-1:] != "0" else "1")
    return x + 1 if isinstance(x, int) else float.fromhex(hex_next(x))


def hex_next(x):
    return math.nextafter(x, math.inf if x != math.inf else 0.0).hex() if x == x else "0x0p+0"


def control(record):
    """Changes one value at a time: 500 of them, spread over the record, and 100 or fewer inside witnesses
    and states. Returns the changes that were not reported as exactly that one difference, and how many were made.
    The first change in a witness is printed."""
    missed, made, shown, every = [], 0, False, list(leaves(record))
    inside = [x for x in every if witness(x[0])]
    for place, x in every[::len(every) // 500 + 1] + inside[::len(inside) // 100 + 1]:
        changed = copy.copy(record)
        at = changed
        for k in place[:-1]:                # copies only along the way
            at[k] = copy.copy(at[k])
            at = at[k]
        at[place[-1]] = other(x)
        found, made = differences(record, changed), made + 1
        if [p for p, *_ in found] != [place]:
            missed.append(place)
        elif not shown and witness(place):
            shown = True
            print("for example, reported:", *text(found[0]))
    return missed, made


def witness(place):
    return any(k in ("state", "witness", "witnesses", "inputs") for k in place[:-1])


def text(d):
    return "/".join(map(str, d[0])), "|", repr(d[1])[:160], "|", repr(d[2])[:160]


def main(args):
    if len(args) != 2:
        sys.exit(__doc__)
    if args[0] == "--control":
        missed, made = control(read(args[1]))
        print(f"{made} changes, each of one value: {made - len(missed)} reported, {len(missed)} missed")
        return bool(missed)
    a, b = map(read, args)
    count = [0]
    found = differences(a, b, count=count)
    for d in found:
        print(*text(d))
    print(f"{count[0]} values compared, {len(found)} differences")
    return bool(found)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
