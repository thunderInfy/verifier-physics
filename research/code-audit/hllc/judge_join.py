"""Judge part B: how the pieces are joined, and the speeds of the estimator. PROPERTIES.md fixes the rules.

    uv run --with pycparser --with sympy==1.13.3 python research/code-audit/hllc/judge_join.py MAP.json [--seconds 60] [--json OUT]

`judge(m)` takes a loaded mapping and returns every verdict. (i), (ii-a), (ii-b) and their plants are in `wiring.py`, (ii-c),
(ii-d), H13 at the speeds and the speed plants in `speeds.py`. For part A: `sstar_status(S)` and `division_by_zero(...)`.

Verdicts: VERIFIED (proved over the reals, for all states of every path), TESTED (at the sample states), FAULT (with a state), REFUTED (only
where a floor acts, with the verdict elsewhere), FACT, UNKNOWN (with the reason), BLOCKED (the audit cannot go on).
"""
import argparse
import os
import sys
import tempfile
import time
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]

import clock  # noqa: E402
import gate  # noqa: E402
import ieee  # noqa: E402
import mapping  # noqa: E402
import reading  # noqa: E402
import records  # noqa: E402
import runs  # noqa: E402
import speeds as sp  # noqa: E402
import textbook  # noqa: E402
import wiring as w  # noqa: E402
import witness  # noqa: E402
import zeros  # noqa: E402
from speeds import sstar_status  # noqa: E402, F401  part A calls these two
from wiring import division_by_zero, shown_division  # noqa: E402, F401

SECONDS = 60                  # for one step (reading, (ii-c), (ii-d)) on one path
STATES = 100                  # random states, besides those of the property list and those aimed at the estimator's paths
DOUBLE_SAMPLES = 300          # inputs drawn for the double reading, besides those of the float test
PIECE_INPUTS = 1000           # of the inputs that a piece got in the float test, for its own check in double
REALS = "over the reals: "
STILL_OPEN = "still open: a term that double loses too, like the 1e-20f of 1.0f + 1e-20f, is not found by the check in double"
CHECKS = ("(i)", "(ii-a)", "(ii-b)", "(ii-c)(1)", "(ii-c)(2)", "(ii-d)", "H13 at the speeds", "(iii) wiring", "(iii) speeds")
SPEED_CHECKS = ("(ii-c)(1)", "(ii-c)(2)", "(ii-d)", "H13 at the speeds", "(iii) speeds")


def attempt(f, J=None):
    """An exception in one check gives UNKNOWN there and does not stop the others. J: for a check that keeps the first state
    where our reading is not the C in J["misread"]; that state blocks, whatever stopped the check later."""
    try:
        with clock.guard():
            return f()
    except Exception as e:  # noqa: BLE001
        why = f"the check stopped: {clock.said(e)}"[:300]
        if J and J.get("misread"):
            return {"verdict": "BLOCKED", "reason": f"{J['misread'][0]}; then {why}", "kind": ieee.MISREAD, "witness": J["misread"][1]}
        return {"verdict": "UNKNOWN", "reason": why}


def wiring_plants(plants):
    missed = [n for n, x in plants.items() if x["changes the flux"] and not x["seen by"] and not x.get("undoes")]
    undone = [n for n, x in plants.items() if x.get("undoes")]
    active = sum(x["changes the flux"] for x in plants.values())
    out = {"plants": plants}
    if missed:
        return {**out, "verdict": "BLOCKED", "kind": ieee.PLANT_MISSED, "reason": f"these plants change the flux and no check sees them: {missed}"}
    return {**out, "verdict": "TESTED", "reason": f"{active} of {len(plants)} plants change the flux, and each of these is seen"
            + (f", except {undone}: the code has this swap itself, and the plant takes it away" if undone else "")}


SAME = ("the formulas are those of a direction judged before, and so are the proofs about them. The states and the witnesses are "
        "of this direction")


