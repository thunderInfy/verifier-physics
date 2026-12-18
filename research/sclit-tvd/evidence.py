"""Independent evidence first. Attach historical labels only after checking."""

from collections import Counter
import json

from attempt import SOLVERS, schedule, validate_attempt
from cohort import SOURCE, pinned, require
import tvd_check

CLAIM = {"sat": "fails", "unsat": "holds", "limiter": "fails"}


def check(row, proposal, raw):
    result = raw["result"]
    if result not in CLAIM:
        return dict(status="unresolved")
    if result == "sat" and raw["lam"] is None:
        return dict(status="invalid", reason=raw["diagnostic"])
    try:
        return tvd_check.check(row, proposal, result, raw["lam"])
    except ValueError as error:
        return dict(status="invalid", reason=str(error))


def checked(evidence):
    return CLAIM[evidence["verdict"]] if evidence["status"] == "checked" else None


def evaluate(inputs, queries, attempts):
    rows, proposals = json.loads(inputs), json.loads(queries)
    for raw, (q, name) in zip(attempts, schedule(proposals), strict=True):
        validate_attempt(raw, q, name)
    remaining = iter(attempts)
    cases = []
    for row, q in zip(rows, proposals, strict=True):
        require(row["id"] == q["id"], "proposal mismatch")
        case = dict(id=row["id"], status=q["status"])
        if q["status"] == "unsupported":
            evidence = check(row, None, dict(result="limiter", lam=None))
            case.update(reason=q["reason"], exact_only=evidence,
                        classification=checked(evidence) or evidence["status"])
        else:
            results = {}
            for raw in (next(remaining), next(remaining)):
                evidence = check(row, q, raw)
                results[raw["solver"]] = dict(result=raw["result"], evidence=evidence,
                                               decision=checked(evidence))
            left, right = (results[s]["decision"] for s in SOLVERS)
            if left and right:
                classification = left if left == right else "conflict"
            elif left or right:
                classification = "one_checked"
            elif any(v["evidence"]["status"] == "invalid" for v in results.values()):
                classification = "invalid"
            else:
                classification = "unresolved"
            case.update(solvers=results, classification=classification)
        cases.append(case)
    return cases


def historical():
    archive = pinned("results_full.json", (SOURCE / "results_full.json").read_bytes())
    return {r["id"]: dict(verdict=r["checker"], relation=r["relation"])
            for r in json.loads(archive)["cases"]}


def comparisons(case, archive):
    votes = {"archive": {"VERIFIED": "holds", "REFUTED": "fails"}.get(archive["verdict"])}
    if "exact_only" in case:
        votes["exact_only"] = checked(case["exact_only"])
    else:
        for name, r in case["solvers"].items():
            votes[name] = CLAIM.get(r["result"])
            votes[name + "_checked"] = r["decision"]
    pairs = [[x, y] for x in votes for y in votes
             if x < y and votes[x] and votes[y] and votes[x] != votes[y]]
    return dict(archive=archive, disagreements=pairs,
                invalid=[name for name, r in case.get("solvers", {}).items()
                         if r["evidence"]["status"] == "invalid"])


def counts(decisions):
    return dict(denominator=len(decisions), checked=sum(bool(x) for x in decisions),
                holds=decisions.count("holds"), fails=decisions.count("fails"))


def report(cases, attempts, archive):
    for case in cases:
        case.update(comparisons(case, archive[case["id"]]))
    linear = [c for c in cases if "solvers" in c]
    direct = [c["exact_only"] for c in cases if "exact_only" in c]
    summary = dict(cohort=len(cases),
                   both=counts([c["classification"] if c["classification"] in ("holds", "fails")
                                else None for c in linear]),
                   exact_only=counts([checked(e) for e in direct]),
                   exact_status=Counter(e["status"] for e in direct),
                   disagreement_ids=[c["id"] for c in cases if c["disagreements"]],
                   invalid_ids=[c["id"] for c in cases if c["invalid"]])
    for name in SOLVERS:
        results = [c["solvers"][name] for c in linear]
        raw = [r for r in attempts if r["solver"] == name]
        summary[name] = dict(**counts([r["decision"] for r in results]),
                             outcomes=Counter(r["result"] for r in results),
                             evidence=Counter(r["evidence"]["status"] for r in results),
                             wall_ns=sum(r["wall_ns"] for r in raw),
                             cpu_ns=sum(r["cpu_ns"] or 0 for r in raw))
    return dict(summary=summary, cases=cases)
