"""The verdicts H1-H15 and V1-V5 of PROPERTIES.md on an HLLC flux in C.

    python judge.py mapping.json [output.json]

The mapping (mapping.py) holds names and positions only. For each value of the direction the pieces are read (reading.py),
part B judges how they are joined and which speeds the estimator returns (judge_join.py), proofs are tried (proofs.py) and
witnesses are searched on the compiled C, through the entry function (hunts.py). Every witness passes gate.py first.

VERIFIED: a proof for all states of the path, and of everything the property rests on. FAULT, or FACT for a property that
an HLLC flux may fail: a witness that counts by rule 6. UNKNOWN: anything else, with the reason and the number of states
tested. Nothing else decides a verdict. The verdict of a property is the worst one of its paths. A proof is about the
formulas in real numbers, not about rounding, underflow or overflow: it says nothing about a state that these take to a path
that is empty over the reals.

BLOCKED: our reading is not the C at some state, a path is neither hit nor shown empty, or a planted mistake is missed. The
reasons are printed first, and no property is VERIFIED; `without_the_block` keeps what its proof gave.

The output file is written after each step. Until the end it is marked as not complete (records.py).
"""
import copy
import subprocess
import sys
import tempfile
import time
from collections import Counter
from contextlib import contextmanager
from fractions import Fraction as Q
from pathlib import Path

import clock
import constants
import gate
import ieee
import mapping
import hunts as H
import judge_join
import proofs as P
import reading
import records
import runs
import scratch
import speeds
import wiring
import witness
import zeros
from cvalues import Refused

HERE = Path(__file__).resolve().parent
LIMITS = {"path": 60, "property": 300, "search": clock.SEARCH}   # CPU seconds (clock.py): one path in one proof; one proof; one search
FAULTS = ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H8", "H10", "H11", "H13", "H15", "V1", "V2", "V3")
FACTS = ("H9", "H12", "H14", "V4", "V5")
RANK = {"FAULT": 0, "FACT": 0, "UNKNOWN": 1, "VERIFIED": 2, "empty": 3, "not applicable": 3}
TITLES = {
    "H1": "outside the fan the flux is F(W)", "H2": "equal states give F(W)", "H3": "the flux is the HLLC flux, in G",
    "H4": "jump conditions of the three waves", "H5": "no jump where a speed is 0", "H6": "a contact is kept exactly",
    "H7": "mirror", "H8": "the speeds enclose u-a and u+a at equal states", "H9": "density, energy, pressure of the star states",
    "H10": "upwind derivative at equal states", "H11": "Jacobian outside the fan", "H12": "scaling of the units",
    "H13": "no undefined operation", "H14": "the code's speeds satisfy G", "H15": "shift of the transverse velocity",
    "V1": "exact flux when vacuum forms", "V2": "mirror, vacuum", "V3": "no undefined operation, vacuum",
    "V4": "size of the jump at the border of vacuum", "V5": "the vacuum test is the exact condition"}
# the pieces whose refusal leaves a property undecided (the entry function is always needed)
NEEDS = {**{h: ("estimator",) for h in TITLES if h[0] == "H"}, "V1": (), "V2": (), "V3": (), "V4": (), "V5": ()}
OVERLOOKED = witness.OVERLOOKED
SMOOTH, STATES = ("any", "equal", "contact"), ("any", "equal", "contact", "vacuum")


# ---------------------------------------------------------------- limits of time and memory

def limited(seconds, f, what="property"):
    """(result, None), or (None, message) if f raised or ran out of time or memory. Never raises, except for a user's interrupt."""
    end = clock.End(seconds)
    P.CLOCK.update(path=LIMITS["path"], end=end)
    P.alarm(P.grace(end.seconds), [f"{x} s per {what}" for x in end.seconds])
    try:
        with clock.guard(P.Late):
            return f(), None
    except P.Late as e:
        clock.silence()
        return None, clock.stopped(e) or str(e)
    except Exception as e:
        clock.silence()
        return None, stop_text(e)
    finally:
        clock.silence()
        P.CLOCK.update(path=None, end=None)


def searched(f, what="search"):
    """`limited` for a search: anything that yields states, hits or witnesses, or that a search needs. Its limit is a safety stop far above
    what a search takes, so that no result depends on the load (PROPERTIES.md, "Searches and the load of the machine"). f puts what it
    finds into something the caller has, and the caller uses that after a stop."""
    return limited(LIMITS["search"], f, what)


def stop_text(e):
    return clock.stopped(e) or f"stopped by {type(e).__name__}: {e}"


@contextmanager
def measured(J, name):
    """Adds the seconds to those of the property, and keeps the largest peak of the memory."""
    head, t = name.split()[0], time.monotonic()
    clock.mark()
    try:
        yield
    finally:
        J["seconds"][head] += time.monotonic() - t
        J["peak"][head] = max(J["peak"][head], clock.peak())


def done(J, name):
    """The property is judged, but for what the end of the direction can withdraw: its seconds and its peak, and the record so far."""
    r, head = J["out"][name], name.split()[0]
    r |= {"seconds": round(J["seconds"].pop(head, 0), 1), "peak_memory_mb": J["peak"].pop(head, 0)}
    J["tell"](name, r, J["out"])