def judge_speeds(J, S, given, seconds=SECONDS, known=None):
    """((ii-c), (ii-d), H13 and the plants of the estimator, signature). known: kept between the directions. What was proved for
    another direction with the same formulas is not proved again; states and witnesses are always those of this direction."""
    t = {}
    if not (S["paths"] and S["est"] and all(e["paths"] for e in S["est"])):
        why = {"verdict": "UNKNOWN", "reason": f"the estimator or the entry function was not read: {S['refused']}"}
        return {c: why for c in SPEED_CHECKS}, None
    known = {} if known is None else known
    sign = sp.signature(S, known)
    done = known.setdefault("speed proofs", [])
    before = next((x for s, x in done if s == sign), None)
    S["proved"] = {} if before is None else before
    if before is None:
        done.append((sign, S["proved"]))
    rs, zero = sp.readings(J, S, given)
    t["(ii-c)(1)"] = attempt(lambda: sp.judge_sstar(J, S, rs, seconds))
    t["(ii-c)(2)"] = attempt(lambda: sp.judge_outside(J, S, rs, seconds))
    t["(ii-d)"] = attempt(lambda: sp.judge_estimate(J, S, rs, seconds))
    if before is not None:
        t = {c: {**x, "same as": SAME} for c, x in t.items()}
    found = t["(ii-d)"]
    t["H13 at the speeds"] = attempt(lambda: sp.division(J, S, rs, zero, found, at_the_speeds))

    def plants():
        made = sp.speed_plants(J, S, rs, found)
        return {**sp.judge_plants(made, found), "plants": made}
    t["(iii) speeds"] = attempt(plants)
    return t, sign


def at_the_speeds(J, S, rs, zero, found):
    """H13 at the speeds, with the states without a value in the order of their class, and the class of the one that is shown."""
    good = []
    for r in rs:                                     # the flux may divide by zero where the speeds have a value
        try:
            sp.flux_at(S, r)
        except ZeroDivisionError as e:
            zero = [*zero, (r["env"], r["WL"], r["WR"], e)]
            continue
        except ValueError:
            pass
        good.append(r)
    named = [(zeros.class_of(found, WL, WR, S["g"]), (env, WL, WR, e)) for env, WL, WR, e in zero]
    named.sort(key=lambda x: witness.ORDER.index(x[0]))
    row = sp.judge_division(J, S, good, [z for _, z in named], found)
    if shown := row.get("witness"):
        name, (_, WL, WR, _) = next(x for x in named if {n: float(v) for n, v in x[1][0].items()} == shown["inputs"])
        row = {**row, "class": name, "textbook": zeros.of_the_textbook(found, WL, WR, S["g"])}
    return {**row, "reason": row["reason"] + not_in_floats(J, S)} if row["verdict"] == "UNKNOWN" else row


def not_in_floats(J, S):
    """What happened at the states found by solving whose divisor floats miss, or "" (PROPERTIES.md, "Zeros that floats miss")."""
    states = sp.exact_zeros(J, S)
    some = [(env, x) for env, WL, WR, _ in states if (x := zeros.missed(S, WL, WR))]
    if not some:
        return ""
    env, (divisor, quotient) = some[0]
    who = "the compiled code computes" if J["gate"].see({n: float(x) for n, x in env.items()}).counts else "our rounded reading gives"
    by = "" if quotient is None else f", and {float(quotient):.7g} for the quotient by it (S*, if the divisor is mL - mR)"
    return (f". At {len(some)} of the {len(states)} states found by solving, the divisor is 0 over the reals but not in floats: at the first one, "
            f"{who} {float(divisor):.7g} for it{by}. So floats do not reach the zero there, and such a state shows nothing. "
            f"{S['tries']} scaled states were tried from the states like this, {S['hits']} with a divisor of 0 in our rounded reading"
            + (f". {why}" if (why := zeros.stopped(S)) else ""))


def judge_wiring(J, S, given, ordered):
    """(i), (ii-a), (ii-b) and the wiring plants. ordered: SL < uL and SR > uR is proved, so some paths can be shown empty."""
    out = {"(ii-a)": attempt(lambda: w.as_joined(J, given, S, ordered), J)}
    found = attempt(lambda: w.arguments(J, S))
    if isinstance(found, dict):
        out |= {"(i)": found, "(ii-b)": found}
    else:
        out["(ii-b)"] = attempt(lambda: w.as_intended(J, given, found), J)
        out["(i)"] = attempt(lambda: w.judge_arguments(found, out["(ii-b)"], J["uncut"], J["test"] is not None,
                                                          J["m"]["entry"]["function"]))
    out["(iii) wiring"] = attempt(lambda: wiring_plants(w.plants(J, S, given)))
    return out


