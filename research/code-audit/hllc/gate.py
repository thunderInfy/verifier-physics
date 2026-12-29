"""The one place that every witness passes before a function of `witness.py` sees it: rule 6 of PROPERTIES.md, "our
reading at the witness", points 1, 2 and 4, and the two-build rule.

A Gate belongs to one C function (the entry function, or the estimator) and one direction. It has the audited build and the
IEEE build of it (the audited flags with `-fno-finite-math-only -fsigned-zeros` last), both behind the driver of flags.py,
and our rounded reading of the whole function, its pieces included.

    seen = gate.see(env)              env: the inputs as the C receives them
    seen.status                       "agrees", "blocked" (our reading is not the C: the audit is blocked) or "UNKNOWN" (a
                                      witness here does not count)
    seen.C                            the outputs of the audited build
    gate.undefined(seen, right, S)    for a witness of H13 or V3: (FAULT or UNKNOWN, reason)

A state that points 1 and 2 let pass is compared once more in double (point 3, `double.py`): `Gate.further`. `in_double` is
rule 5 in double. Both only find misreadings. A term that double loses too, like the 1e-20f of 1.0f + 1e-20f, is not found.
"""
import copy
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]

import double  # noqa: E402
import flags  # noqa: E402
import ieee  # noqa: E402
import pieces as pc  # noqa: E402
import witness  # noqa: E402
from cvalues import Refused  # noqa: E402
from mapping import integers  # noqa: E402

NOT_IEEE = {"-ffinite-math-only", "-fno-signed-zeros", "-ffast-math", "-Ofast", "-funsafe-math-optimizations"}
MOST = 4096                   # paths of the whole function; an estimator with 128 gives more than the usual limit
KEPT = 5                      # blocked states kept for the report; all are counted


def one_build(audited):
    """Is the audited build itself the IEEE build?"""
    return not NOT_IEEE & set(audited)


def bare(blocked):
    """An entry of Gate.blocked as the report shows it: the kind stands beside it."""
    return {k: x for k, x in blocked.items() if k != "kind"}


def finite(out):
    return all(math.isfinite(x) for x in out)


def division_by_zero(audited, other, textbook=None, S=None):
    """The two-build rule for one state where our reading has an undefined operation: (verdict, reason). audited, other:
    the outputs of the audited build and of the IEEE build. textbook: None if it has no value there either."""
    one, two = not finite(audited), not finite(other)
    if one and two:
        return "FAULT", "inf or NaN comes out of the audited build and of the IEEE build"
    if one or two:
        return "UNKNOWN", ("inf or NaN comes out of the " + ("audited build" if one else "IEEE build")
                           + f" only, so it is not evidence (audited {audited}, IEEE {other})")
    if textbook is not None and any(witness.undefined(x, w, s) for x, w, s in zip(audited, textbook, S)):
        return "FAULT", "the audited build gives a finite value that is off the textbook flux by the rule"
    return "UNKNOWN", "neither build shows it: no inf, no NaN, and no value off by the rule"


def whole(table, entry, pieces):
    """Our rounded reading of the entry function with the paths of its pieces put in: (paths, None) or (None, why)."""
    try:
        return pc.compose(table, entry, pieces, MOST)["paths"], None
    except (Refused, ValueError, KeyError) as e:
        return None, f"our reading of the pieces could not be joined to one of the whole function: {e}"[:300]


def said_in_double(c):
    """For the report: one double.Checked."""
    out = {"status": c.status, "reason": c.reason, "inputs": c.inputs, "inputs where our reading meets inf or NaN": c.skipped}
    if c.not_checked:
        out["paths not checked in double"] = c.not_checked
    if c.mismatches:
        out["mismatches"], out["first mismatches"] = len(c.mismatches), c.mismatches[:KEPT]
    return out


class Seen:
    """One state behind the gate. outputs, raised: {"audited": .., "IEEE": ..}, in the order of the gate's `names`."""

    def __init__(self, env, outputs, raised, changed, answer, path, met):
        self.env, self.outputs, self.raised, self.changed, self.path = env, outputs, raised, changed, path
        self.status, self.reason, self.note, self.kind = answer.status, answer.reason, answer.note, answer.kind
        self.met = met                                                       # our reading has inf or NaN at some step
        self.C = outputs["audited"]
        self.further = []                                                    # what `Gate.further` adds to the report
        self.undefined = None                                                # what `Gate.undefined` said of it

    @property
    def counts(self):
        return self.status == ieee.AGREES

    def said(self):
        """For the report of a witness."""
        out = {"audited": self.outputs["audited"], "IEEE": self.outputs["IEEE"],
               "flags": {n: [f for f in flags.FLAGS if f in on] for n, on in self.raised.items()}}
        if self.note or self.further:
            out["note"] = "; ".join([*([self.note] if self.note else []), *self.further])
        if self.undefined:
            out["undefined operation"] = self.undefined
        return out