def collect(hunt, *args, **kw):
    """({path: witness.Found}, message or None). What was found before a limit stays."""
    found, early = {}, {}

    def steps():
        early["why"] = yield from hunt(*args, **kw)

    def run():
        end = clock.End(LIMITS["search"])
        for k, x in steps():
            found.setdefault(k if k is not None else f"estimator {x.get('estimator_path')}", witness.Found()).add(x)
            if over := end.over(" per search"):
                raise P.Late(over)
    message = searched(run)[1]
    why = early.get("why")
    for k, x in found.items():
        x.cut = message or (why.get(k) if isinstance(why, dict) else why)
    return found, message


# ---------------------------------------------------------------- one verdict

def decide(kind, paths, proof, found, unmet, tested, empty):
    """{path: {verdict, reason, ...}}. proof: {path: (proved, reason)}; unmet: why a proof of the formula would not be
    enough, or None."""
    out = {}
    for k in [*paths, *(k for k in found if k not in paths)]:
        proved, reason = proof.get(k, (False, "no proof was tried"))
        row = {"tested": tested[k]} if k in tested else {}
        if k in found:
            row |= {"verdict": kind, "reason": "witness on the compiled C" + (f"; {OVERLOOKED}" if kind == "FAULT" else ""), **found[k].row()}
            if proved and not unmet:
                row |= {"verdict": "UNKNOWN", "reason": f"the judge contradicts itself: proved ({reason}) and a witness"}
        elif k in empty:
            row |= {"verdict": "empty", "reason": empty[k]}
        elif proved and not unmet:
            row |= {"verdict": "VERIFIED", "reason": reason}
        else:
            why = unmet if proved else reason if not unmet or proof.get(k) else unmet
            row |= {"verdict": "UNKNOWN", "reason": why}
        out[k] = row
    return out


def worst(rows, none="no path"):
    if not rows:
        return "UNKNOWN", none
    k = min(rows, key=lambda k: RANK[rows[k]["verdict"]])
    if rows[k]["verdict"] == "empty":
        return "UNKNOWN", "every path is empty"
    same = [j for j in rows if rows[j]["verdict"] == rows[k]["verdict"]]
    if rows[k]["verdict"] == "VERIFIED":
        return "VERIFIED", "; ".join(sorted({rows[j]["reason"] for j in same}, key=lambda r: (r.startswith("no "), r)))
    return rows[k]["verdict"], f"path {', '.join(map(str, same[:12]))}{' ...' if len(same) > 12 else ''}: {rows[k]['reason']}"


def all_proved(proof):
    return bool(proof) and all(ok for ok, _ in proof.values())


# ---------------------------------------------------------------- one direction

def textbook_sstar(S):
    """(may the proofs use that S* is the textbook S* of the SL and SR outputs?, what part B says of S*)."""
    if all("S*" not in p["symbols"] for p in S["paths"]):
        return True, "S* is computed after the estimator: compared where it is used"
    good, how = speeds.sstar_status(S)
    if good and not how.startswith("textbook:"):        # accepted, but not an identity between the outputs
        return False, f"accepted ({how}), but the proofs here need the identity for the clipped speeds"
    return good is True, how


