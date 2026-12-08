"""Round 7: OUT OF DOMAIN, no injectable right-hand side; the two-writer rule of PREREG_R7.md item 2(a).

Inputs: the outputs of the writer sessions (benchmark/claims_r7/writer_rhs/BRIEF.md, schema OUTPUT_SCHEMA.json),
two per method, and the list of repository paths the sessions were given (writer_rhs/inputs.json). Output: per
claim, the decision, both sessions' call paths, and the reason when the claim is kept.

THE RULE. A method's claims move to OUT OF DOMAIN (no injectable right-hand side) iff ALL of:
  1. there are exactly two session outputs for the method, and both are well formed (`validate`: schema, method,
     answer, evidence either way, and the call paths when the answer is the fixed reason);
  2. both answers are exactly the fixed reason FIXED_REASON = "no injectable right-hand side";
  3. both stage operators are the SAME STAGE OPERATOR (`same_operator`).
Anything else keeps every claim of the method NOT REACHED: a missing output, a malformed one, an injection point
or an 'undetermined' answer from either session, or two different stage operators. There is no partial move and no tie-break.

SAME STAGE OPERATOR, mechanically. Each session gives the stage operator as {path, line, line_end, function}.
  * PATH: separators to '/', normalised (posixpath.normpath), then mapped to a path of the inputs: the longest
    trailing part of the given path that equals an input path (so '/work/x/repo/src/a/b.jl' -> 'src/a/b.jl'); failing
    that, the one input path that ends with '/' + the given path (so 'a/b.jl' -> 'src/a/b.jl' if no other input path
    ends that way). A path that maps to no input path, or to several, is unresolved: the output is malformed.
  * FUNCTION: the text before the first '(' , stripped, last dotted component ('XCALibre.Solvers.f!(::T)' -> 'f!').
  * SPAN: (line, line_end), with line_end = line when it is null.
  Two operators are the same iff their paths map to the same input path AND (their functions are equal and
  non-empty, OR their spans are equal). Known weakness: in a language with multiple dispatch one function name can
  have several methods in one file; equal names count as the same operator even if the sessions meant different
  methods of it. The step paths are recorded and reported but not compared (item 2(a) asks for the operator only).
"""
from __future__ import annotations

import json
import os
import posixpath

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WRITER_DIR = os.path.join(HERE, "writer_rhs")
INPUTS = os.path.join(WRITER_DIR, "inputs.json")
BASELINE = os.path.join(ROOT, "benchmark", "claims_r6", "REACH_BASELINE.json")

OUTPUT_SCHEMA = "claims_r7/writer_rhs v1"
FIXED_REASON = "no injectable right-hand side"
INJECTION_FOUND = "injection point"
UNDETERMINED = "undetermined"
ANSWERS = (INJECTION_FOUND, FIXED_REASON, UNDETERMINED)
REQUIRED = ("schema", "method", "answer", "injection_point", "step", "stage_operator", "evidence", "notes")
MOVED = "OUT OF DOMAIN: no injectable right-hand side"
KEPT = "NOT REACHED"
SESSIONS = ("a", "b")
CANDIDATE_CAUSE = "NOT REACHED (resolution), reason other than member not named"


# ---------------------------------------------------------------- normalisation

def norm_path(path, known) -> str | None:
    """The input path a session's path names (see the module docstring), or None."""
    if not isinstance(path, str) or not path.strip():
        return None
    p = posixpath.normpath(path.strip().replace("\\", "/")).lstrip("/")
    parts = p.split("/")
    known = set(known)
    for k in range(len(parts)):
        if "/".join(parts[k:]) in known:
            return "/".join(parts[k:])
    ends = [q for q in known if q.endswith("/" + p)]
    return ends[0] if len(ends) == 1 else None


def norm_function(name) -> str:
    if not isinstance(name, str):
        return ""
    return name.split("(")[0].strip().split(".")[-1].strip()


