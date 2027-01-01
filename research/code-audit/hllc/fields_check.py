"""Do the fields of (ii-a) that a program reads agree with its prose? For the records of finished runs.

    python fields_check.py verdicts.json [verdicts.json ...]

"open paths", "scans" and "counts" are set where a proof or a scan stops; the texts beside them are older and are written for
people. Here the texts are parsed, only to compare. One line for each disagreement; the exit code is 1 if there is one, or if no
row was compared.
"""
import re
import sys

import records

LIMIT, NO_PROOF, ERROR, MEMORY = "time limit", "no proof found", "error", "memory limit"
NEVER_RUN = "never run, empty over the reals"
OVER = re.compile(r"\b(time|clock) limit of ")
FULL = re.compile(r"\bmemory limit of ")
RAISED = re.compile(r"(^undecided: |[:(] ?[A-Z]\w*: )")        # "ValueError: ..." after our own words
NAMES = "random states", "constants of the code", "colliding gases"
COUNTS = re.compile(r"(\d+) hit, (\d+) empty, (\d+) in all")
AT = "; then at the constants "
COLLIDE = "; then with colliding gases: "
LEFT = "; constants left out: "


def cause(text):
    return MEMORY if FULL.search(text) else ERROR if RAISED.search(text) else LIMIT if OVER.search(text) else NO_PROOF


def disagree(row):
    """[text] for one row of (ii-a), or None if it has none of the fields: a check that could not run."""
    if "open paths" not in row:
        return None
    out, prose, paths = [], row.get("not hit", []), row["open paths"]
    if len(prose) != len(paths):
        out.append(f"{len(prose)} open paths in the text, {len(paths)} in the field")
    for text, x in zip(prose, paths):
        if not text.startswith(f"{x['piece']} path {x['path']}: {x['text']}"):
            out.append(f"the text has {text[:80]!r}, the field {x['piece']} path {x['path']}")
        if cause(x["text"]) != x["cause"]:
            out.append(f"{x['piece']} path {x['path']}: cause {x['cause']!r}, but the text is {x['text']!r}")
    if (row["verdict"] == "TESTED" and paths) or (row["verdict"] == "UNKNOWN" and not paths):
        out.append(f"{row['verdict']} with {len(paths)} open paths")
    last = {x["piece"]: x for x in row["counts"]}               # the text keeps one reading of each piece
    if set(last) != set(row["paths"]):
        out.append("the pieces of the counts are not those of the text")
    for piece, text in row["paths"].items():
        x = last.get(piece, {})
        if tuple(map(int, COUNTS.fullmatch(text).groups())) != tuple(x.get(k) for k in ("hit", NEVER_RUN, "in all")):
            out.append(f"{piece}: {text!r} against {x}")
    for x in row["counts"]:
        n = sum((y["piece"], y["fixed"]) == (x["piece"], x["fixed"]) for y in paths)
        if n != x["open"] or x["hit"] + x[NEVER_RUN] + x["open"] != x["in all"]:
            out.append(f"{x['piece']}: the counts do not add up")
    return out + scans(row["scan"].get("said", ""), row["scans"])


def scans(said, entries):
    """[text]: where the entries of "scans" and the prose about the scans differ."""
    out = []
    head, _, left = said.partition(LEFT)
    head, _, third = head.partition(COLLIDE)
    first, _, second = head.partition(AT)
    texts = [x for x, there in ((first, first), (second, second or left), (third, third)) if there]
    told = len(texts)
    if told != len(entries):
        return [f"{told} scans in the text, {len(entries)} in the field"]
    for text, x in zip(texts, entries):
        if bool(OVER.search(text)) != x["stopped at time limit"]:
            out.append(f"{x['scan']}: stopped at time limit is {x['stopped at time limit']}, the text says {text!r}")
    if entries and entries[0]["stopped at constant limit"]:
        out.append("the scan from random states has no limit on constants")
    if [x["scan"] for x in entries] != [name for name, there in zip(NAMES, (first, second or left, third)) if there]:
        return [*out, f"the scans in the field are {[x['scan'] for x in entries]}, which is not what the text has"]
    for x in entries:
        if x["scan"] != NAMES[1]:
            continue
        for name, there, more in (("constants left out", left, x["constants that cannot be used"]),
                                  ("constants not begun", second.partition("not begun: ")[2], [])):
            numbers = x.get(name, [])
            if not there.startswith(", ".join(f"{c:.9g}" for c in numbers)) or bool(there) != bool(numbers or more):
                out.append(f"{name}: {numbers} in the field, {there!r} in the text")
        if x["stopped at constant limit"] != bool(x["constants left out"]):
            out.append("stopped at constant limit does not go with the constants left out")
    return out


def main(files):
    n = bad = 0
    for name in files:
        record = records.read(name)
        for r in record.get("directions", []):
            row = r.get("joining", {}).get("(ii-a)")
            said = disagree(row) if row else None
            where = f"{name} direction {r.get('direction')}"
            if said is None:
                print(f"{where}: no fields: {row['reason'][:200] if row else 'no row (ii-a)'}")
                continue
            n, bad = n + 1, bad + len(said)
            for x in said:
                print(f"{where}: DISAGREES: {x}")
            for x in row["open paths"]:
                print(f"{where}: open: {x['piece']} {x['fixed']} path {x['path']}: {x['cause']}")
            for x in row["scans"]:
                stops = [k for k in ("stopped at time limit", "stopped at constant limit") if x[k]]
                if stops:
                    print(f"{where}: scan from {x['scan']}: {', '.join(stops)}")
    print(f"{n} rows compared, {bad} disagreements")
    return 1 if bad or not n else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