def judge_direction(m, d, build, memory=None):
    """{"verdicts": {...}, "joining": part B, "blocked": [...], "paths": ..., ...}. memory: kept between the directions."""
    S, message = searched(lambda: reading.read(m, d), "reading")
    if S is None or S["paths"] is None:
        why = message or f"not audited: {m['entry']['function']}: {S['refused']['entry']}"
        return {"direction": d, "refused": S["refused"] if S else {}, "notes": S["notes"] if S else [], "constants": [*S["literals"].values()] if S else [],
                "verdicts": {n: unknown(n, why) for n in TITLES}}
    if scratch.parameters(m):
        filled, message = searched(lambda: scratch.check(m, S, build), "the calls with filled scratch parameters")
        if message:
            message = message.removeprefix(f"stopped by {Refused.__name__}: ")
            S["refused"]["scratch"] = message
            return {"direction": d, "refused": S["refused"], "notes": S["notes"], "constants": [*S["literals"].values()], "verdicts": {n: unknown(n, f"not audited: {message}") for n in TITLES}}
        S["notes"] += scratch.notes(m, filled)
    J = {"S": S, "m": m, "out": {}, "proofs": {}, "notes": list(S["notes"]), "seconds": Counter(), "peak": Counter()}
    memory = {"known": {}, "first": None} if memory is None else memory
    tell = memory.get("tell") or (lambda *_: None)
    apart = tempfile.mkdtemp(dir=build)              # part B builds files of the same names
    try:
        with clock.guard(), measured(J, "joining"):
            joining, facts, of_speeds = judge_join.direction(m, d, apart, known=memory["known"], first=memory["first"])
    except Exception as e:
        stop = {"verdict": "UNKNOWN", "reason": stop_text(e)[:300], "skipped inputs": 0}
        joining, facts, of_speeds = {c: stop for c in judge_join.CHECKS}, {}, None
    # Part B reads the pieces with the integers of the calls, which a wrong call gives other values than the mapping: their literals
    # are in S["literals"] too. What it reads after that, its controls included, has a list of its own (reading.read).
    literals = copy.deepcopy([*S["literals"].values()])
    memory["first"] = memory["first"] or of_speeds
    of_joining = {"seconds": round(J["seconds"].pop("joining"), 1), "peak_memory_mb": J["peak"].pop("joining")}
    J["tell"] = lambda name, r, out: tell(d, name, r, {"joining": judge_join.plain(joining), "verdicts": out})
    J["tell"]("joining", of_joining, {})
    S |= memory["known"].get("zeros", {}).get(d, {})
    S["matched"] = of_speeds[0]["(ii-d)"] if of_speeds else None    # the estimate that the notes on exact zeros compare with
    J["outside"] = "VERIFIED" in (joining["(ii-c)(2)"]["verdict"], joining["(ii-c)(2)"].get("without_the_block"))
    try:
        with clock.guard():
            S["sstar"] = textbook_sstar(S)           # it has its own time limits, so it is not inside `limited`
    except Exception as e:
        S["sstar"] = False, stop_text(e)
    J["L"], message = searched(lambda: H.lab(S, build), "laboratory")
    if message:
        J["notes"].append(f"no witness can be searched, the entry function was not compiled: {message}")
    elif J["L"]["note"]:
        J["notes"].append(J["L"]["note"])
    J["roles"], message = limited(LIMITS["property"], lambda: P.roles(S))
    if message:
        J["roles"] = [f"the arguments of the pieces could not be checked: {message}"]
    if J["L"]:
        seen = Counter()
        differ, message = searched(lambda: H.vacuum_roles(S, J["L"], build, seen))
        S["unchecked"] += [f"vacuum_test: that its arguments have the roles in the mapping was not checked: {message}"] * bool(message)
        J["roles"] = [*J["roles"], *(differ or H.wrong_roles(seen))]
    remarks = []
    if J["L"]:
        _, message = searched(lambda: speeds.floor_remarks(S, J["L"]["entry"], remarks))
        remarks += [f"whether the floors of the mapping act as floors was not checked{' further' if remarks else ''}: {message}"] * bool(message)
        if "zeros" not in S:                         # part B did not get to it
            limited(speeds.ZEROS, lambda: zeros.states(S), "search")
    joined = join_check(J)
    J["ordered"] = all_proved(prove(J, "H14", P.order))
    J["empty"], message = limited(LIMITS["property"], lambda: P.empty(S, J["ordered"]))
    J["empty"] = J["empty"] or {}
    if message:
        J["notes"].append(f"no path is shown to be empty: {message}")
    for step in (h_flux, h_speeds, h_changes, h_derivatives, v_all):
        step(J)
    if J["L"] and "border" in J["L"]:
        n, first = J["L"]["border"]["states"], J["L"]["border"]["first"]
        remarks.append(f"rounded constant at the border: at {n} states at the border of vacuum, or within about 2^-20 of it, the code takes the other "
                       f"route, and the sides of its test are closer than 2^-20 but not equal; not counted for H3 and V1; first state: {first['inputs']}, "
                       f"flux of the C: {', '.join(first['C'])}, expected: {', '.join(first['expected'])}")
    for name, piece in S["refused"].items():
        for n, r in J["out"].items():
            if name in NEEDS[n.split()[0]]:
                for x in (r, *r.get("paths", {}).values()):
                    x |= {"verdict": "UNKNOWN", "reason": f"not audited: {name}: {piece}"}
    for r in J["out"].values():
        for x in (r, *r.get("paths", {}).values()):
            x |= judge_join.of_reals(x)
    gates = [g for g in (J["L"]["gate"], J["L"].get("est gate")) if g] if J["L"] else []
    why = reasons(joining, joined, gates)
    blocked = [x for _, x in why]
    if J["roles"]:
        demote(J, f"the mapping and the code disagree: {J['roles'][0]}")
    if blocked:
        demote(J, f"the audit is blocked: {blocked[0]}")
    elif joining["(ii-a)"]["verdict"] != "TESTED":
        demote(J, f"the joining of the pieces was not checked: {joining['(ii-a)']['reason']}")
    elif facts.get("not checked in double"):
        demote(J, facts["not checked in double"])
    skipped = max([J["L"].get("skipped", 0), *(g.met for g in gates)] if J["L"] else [0])
    for r in J["out"].values():
        r["skipped_inputs"] = skipped
        if said := small_gas(r, memory["known"].get("thresholds", {}).get(d, [])):
            r["notes"] = [*r.get("notes", []), *said]
        if (said := constants.note(literals)) and r["verdict"] != "UNKNOWN":
            r["notes"] = [*r.get("notes", []), *said]
    kinds = {*judge_join.kinds(joining, facts.get("not checked in double")), *(k for k, _ in why)}
    return {"direction": d, "blocked": blocked, "blocked_kinds": [k for k, _ in why], "kinds": sorted(kinds), "joining": judge_join.plain(joining), "joining_run": of_joining, "joining_facts": judge_join.plain(facts),
            "gates": [g.report() for g in gates], "sstar": {"textbook": S["sstar"][0], "how": S["sstar"][1]}, "refused": S["refused"],
            "notes": J["notes"], "constants": literals, "remarks": remarks, "role_check": J["roles"], "wrong_route": J["L"].get("misrouted", {}) if J["L"] else {}, "roles_not_checked": S["unchecked"], "join_check": joined,
            "verdicts": {n: J["out"][n] for n in sorted(J["out"], key=place)}, "paths": listed(J, joined["hit"]),
            "path labels": {"paths": WHOLE, "hit": HIT, "joining": judge_join.w.CUT}}


