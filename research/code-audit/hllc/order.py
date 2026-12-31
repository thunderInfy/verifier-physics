"""Do the conditions of one path contradict each other by order alone? PROPERTIES.md, "Conditions that contradict each other
by order alone". The numbers that are compared are letters: anything hashable, equal only for the same value.

Two numbers of the C are in one of four relations: less, equal, greater, or unordered if one of them is NaN. A comparison
that came out true or false allows some of the four. A contradiction is a pair that no relation is left for, or a chain
a <= b <= ... <= a with a strict link, or with a link between two letters that are known to differ."""
from branches import TRUE

LESS, EQUAL, GREATER, UNORDERED = ALL = range(4)
TURNED = {LESS: GREATER, EQUAL: EQUAL, GREATER: LESS, UNORDERED: UNORDERED}


def allowed(op, taken):
    """The relations of left to right for which `left op right` comes out as `taken`. With NaN only != is true."""
    true = {*TRUE[op], *([UNORDERED] if op == "!=" else [])}
    return true if taken else set(ALL) - true


def pairs(conditions):
    """{(a, b): the relations that all conditions on a and b allow}, each pair once. conditions: [(op, left, right, taken)]."""
    out, place = {}, {}
    for op, left, right, taken in conditions:
        for x in (left, right):
            place.setdefault(x, len(place))
        now = allowed(op, taken)
        if place[left] > place[right]:
            left, right, now = right, left, {TURNED[x] for x in now}
        if left == right:
            now &= {EQUAL, UNORDERED}
        out[left, right] = out.get((left, right), set(ALL)) & now
    return out


def contradict(conditions, numbers=()):
    """No values of the letters give these outcomes, NaN included, except that the letters in `numbers` are not NaN."""
    rel = pairs(conditions)
    known = {x for pair, now in rel.items() if UNORDERED not in now for x in pair} | set(numbers)
    rel = {(a, b): now - {UNORDERED} if a in known and b in known else now for (a, b), now in rel.items()}
    if not all(rel.values()):
        return True
    ordered = {pair: now for pair, now in rel.items() if UNORDERED not in now}
    after = {}                                      # a: the letters that are >= a by one condition
    for (a, b), now in ordered.items():
        if GREATER not in now:
            after.setdefault(a, set()).add(b)
        if LESS not in now:
            after.setdefault(b, set()).add(a)

    def reaches(a, b):
        seen, todo = {a}, [a]
        while todo:
            for y in after.get(todo.pop(), ()):
                if y not in seen:
                    seen.add(y)
                    todo.append(y)
        return b in seen
    return any(EQUAL not in now and reaches(a, b) and reaches(b, a) for (a, b), now in ordered.items())


def empty(conditions, numbers=()):
    """None, or the letters that must not be NaN for the conditions to contradict each other: () if they do so for every
    float. numbers: letters that are numbers in any case, which are not named. No letter in the answer can be left out."""
    conditions = list(conditions)
    if contradict(conditions, numbers):
        return ()
    need = list(dict.fromkeys(x for _, a, b, _ in conditions for x in (a, b) if x not in set(numbers)))
    if not contradict(conditions, [*numbers, *need]):
        return None
    for x in list(need):
        rest = [y for y in need if y != x]
        if contradict(conditions, [*numbers, *rest]):
            need = rest
    return tuple(need)


def takes(conditions, x, numbers=()):
    """With NaN for x, order does not exclude the outcomes: conditions on x come out so, and the others do not contradict."""
    conditions = list(conditions)
    return (all(UNORDERED in allowed(op, taken) for op, a, b, taken in conditions if x in (a, b))
            and not contradict([c for c in conditions if x not in c[1:3]], numbers))
