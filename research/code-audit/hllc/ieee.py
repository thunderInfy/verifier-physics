"""Our rounded reading carried on by the IEEE rules through inf and NaN, and its comparison with the compiled C at a state
("Our reading at the witness", points 1 and 2, in rule 6 of PROPERTIES.md).

`branches.numbers` stops at the first inf or NaN, and the path test needs that. `carry` goes on. The rules, where they are
not Python's:

- a comparison with NaN is unordered: false, except !=. A path keeps (comparison, taken), so "not (a < b)" stays that and
  does not become a >= b;
- fmin and fmax of a number and NaN are the number, whichever comes first;
- x/0 is inf with the sign of x times the sign of the zero, 0/0 is NaN, the root of a negative number is NaN, and what is
  too large for its type is inf. Powers come from the C library, as everywhere here;
- zeros keep their signs. Only fmin and fmax of +0 and -0 may return either one, in every build: both are carried on.

Nothing here gives a verdict. The answers are "agrees", "blocked" (the reading or the C is not what we think, so the audit
must stop) and "UNKNOWN" (the state cannot be used as a witness).
"""
import math
import os
import sys
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]

from branches import TRUE, bits  # noqa: E402
from cvalues import LIBM, SINGLE, narrow, nearest  # noqa: E402

AGREES, BLOCKED, UNKNOWN = "agrees", "blocked", "UNKNOWN"
# The kinds of reason that block an audit. The code that makes a reason gives its kind, and nothing reads it off the text.
MISREAD = "misread"                             # our reading differs from the compiled C at a state
DOUBLE_STOPPED = "double stopped"               # the check in double raised or could not finish
NOT_HIT = "not hit"                             # a path is neither reached nor shown empty
PLANT_MISSED = "plant missed"                   # no check sees a planted mistake
OTHER = "other"
UNORDERED = 3                                   # a fourth side, beside 0 less, 1 equal, 2 greater of branches.side
HOLDS = {op: (*sides, UNORDERED) if op == "!=" else sides for op, sides in TRUE.items()}
IEEE = ["-fno-finite-math-only", "-fsigned-zeros"]
MAX_CHOICES = 64                                # readings of one state that differ only in the zeros of fmin and fmax


class _Choose(Exception):
    """fmin or fmax of +0 and -0 at a node that has no choice yet."""


class _NoRule(Exception):
    pass


@dataclass
class Reading:
    """Our reading at one state. finite: no step met inf or NaN, whatever zero fmin and fmax return.
    ways: (index of the path, outputs), one for every choice of those zeros. problem: why there is no value, or None."""
    finite: bool
    ways: list = field(default_factory=list)
    problem: str | None = None

    @property
    def outputs(self):
        return self.ways[0][1] if self.ways else None

    @property
    def depends(self):
        """Do the outputs depend on the zeros that fmin and fmax return? inf and -inf differ here, +0 and -0 do not."""
        return any(len(out) != len(self.outputs) or any(_kind(x) != _kind(y) for x, y in zip(out, self.outputs))
                   for _, out in self.ways)


@dataclass
class Answer:
    """status: "agrees", "blocked" or "UNKNOWN". note: something to report that does not change the status."""
    status: str
    reason: str
    reading: list | None = None
    outputs: dict = field(default_factory=dict)  # {build: its outputs}
    note: str = ""
    kind: str | None = None                      # of a "blocked" one


def ieee_flags(audited):
    """The flags of the IEEE build. Of two flags that contradict each other gcc takes the last."""
    return [*audited, *IEEE]


def _kind(x):
    return "nan" if math.isnan(x) else bits(x + 0.0)  # -0.0 + 0.0 is +0.0


def same(one, two):
    """The same output: the same bits, either zero accepted, or inf or NaN in both. Of whole lists."""
    return len(one) == len(two) and all(bits(x) == bits(y) or x == y == 0 or not (math.isfinite(x) or math.isfinite(y))
                                        for x, y in zip(one, two))


def finite(xs):
    return all(map(math.isfinite, xs))


# one operation -------------------------------------------------------------------------------------------------------
def side(a, b):
    return UNORDERED if a != a or b != b else 0 if a < b else 1 if a == b else 2


def divide(a, b):
    if b != 0:
        return a / b
    return math.nan if a == 0 or a != a else math.copysign(math.inf, math.copysign(1, a) * math.copysign(1, b))


def _operation(op, x, single, zero):
    """zero: what fmin and fmax of +0 and -0 return, or None if that was not chosen yet."""
    if op == "float":
        return narrow(x[0])
    if op == "+":
        return x[0] + x[1]
    if op == "-":
        return x[0] - x[1]
    if op == "*":
        return x[0] * x[1]
    if op == "/":
        return divide(*x)
    if op == "neg":
        return -x[0]
    if op == "fabs":
        return abs(x[0])
    if op == "sqrt":
        return math.nan if x[0] < 0 else math.sqrt(x[0])  # sqrt(-0) = -0, of NaN it is NaN
    if op == "pow":
        return (LIBM.powf if single else LIBM.pow)(*x)
    if op in ("fmin", "fmax"):
        a, b = x
        if a != a or b != b:
            return b if a != a else a
        if a == b == 0 and bits(a) != bits(b):
            if zero is None:
                raise _Choose
            return zero
        return (min if op == "fmin" else max)(a, b)
    raise _NoRule(op)