THIN_GAS = "every kept witness has a "


def small_gas(row, constants):
    """What a FAULT says about the constants that the code compares rho or p with: PROPERTIES.md, rule 7. constants: of `wiring.thresholds`.
    The kept witnesses are a sample, so this names no cause."""
    if row["verdict"] != "FAULT":
        return []
    rows = [x for x in row.get("paths", {}).values() if x["verdict"] == "FAULT"] or [row]
    states = [x for r in rows for x in r.get("witnesses", [])]
    if not states or not all("WL" in x and "WR" in x for x in states):
        return []
    return [f"{THIN_GAS}{'p' if k else 'rho'} below {float(c):.9g}, a constant that the code compares it with. The kept witnesses are a sample: that "
            "the constant is the cause is TESTED only if the same states pass with the comparison set to 0"
            for k, c in constants if all(min(Q(x[side][k].split(" ")[0]) for side in ("WL", "WR")) < c for x in states)]


def reasons(joining, joined, gates):
    """Why the audit is blocked: (kind, text)."""
    out = judge_join.reasons(joining)
    if joined["differ"]:
        out.append((ieee.MISREAD, f"the reading and the compiled entry function differ at {joined['differ']} states; first state: {joined['first']}"
                   + (f"; then the comparison stopped: {joined['message']}" if joined.get("message") else "")))
    for g in gates:
        if g.blocked:
            out.append((g.blocked[0].get("kind", ieee.OTHER),
                        f"at {g.number_blocked} states our reading of {g.function} is not the C; first state: {gate.bare(g.blocked[0])}"))
    return out


def why_blocked(joining, joined, gates):
    return [text for _, text in reasons(joining, joined, gates)]


def demote(J, why):
    """No property is VERIFIED. What its proof gave is kept beside it."""
    for r in J["out"].values():
        for x in (r, *r.get("paths", {}).values()):
            if x["verdict"] == "VERIFIED":
                x |= {"verdict": "UNKNOWN", "without_the_block": "VERIFIED", "reason": why, "proof": x["reason"]}


def place(n):
    head = n.split()[0]
    return head[0], int(head[1:]), n


def unknown(name, why):
    return {"title": TITLES[name], "kind": "FAULT" if name in FAULTS else "FACT", "verdict": "UNKNOWN", "reason": why}


def join_check(J):
    """Rule 2 (ii), at position 0."""
    if not J["L"]:
        return {"compared": 0, "differ": 0, "first": None, "hit": {}}
    found, hits = [], {}                             # what differs before a stop still blocks, and what was hit counts
    r, message = searched(lambda: H.joined(J["S"], J["L"], found, hits))
    before = max(len(found), sum(x for k, x in hits.items() if isinstance(k, int)))
    hit, bad, n = r or (hits, found, len(found))     # "compared" is the count of a finished comparison: a stopped one has its own
    return {"compared": n, "differ": len(bad), "first": bad[0] if bad else None, "hit": hit,
            **({"message": message, "compared before the stop": before} if message else {})}


WHOLE = "entry with only the estimator left out"        # not the numbers of "not hit: entry path k": those are of wiring.CUT
HIT = "hit at position 0, separate comparison"          # not the hits of (ii-a), which has more states and positions


def listed(J, hit):
    """Every path of every piece, with its conditions. "path labels" says what the numbers and "hit" are."""
    S, out = J["S"], {}
    out["entry"] = {p["k"]: {"route": p["route"], "conditions": [c[3] for c in p["conds"]], "hit": hit.get(p["k"], 0),
                             **({"empty": J["empty"][p["k"]]} if p["k"] in J["empty"] else {})} for p in S["paths"]}
    for name, paths in S["pieces"].items():
        rows = out[name] = {}
        for k, p in enumerate(paths):
            rows[k] = {"conditions": [c[3] for c in p["conds"]]}
            if name == "estimator":
                rows[k]["hit"] = sum(hit.get(f"{n}.{k}", 0) for n in range(len(S["est"])))
    return out


def prove(J, name, f, *args, **kw):
    """The proof, once; a failure of the whole proof is a reason for every path."""
    if name not in J["proofs"]:
        with measured(J, name):
            r, message = limited(LIMITS["property"], lambda: f(J["S"], *args, **kw))
        J["proofs"][name] = Unproved(message) if message else r
    return J["proofs"][name]


class Unproved(dict):
    """The result of a proof that stopped as a whole: every path has the same reason."""
    def __init__(self, reason):
        super().__init__()
        self.reason = reason

    def get(self, k, default=None):
        return False, self.reason