def in_double(J, given):
    """Rule 5 again in double: (the gates it was run on, why nothing is proved about the C, or None). The entry function as a
    whole and the estimator; if the entry function could not be read whole, its pieces one by one."""
    signs = lambda F: {n: "pos" for n, x in F["inputs"].items() if x.split(".")[-1] in ("rho", "p", "E")}  # noqa: E731
    seen = {}                                        # the inputs the pieces got in (ii-a)
    for function, fixed, values in J["cache"]:
        if len(seen.setdefault((function, fixed), [])) < PIECE_INPUTS:
            seen[function, fixed].append(dict(values))
    P, G, why = J["m"]["pieces"], [(J["gate"], J["m"]["entry"], [e for e, _, _ in given])], None
    stopped = lambda F, e: f"{F['function']}: the check in double stopped: {clock.said(e)}"[:300]  # noqa: E731
    names = list(J["by"].values()) if J["gate"].paths is None else ["estimator"]
    for piece in names:                              # one that stops leaves what the others found: a mismatch there still blocks
        try:
            with clock.guard():
                r = w._at(J, piece, J["axis"])
                g = w.estimator_gate(J) if piece == "estimator" else gate.Gate(
                    J["m"], P[piece], r, os.path.join(J["folder"], f"d{J['d']}", f"{piece}_gate"), J["table"], r["paths"])
        except Exception as e:  # noqa: BLE001
            why = why or stopped(P[piece], e)
            continue
        if g:
            G.append((g, P[piece], seen.get((P[piece]["function"], tuple(r["fixed"].items())), [])))
    for g, F, envs in G:
        try:
            with clock.guard():
                c = g.in_double(envs, signs(F), DOUBLE_SAMPLES)
        except Exception as e:  # noqa: BLE001
            why = why or stopped(F, e)
            continue
        if c.stop:                                   # after a mismatch, which blocks
            why = why or f"{F['function']}: the check in double stopped: {c.stop}"[:300]
        if c.status == ieee.UNKNOWN and not (g is J["gate"] and g.paths is None):
            why = why or f"{F['function']}: {c.reason}"
    return [g for g, _, _ in G], why


def not_proved(verdicts, why):
    """Without the check in double nothing is VERIFIED about the C. What the proof gave is kept beside it."""
    return {c: {**v, "verdict": "UNKNOWN", "without_the_block": "VERIFIED", "reason": why, "proof": v["reason"]}
            if v["verdict"] == "VERIFIED" else v for c, v in verdicts.items()}


def of_reals(row):
    """The row of a proof says what it is about: a float state may take a path that no real one takes."""
    said = row["verdict"] != "VERIFIED" or row["reason"].startswith(REALS)
    return row if said else {**row, "reason": REALS + row["reason"]}


def not_excluded(row):
    """Every REFUTED and every FAULT says what the comparison with the C can miss."""
    says = row["verdict"] not in ("REFUTED", "FAULT") or witness.OVERLOOKED in row["reason"]
    return row if says else {**row, "reason": f"{row['reason']}; {witness.OVERLOOKED}"}


def states_for(J, states=STATES):
    return w.inputs_for(J, w.some_states([(c[0], c[1]) for c in textbook.SWAP_CASES], states) + w.colliding(J["m"]["g"]) + w.aimed(J)
                        + w.nearly_empty(J))