class Gate:
    def __init__(self, m, F, raw, folder, table, paths, why=None, names=None, first=None):
        """F: the mapping's entry for the function. raw: what extract_paths gave for it. paths: our reading of all of it, or
        None and why. names: the order of the outputs. first: a build of `wiring.compiled` to start from."""
        import wiring                                    # it makes gates itself
        self.function, self.table, self.paths, self.why = F["function"], table, paths, why
        self.cfile, self.order = m["cfile"], list(raw["paths"][0].out_names)
        self.names = list(names or self.order)
        first = first or wiring.compiled(m, self.function, raw["fixed"] or None, os.path.join(folder, "first"), self.order, raw["outputs"])
        audited = wiring.audited_flags(m)
        self.one, self.code, self.commands = one_build(audited), {}, {}
        for name, given in (("audited", audited), ("IEEE", ieee.ieee_flags(audited))):
            if name == "IEEE" and self.one:
                self.code[name], self.commands[name] = self.code["audited"], ["the audited build is the IEEE build"]
            else:
                self.code[name], self.commands[name] = flags.flagged(first, self.function, os.path.join(folder, name), given)
        self.full = wiring.full
        self.checked = None                                                  # rule 5 in double: a double.Checked
        try:
            self.double, self.commands["double"], _ = double.doubled(first, os.path.join(folder, "double"), audited)
        except double.Stopped as e:
            self.double, self.commands["double"] = e, [f"no copy in double: {e}"]
        self.floats = first.floats[self.function]
        self.lost = flags.lost_constants(self.cfile)
        ops = {table.nodes[i][0] for p in paths or () for i in table.reach([*p.out, *(x for c, _ in p.conditions for x in (c.left, c.right))])}
        self.powers = sorted(ops & {"pow", "powf"})
        self.memo, self.blocked, self.doubtful, self.undecided = {}, [], [], []
        self.states = self.doubts = self.met = self.notes = self.number_blocked = 0

    def aside(self):
        """A gate with the same builds, whose states are not counted here and do not block the audit."""
        other = copy.copy(self)
        other.memo, other.blocked, other.doubtful, other.undecided = dict(self.memo), [*self.blocked], [*self.doubtful], [*self.undecided]
        return other

    def run(self, which, env):
        """(outputs in the order of our reading, then others that it wrote; the exception flags) of one build."""
        code = self.code[which]
        return flags.call(code, self.function, self.full(code, self.function, env))

    def compare(self, env, outputs):
        """Points 1 and 2: our reading against both builds, at these inputs: (the reading or None, ieee.py's answer)."""
        if self.paths is None:
            return None, ieee.Answer(ieee.UNKNOWN, self.why, None, outputs)
        reading = ieee.carry(self.table, self.paths, env)
        return reading, ieee.compare(reading, outputs["audited"], outputs["IEEE"])

    def further(self, seen):
        """Point 3, called once for each state that points 1 and 2 let pass: our reading against the C, both in double. They
        differ, or there is no copy in double: the state does not count. A check here sets seen.status to ieee.UNKNOWN or
        ieee.BLOCKED with a seen.reason and a seen.kind, or adds a text to seen.further."""
        a = double.check_state(self.table, self.paths, self.double, self.function, self.whole_env(self.double, seen.env))
        if a.status != ieee.AGREES:
            seen.status = ieee.UNKNOWN
            seen.reason = a.reason if isinstance(self.double, double.Stopped) else \
                f"{a.reason} (ours {a.reading}, the C {a.outputs['double']}): a misreading that float does not show"

    def whole_env(self, code, env):
        return env if isinstance(code, double.Stopped) else self.full(code, self.function, env)

    def in_double(self, envs, signs, samples):
        """Rule 5 in double, on the inputs of the float test and on some drawn for the double reading. A mismatch blocks."""
        if self.paths is None:
            self.checked = double.Checked(ieee.UNKNOWN, f"{self.function} was not compared whole in double: {self.why}")
            return self.checked
        envs = [self.whole_env(self.double, e) for e in envs]
        c = self.checked = double.check_reading(self.table, self.paths, self.double, self.function, envs, signs, samples)
        if c.status == ieee.BLOCKED:
            self.number_blocked += len(c.mismatches)
            self.blocked.append({"function": self.function, "reason": f"{c.reason}: {c.mismatches[0]}", "kind": c.kind, "inputs": None})
        return c

    def see(self, env):
        key = tuple((n, float(x).hex()) for n, x in sorted(env.items()))
        if key in self.memo:
            return self.memo[key]
        n, got = len(self.order), {}
        for which in ("audited", "IEEE"):
            got[which] = got["audited"] if which == "IEEE" and self.one else self.run(which, env)
        mine = {w: list(out[:n]) for w, (out, _) in got.items()}
        reading, answer = self.compare(env, mine)
        path = reading.ways[0][0] if reading is not None and len(reading.ways) == 1 else None
        at = {x: k for k, x in enumerate(self.order)}
        seen = Seen(env, {w: [out[at[x]] for x in self.names] for w, out in mine.items()}, {w: set(on) for w, (_, on) in got.items()},
                    list(got["audited"][0][n:]), answer, path, reading is not None and not reading.finite)
        if seen.counts:
            self.further(seen)
        self.states += 1
        self.met += seen.met
        self.notes += bool(seen.note)
        if seen.status == ieee.UNKNOWN:
            self.doubt(seen, seen.reason)
        if seen.status == ieee.BLOCKED:
            self.number_blocked += 1
            if self.powers:
                seen.reason += f" ({self.function} calls {' and '.join(self.powers)}: a build without -fno-builtin-pow lets gcc replace it)"
            if len(self.blocked) < KEPT:
                self.blocked.append({"function": self.function, "reason": seen.reason, "kind": seen.kind or ieee.OTHER, "inputs": env, **seen.said()})
        self.memo[key] = seen
        return seen

    def doubt(self, seen, reason, kept=None):
        """Keep a state that does not count, for the report: a few of each reason, so that a common one does not hide a rare
        one. kept: self.undecided for a witness of H13 or V3."""
        self.doubts += 1
        kept = self.doubtful if kept is None else kept
        kind = reason.split(" (")[0]
        if len(kept) < 4 * KEPT and sum(x["reason"].split(" (")[0] == kind for x in kept) < KEPT:
            kept.append({"function": self.function, "reason": reason, "inputs": seen.env, **seen.said()})

    def constants(self, seen):
        """The constants on the path of a state that are 0 or inf once compiled, though they are not in the C."""
        if self.paths is None:
            return []
        on = [self.paths[seen.path]] if seen.path is not None else self.paths
        return list({str(x): x for p in on for x in (*flags.on_path(self.cfile, self.function, p, self.lost), *flags.folded(self.table, p))}.values())

    def undefined(self, seen, textbook=None, S=None):
        """The two-build rule and point 4, for a witness of H13 or V3: a state where the exact reading has no value:
        (verdict, reason)."""
        if not seen.counts:
            one, two = finite(seen.outputs["audited"]), finite(seen.outputs["IEEE"])
            said = "; " + division_by_zero(seen.outputs["audited"], seen.outputs["IEEE"])[1] if one != two else ""
            return "UNKNOWN", seen.reason + said
        verdict, reason = self._undefined(seen, textbook, S)
        seen.undefined = reason
        if verdict != "FAULT":
            self.doubt(seen, reason, self.undecided)
        return verdict, reason

    def _undefined(self, seen, textbook, S):
        verdict, reason = division_by_zero(seen.outputs["audited"], seen.outputs["IEEE"], textbook, S)
        if verdict != "FAULT":
            return verdict, reason
        if not seen.met:
            return "UNKNOWN", "our rounded reading meets no inf or NaN there"
        a = flags.undefined(seen.raised, self.constants(seen), seen.outputs)
        if a.status != flags.COUNTS:
            return "UNKNOWN", f"{reason}, but {a.reason}"
        return "FAULT", "; ".join(x for x in (reason, a.reason, a.note) if x)

    def report(self):
        """What the audit prints about this function."""
        out = {"function": self.function, "states": self.states, "states where our reading meets inf or NaN": self.met,
               "states that do not count": self.doubts, "states where only the IEEE build gives another finite output": self.notes,
               "commands": self.commands, "constants lost in compilation": [str(x) for x in self.lost]}
        for name, kept in (("first states that do not count", self.doubtful), ("undefined, but not shown by the C", self.undecided)):
            if kept:
                out[name] = kept
        if self.why:
            out["not checked"] = self.why
        if self.checked:
            out["rule 5 in double"] = said_in_double(self.checked)
        return out