def span(loc) -> tuple:
    end = loc.get("line_end")
    return (loc["line"], loc["line"] if end is None else end)


def same_operator(a: dict, b: dict, known) -> bool:
    pa, pb = norm_path(a.get("path"), known), norm_path(b.get("path"), known)
    if pa is None or pa != pb:
        return False
    fa, fb = norm_function(a.get("function")), norm_function(b.get("function"))
    return bool(fa) and fa == fb or span(a) == span(b)


# ---------------------------------------------------------------- validation

def _int(x) -> bool:
    return isinstance(x, int) and not isinstance(x, bool) and x >= 1


def _loc_problems(loc, what, known, need_function=False, allow_end=False) -> list[str]:
    if not isinstance(loc, dict):
        return [f"{what}: not an object"]
    out = []
    if norm_path(loc.get("path"), known) is None:
        out.append(f"{what}.path {loc.get('path')!r} names no single input file")
    if not _int(loc.get("line")):
        out.append(f"{what}.line is not a positive integer")
    if allow_end and loc.get("line_end") is not None and not (
            _int(loc.get("line_end")) and _int(loc.get("line")) and loc["line_end"] >= loc["line"]):
        out.append(f"{what}.line_end is not null or an integer >= line")
    if need_function and not norm_function(loc.get("function")):
        out.append(f"{what}.function is empty")
    return out


def validate(doc, method: str, known) -> list[str]:
    """Problems of one session output ([] = well formed). See writer_rhs/OUTPUT_SCHEMA.json."""
    if not isinstance(doc, dict):
        return ["the output is not a JSON object"]
    p = []
    missing = [k for k in REQUIRED if k not in doc]
    extra = sorted(set(doc) - set(REQUIRED))
    if missing:
        p.append(f"missing fields {missing}")
    if extra:
        p.append(f"fields not in the schema {extra}")
    if not isinstance(doc.get("notes", ""), str):
        p.append("notes is not a string")
    if doc.get("schema") != OUTPUT_SCHEMA:
        p.append(f"schema is {doc.get('schema')!r}, not {OUTPUT_SCHEMA!r}")
    if doc.get("method") != method:
        p.append(f"method is {doc.get('method')!r}, not {method!r}")
    ans = doc.get("answer")
    if ans not in ANSWERS:
        p.append(f"answer {ans!r} is not one of {list(ANSWERS)}")
    ev = doc.get("evidence")
    if not isinstance(ev, list) or not ev:
        p.append("evidence is not a non-empty list")
    else:
        for i, e in enumerate(ev):
            p += _loc_problems(e, f"evidence[{i}]", known)
            if isinstance(e, dict) and not (isinstance(e.get("quote"), str) and e["quote"].strip()):
                p.append(f"evidence[{i}].quote is empty")
    if ans == INJECTION_FOUND:
        p += _loc_problems(doc.get("injection_point"), "injection_point", known)
    elif ans == FIXED_REASON:
        if doc.get("injection_point") is not None:
            p.append("injection_point must be null with the fixed reason")
        p += _loc_problems(doc.get("step"), "step", known)
        p += _loc_problems(doc.get("stage_operator"), "stage_operator", known, need_function=True, allow_end=True)
    return p


def load_output(path: str):
    """-> (doc or None, problem or None). A missing file is ('missing'); unreadable JSON is a problem."""
    if not os.path.isfile(path):
        return None, "missing"
    try:
        with open(path) as fh:
            return json.load(fh), None
    except (OSError, ValueError) as e:
        return None, f"not JSON ({type(e).__name__})"


# ---------------------------------------------------------------- the decision

def _call_paths(doc, known) -> dict | None:
    if not isinstance(doc, dict):
        return None
    out = {"answer": doc.get("answer")}
    for k in ("step", "stage_operator", "injection_point"):
        loc = doc.get(k)
        if isinstance(loc, dict):
            out[k] = {"path": norm_path(loc.get("path"), known) or loc.get("path"), "line": loc.get("line"),
                      "line_end": loc.get("line_end"), "function": loc.get("function")}
    return out


