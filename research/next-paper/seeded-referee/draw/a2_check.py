"""Amendment 2's check (PREREG.md, Amendment 2): what closing a base at a label wall-clock timeout at 8,000,000
heartbeats does to the draw as run. Reads only the Lean cache (`lean/cache/`) or, once assembled, the committed
`lean/*.json`, and the code; no Lean. Writes `A2-CHECK.md` (same directory).

  uv run python research/next-paper/seeded-referee/draw/a2_check.py [--write | --check]

The closing rule, as Amendment 2 words it: a base (one atom's walk of one base) is closed at the first site, in its walk
order, whose label call ends BatchFailed at leanrun's wall-clock guard at 8,000,000 heartbeats. The site is listed as
usual; every later site is not reached. On the pure functions of draw.py (needs, capacity, draw_rounds, prefix_reach),
which scan a base's sites in order, this is the same as cutting the base's site list just after its closing site.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "A2-CHECK.md"
FOUR = (("O", "k1 w15"), ("O", "k1 w09"), ("C", "k1 w15"), ("C", "k1 w09"))


def _load():
    spec = importlib.util.spec_from_file_location("sr_draw_a2", HERE / "draw.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["sr_draw_a2"] = mod
    spec.loader.exec_module(mod)
    return mod


D = _load()


def wall(rec) -> bool:
    return rec is not None and rec["out"]["batch_failed"] == D.WALL


def wall_8m(book, key: str, unit: str) -> bool:
    """The site's final label call is the 8M one and it ended BatchFailed at the wall-clock guard."""
    if key not in book.recs["label-4M"]:
        return False
    lab = D.final_label(book.recs, key, unit)
    return "pending" not in lab and lab["budget"] == D.N2 and lab["u"]["outcome"] == "BATCH-FAILED" \
        and lab["u"]["batch_failed"] == D.WALL


def closed_lists(book, atom: str) -> tuple[list, dict, dict]:
    """(clusters, sites cut after the closing site, {base: index of its closing site (0-based)})."""
    cl, sites = book.lists(atom)
    cut, close = {}, {}
    for b, lst in sites.items():
        cut[b] = lst
        for i, s in enumerate(lst):
            st = book.sites[(atom, b, s)]
            if wall_8m(book, st["key"], st["unit"]):
                cut[b] = lst[: i + 1]
                close[b] = i
                break
    return cl, cut, close