def write(J, name, *args, **kw):
    """One entry of the output."""
    with measured(J, name):
        J["out"][name] = entry(J, name, *args, **kw)
    done(J, name)


def entry(J, name, paths, proof, hunt=None, args=(), kw=None, unmet=None, kinds=("any",), low=True, notes=None, kind=None):
    """Search, decide, and the second verdict where a declared floor acts (rule 7)."""
    S, L, kw = J["S"], J["L"], kw or {}
    kind = kind or ("FAULT" if name.split()[0] in FAULTS else "FACT")
    found, message, notes = {}, None, list(notes or [])
    if hunt and L:
        found, message = collect(hunt, S, L, *args, **kw)
        if message:
            notes.append(f"search for witnesses: {message}")
    elif hunt:
        notes.append("no search for witnesses")
    tested = H.tested(S, L, kinds) if hunt and L else {}
    if any(isinstance(k, str) for k in paths):
        tested = {}
        for kk in kinds if L else ():
            for r in L["pools"].get((kk, False), {"out": []})["out"]:
                tested[r["est"]] = tested.get(r["est"], 0) + 1
    rows = decide(kind, paths, proof, found, unmet, tested, J["empty"] if not any(isinstance(k, str) for k in paths) else {})
    verdict, reason = worst(witness.finite_first(rows))
    out = {"title": TITLES[name.split()[0]], "kind": kind, "verdict": verdict, "reason": reason, "paths": rows}
    if hunt and L and S["floors"] and low:
        below, message = collect(hunt, S, L, *args, **kw, low=True)
        region = "states with " + " or ".join(f"{n} < {float(x):g}" for n, x in S["floors"].items())
        if below:
            below = {k: below[k] for k in sorted(below, key=lambda k: witness.place(below[k].kept[0]))}    # as in `finite_first`
            k, x = next(iter(below.items()))
            out["with_floors"] = {"verdict": "REFUTED", "region": region, "path": k, **x.row(), "reason": OVERLOOKED}
            if len(below) > 1:
                out["with_floors"]["other paths"] = {j: y.row() for j, y in below.items() if j != k}
        else:
            out["with_floors"] = {"verdict": "UNKNOWN", "region": region, "reason": message or "tested, no witness"}
    if name in ("H13", "V3") and verdict == "UNKNOWN" and L:
        notes += [f"undefined in our reading, but it does not count: {x['reason']} (inputs {x['inputs']}, audited {x['audited']}, "
                  f"IEEE {x['IEEE']}, flags {x['flags']})" for x in L["gate"].undecided[:1]]
        if name == "H13" and (more := judge_join.not_in_floats({"m": J["m"], "gate": L["gate"]}, S)):
            out["reason"] += more
    if name.split()[0] in ("H12", "H13", "H15") and zeros.stopped(S):
        notes.append(zeros.stopped(S))
    if notes:
        out["notes"] = notes
    return out


def rests(J, *names):
    """None if all are VERIFIED, else the reason that a property resting on them is not."""
    bad = [n for n in names if J["out"][n]["verdict"] != "VERIFIED"]
    return f"it rests on {' and '.join(bad)}, which {'is' if len(bad) == 1 else 'are'} not verified" if bad else None


def passed(paths, why):
    return {k: (True, why) for k in paths}


def hllc(J):
    return [p["k"] for p in J["S"]["paths"] if p["route"] == "hllc"]


def smooth(J):
    """All paths: a state without vacuum may also be sent to the vacuum route (rule 10)."""
    return [p["k"] for p in J["S"]["paths"]]


def estimators(J, *proofs):
    keys = [k for p in proofs for k in p]
    return list(dict.fromkeys(keys)) or ["estimator"]


def one_side(J):
    """SL < uL and SR > uR: (ii-c)(2) of part B. H14, or SL <= uL - aL and SR >= uR + aR, is enough for it too."""
    return J["outside"] or J["ordered"] or all_proved(prove(J, "H8 (i)", P.order, False))


def h_speeds_equal(J):
    e = prove(J, "H8", P.h8_equal)
    write(J, "H8", estimators(J, e), e, H.h8, kinds=("equal",))


def h_flux(J):
    h_speeds_equal(J)
    h3 = prove(J, "H3", P.h3)
    write(J, "H3", smooth(J), h3, H.h3, kinds=SMOOTH)
    write(J, "H1", smooth(J), prove(J, "H1", P.h1), H.h1, kinds=SMOOTH)
    write(J, "H2", smooth(J), prove(J, "H2", P.h2), H.h2, unmet=rests(J, "H8"), kinds=("equal",))
    write(J, "H4", hllc(J), passed(hllc(J), "follows from H3"), H.h4, unmet=rests(J, "H3"))
    write(J, "H5", hllc(J), passed(hllc(J), "follows from H3: the exact fluxes meet at SL = 0, S* = 0, SR = 0"), H.h5,
          unmet=rests(J, "H3"))
    write(J, "H7", hllc(J), passed(hllc(J), "follows from H3, for the flux as a function of the states and the speeds"), H.h7,
          unmet=rests(J, "H3"), notes=[mirrors(J)])
    write(J, "H6", smooth(J), prove(J, "H6", P.h6), H.h6, kinds=("contact",),
          unmet=None if one_side(J) else "SL < u < SR at a contact is not shown for the code's speeds")
    inside = None if J["ordered"] else "that the code's speeds satisfy G (H14) is not shown"
    write(J, "H3 outside G", smooth(J), passed(smooth(J), "no state: the code's speeds satisfy G"), H.h3, kw={"inside": False},
          unmet=inside, kinds=SMOOTH, kind="FACT", low=False)
    write(J, "H5 estimate jumps", hllc(J), {k: (False, "the estimates may jump; no proof is tried") for k in hllc(J)}, H.h5,
          kw={"ties": False}, kind="FACT", low=False)