def direction(m, d, folder, seconds=SECONDS, states=STATES, known=None, first=None):
    """(all verdicts for one direction, facts of the run, what judge_speeds returned)."""
    start, cpu = time.time(), time.process_time()
    try:
        with clock.guard():
            J, S = w.reading_of(m, d, folder), reading.read(m, d)
            J["shared"] = {} if known is None else known.setdefault("shared", {})
            given = states_for(J, states)
    except Exception as e:  # noqa: BLE001
        stop = {"verdict": "UNKNOWN", "reason": f"not read: {clock.said(e)}"[:300], "skipped inputs": 0}
        return {c: stop for c in CHECKS}, {}, None
    try:
        with clock.guard():
            remarks = sp.floor_remarks(S, J["code"]["audited"])
    except Exception as e:  # noqa: BLE001
        remarks = [f"whether the floors of the mapping act as floors was not checked: {clock.said(e)}"]
    of_speeds = judge_speeds(J, S, given, seconds, known)
    if known is not None:
        known.setdefault("thresholds", {})[d] = J.get("thresholds", [])            # for the notes of the same direction
    if known is not None and "zeros" in S:
        known.setdefault("zeros", {})[d] = {n: S[n] for n in zeros.KEPT if n in S}      # for the hunts of the same direction
    sign = of_speeds[1]                              # a proof holds for another direction only if the formulas are the same
    if not (first and sign is not None and sign == first[1] == J["shared"].get("proofs of")):
        J["shared"].pop("proofs", None)
    J["shared"]["proofs of"] = sign                  # with three directions the proofs at hand may be of the second one
    out = {**of_speeds[0], **judge_wiring(J, S, given, of_speeds[0]["(ii-c)(2)"]["verdict"] == "VERIFIED")}
    try:
        gates, undoubled = in_double(J, given)
    except Exception as e:  # noqa: BLE001
        gates, undoubled = [g for g in (J["gate"], J.get("est gate")) if g], f"the check in double stopped: {clock.said(e)}"[:300]
    out = {c: of_reals(v) for c, v in out.items()}
    if undoubled:
        out = not_proved(out, undoubled)
    if stopped := [x for g in gates for x in g.blocked]:        # a state of a witness, compared like the others: rule 6
        first_one = stopped[0]
        out["(ii-a)"] = {**out["(ii-a)"], "verdict": "BLOCKED", "kind": first_one.get("kind", ieee.OTHER), "witness": gate.bare(first_one),
                         "reason": f"at {sum(g.number_blocked for g in gates)} states our reading of {first_one['function']} is not the C: {first_one['reason']}"}
    skipped = max([J.get("skipped", 0), *(x.get("skipped", 0) for x in out.values())])
    return {c: {"skipped inputs": skipped, **not_excluded(out[c])} for c in CHECKS}, {
        "remarks": remarks, "inputs": len(given), "seconds": round(time.time() - start, 1),
        "cpu_seconds": round(time.process_time() - cpu, 1), "commands": J["commands"],
        "paths": len(sp.paths_of(S)) if of_speeds[1] else None, "time limit": seconds, "time limit counts": clock.MEANING, "gates": [g.report() for g in gates], "not checked in double": undoubled,
        "slowest": sorted(J.get("times", {}).items(), key=lambda x: -x[1])[:3]}, of_speeds


def judge(m, seconds=SECONDS, states=STATES):
    """Every verdict of part B for a loaded mapping."""
    out = {"file": os.path.basename(m["path"]), "sha256": m["sha256"], "gcc": w.gcc_version(), "notes": list(m["notes"]), "directions": {}}
    if m["build"] is None:
        out["notes"].append("the mapping gives no build flags: the second build uses the flags of the reader and `cflags`")
    out["notes"].append("inputs that meet NaN or infinity are skipped and counted; where the flags allow it either zero is accepted")
    known, first = {}, None
    for d in m["directions"] or [None]:
        with tempfile.TemporaryDirectory() as folder:
            verdicts, info, of_speeds = direction(m, d, folder, seconds, states, known, first)
        why = reasons(verdicts)
        out["directions"][d] = {"verdicts": verdicts, "blocked": [x for _, x in why], "blocked_kinds": [k for k, _ in why],
                                "kinds": kinds(verdicts, info.get("not checked in double")), **info}
        first = first or of_speeds
    return out


