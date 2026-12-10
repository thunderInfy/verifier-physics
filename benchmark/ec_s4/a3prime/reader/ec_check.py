"""Identity check, witness search, limits and certificates for one stage 4 key (prereg EC s4, M2, M6, N2, N5, N6).

check_key(files, path, system, line=..., name=..., reading='PRIMARY'|'S') returns a result dict:
  {"verdict", "reason", "tags", "certificate", "sha256", "recheck", "timing"}
The certificate is canonical JSON (sorted keys, no whitespace, no timing) and its sha256 is over exactly those bytes.

M2 per direction (each integer orientation 1..d, or the symbolic normal n = (n1..nd), not unit):
  (i)  consistency: the method read with the R inputs bound to the L inputs (N2: R atoms set to L before reading,
       so the helper extension point applies), minus the physical flux f_n(u_L), every component;
  (ii) Tadmor: sum_k (v_R - v_L)_k F_k - (psi_n(u_R) - psi_n(u_L)), against the M3 pair.
  symmetry F(uL, uR) - F(uR, uL): computed and reported only.
Verdicts (M6): VERIFIED iff every (i) and (ii) residual has the zero numerator, and the independent re-check
(ec_recheck) confirms it from the certificate; REFUTED iff a candidate point of N5 gives a residual enclosure that
excludes 0, re-checked by ec_recheck; UNKNOWN otherwise (refusal reason in R0 order, 'time', 'non-identity, no
witness'). A verdict whose re-check fails is reported as verdict "UNKNOWN" with reason "re-check failed" and the
reader's claim kept in the certificate's "reader_verdict": it is never shipped as VERIFIED/REFUTED.
"""
from __future__ import annotations

import hashlib
import json
import random
import time
from fractions import Fraction

import ec_interval as I
import ec_pm as PM
from ec_poly import set_deadline, Deadline
from ec_reader import Source, KeyReader, Stop, Reason, R0_ORDER, SYSTEMS, rank_of

R_PARSE = rank_of("unparsed", "parse")

LIMIT_SECONDS = 600            # N6, per key per check
SEED = 20261210
N_POINTS = 64
GAMMAS = (Fraction(7, 5), Fraction(5, 3))

CONTINUITY_SENTENCE = (
    "(ii) holds as a formal identity on the open dense set where helper denominators are nonzero; both sides are "
    "continuous on the domain under N4, so it holds on the whole domain.")
HELPER_SENTENCE = (
    '"VERIFIED [helper:math]" means the formula the code encodes is EC. It does not mean the floating-point code '
    "conserves entropy exactly.")
LIT_SENTENCE = ("VERIFIED with [lit:text] means the formula the text encodes is EC, not that the float64 code is.")
# A3' (draft): every acceptance of a package method of a math name is listed in static.package_math
PM_SENTENCE = ("[overload:package-math]: package methods of math names were read and each method a number can "
               "select was shown to compute the math function on the domain where the reading evaluates it "
               "(A3'); static.package_math lists each method (file:line) and the argument used.")


# ------------------------------------------------------------------------------------------------ M3 pairs

def physical_flux(A, kind, st, n):
    """f_n(u) in the reader's algebra; n is a list of Sc (symbolic or unit)."""
    if kind == "euler":
        rho, w, p = st["rho"], st["w"], st["p"]
        wn = _dot(A, w, n)
        ke = _dot(A, w, w)
        E = A.add(A.div(p, A.atom("G"), "pair"), A.mul(A.const(Fraction(1, 2)), A.mul(rho, ke)))
        return ([A.mul(rho, wn)] + [A.add(A.mul(A.mul(rho, wi), wn), A.mul(p, ni)) for wi, ni in zip(w, n)]
                + [A.mul(A.add(E, p), wn)])
    if kind == "swe":
        h, w = st["h"], st["w"]
        wn = _dot(A, w, n)
        half_g_h2 = A.mul(A.const(Fraction(1, 2)), A.mul(A.atom("g"), A.mul(h, h)))
        return [A.mul(h, wn)] + [A.add(A.mul(A.mul(h, wi), wn), A.mul(half_g_h2, ni)) for wi, ni in zip(w, n)]
    if kind == "burgers":
        u = st["u"]
        return [A.mul(n[0], A.mul(A.const(Fraction(1, 2)), A.mul(u, u)))]
    if kind == "advection":
        u = st["u"]
        return [A.mul(n[0], A.mul(A.atom("a"), u))]
    raise ValueError(kind)