def mirrors(J):
    """The remark of H7: do the code's own estimates mirror?"""
    L, S = J["L"], J["S"]

    seen = Counter()

    def count():
        for r in list(H.pool(S, L, "any")):
            try:
                q = H.at(S, L, H.mirror(r["WR"]), H.mirror(r["WL"]))
            except H.Skip:
                continue
            if r["SL"] is not None and q["SL"] is not None:
                good = (r["SL"], r["SR"]) == (-q["SR"], -q["SL"])
                seen["states"] += 1
                seen["good"] += good
    message = searched(count)[1] if L else "nothing compiled"
    if message and not seen["states"]:
        return f"whether the code's own SL and SR mirror was not tested: {message}"
    return f"the code's own SL and SR mirror at {seen['good']} of {seen['states']} states (exact formulas)" + (
        f"; the count was stopped: {message}" if message else "")


def h_speeds(J):
    both, own = prove(J, "H14", P.order), prove(J, "H8 (i)", P.order, False)
    write(J, "H14", estimators(J, both), both, H.h14, kinds=("any", "equal"),
          unmet=None if J["S"]["sstar"][0] else f"S* is not shown to be the textbook S*: {J['S']['sstar'][1]}")
    write(J, "H8 (i)", estimators(J, own), own, H.h8_unequal, kind="FACT", low=False)
    keys = estimators(J, own)
    write(J, "H8 (ii)", keys, {k: (False, "whether the speeds bound the exact ones: only searched for a witness") for k in keys},
          H.h8_exact, kind="FACT", low=False)
    unmet = rests(J, "H3", "H14")
    for what, why in (("density", "SK - uK and SK - S* have one sign in G"),
                      ("energy", "|SK - uK| >= aK (H14 is proved by it) is enough for every S*")):
        write(J, f"H9 {what}", hllc(J), passed(hllc(J), why), H.h9, (what,), unmet=unmet, low=False)
    write(J, "H9 pressure", hllc(J), {k: (False, "may be negative: only searched for a witness") for k in hllc(J)}, H.h9,
          ("pressure",), low=False)
    needs = prove(J, "H13 estimator", P.est_needs, one_side(J))
    flux = prove(J, "H13", P.h13, J["ordered"], one_side(J))
    e = {f"estimator {k}": r for k, r in needs.items()} if needs else {"estimator": needs.get("estimator")}
    paths = smooth(J)
    proof = {**{k: flux.get(k, (False, "no proof")) for k in paths}, **e}
    write(J, "H13", [*paths, *e], proof, H.h13, kinds=SMOOTH)


def h_changes(J):
    """H12 and H15: the flux follows the change of the states and speeds, and the code's speeds follow it too."""
    S = J["S"]
    parts = [("s", P.scaling(S["g"])), ("shift", P.shift())]
    sides = None if one_side(J) else "that SL < uL and SR > uR hold for the code's speeds is not shown"
    for name, letter, change, hunt in (("H12", *parts[0], H.h12), ("H15", *parts[1], H.h15)):
        speeds = prove(J, f"{name} speeds", P.unchanged, change[0], change[1], change[3])
        flux = prove(J, name, P.follows, *change)
        unmet = sides if all_proved(speeds) else next((r for ok, r in speeds.values() if not ok), None) or (
            speeds.reason if isinstance(speeds, Unproved) else "the estimator was not read")
        write(J, name, smooth(J), flux, hunt, unmet=unmet)


def h_derivatives(J):
    r = prove(J, "H10", P.continuous)
    good = r if isinstance(r, tuple) else (False, r.reason)
    unmet = rests(J, "H2", "H3", "H8") or (None if good[0] else f"continuity of SL and SR at equal states: {good[1]}")
    write(J, "H10", hllc(J), passed(hllc(J), f"follows from H2, H3 and H8; {good[1]}"), H.h10, unmet=unmet,
          kinds=("smooth",), low=False)
    write(J, "H11", hllc(J), passed(hllc(J), "follows from H1"), H.h11, unmet=rests(J, "H1"), kinds=("smooth",), low=False)


