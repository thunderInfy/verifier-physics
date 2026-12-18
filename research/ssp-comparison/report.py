"""Pure reduction of sealed attempt records. No solver calls."""

from collections import Counter, defaultdict
from fractions import Fraction as Q

from protocol import ACCS, TOLS, digest, encode


def status(row):
    if row["status"] != "ok":
        return row["status"]
    return row["result"].get("status", "ok")


def costs(rows):
    measured = [r["cost"] for r in rows if "cost" in r]
    totals = Counter()
    phases = defaultdict(list)
    for cost in measured:
        for key in ("wall_ns", "user_s", "system_s", "input_bytes", "output_bytes", "stderr_bytes"):
            if cost[key] is not None:
                totals[key] += cost[key]
        for phase, ns in cost["phase_ns"].items():
            phases[phase].append(ns)
    wall = [c["wall_ns"] for c in measured]
    return dict(slots=len(rows), attempts=len(measured), statuses=Counter(map(status, rows)),
                totals=totals, wall_range_ns=[min(wall), max(wall)] if wall else None,
                peak_rss_kib=max((c["rss_kib"] or 0 for c in measured), default=None),
                phases_ns={k: dict(count=len(v), total=sum(v), minimum=min(v), maximum=max(v))
                           for k, v in phases.items()})


def group_costs(rows):
    groups = defaultdict(list)
    for row in rows:
        job = row["job"]
        key = job["side"] if job["budget"] == "primary" else job["budget"]
        groups[key].append(row)
    return {k: costs(v) for k, v in groups.items()}


def difference(x, base):
    if base["C"] is not None:
        d = x-Q(base["C"])
        return dict(signed=d, absolute=abs(d))
    a, b = x-Q(base["hi"]), x-Q(base["lo"])
    return dict(signed_interval=[a, b], distance=max(Q(0), a, -b), width=b-a)


def cell(row, base=None):
    value = row.get("result", {})
    result = dict(settings=row["job"]["settings"], status=status(row), raw=value.get("raw"),
                  binary=value.get("binary"))
    if base and status(row) == "estimate":
        result["difference"] = difference(Q(value["binary"]), base)
    return result


def changes(cells):
    for field, fixed, values, other in (("tol", "acc", TOLS, ACCS), ("acc", "tol", ACCS, TOLS)):
        for level in other:
            a, b = [next(c for c in cells if c["settings"][fixed] == level
                         and c["settings"][field] == v) for v in values]
            delta = None
            if a["status"] == b["status"] == "estimate":
                delta = Q(b["binary"])-Q(a["binary"])
            yield dict(vary=field, fixed={fixed: level}, levels=values,
                       statuses=[a["status"], b["status"]], second_minus_first=delta)


def pair(rows, rep):
    block = [r for r in rows if r["job"]["rep"] == rep and r["job"]["budget"] != "cap"]
    by_side = {r["job"]["side"]: r for r in block if r["job"]["budget"] != "sensitivity"}
    node, num, replay = (by_side[k] for k in ("nodepy", "numspec", "replay"))
    verified = status(replay) == "proved"
    base = num.get("result")
    cells = [cell(r, base if verified else None) for r in block if r["job"]["side"] == "nodepy"]
    reasons = []
    if status(node) != "estimate":
        reasons.append(["nodepy", status(node)])
    if not base:
        reasons.append(["missing-baseline", status(num)])
    elif not verified:
        reasons.append(["replay", status(replay)])
    native = {k: base.get(k) for k in ("C", "lo", "hi", "r", "binding")} if base else None
    return dict(rep=rep, first=block[0]["job"]["side"], exclusions=reasons,
                completed=status(node) in ("estimate", "cap-censored") and status(num) == "ok",
                numspec=status(num), native=native, replay=status(replay), checks=replay.get("result"),
                primary=cells[0], sensitivity=cells[1:], changes=list(changes(cells)) if len(cells)>1 else [])


def case_report(rows):
    reps = sorted({r["job"]["rep"] for r in rows if r["job"]["budget"] == "primary"})
    pairs = [pair(rows, rep) for rep in reps]
    points, caps, generation = [], [], []
    for row in rows:
        job = row["job"]
        if job["budget"] == "point":
            result = row.get("result", {})
            points.append(dict(r=job["settings"]["r"], status=status(row),
                               **{k: result.get(k) for k in ("native", "cast_error", "nodepy_aux", "numspec")},
                               predicates={k: [result[k]["vP"], result[k]["vB"]]
                                           for k in ("exact", "rounded") if k in result}))
        if job["budget"] == "cap":
            caps.append(dict(rep=job["rep"], **cell(row)))
        if job["budget"] == "generation":
            value = row.get("result", {})
            matches = [digest(encode(x["result"])) == value["result_sha256"]
                       if x["status"] == row["status"] == "ok" else None
                       for x in rows if x["job"]["side"] == "numspec"]
            generation.append(dict(status=status(row), matches=matches, **value))
    return dict(pairs=pairs, points=points, caps=caps, generation=generation,
                costs=group_costs(rows), completed=sum(p["completed"] for p in pairs),
                comparable=sum(not p["exclusions"] for p in pairs), attempted=len(pairs))


def summary(header, raw, checks, trailer, end):
    groups = defaultdict(list)
    for row in raw + checks:
        groups[row["job"]["case"]].append(row)
    cases = {name: case_report(rows) for name, rows in groups.items()}
    counts = []
    for rep in range(1 if header["smoke"] else 4):
        pairs = {name: c["pairs"][rep] for name, c in cases.items() if c["pairs"]}
        excluded = {name: p["exclusions"] for name, p in pairs.items() if p["exclusions"]}
        counts.append(dict(rep=rep, attempted=len(pairs), completed=sum(p["completed"] for p in pairs.values()),
                           comparable=len(pairs)-len(excluded), excluded=excluded))
    setup = dict(header["preflight"], job=dict(side="preflight", budget="preflight"))
    rows = [setup] + raw + checks
    return dict(smoke=header["smoke"], nodepy_proof="unavailable", counts=counts,
                pairs={k: sum(c[k] for c in counts) for k in ("attempted", "completed", "comparable")},
                cases=cases, costs=group_costs(rows), overall=costs(rows),
                ledger_bytes=sum(len(encode(x))+1 for x in raw+checks),
                run_elapsed_ns=trailer["elapsed_ns"], replay_elapsed_ns=end["elapsed_ns"])