def entropy_vars(A, kind, st):
    if kind == "euler":
        rho, w, p = st["rho"], st["w"], st["p"]
        gamma = A.gamma()
        s = A.sub(A.ln(p, "pair"), A.mul(gamma, A.ln(rho, "pair")))
        ke = _dot(A, w, w)
        v1 = A.sub(A.div(A.sub(gamma, s), A.atom("G"), "pair"),
                   A.div(A.mul(rho, ke), A.mul(A.const(2), p), "pair"))
        return [v1] + [A.div(A.mul(rho, wi), p, "pair") for wi in w] + [A.neg(A.div(rho, p, "pair"))]
    if kind == "swe":
        h, w = st["h"], st["w"]
        return [A.sub(A.mul(A.atom("g"), h), A.mul(A.const(Fraction(1, 2)), _dot(A, w, w)))] + list(w)
    return [st["u"]]


def potential(A, kind, st, n):
    if kind == "euler":
        return A.mul(st["rho"], _dot(A, st["w"], n))
    if kind == "swe":
        h = st["h"]
        return A.mul(A.mul(A.const(Fraction(1, 2)), A.mul(A.atom("g"), A.mul(h, h))), _dot(A, st["w"], n))
    if kind == "burgers":
        u = st["u"]
        return A.mul(n[0], A.mul(A.const(Fraction(1, 6)), A.mul(u, A.mul(u, u))))
    if kind == "advection":
        u = st["u"]
        return A.mul(n[0], A.mul(A.atom("a"), A.mul(A.const(Fraction(1, 2)), A.mul(u, u))))
    raise ValueError(kind)


def _dot(A, x, y):
    r = None
    for a, b in zip(x, y):
        t = A.mul(a, b)
        r = t if r is None else A.add(r, t)
    return r


# ------------------------------------------------------------------------------------------------ candidates (N5)

def candidate_points(kind, d, normal: bool, seed=SEED, n=N_POINTS):
    """The N5 candidates, in the order drawn (READER_RULES W1): one random.Random(seed) per key; per point, side L
    then R, each: positive state variables (rho then p; h), then velocities w1..wd (Burgers / advection: u, drawn
    like a velocity); then, for a normal-direction key only, n1..nd, redrawn as a block while all are zero."""
    rng = random.Random(seed)
    pts = []
    for _ in range(n):
        pt = {}
        for side in ("L", "R"):
            if kind == "euler":
                pt[f"rho_{side}"] = Fraction(rng.randint(1, 32), 8)
                pt[f"p_{side}"] = Fraction(rng.randint(1, 32), 8)
            elif kind == "swe":
                pt[f"h_{side}"] = Fraction(rng.randint(1, 32), 8)
            if kind in ("euler", "swe"):
                for i in range(1, d + 1):
                    pt[f"w{i}_{side}"] = Fraction(rng.randint(-16, 16), 8)
            else:
                pt[f"u_{side}"] = Fraction(rng.randint(-16, 16), 8)
        if normal:
            while True:
                ns = [Fraction(rng.randint(-16, 16), 8) for _ in range(d)]
                if any(ns):
                    break
            for i, v in enumerate(ns, 1):
                pt[f"n{i}"] = v
        pts.append(pt)
    return pts


def all_candidates(kind, d, normal):
    pts = candidate_points(kind, d, normal)
    out = []
    for pas, gamma in enumerate(GAMMAS, 1):
        for i, pt in enumerate(pts, 1):
            q = dict(pt)
            q["G"] = gamma - 1
            q["g"] = Fraction(1)
            q["a"] = Fraction(1)
            out.append((pas, i, gamma, q))
    return out


# ------------------------------------------------------------------------------------------------ certificate

def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def sha256(obj) -> str:
    return hashlib.sha256(canonical(obj)).hexdigest()