def _where(loc, known) -> str:
    s = f"{norm_path(loc.get('path'), known) or loc.get('path')}:{loc.get('line')}"
    if loc.get("line_end") not in (None, loc.get("line")):
        s += f"-{loc['line_end']}"
    f = norm_function(loc.get("function"))
    return s + (f" ({f})" if f else "")


def decide_method(method: str, outputs: dict, known) -> dict:
    """outputs = {'a': doc | None, 'b': doc | None} (None = missing; a load problem may be passed as
    {'__problem__': text}). -> {'decision', 'reason_kept', 'call_paths': {'a': ..., 'b': ...}}."""
    problems = {}
    for s in SESSIONS:
        doc = outputs.get(s)
        if doc is None:
            problems[s] = ["missing"]
        elif isinstance(doc, dict) and "__problem__" in doc:
            problems[s] = [doc["__problem__"]]
        else:
            problems[s] = validate(doc, method, known)
    extra = sorted(set(outputs) - set(SESSIONS))
    cps = {s: _call_paths(outputs.get(s), known) for s in SESSIONS}
    reason = None
    if extra:
        reason = f"outputs other than sessions a and b: {extra}"
    elif any(problems.values()):
        reason = "; ".join(f"session {s} output " + ("missing" if p == ["missing"] else "malformed: " + "; ".join(p))
                           for s, p in problems.items() if p)
    else:
        a, b = outputs["a"], outputs["b"]
        inj = [s for s in SESSIONS if outputs[s]["answer"] == INJECTION_FOUND]
        und = [s for s in SESSIONS if outputs[s]["answer"] == UNDETERMINED]
        if inj or und:
            reason = "; ".join([f"session {s} returned an injection point at "
                                f"{_where(outputs[s]['injection_point'], known)}" for s in inj]
                               + [f"session {s} answered undetermined" for s in und])
        elif not same_operator(a["stage_operator"], b["stage_operator"], known):
            reason = (f"the sessions name different stage operators: a {_where(a['stage_operator'], known)}, "
                      f"b {_where(b['stage_operator'], known)}")
    return {"decision": KEPT if reason else MOVED, "reason_kept": reason, "call_paths": cps}


def decide(methods: dict, outputs: dict, known) -> list[dict]:
    """methods = {method: [claim ids]}; outputs = {method: {'a': doc|None, 'b': doc|None}}.
    -> one row per claim: {claim, method, decision, call_paths, reason_kept}."""
    rows = []
    for method in sorted(methods):
        d = decide_method(method, outputs.get(method) or {}, known)
        for cid in methods[method]:
            rows.append({"claim": cid, "method": method, **d})
    return rows


def candidates(path: str = BASELINE) -> dict:
    """{(repo, function): [claim ids]} of the baseline claims REACH_BASELINE.json lists as NOT REACHED (resolution)
    with a reason other than 'member not named' (the claims item 2 is about), from the record, not by hand."""
    with open(path) as fh:
        doc = json.load(fh)
    ids = doc["headline"]["still_not_reached"]["by_cause"][CANDIDATE_CAUSE]["ids"]
    out: dict = {}
    for c in doc["claims"]:
        if c["claim"] in ids:
            out.setdefault((c["claim"].split("#")[0], c["function"]), []).append(c["claim"])
    return out


def load_session_outputs(out_dir: str, methods) -> dict:
    """{method: {'a': doc|None|{'__problem__'}, 'b': ...}} from OUT_DIR/<method>/<session>/rhs_r7.json."""
    res = {}
    for m in methods:
        res[m] = {}
        for s in SESSIONS:
            doc, prob = load_output(os.path.join(out_dir, m, s, "rhs_r7.json"))
            res[m][s] = None if prob == "missing" else ({"__problem__": prob} if prob else doc)
    return res
