"""Usage:
    python3 -I benchmark/later_readings/shape_tabulation.py            # print the page
    python3 -I benchmark/later_readings/shape_tabulation.py --write    # write SHAPES_V3_V4.md

Tabulates the shapes of the uncovered claims of outside sets 3 and 4 (development data) from one reader's
classification, stored as data in `shapes_v3_v4.json`. Reads, besides that file: the two binners' outputs of set 4
(`bins_v4_b{1,2}.json`), the layer-B copies of both sets (`layer_b_v{3,4}_r{1,2}.json`, for the property, the
scheme quantifier and, in set 3, the no-kind reason) and `view_v4.jsonl` (the claim sentences quoted in Table D).
Changes no record and runs no checker. Standard library only; deterministic (the same inputs give the same bytes).

Checks before counting (exit 2 on a failure): every shape and secondary is a listed shape; n_independent is set
exactly for the claims with all_n_iteration as primary or secondary; the set-4 claims classified are exactly the
claims either binner put in F or L; the set-3 claims are exactly the claims of the two layer-B copies of set 3.
tests/test_shape_tabulation.py compares the committed page with what this script prints.
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "shapes_v3_v4.json"
BINS = {b: HERE / f"bins_v4_{b}.json" for b in ("b1", "b2")}
LAYER_B = {(s, r): HERE / f"layer_b_{s}_{r}.json" for s in ("v3", "v4") for r in ("r1", "r2")}
VIEW = HERE / "view_v4.jsonl"
PAGE = HERE / "SHAPES_V3_V4.md"

BINNERS = ("b1", "b2")
READERS = ("r1", "r2")
NIND = ("yes", "unclear", "no")
MIN_CLAIMS = 3
EXAMPLES = 3


class Refused(Exception):
    pass


def source(item_id: str) -> str:
    return item_id.split(":")[0]


def tag(e: dict) -> str:
    """F, F? or L for a binner entry in F or L; None otherwise."""
    if e["bin"] == "F":
        return "F"
    if e["bin"] == "L":
        return "F?" if e["f_query"] else "L"
    return None


def layer_b_claims(s: str, r: str) -> dict:
    out = {}
    for it in json.loads(LAYER_B[(s, r)].read_text())["items"]:
        for i, c in enumerate(it.get("claims", [])):
            out[(r, it["id"], i)] = c
    return out


def load() -> dict:
    data = json.loads(DATA.read_text())
    names = [s["name"] for s in data["shapes"]]
    bins = {b: {(e["reader"], e["id"], e["claim_index"]): e for e in json.loads(BINS[b].read_text())["entries"]}
            for b in BINNERS}
    lb = {s: {} for s in ("v3", "v4")}
    for (s, r) in LAYER_B:
        lb[s].update(layer_b_claims(s, r))
    view = {}
    for line in VIEW.read_text().splitlines():
        if line.strip():
            o = json.loads(line)
            view[o["id"]] = o["sentence"]
    cls = {"v3": {}, "v4": {}}
    for c in data["claims"]:
        k = (c["reader"], c["id"], c["claim_index"])
        if k in cls[c["set"]]:
            raise Refused(f"claim classified twice: {c['set']} {k}")
        if c["shape"] not in names or (c["secondary"] is not None and c["secondary"] not in names):
            raise Refused(f"unknown shape: {c['set']} {k}")
        if c["secondary"] == c["shape"]:
            raise Refused(f"secondary equals primary: {c['set']} {k}")
        iterated = "all_n_iteration" in (c["shape"], c["secondary"])
        if iterated != (c["n_independent"] is not None) or (iterated and c["n_independent"] not in NIND):
            raise Refused(f"n_independent must be set exactly for all_n_iteration: {c['set']} {k}")
        if not c["reason"].strip():
            raise Refused(f"no reason: {c['set']} {k}")
        if c["family"] is not None and c["family"] not in data["families"]:
            raise Refused(f"unknown family: {c['set']} {k}")
        cls[c["set"]][k] = c
    if set(bins["b1"]) != set(bins["b2"]):
        raise Refused("the two binners cover different claims")
    want4 = {k for k in bins["b1"] if any(tag(bins[b][k]) for b in BINNERS)}
    if set(cls["v4"]) != want4:
        raise Refused(f"set 4: classified {len(cls['v4'])}, claims in F or L by a binner {len(want4)}")
    if set(cls["v3"]) != set(lb["v3"]):
        raise Refused(f"set 3: classified {len(cls['v3'])}, layer-B claims {len(lb['v3'])}")
    for k, c in cls["v4"].items():
        inside = any(tag(bins[b][k]) in ("F", "F?") for b in BINNERS)
        if inside != (c["family"] is not None):
            raise Refused(f"family must be set exactly for the set-4 claims some binner put in F or F?: {k}")
    if any(c["family"] is not None for c in cls["v3"].values()):
        raise Refused("set 3 claims have no family")
    return {"data": data, "names": names, "bins": bins, "lb": lb, "view": view, "cls": cls}


def row(cells) -> str:
    return "| " + " | ".join(str(c) for c in cells) + " |"


def table(head, rows) -> list[str]:
    return [row(head), row(["---"] * len(head)), *[row(r) for r in rows]]


def table_a(d: dict) -> list[str]:
    bins, cls = d["bins"], d["cls"]["v4"]
    cnt = {b: Counter() for b in BINNERS}
    pooled = {p: Counter() for p in ("FF", "FFq", "any")}
    srcs = defaultdict(set)
    for k, c in cls.items():
        tags = [tag(bins[b][k]) for b in BINNERS]
        for b, t in zip(BINNERS, tags):
            if t:
                cnt[b][(c["shape"], t)] += 1
                srcs[c["shape"]].add(source(k[1]))
        if all(tags):
            pooled["any"][c["shape"]] += 1
            if all(t in ("F", "F?") for t in tags):
                pooled["FFq"][c["shape"]] += 1
            if all(t == "F" for t in tags):
                pooled["FF"][c["shape"]] += 1
    head = ["shape", "b1 F", "b1 F?", "b1 L", "b2 F", "b2 F?", "b2 L", "both F", "both F or F?", "both F/F?/L",
            "sources"]
    rows, tot = [], [0] * 9
    for s in d["names"]:
        vals = [cnt[b][(s, t)] for b in BINNERS for t in ("F", "F?", "L")]
        vals += [pooled["FF"][s], pooled["FFq"][s], pooled["any"][s]]
        if not any(vals):
            continue
        tot = [a + b for a, b in zip(tot, vals)]
        rows.append([f"`{s}`", *vals, ", ".join(f"`{x}`" for x in sorted(srcs[s]))])
    rows.append(["total", *tot, ""])
    return table(head, rows)


def table_b(d: dict) -> list[str]:
    cls, lb = d["cls"]["v3"], d["lb"]["v3"]
    cnt = Counter()
    srcs = defaultdict(set)
    whys = sorted({c["layer_b"]["why"] for c in lb.values()})
    for k, c in cls.items():
        cnt[(k[0], c["shape"])] += 1
        cnt[(k[0], c["shape"], lb[k]["layer_b"]["why"])] += 1
        srcs[c["shape"]].add(source(k[1]))
    head = ["shape"] + [h for r in READERS for h in (f"{r} all", *(f"{r} {w}" for w in whys))] + ["sources"]
    rows = []
    tot = Counter()
    for s in d["names"]:
        vals = [v for r in READERS for v in (cnt[(r, s)], *(cnt[(r, s, w)] for w in whys))]
        if not any(vals):
            continue
        for i, v in enumerate(vals):
            tot[i] += v
        rows.append([f"`{s}`", *vals, ", ".join(f"`{x}`" for x in sorted(srcs[s]))])
    rows.append(["total", *(tot[i] for i in range(len(head) - 2)), ""])
    return table(head, rows)


def table_c(d: dict) -> list[str]:
    bins = d["bins"]
    head = ["claims", "role", "n-independent", "unclear", "not", "items"]
    rows = []
    for role in ("primary", "secondary"):
        groups = [("set 4, every classified claim", list(d["cls"]["v4"].items()))]
        for b in BINNERS:
            groups.append((f"set 4, {b} (F, F?, L)",
                           [(k, c) for k, c in d["cls"]["v4"].items() if tag(bins[b][k])]))
        for r in READERS:
            groups.append((f"set 3, {r}", [(k, c) for k, c in d["cls"]["v3"].items() if k[0] == r]))
        for name, cs in groups:
            field = "shape" if role == "primary" else "secondary"
            sel = [(k, c) for k, c in cs if c[field] == "all_n_iteration"]
            n = Counter(c["n_independent"] for _, c in sel)
            items = ", ".join(f"`{x}`" for x in sorted({k[1] for k, _ in sel})) or "-"
            rows.append([name, role, n["yes"], n["unclear"], n["no"], items])
    return table(head, rows)


def table_d(d: dict) -> list[str]:
    """Candidate F kinds: the families of the set-4 claims that some binner put in F or F?."""
    bins, cls, view, fams = d["bins"], d["cls"]["v4"], d["view"], d["data"]["families"]
    groups = defaultdict(list)
    for k, c in cls.items():
        if c["family"] is not None:
            groups[c["family"]].append((k, c, [tag(bins[b][k]) for b in BINNERS]))
    rows, small = [], []
    for f in fams:
        cs = groups.get(f, [])
        nF = {b: sum(t[i] == "F" for _, _, t in cs) for i, b in enumerate(BINNERS)}
        nQ = {b: sum(t[i] == "F?" for _, _, t in cs) for i, b in enumerate(BINNERS)}
        items = sorted({k[1] for k, _, _ in cs})
        shapes = Counter(c["shape"] for _, c, _ in cs)
        shape_txt = ", ".join(f"`{s}` {n}" for s, n in sorted(shapes.items(), key=lambda x: (-x[1], x[0])))
        r = (f, cs, nF, nQ, items, shape_txt, fams[f]["nearest_kind"])
        (rows if len(cs) >= MIN_CLAIMS else small).append(r)
    rows.sort(key=lambda r: (-len(r[1]), r[0]))
    out = table(["family", "primary shapes", "claims", "items", "b1 F", "b1 F?", "b2 F", "b2 F?",
                 "nearest existing kind"],
                [[f"`{f}`", st, len(cs), len(items), nF["b1"], nQ["b1"], nF["b2"], nQ["b2"], nk]
                 for f, cs, nF, nQ, items, st, nk in rows])
    out += ["", "Below the threshold: " + "; ".join(f"`{f}` ({len(cs)} claims)" for f, cs, *_ in small) + ".", ""]
    for f, cs, nF, nQ, items, st, nk in rows:
        out.append(f"**`{f}`**: {fams[f]['description']}. {len(cs)} claims, {len(items)} items: "
                   f"{', '.join(f'`{i}`' for i in items)}.")
        out.append("")
        picked, seen = [], set()
        for i in sorted(items, key=lambda i: (len(view[i]), i)):
            if source(i) in seen:
                continue
            picked.append(i)
            seen.add(source(i))
            if len(picked) == EXAMPLES:
                break
        for i in sorted(items, key=lambda i: (len(view[i]), i)):
            if len(picked) == EXAMPLES:
                break
            if i not in picked:
                picked.append(i)
        for i in picked:
            out.append(f"- `{i}`: \"{view[i]}\"")
        out.append("")
    return out


def page(d: dict) -> str:
    data = d["data"]
    n4 = Counter(k[0] for k in d["cls"]["v4"])
    n3 = Counter(k[0] for k in d["cls"]["v3"])
    L = ["# Shapes of the uncovered claims, sets 3 and 4 (development data)", "",
         "Generated by `benchmark/later_readings/shape_tabulation.py --write` from `shapes_v3_v4.json`; do not edit "
         "by hand (`tests/test_shape_tabulation.py` checks it).", "",
         "**One reader's classification, unblinded, development data only.** The shapes were assigned by one "
         "reader (a worker of the team) who had seen the bins, the binners' reasons and the readings. No second "
         "reader, no agreement measure. Sets 3 and 4 are development data for coverage: nothing here is a coverage "
         "claim, and no record, bin or verdict was changed. The shapes are meant for choosing new claim kinds, "
         "not for scoring.", "",
         f"Claims classified: set 4, every claim that either binner put in F or L (r1 {n4['r1']}, r2 {n4['r2']}; "
         f"a claim is counted once per binner in Table A); set 3, every claim of the re-read (r1 {n3['r1']}, r2 "
         f"{n3['r2']}), which layer B gave no kind and which no blind binner binned, so its counts stay in Table B "
         "and are never pooled with set 4's.", "",
         "## The shapes", "",
         "Each claim gets the first shape in this list whose test fits (the order is the precedence), and an "
         "optional secondary shape. 'Existing kinds' are the kinds of `physverify/claimkinds.py` of that shape.",
         ""]
    L += table(["shape", "test", "existing kinds"],
               [[f"`{s['name']}`", s["test"], ", ".join(f"`{k}`" for k in s["existing_kinds"]) or "none"]
                for s in data["shapes"]])
    L += ["", f"Change to the list: {data['shape_list_change']}", ""]
    L += ["## Table A: set 4, shape x bin", "",
          "Per binner, the claims it put in F, in L marked 'F?' (F?), and in L unmarked (L). Pooled by claim: "
          "claims both binners put in F; in F or F?; in any of F, F?, L. Sources: papers with a claim of that shape "
          "that some binner put in F or L.", ""]
    L += table_a(d)
    L += ["", "## Table B: set 3, shape counts", "",
          "Per reader of the re-read of set 3; the columns after 'all' split by layer B's no-kind reason (its "
          "existing gap classes: `no_row`, no row of layer B fits; `existential_scheme`, an existential over "
          "schemes, which layer B does not map). Not binned by the blind binners, so there is no F/L split.", ""]
    L += table_b(d)
    L += ["", "## Table C: all n by iteration", "",
          "Claims with `all_n_iteration` as primary or secondary shape, by whether the one-step hypotheses are "
          "n-independent (same CFL, same set, coefficients not time-dependent) as the sentence states them. "
          "Per binner, only the claims that binner put in F, F? or L: b1 put the three set-4 items "
          "`droniou_2008_fv_notes:01`, `:04`, `:05` in K (direction of a one-step kind), so its primary row is "
          "empty.", ""]
    L += table_c(d)
    L += ["", "## Table D: candidate F kinds", "",
          f"Families of the set-4 claims inside the present format (some binner put the claim in F or F?), with "
          f"at least {MIN_CLAIMS} claims. A family is a finer grouping than the shape (the `family` field of "
          "the json); claims are reader-claims, so an item read by both readers counts twice. The b1/b2 columns "
          "count the family's claims that binner put in F or F? (the rest it put in L, K or X). The nearest "
          f"existing kind is this reader's judgement. Up to {EXAMPLES} example sentences per family, verbatim from "
          "`view_v4.jsonl`, shortest first, one per source paper where possible.", ""]
    L += table_d(d)
    return "\n".join(L).rstrip("\n") + "\n"


def main(argv: list[str]) -> int:
    try:
        d = load()
    except Refused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    text = page(d)
    if "--write" in argv:
        PAGE.write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