def _dedupe(seq, key):
    out, seen = [], set()
    for x in seq:
        k = key(x)
        if k not in seen:
            seen.add(k)
            out.append(x)
    return out


def check_key(files: dict, path: str, system: str, line=None, name=None, reading="PRIMARY",
              limit=LIMIT_SECONDS, direction=None, key_id=None, recheck=True):
    kind, d = SYSTEMS[system]
    timing = {}
    cert = {
        "schema": "ec_s4_reader_certificate/1",
        "key": {"id": key_id, "file": path, "line": line, "name": name, "system": system},
        "reading": reading,
        "r0_order": [f"{r}: {c}" + (f" ({s})" if s else "") for r, c, s in R0_ORDER],
        "atoms": {
            "state": "rho_S, w<i>_S, p_S (Euler); h_S, w<i>_S (shallow water); u_S (Burgers, advection); S in L, R",
            "parameters": "G = gamma - 1 > 0 (gamma = G + 1, READER_RULES P1), g > 0, a",
            "normal": "n1..nd symbolic, not unit (M2)",
            "logs": "lam(x) = ln x for positive atoms; lam(gamma); lam[c] = ln c, one atom per rational c != 1",
            "roots": "positive atoms carry half-integer exponents (x^(1/2)^2 = x); c[q]^(1/2) = sqrt(q)",
        },
        "continuity_sentence": CONTINUITY_SENTENCE,
    }
    src = Source(files)
    if path in src.errors:
        return _finish(cert, "UNKNOWN", Reason(R_PARSE, "unparsed", f"file: {src.errors[path]}", path), [], timing,
                       recheck)
    fd = src.find_key(path, line, name, direction)
    if fd is None:
        return _finish(cert, "UNKNOWN", Reason(R_PARSE, "unparsed", "key method not found uniquely", path), [], timing,
                       recheck)
    cert["key"]["method"] = {"name": fd.name, "loc": fd.loc,
                             "params": [[p.name, p.type_text] for p in fd.params]}
    kr = KeyReader(src, fd, system, reading)
    t0 = time.monotonic()
    set_deadline(t0 + limit)
    readings, residuals, symmetry = [], [], []
    stop_msg = None
    try:
        st = kr.run_static()
        dkind = kr.direction_kind()
        cert["direction"] = dkind
        if not st.reasons:
            if dkind is None:
                kr.sink("unparsed", "direction argument is neither Integer nor AbstractVector", fd.loc)
                raise Stop("direction")
            A = kr.alg
            dirs = list(range(1, d + 1)) if dkind == "orientation" else ["n"]
            for dr in dirs:
                if dr == "n":
                    nvec = kr.normal()
                    darg = nvec
                else:
                    nvec = [A.const(1 if i == dr else 0) for i in range(1, d + 1)]
                    darg = dr
                stL, stR = kr.state("L"), kr.state("R")
                uL, uR = kr.conserved(stL), kr.conserved(stR)
                inputs_c = {"u_ll": [x.node for x in uL], "u_rr": [x.node for x in uL],
                            "normal": [x.node for x in nvec] if dr == "n" else None}
                F = kr.evaluate(uL, uL, darg)
                f = kr.alg and physical_flux(A, kind, stL, nvec)
                if len(F) != len(f):
                    kr.sink("unparsed", f"flux has {len(F)} components, the system {len(f)}", fd.loc)
                    raise Stop("length")
                readings.append({"check": "consistency", "direction": dr, "inputs": inputs_c,
                                 "outputs": [x.node for x in F]})
                for k, (a, b) in enumerate(zip(F, f)):
                    r = A.sub(a, b)
                    residuals.append({"check": "consistency", "direction": dr, "component": k + 1,
                                      "zero": r.rf.is_zero(), "node": r.node})
                F2 = kr.evaluate(uL, uR, darg)
                inputs_t = {"u_ll": [x.node for x in uL], "u_rr": [x.node for x in uR],
                            "normal": inputs_c["normal"]}
                readings.append({"check": "tadmor", "direction": dr, "inputs": inputs_t,
                                 "outputs": [x.node for x in F2]})
                vL, vR = entropy_vars(A, kind, stL), entropy_vars(A, kind, stR)
                acc = None
                for a, b, Fk in zip(vL, vR, F2):
                    t = A.mul(A.sub(b, a), Fk)
                    acc = t if acc is None else A.add(acc, t)
                r = A.sub(acc, A.sub(potential(A, kind, stR, nvec), potential(A, kind, stL, nvec)))
                residuals.append({"check": "tadmor", "direction": dr, "component": None,
                                  "zero": r.rf.is_zero(), "node": r.node})
                F3 = kr.evaluate(uR, uL, darg)
                symmetry.append({"direction": dr, "symmetric": all(A.sub(a, b).rf.is_zero()
                                                                   for a, b in zip(F2, F3))})
    except Stop as e:
        stop_msg = str(e)
    except Deadline:
        set_deadline(None)
        timing["identity_s"] = round(time.monotonic() - t0, 3)
        cert["static"] = _static_json(kr)
        return _finish(cert, "UNKNOWN", Reason(0, "time", "identity check", fd.loc), [], timing, recheck)
    finally:
        set_deadline(None)
    timing["identity_s"] = round(time.monotonic() - t0, 3)
    cert["static"] = _static_json(kr)
    # A3'-2: the package preference settings the reading assumed (the package defaults), stated once
    settings = []
    for p in (kr.static.preferences if kr.static else []):
        for s in p["settings"]:
            s = {"setting": s["setting"], "value": s["value"], "constant": s["constant"], "where": s["where"]}
            if s not in settings:
                settings.append(s)
    cert["preference_settings"] = settings
    # C2: what the reading assumed (M5 series read as the exact helper, M2 intrinsics, preference defaults); the
    # counted verdict text (tripwire_a3.combine) carries these lines
    cert["scope_assumptions"] = PM.scope_lines(kr.static.package_math if kr.static else [], settings)
    reasons = kr.reasons()
    if stop_msg is not None and not reasons:
        reasons = [Reason(rank_of("unparsed"), "unparsed", stop_msg, fd.loc)]
    cert["reasons_all"] = [r.as_json() for r in reasons]
    tags = sorted(set(kr.static.file_tags if kr.static else []))
    if kr.static is not None and kr.static.package_math:
        tags = sorted(set(tags) | {"overload:package-math"})          # A3'-1
    if kr.ev is not None:
        tags = sorted(set(tags) | kr.ev.tags | ({"helper:math"} if kr.alg.helpers_used else set()))
        lits = _dedupe(kr.ev.literals, lambda r: (r["text"], r["loc"]))
        cert["literals"] = lits
        cert["literal_counts"] = {"read": len(lits), "inexact_binary": sum(r["inexact_binary"] for r in lits),
                                  "float32": sum(r["kind"] == "float32" for r in lits)}
        cert["inlined"] = [{"name": n, "loc": l} for n, l in kr.ev.inlined]
        if any(r["inexact_binary"] for r in lits):
            tags = sorted(set(tags) | {"lit:text"})
    cert["tags"] = tags
    if reasons:
        return _finish(cert, "UNKNOWN", reasons[0], [], timing, recheck)
    cert["trace"] = kr.trace.nodes
    cert["readings"] = readings
    cert["residuals"] = [{k: v for k, v in r.items()} for r in residuals]
    cert["symmetry"] = symmetry
    if all(r["zero"] for r in residuals):
        cert["helper_sentence"] = HELPER_SENTENCE if "helper:math" in tags else None
        cert["lit_sentence"] = LIT_SENTENCE if "lit:text" in tags else None
        cert["pm_sentence"] = PM_SENTENCE if "overload:package-math" in tags else None
        return _finish(cert, "VERIFIED", None, [], timing, recheck)
    # W7: a system parameter the reading never takes from the equations may be fixed by the source (N1: "symbolic
    # unless the method's signature or body fixes a value"; N5: "a parameter fixed by the source keeps its value"),
    # at a value the reader does not determine; a witness at gamma = 7/5 or 5/3 (g = 1, a = 1) would then test a
    # different statement. No witness is searched.
    needed = {"euler": "gamma", "swe": "g", "advection": "a"}.get(kind)
    cert["parameters_read"] = sorted(kr.ev.params_read)
    if needed is not None and needed not in kr.ev.params_read:
        cert["witness"] = None
        return _finish(cert, "UNKNOWN", Reason(0, "non-identity, no witness",
                                               f"{needed} is never read from the equations (W7)", fd.loc),
                       [], timing, recheck)
    # witness search (N5)
    t1 = time.monotonic()
    set_deadline(t1 + limit)
    try:
        nonzero = [r for r in residuals if not r["zero"]]
        w = None
        for pas, i, gamma, pt in all_candidates(kind, d, cert["direction"] == "normal"):
            vals = I.eval_trace(kr.trace.nodes, pt, [r["node"] for r in nonzero])
            for r, iv in zip(nonzero, vals):
                if iv is not None and not iv.contains_zero():
                    w = {"pass": pas, "index": i, "gamma": str(gamma),
                         "point": {k: str(v) for k, v in sorted(pt.items())},
                         "residual": {"check": r["check"], "direction": r["direction"],
                                      "component": r["component"]},
                         "enclosure": [str(iv.lo), str(iv.hi)]}
                    break
            if w:
                break
    except Deadline:
        set_deadline(None)
        timing["witness_s"] = round(time.monotonic() - t1, 3)
        return _finish(cert, "UNKNOWN", Reason(0, "time", "witness search", fd.loc), [], timing, recheck)
    finally:
        set_deadline(None)
    timing["witness_s"] = round(time.monotonic() - t1, 3)
    cert["witness"] = w
    if w is None:
        return _finish(cert, "UNKNOWN", Reason(0, "non-identity, no witness", "", fd.loc), [], timing, recheck)
    return _finish(cert, "REFUTED", None, [], timing, recheck)