def v_all(J):
    S, L, paths = J["S"], J["L"], smooth(J)
    write(J, "V1", paths, prove(J, "V1", P.v1), H.v1, kinds=("vacuum",))
    vacuum = [p["k"] for p in S["paths"] if p["route"] == "vacuum"]
    if "vacuum_solution" in J["m"]["pieces"] or vacuum:
        write(J, "V2", vacuum, passed(vacuum, "follows from V1"), H.v2, unmet=rests(J, "V1"), kinds=("vacuum",))
        write(J, "V3", paths, prove(J, "V3", P.v3), H.v3, kinds=("vacuum",))
    else:
        for n in ("V2", "V3"):
            J["out"][n] = {**unknown(n, "the code has no vacuum solution (V1 judges what it does instead)"),
                           "verdict": "not applicable"}
            done(J, n)
    write(J, "V5", paths, prove(J, "V5", P.v5), H.v5, kinds=("any", "vacuum"))
    with measured(J, "V4"):
        r = {}
        message = searched(lambda: H.v4(S, L, r))[1] if L else "nothing compiled"
    J["out"]["V4"] = {**unknown("V4", message or "no pair of states across the border was found")}
    if r:
        J["out"]["V4"] |= {"verdict": "FACT", "witness": r,
                           "reason": f"the flux jumps by {r['jump_over_size']:.3g} of the size of the fluxes (largest one found)"
                                     + (f"; the search was stopped: {message}" if message else "")}
    done(J, "V4")
    with measured(J, "V1 rho = 0"):
        seen = []
        message = searched(lambda: H.v1_empty(S, L, seen))[1] if L else "nothing compiled"
    J["out"]["V1 rho = 0"] = {**unknown("V1", message or "no such state could be used"), "kind": "FACT"}
    if seen and seen[-1][0]:
        n, bad, first = seen[-1]
        J["out"]["V1 rho = 0"] |= {"verdict": "FACT" if bad else "UNKNOWN", "witness": first, "reason": (
            f"with rho = 0 on one or both sides the flux is not the exact one at {bad} of {n} states" if bad
            else f"tested at {n} states with rho = 0 on one or both sides, no witness")
            + (f"; the search was stopped: {message}" if message else "")}
    done(J, "V1 rho = 0")


# ---------------------------------------------------------------- the whole

def judge(path, progress=None):
    """The record that is written. Raises mapping.BadMapping for a wrong mapping. progress: gets the record so far after each step;
    it is not complete, has no key "directions", and its verdicts are provisional."""
    runs.need_python_integers()
    with clock.watched():
        return {**judged(path, progress or (lambda record: None)), "complete": True}


def judged(path, progress):
    began = time.monotonic(), time.process_time()
    record = {"judge_commit": commit(), "mapping": Path(path).name, "limits_in_seconds": LIMITS, "limits_count": clock.MEANING, "memory_limits": clock.limits(),
              "compiler": wiring.gcc_version(), "run": runs.facts(), "order of the proofs": []}
    try:
        m = mapping.load(path)
    except Refused as e:
        return {**record, "not_audited": str(e), "directions": [{"direction": None, "verdicts": {
            n: unknown(n, f"not audited: {e}") for n in TITLES}}]}
    record |= {"sha256": m["sha256"], "flags": wiring.audited_flags(m), "build": m["build"] if m["build"] is not None else
               "not in the mapping: the audited flags are those of the reader and `cflags`", "notes": list(m["notes"]), "directions": []}
    everything, ended = m["directions"] or [None], record["directions"]

    def so_far(d=None, now=None):
        """now: what direction d has until now."""
        rest = [f"direction {x}" for x in everything[len(ended) + (now is not None):]]
        here = [f"direction {d}: {n}" for n in [*(n for n in TITLES if n not in now["verdicts"]), "what can still withdraw a verdict"]] if now else []
        head = {k: v for k, v in record.items() if k != "directions"}
        progress({**head, "complete": False, "open": here + rest, "finished directions": records.provisional(ended),
                  "in progress": {"direction": d, **records.provisional(now)} if now else None})

    def tell(d, name, r, now):
        print(f"direction {d}, {name}: {r['seconds']} s, peak {r['peak_memory_mb']} MB", file=sys.stderr, flush=True)
        record["order of the proofs"].append(f"direction {d}: {name}")
        so_far(d, now)

    memory, peaks = {"known": {}, "first": None, "tell": tell}, []
    so_far()
    for d in everything:
        t = time.monotonic(), time.process_time()
        clock.mark()
        clock.MEMORY.most = 0
        with tempfile.TemporaryDirectory() as build:
            try:
                r = judge_direction(m, d, build, memory)
            except (MemoryError, clock.Full) as e:       # outside every step that has a limit of its own
                why = clock.stopped(e)
                r = {"direction": d, "refused": {}, "notes": [f"the direction was stopped: {why}"],
                     "verdicts": {n: unknown(n, why) for n in TITLES}}
        clock.peak()
        peaks.append(clock.MEMORY.most)
        ended.append({**r, **took(*t), "peak_memory_mb": peaks[-1]})
        so_far()
    return {**record, "paths in all": runs.paths(ended), **took(*began), "peak_memory_mb": max(peaks)}


def took(t, cpu):
    """Seconds of clock time, and CPU seconds of this process, since a moment."""
    return {"seconds": round(time.monotonic() - t, 1), "cpu_seconds": round(time.process_time() - cpu, 1)}