def build(recs: dict, source: str) -> str:
    book = D.Book(recs)
    nrec = {k: len(recs[k]) for k in D.KINDS}
    L = ["# Amendment 2: the check before amending (PREREG.md, Amendment 2)", "",
         "Written by `a2_check.py` (same directory) from the draw's Lean records and the code, with no Lean; do not "
         f"edit. Records read: {source}, {sum(nrec.values())} files ("
         + ", ".join(f"{k} {v}" for k, v in nrec.items()) + ").", "",
         "The rule checked: a base (one atom's walk of one base) is closed at the first site, in its walk order, whose "
         "label call ends BatchFailed at leanrun's wall-clock guard at 8,000,000 heartbeats; the site is listed as "
         "usual, every later site of the base is not reached. 'Walk order' is the base's site order in `order.txt` "
         "(site rank). 'Current rules' are section 8 as `draw.py` implemented it before this amendment.", ""]

    # (a) every site whose final label call is an 8M wall-clock timeout, on any base of any atom
    L += ["## (a) Sites whose label call ended BatchFailed at the wall-clock guard at 8,000,000", "",
          "| atom | cluster (rank) | base (rank in cluster) | unit | site rank / sites of the base | entry key | rule | "
          "label at 4M | 8M call seconds |", "|---|---|---|---|---:|---|---|---|---:|"]
    hits = []
    for atom in D.ATOMS:
        for ci, c in enumerate(book.ordr[atom], 1):
            for bi, b in enumerate(c["bases"], 1):
                for si, s in enumerate(b["sites"], 1):
                    st = book.sites[(atom, b["base"], s["sid"])]
                    if wall_8m(book, st["key"], st["unit"]):
                        r4 = book.recs["label-4M"][st["key"]]
                        at4 = ("BatchFailed (wall-clock guard)" if wall(r4) else
                               (f"BatchFailed ({r4['out']['batch_failed'][:40]})" if r4["out"]["batch_failed"] else
                                D.label_unit(r4, st["key"], st["unit"])["outcome"]))
                        hits.append((atom, b["base"], si))
                        L.append(f"| {atom} | {c['cluster']} ({ci}) | {b['base']} ({bi}) | {st['unit']} | {si} / "
                                 f"{len(b['sites'])} | {st['key']} | {st['plant'].rule} | {at4} | "
                                 f"{book.recs['label-8M'][st['key']]['run']['seconds']} |")
    on_four = [h for h in hits if (h[0], h[1]) in FOUR]
    L += ["", f"{len(hits)} such site(s); {len(on_four)} on the four bases (O k1 w15, O k1 w09, C k1 w15, C k1 w09), "
          f"{len(hits) - len(on_four)} on any other base.", ""]

    # label calls on the two minmod MUSCL units, any atom
    units = sorted({book.by[b]["key"] for _, b in FOUR})
    keys_on = sorted({st["key"] for st in book.sites.values() if st["unit"] in units})
    lab_calls = [(k, key) for k in ("label-4M", "label-8M") for key in keys_on if key in book.recs[k]]
    walls = [(k, key) for k, key in lab_calls if wall(book.recs[k][key])]
    secs = sorted(book.recs[k][key]["run"]["seconds"] for k, key in lab_calls)
    tr_calls = [(k, key) for k in ("truth-4M", "truth-8M") for key in keys_on if key in book.recs[k]]
    tsecs = sorted(book.recs[k][key]["run"]["seconds"] for k, key in tr_calls)
    L += ["Label calls on the two minmod MUSCL units (" + ", ".join(f"`{u}`" for u in units) + "), any atom: "
          f"{len(lab_calls)} ({sum(k == 'label-4M' for k, _ in lab_calls)} at 4M, "
          f"{sum(k == 'label-8M' for k, _ in lab_calls)} at 8M); ended BatchFailed at the wall-clock guard: "
          f"{len(walls)}; wall time {secs[0] if secs else '-'}-{secs[-1] if secs else '-'} s. "
          f"Sites of any atom on these units: {sum(st['unit'] in units for st in book.sites.values())}, under the "
          f"atoms {', '.join(sorted({st['atom'] for st in book.sites.values() if st['unit'] in units}))}. Truth "
          f"calls on these units: {len(tr_calls)} ({sum(k == 'truth-4M' for k, _ in tr_calls)} at 4M, "
          f"{sum(k == 'truth-8M' for k, _ in tr_calls)} at 8M), {tsecs[0] if tsecs else '-'}-"
          f"{tsecs[-1] if tsecs else '-'} s, of which "
          f"{sum(wall(book.recs[k][key]) for k, key in tr_calls)} at the guard.", ""]

    # (b) other bases: a later site plantable or drawn?
    L += ["## (b) On every other base: a later site (walk order) plantable, or in the current rules' plant list", ""]
    stop = []
    for atom, b, si in [h for h in hits if (h[0], h[1]) not in FOUR]:
        cl, sites = book.lists(atom)
        later = sites[b][si:]
        f = book.plantable(atom)
        pl = [s for s in later if f(b, s)]
        drawn = []
        if not D.needs(sites, f):
            dr = D.draw_rounds(cl, sites, f)
            drawn = [x["site"] for x in dr["plants"] if x["base"] == b and x["site"] in later]
        L.append(f"- {atom} {b} site {si}: later sites {len(later)}, plantable among the known ones {len(pl)}, "
                 f"drawn under the current rules {len(drawn)}.")
        if pl or drawn:
            stop.append(f"{atom} {b}")
    if not [h for h in hits if (h[0], h[1]) not in FOUR]:
        L.append("- No such site on any other base: the rule closes no other base, so it removes, adds or moves no "
                 "plant there.")
    L += ["", "STOP: the rule would remove or move a plant on " + ", ".join(stop) + "." if stop else
          "Result: no plant on any other base is removed, added or moved.", ""]

    # (c) the four bases: closing site and records computed after it
    L += ["## (c) The four bases: the closing site and the Lean records made after it", "",
          "| atom | base | cluster | unit | sites | closing site (rank, key, rule) | its label | its truth (budget) |",
          "|---|---|---|---|---:|---|---|---|"]
    after_rows, n_after, closes = [], 0, {}
    for atom, b in FOUR:
        cl, cut, close = closed_lists(book, atom)
        _, sites = book.lists(atom)
        i = close.get(b)
        closes[(atom, b)] = i
        cluster = book.by[b]["cluster"]
        if i is None:
            L.append(f"| {atom} | {b} | {cluster} | {book.by[b]['key']} | {len(sites[b])} | NOT CLOSED | | |")
            continue
        s = sites[b][i]
        st = book.sites[(atom, b, s)]
        inf = book.info(atom, b, s)
        lab = "pending" if "pending" in inf else f"{inf['label']['label']} ({inf['label']['budget'] // 10**6}M, " \
            f"{inf['label']['retry_cause']})"
        tr = "pending" if "pending" in inf else f"{inf['truth']['truth']} ({inf['truth']['budget'] // 10**6}M)"
        L.append(f"| {atom} | {b} | {cluster} | {st['unit']} | {len(sites[b])} | {i + 1}, {st['key']}, "
                 f"{st['plant'].rule} | {lab} | {tr} |")
        for j, s2 in enumerate(sites[b][i + 1:], i + 2):
            st2 = book.sites[(atom, b, s2)]
            kinds = [k for k in D.KINDS if st2["key"] in book.recs[k]]
            if kinds:
                n_after += len(kinds)
                inf2 = book.info(atom, b, s2)
                res = "incomplete (calls missing)" if "pending" in inf2 else (
                    f"label {inf2['label']['label']} ({inf2['label']['budget'] // 10**6}M), truth "
                    f"{inf2['truth']['truth']} ({inf2['truth']['budget'] // 10**6}M), plantable {inf2['plantable']}")
                after_rows.append(f"| {atom} | {b} | {j} | {st2['key']} | {st2['plant'].rule} | "
                                  + ", ".join(f"{k} ({book.recs[k][st2['key']]['run']['seconds']} s"
                                              + (", wall-clock guard" if wall(book.recs[k][st2['key']]) else "")
                                              + ")" for k in kinds) + f" | {res} |")
    L += ["", "Lean records of sites after a closing site (they stay in the records, listed in DRAW.md, and do not "
          f"enter the draw): {n_after} record(s).", ""]
    if after_rows:
        L += ["| atom | base | site rank | entry key | rule | records | what they say |", "|---|---|---:|---|---|---|---|"]
        L += after_rows
    L.append("")

    # (d) sites not reached
    L += ["## (d) Sites not reached (after the closing site)", "", "| atom | base | sites | reached | not reached |",
          "|---|---|---:|---:|---:|"]
    per_atom: dict[str, int] = {}
    for atom, b in FOUR:
        _, sites = book.lists(atom)
        i = closes[(atom, b)]
        nr = len(sites[b]) - (i + 1) if i is not None else 0
        per_atom[atom] = per_atom.get(atom, 0) + nr
        L.append(f"| {atom} | {b} | {len(sites[b])} | {i + 1 if i is not None else '-'} | {nr} |")
    L += ["", "Per atom: " + ", ".join(f"{a} {per_atom.get(a, 0)}" for a in D.ATOMS) + f"; total "
          f"{sum(per_atom.values())}.", ""]
    unresolved = 0
    for atom, b in FOUR:
        _, sites = book.lists(atom)
        unresolved += sum("pending" in book.info(atom, b, s) for s in sites[b])
    L += [f"Sites of the four bases without a complete set of Lean calls (the 'remaining sites' a full walk would "
          f"still label, as of the stop): {unresolved}.", ""]

    # (e) plants and clusters with a plant: closed vs open
    L += ["## (e) Plants and clusters with a plant per atom: the four bases closed, against the four bases open", "",
          "'Closed': the draw with every base's site list cut after its closing site (Amendment 2). 'Open': the four "
          "bases' sites left out of the draw as not yet labelled (an open base has contributed no plant so far); every "
          "other base as the current rules walk it. The plant lists are compared row by row (round, cluster, base, "
          "site).", "",
          "| atom | plants (closed) | plants (open) | clusters with a plant (closed) | (open) | identical lists |",
          "|---|---:|---:|---:|---:|---|"]
    diffs = []
    for atom in D.ATOMS:
        cl, cut, _ = closed_lists(book, atom)
        f = book.plantable(atom)
        if D.needs(cut, f):
            L.append(f"| {atom} | incomplete: " + ", ".join(f"{b}" for b, _ in D.needs(cut, f)) + " | | | | |")
            diffs.append(atom)
            continue
        dc = D.draw_rounds(cl, cut, f)
        _, full = book.lists(atom)
        op = {b: ([] if (atom, b) in FOUR else lst) for b, lst in full.items()}
        if D.needs(op, f):
            L.append(f"| {atom} | open walk incomplete | | | | |")
            diffs.append(atom)
            continue
        do = D.draw_rounds(cl, op, f)
        same = dc["plants"] == do["plants"]
        if not same:
            diffs.append(atom)
        L.append(f"| {atom} | {len(dc['plants'])} | {len(do['plants'])} | {len({x['cluster'] for x in dc['plants']})} "
                 f"| {len({x['cluster'] for x in do['plants']})} | {'yes' if same else 'NO'} |")
    clusters4 = sorted({(a, book.by[b]["cluster"]) for a, b in FOUR})
    L += ["", "Clusters of the four bases: " + "; ".join(
        f"{a} {c}: bases " + ", ".join(x["base"] for x in next(cc for cc in book.ordr[a] if cc["cluster"] == c)["bases"])
        for a, c in clusters4) + ".", "",
        ("Result: closing the four bases changes no atom's plants or clusters with a plant beyond those bases (which "
         "have no plantable site either way)." if not diffs else "DIFFERENCE in: " + ", ".join(diffs) + "."), ""]
    return "\n".join(L)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if all((D.LEAN / f"{k}.json").is_file() for k in D.KINDS):
        recs, source = D.load_records(), "the committed `lean/*.json`"
    else:
        recs, source = D.load_cache(), "the run cache `lean/cache/`"
    text = build(recs, source)
    if "--check" in argv:
        # A2-CHECK.md was written from the run cache before the records were committed; the committed lean/*.json hold
        # the same 427 records, so the page is checked against them under the source it names
        text = build(recs, "the run cache `lean/cache/`")
        ok = OUT.is_file() and OUT.read_text() == text
        print("ok" if ok else "differs: A2-CHECK.md")
        return 0 if ok else 1
    if "--write" in argv:
        OUT.write_text(text)
        print(f"wrote {OUT.name}")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