def _leaf(op, a, env):
    if op == "num":
        return float(a[0])
    if op == "var":
        return float(env[a[0]])
    try:
        return nearest(*a)
    except OverflowError:
        return math.inf if a[0] > 0 else -math.inf


# a whole path --------------------------------------------------------------------------------------------------------
def values(table, roots, env, memo, choice=None):
    """The values of the roots by the IEEE rules. memo: {node: value} for this input, extended in place.
    choice: {node: zero} for fmin and fmax of +0 and -0."""
    for i in table.reach(roots):
        if i in memo:
            continue
        op, *a = table.nodes[i]
        if op in ("num", "var", "decimal"):
            memo[i] = _leaf(op, a, env)
            continue
        single, op = op in SINGLE, SINGLE.get(op, op)
        try:
            y = _operation(op, [memo[j] for j in a], single, (choice or {}).get(i))
        except _Choose:
            raise _Choose(i) from None
        memo[i] = narrow(y) if single else y
    return [memo[r] for r in roots]


def _walk(table, paths, env, choice, memo):
    hit = []
    for k, p in enumerate(paths):
        for c, taken in p.conditions:
            if (side(*values(table, [c.left, c.right], env, memo, choice)) in HOLDS[c.op]) != taken:
                break
        else:
            hit.append(k)
    for k in hit:
        values(table, [n for _, n in paths[k].needs] + paths[k].out, env, memo, choice)
    return hit


def carry(table, paths, env):
    """Our reading at env: a Reading. Every path is followed by its own conditions; exactly one must have them all true."""
    out, todo = Reading(True), [{}]
    while todo:
        choice, memo = todo.pop(), {}
        try:
            hit = _walk(table, paths, env, choice, memo)
        except _Choose as e:
            i, = e.args
            todo += [{**choice, i: -0.0}, {**choice, i: 0.0}]
            if len(todo) + len(out.ways) > MAX_CHOICES:
                out.finite, out.problem = False, f"more than {MAX_CHOICES} choices of zeros in fmin and fmax"
                return out
            continue
        except _NoRule as e:
            out.finite, out.problem = False, f"no IEEE rule for the operation {e}"
            return out
        out.finite &= finite(memo.values())
        if len(hit) != 1:
            out.problem = f"{len(hit) or 'no'} path{'s have' if len(hit) > 1 else ' has'} all conditions true"
        else:
            out.ways.append((hit[0], [memo[i] for i in paths[hit[0]].out]))
    return out


# the comparison ------------------------------------------------------------------------------------------------------
def compare(reading, audited, ieee):
    """Points 1 and 2: our reading against the outputs of the audited build and of the IEEE build at the same state."""
    mine = reading.outputs

    def answer(status, reason, note="", kind=None):
        return Answer(status, reason, mine, {"audited": list(audited), "IEEE": list(ieee)}, note, kind)

    if reading.finite:
        if reading.problem:                     # all values are known, so this is a wrong list of paths
            return answer(BLOCKED, f"our reading has no value: {reading.problem}", kind=MISREAD)
        if not same(mine, audited):
            return answer(BLOCKED, "our reading is finite and the audited build gives something else", kind=MISREAD)
        if not finite(ieee):
            return answer(UNKNOWN, "our reading is finite and the IEEE build gives inf or NaN")
        return answer(AGREES, "our reading is finite and the audited build gives the same",
                      "" if same(mine, ieee) else "the IEEE build gives another finite output")
    if stop := cannot(reading):
        return answer(UNKNOWN, stop)
    if not same(mine, ieee):
        return answer(BLOCKED, "our reading meets inf or NaN, and carried on it is not what the IEEE build gives", kind=MISREAD)
    if not same(audited, ieee):
        return answer(UNKNOWN, "our reading meets inf or NaN, and the audited build and the IEEE build differ")
    return answer(AGREES, "our reading meets inf or NaN, and carried on it is what both builds give")


def cannot(reading):
    """The first two cases of point 2, where a reading that meets inf or NaN has no value to compare. None otherwise."""
    if reading.problem:
        return f"our reading cannot be carried on: {reading.problem}"
    if reading.depends:
        return "the outputs depend on which zero fmin or fmax of +0 and -0 returns"
    return None


def check(table, paths, env, audited, ieee):
    """`compare` at env, with the outputs of the two builds there. Call it before any function of witness.py."""
    return compare(carry(table, paths, env), audited, ieee)