def git(*args):
    return subprocess.run(["git", "-C", str(HERE), *args], capture_output=True, text=True).stdout.strip()


def commit():
    """The commit of the judge, and whether its files were changed since."""
    changed = git("status", "--porcelain", "--untracked-files=no", "--", str(HERE.parent))
    return git("rev-parse", "HEAD") + (" with changes" if changed else "")


def cut(reason, n):
    """The first n characters. What rounding can hide is printed always, also when it is said after them."""
    return reason[:n] + (f" ...; {OVERLOOKED}" if OVERLOOKED in reason and OVERLOOKED not in reason[:n] else "")


def kept(rows, most=6):
    """[one line with the number of witnesses], or []. rows: {path: row}."""
    some = [f"{witness.how_many(x)}, path {k}" for k, x in rows.items() if "witnesses" in x]
    return ["witnesses: " + "; ".join(some[:most]) + (f"; and on {len(some) - most} more paths" if len(some) > most else "")] if some else []


def summary(record):
    records.check(record)
    lines = [f"{record['mapping']}  gcc: {record['compiler']}"]
    lines += [f"not audited: {record['not_audited']}"] if "not_audited" in record else [f"audited flags: {' '.join(record['flags'])}",
                                                                                        f"build in the mapping: {record['build']}"]
    lines += [f"time limits: {record['limits_in_seconds']}, in {record['limits_count']}"] if "limits_count" in record else []
    lines += [f"memory limits: {record['memory_limits']}, peak {record.get('peak_memory_mb')} MB"] if "memory_limits" in record else []
    lines += runs.shown(record)
    lines += [f"note: {n}" for n in record.get("notes", [])]
    for r in record["directions"]:
        lines.append(f"direction {r['direction']}" + (f", {r['seconds']} s, {r.get('cpu_seconds')} CPU s" if "seconds" in r else ""))
        lines += [f"  THE AUDIT IS BLOCKED ({k}): {x[:1000]}" for k, x in zip(r.get("blocked_kinds", []), r.get("blocked", []))]
        for g in r.get("gates", []):
            lines += [f"  build {g['function']}, {k}: {v}" for k, v in g["commands"].items()]
            lines += [f"  {g['function']}: constants that are 0 or inf once compiled: {g['constants lost in compilation']}"] * bool(g["constants lost in compilation"])
            if "not checked" in g:
                lines.append(f"  {g['function']}: NOT COMPARED WITH THE C: {g['not checked']}")
            lines.append(f"  {g['function']}: {g['states']} states compared, our reading meets inf or NaN at {g['states where our reading meets inf or NaN']}, "
                         f"{g['states that do not count']} do not count")
        lines += [f"  {x}" for x in judge_join.shown_double(r.get("joining_facts", {}))]
        lines += [f"  {x}" for x in r.get("role_check", []) + r.get("roles_not_checked", [])]
        lines += [f"  {x}" for x in constants.shown(r.get("constants", []))]
        lines += [f"  REMARK: {x}" for x in r.get("remarks", [])]
        lines += [f"  {x}" for x in r.get("notes", []) if x.startswith(("scratch of ", reading.ASSUMED))]
        for n, x in r.get("joining", {}).items():
            lines.append(f"  {n:18} {x['verdict']:9} [{x['skipped inputs']} skipped] {cut(x['reason'], 300)}")
            lines += [f"  {'':18} paths of {y}" for y in judge_join.w.ran(x)]
            lines += [f"  {'':18} witnesses: {witness.how_many(x)}"] if "witnesses" in x else []
        for n, x in r["verdicts"].items():
            was = f" (without the block: {x['without_the_block']})" if "without_the_block" in x else ""
            lines.append(f"  {n:18} {x['kind']:5} {x['verdict']:9} [{x.get('skipped_inputs', 0)} skipped]{was} {cut(x['reason'], 150)}")
            lines += [f"  {'':18} {'':5} {y[:600]}" for y in x.get("notes", []) if y.startswith(("undefined in our reading", THIN_GAS))]
            lines += [f"  {'':18} {'':5} {y}" for y in kept(x.get("paths", {}))]
            if "with_floors" in x:
                lines.append(f"  {'':18} {'':5} {x['with_floors']['verdict']} where a floor acts ({x['with_floors']['region']})"
                             + (f"; {OVERLOOKED}" if x['with_floors']['verdict'] == "REFUTED" else ""))
                floored = x["with_floors"]
                lines += [f"  {'':18} {'':5} {y}" for y in kept({floored.get("path"): floored, **floored.get("other paths", {})})]
    return "\n".join(lines)


def main(args):
    if not 1 <= len(args) <= 2:
        sys.exit(__doc__.split("\n\n")[1])
    out = Path(args[1] if len(args) == 2 else Path(args[0]).with_suffix(".verdicts.json").name)
    record = judge(args[0], lambda x: records.write(out, x))
    records.write(out, record)
    print(summary(record))
    print(f"written to {out}")


if __name__ == "__main__":
    clock.cap()
    try:
        main(sys.argv[1:])
    except runs.WrongIntegers as e:
        sys.exit(str(e))
    except mapping.BadMapping as e:
        sys.exit(f"the mapping is wrong: {e}")