def _static_json(kr):
    st = kr.static
    if st is None:
        return None
    return {
        "macros": st.macros,
        "annotations_counted": dict(sorted(st.annotations.items())),
        "helpers": [st.helpers[k] for k in sorted(st.helpers)],
        "reachable": [{"name": f.name, "loc": f.loc} for f in st.reachable],
        "constructors": {k: v.loc for k, v in sorted(st.ctor.items())},
        "file_tags": st.file_tags,
        "files_read": st.files_read,
        "operator_overloads": st.overloads,      # R0.6
        "package_math": st.package_math,         # A3'-1, -3: accepted judgments
        "package_math_refused": st.package_math_refused,   # A3'-1, -3: judgments that did not accept
        "preferences": st.preferences,           # A3'-2: `@static if` blocks in read files, settings used
        "preference_dead": st.preference_dead,   # A3'-2: definitions in branches not selected
        "overloads_unused": [{"name": n, "loc": l, "judgment": j.detail}
                             for (n, l), j in sorted(kr.scanner.pending_unused.items())],
    }


def _finish(cert, verdict, reason, _unused, timing, recheck, limit=LIMIT_SECONDS):
    cert["reader_verdict"] = verdict
    cert["reason"] = None if reason is None else (reason.text() if reason.code != "time" else "time")
    cert["reason_code"] = None if reason is None else reason.code
    cert.setdefault("tags", [])
    h = sha256(cert)
    out = {"verdict": verdict, "reason": cert["reason"], "tags": cert["tags"], "certificate": cert, "sha256": h,
           "timing": timing, "recheck": None}
    if verdict in ("VERIFIED", "REFUTED") and recheck:
        import ec_recheck
        t = time.monotonic()
        try:
            rc = ec_recheck.recheck(json.loads(canonical(cert)), limit=limit)
        except Exception as e:      # a crash of the re-check is a failed re-check
            rc = {"ok": False, "why": f"re-check raised {type(e).__name__}: {e}"}
        timing["recheck_s"] = round(time.monotonic() - t, 3)
        out["recheck"] = rc
        if not rc.get("ok"):
            out["verdict"] = "UNKNOWN"
            out["reason"] = "time" if rc.get("why") == "time" else "re-check failed"
    return out