def reasons(verdicts):
    """Why the audit is blocked: (kind, text) for a mismatch, a path that is not hit, a missed plant."""
    return [(v.get("kind", ieee.OTHER), f"{c}: {v['reason']}" + (f"; first state: {v['witness']}" if v.get("witness") else ""))
            for c, v in verdicts.items() if v["verdict"] == "BLOCKED" or v.get("not hit")]


def blocked(verdicts):
    return [text for _, text in reasons(verdicts)]


def kinds(verdicts, undoubled=None):
    """All kinds, each once. Two may have no reason of their own: paths that are not hit beside a mismatch in the same row, and
    a check in double that stopped (undoubled: why), which alone does not block but leaves nothing VERIFIED."""
    found = {k for k, _ in reasons(verdicts)} | ({ieee.NOT_HIT} if any(v.get("not hit") for v in verdicts.values()) else set())
    return sorted(found | ({ieee.DOUBLE_STOPPED} if undoubled else set()))


def shown_double(facts):
    """The lines of the report on rule 5 in double."""
    lines = []
    for g in facts.get("gates", []):
        if c := g.get("rule 5 in double"):
            lines.append(f"in double, {g['function']}: {c['status']}: {c['reason']} [{c['inputs']} inputs, "
                         f"{c['inputs where our reading meets inf or NaN']} skipped]")
            if x := c.get("paths not checked in double"):
                lines.append(f"  not checked in double, though the float inputs hit them in float: paths {x} of {g['function']}")
    if facts.get("not checked in double"):
        lines.append(f"nothing is VERIFIED about the C ({ieee.DOUBLE_STOPPED}): {facts['not checked in double']}")
    return lines + [STILL_OPEN] * bool(lines)


def show(out):
    lines = [f"{out['file']}  gcc: {out['gcc']}", *(f"note: {n}" for n in out["notes"])]
    for d, x in out["directions"].items():
        lines.append(f"\ndirection {d}: {x.get('inputs')} inputs, {x.get('paths')} estimator paths, {x.get('seconds')} s, {x.get('cpu_seconds')} CPU s, slowest {x.get('slowest')}, "
                     f"limit {x.get('time limit')} s for each step of a path, in {x.get('time limit counts')}")
        lines += [f"  build {k}: {v}" for k, v in x.get("commands", {}).items()]
        lines += [f"  REMARK: {r}" for r in x.get("remarks", [])]
        lines += [f"  {line}" for line in shown_double(x)]
        lines += [f"  THE AUDIT IS BLOCKED ({k}): {r}" for k, r in reasons(x["verdicts"])]
        for c, v in x["verdicts"].items():
            lines.append(f"  {c}: {v['verdict']} [{v['skipped inputs']} skipped] {v['reason']}")
            lines += [f"      paths of {x}" for x in w.ran(v)]
            lines += [f"      {k}: {v[k]}" for k in ("same as", "state", "witness") if v.get(k)]
            lines += [f"      witnesses: {witness.how_many(v)}"] if "witnesses" in v else []
            lines += [f"      open: estimator path {k}: " + "; ".join(x) for k, x in v.get("open", {}).items()]
            for name, p in v.get("plants", {}).items():
                lines.append(f"      plant {name}: " + ("changes the flux, seen by " + (", ".join(p["seen by"]) or ("nothing: it takes away the code's own swap" if p.get("undoes") else "NONE")) if p["changes the flux"] else "no change of the flux")
                             + (f" ({p['planted in']})" if "planted in" in p else ""))
    return "\n".join(lines)


def plain(x):
    """For JSON."""
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items() if k not in ("pair", "base")}
    if isinstance(x, (list, tuple, set)):
        return [plain(v) for v in x]
    return str(x) if isinstance(x, Q) else x if isinstance(x, (str, int, float, bool, type(None))) else str(x)


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("map")
    a.add_argument("--seconds", type=float, default=SECONDS)
    a.add_argument("--json")
    a = a.parse_args()
    runs.need_python_integers()
    with clock.watched():
        facts = runs.facts()
        out = judge(mapping.load(a.map), a.seconds)
    print(show(out))
    if a.json:
        records.write(a.json, {**plain(out), "run": facts, "complete": True})


if __name__ == "__main__":
    clock.cap()
    main()
