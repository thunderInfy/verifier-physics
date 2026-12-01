"""Usage:
    python3 -I benchmark/later_readings/coverage_bins_v4_report.py            # print the page
    python3 -I benchmark/later_readings/coverage_bins_v4_report.py --write    # write COVERAGE_V4.md

The report of the coverage bins of set 4: the two binners' outputs `bins_v4_b1.json` and `bins_v4_b2.json`,
counted as the Report paragraph of `COVERAGE_BINS_V4.md` asks, side by side, with no adjudication. Standard
library only; deterministic (the same inputs give the same bytes).

Before it counts, it checks (exit 2 on a failure): both files' `rules_sha256` equal the sha256 of the rules; both
cover the same (reader, id, claim_index) set; that set is exactly the claims of `layer_b_v4_r{1,2}.json` whose
stored layer-B entry has no kind (no `rule`, as the prereg line on layer B of set 4 counts them).
tests/test_coverage_bins_v4.py compares the committed page with what this script prints.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RULES = HERE / "COVERAGE_BINS_V4.md"
BINS = {b: HERE / f"bins_v4_{b}.json" for b in ("b1", "b2")}
LAYER_B = {r: HERE / f"layer_b_v4_{r}.json" for r in ("r1", "r2")}
VIEW = HERE / "view_v4.jsonl"
PAGE = HERE / "COVERAGE_V4.md"

FOUR = ("K", "X", "F", "L")
FIVE = ("K", "X", "F", "F?", "L")
K_SUBS = ("no_row", "direction", "existential")
X_SUBS = ("qualitative", "comparative", "cost", "history", "underdetermined")
CFL_PATTERNS = ("suitable CFL", "CFL condition", "appropriate CFL", "CFL restriction", "under a CFL")
DIGITS = "0123456789"
INEQ = ("≤", "<=", "<")
WINDOW = 40


class Refused(Exception):
    pass


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def key(e: dict) -> tuple:
    return (e["reader"], e["id"], e["claim_index"])


def untyped(reader: str, path: Path) -> tuple[set, int]:
    """The (reader, id, claim_index) of the claims whose stored layer-B entry has no kind, and the number with one.
    The reader is the one of the file name (the files' `reader` field is the same in both)."""
    data = json.loads(path.read_text())
    out, typed = set(), 0
    for item in data["items"]:
        for i, claim in enumerate(item.get("claims", [])):
            if "rule" in claim["layer_b"]:
                typed += 1
            else:
                out.add((reader, item["id"], i))
    return out, typed


def load() -> dict:
    rules_sha = sha(RULES)
    bins = {b: json.loads(p.read_text()) for b, p in BINS.items()}
    for b, d in bins.items():
        if d.get("rules_sha256") != rules_sha:
            raise Refused(f"{b}: rules_sha256 {d.get('rules_sha256')} is not the sha256 of the rules {rules_sha}")
    sets = {}
    for b, d in bins.items():
        keys = [key(e) for e in d["entries"]]
        if len(keys) != len(set(keys)):
            raise Refused(f"{b}: a (reader, id, claim_index) appears twice")
        for e in d["entries"]:
            if e["bin"] not in FOUR:
                raise Refused(f"{b}: bin {e['bin']!r} at {key(e)}")
            if e["f_query"] and e["bin"] != "L":
                raise Refused(f"{b}: f_query on a {e['bin']} entry at {key(e)}")
        sets[b] = set(keys)
    if sets["b1"] != sets["b2"]:
        raise Refused(f"b1 and b2 cover different claims ({len(sets['b1'] ^ sets['b2'])} differ)")
    want, typed = set(), {}
    for r, p in LAYER_B.items():
        u, typed[r] = untyped(r, p)
        want |= u
    if sets["b1"] != want:
        raise Refused(f"the binned claims are not the claims without a kind ({len(sets['b1'] ^ want)} differ)")
    by = {b: {key(e): e for e in d["entries"]} for b, d in bins.items()}
    view = {}
    for line in VIEW.read_text().splitlines():
        if line.strip():
            v = json.loads(line)
            view[v["id"]] = v
    return {"bins": bins, "by": by, "keys": sorted(want), "typed": typed, "view": view}


def five(e: dict) -> str:
    return "F?" if e["bin"] == "L" and e["f_query"] else e["bin"]


def pct(n: int, d: int) -> str:
    return f"{100 * n / d:.1f}%"


def kappa(pairs: list[tuple], cats: tuple) -> tuple[float, float]:
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in cats) / (n * n)
    return po, (po - pe) / (1 - pe)


def cfl_phrase(v: dict) -> bool:
    """A CFL pattern in the sentence or the scheme text with no number after it: the WINDOW characters that follow
    the match hold no digit and no inequality sign."""
    for text in (v["sentence"], v["scheme"]):
        low = text.lower()
        for p in CFL_PATTERNS:
            start = low.find(p.lower())
            while start >= 0:
                after = text[start + len(p):start + len(p) + WINDOW]
                if not any(c in after for c in DIGITS) and not any(s in after for s in INEQ):
                    return True
                start = low.find(p.lower(), start + 1)
    return False


def page(d: dict) -> str:
    by, keys, readers = d["by"], d["keys"], ("r1", "r2")
    rk = {r: [k for k in keys if k[0] == r] for r in readers}
    L = ["# Coverage bins of set 4: report", "",
         "Generated by `benchmark/later_readings/coverage_bins_v4_report.py --write` (do not edit by hand). The rules "
         "are `benchmark/later_readings/COVERAGE_BINS_V4.md`; this page gives what their Report paragraph asks, each "
         "binner's counts side by side, no adjudication.", "",
         "## Inputs", "", "| file | sha256 |", "|---|---|"]
    for p in (RULES, *BINS.values(), *LAYER_B.values(), VIEW):
        L.append(f"| `{rel(p)}` | `{sha(p)}` |")
    L += ["", "Checked before counting: both binners' `rules_sha256` equal the sha256 of the rules; both cover the same "
          "(reader, id, claim_index) set; that set is exactly the claims of `layer_b_v4_r1.json` and "
          "`layer_b_v4_r2.json` whose layer-B entry has no kind (r1: "
          f"{len(rk['r1'])}, r2: {len(rk['r2'])}).", ""]

    # Table 1
    L += ["## Table 1: bins per reader", "",
          "Percent of the reader's claims without a kind. F? = L entries the binner marked F?. "
          "New kind inside the format = F to F + F?; new layer = (L without F?) to L.", ""]
    for r in readers:
        n = len(rk[r])
        rows = []
        cnt = {b: Counter() for b in BINS}
        for b in BINS:
            for k in rk[r]:
                e = by[b][k]
                c = cnt[b]
                c[e["bin"]] += 1
                if e["bin"] == "K":
                    c["K:" + e["sub"]] += 1
                if e["bin"] == "X":
                    c["X:" + e["sub"]] += 1
                if e["bin"] == "L":
                    c["F?" if e["f_query"] else "L-"] += 1

        def row(label, f):
            vals = [f(cnt[b]) for b in BINS]
            return f"| {label} | " + " | ".join(f"{v} ({pct(v, n)})" for v in vals) + " |"
        def rng(label, lo, hi):
            vals = [(lo(cnt[b]), hi(cnt[b])) for b in BINS]
            return (f"| {label} | " + " | ".join(f"{a} to {c} ({pct(a, n)} to {pct(c, n)})" for a, c in vals) + " |")
        rows.append(row("K", lambda c: c["K"]))
        for s in K_SUBS:
            rows.append(row(f"K: {s}", lambda c, s=s: c["K:" + s]))
        rows.append(row("X", lambda c: c["X"]))
        for s in X_SUBS:
            rows.append(row(f"X: {s}", lambda c, s=s: c["X:" + s]))
        rows.append(row("F", lambda c: c["F"]))
        rows.append(row("F? (L with F?)", lambda c: c["F?"]))
        rows.append(row("L without F?", lambda c: c["L-"]))
        rows.append(row("L (with F?)", lambda c: c["L"]))
        rows.append(row("total", lambda c: c["K"] + c["X"] + c["F"] + c["L"]))
        rows.append(rng("new kind inside the format (F to F + F?)", lambda c: c["F"], lambda c: c["F"] + c["F?"]))
        rows.append(rng("new layer (L without F? to L)", lambda c: c["L-"], lambda c: c["L"]))
        unknown = [s for b in BINS for s in cnt[b] if (s.startswith("K:") and s[2:] not in K_SUBS)
                   or (s.startswith("X:") and s[2:] not in X_SUBS)]
        if unknown:
            raise Refused(f"sub-reason outside the rules: {sorted(set(unknown))}")
        L += [f"### {r} ({n} claims without a kind)", "", "| bin | b1 | b2 |", "|---|---|---|", *rows, ""]

    # Table 2
    L += ["## Table 2: layer B and bin K per reader", "",
          "| reader | layer B gave a kind | binner | binner: an existing kind fits (K) | "
          "binner: an existing kind fits, direction | binner: an existing kind fits, no_row | "
          "binner: an existing kind fits, existential |",
          "|---|---|---|---|---|---|---|"]
    for r in readers:
        for b in BINS:
            c = Counter(by[b][k]["sub"] for k in rk[r] if by[b][k]["bin"] == "K")
            L.append(f"| {r} | {d['typed'][r]} | {b} | {sum(c.values())} | {c['direction']} | {c['no_row']} | "
                     f"{c['existential']} |")
    L.append("")

    # Agreement
    L += ["## Agreement of b1 and b2", "",
          "Cohen's kappa = (p_o - p_e) / (1 - p_e), p_o = share of claims with the same bin, p_e = sum over bins of "
          "(b1's share in the bin) x (b2's share in the bin).", "",
          "| claims | n | raw agreement, four bins | kappa, four bins | raw agreement, five (extra) | "
          "kappa, five (extra) |", "|---|---|---|---|---|---|"]
    kap = {}
    for label, ks in (("r1", rk["r1"]), ("r2", rk["r2"]), ("pooled", keys)):
        p4, k4 = kappa([(by["b1"][k]["bin"], by["b2"][k]["bin"]) for k in ks], FOUR)
        p5, k5 = kappa([(five(by["b1"][k]), five(by["b2"][k])) for k in ks], FIVE)
        kap[label] = k4
        L.append(f"| {label} | {len(ks)} | {p4:.3f} | {k4:.3f} | {p5:.3f} | {k5:.3f} |")
    L += ["", "Four bins: K, X, F, L (F? counted in L). Five (extra): K, X, F, F?, L (F? separate).", ""]

    # Disagreements
    dis = [k for k in keys if by["b1"][k]["bin"] != by["b2"][k]["bin"]]
    pairs = Counter((by["b1"][k]["bin"], by["b2"][k]["bin"]) for k in dis)
    L += ["## Disagreements (four bins)", "", f"{len(dis)} claims.", "",
          "| b1 bin | b2 bin | count |", "|---|---|---|"]
    L += [f"| {a} | {b} | {n} |" for (a, b), n in sorted(pairs.items())]
    L.append("")
    for k in dis:
        e1, e2 = by["b1"][k], by["b2"][k]
        L += [f"- {k[0]} `{k[1]}` [{k[2]}]: b1 {five(e1)}, b2 {five(e2)}",
              f"  - b1: {e1['reason']}", f"  - b2: {e2['reason']}"]
    L.append("")

    # Gaps
    L += ["## Gaps the binners wrote (verbatim)", ""]
    for b in BINS:
        L += [f"- {b}: {g}" for g in d["bins"][b]["gaps"]]
    L.append("")

    # Post hoc
    L += ["## Post hoc (added after both binners finished; not in the frozen rules)", "",
          "Claims whose item sentence or scheme text in `view_v4.jsonl` contains one of these patterns "
          "(case-insensitive) with no number after it: "
          + ", ".join(f'"{p}"' for p in CFL_PATTERNS) + f". \"No number\": the {WINDOW} characters after the match "
          "hold no digit 0-9 and none of " + ", ".join(f'"{s}"' for s in INEQ) + " (an equation number such as "
          "\"(3.8)\" counts as a number). All binned claims of a matching item are counted.", "",
          "| reader | claims | binner | K | X | F | F? | L without F? |", "|---|---|---|---|---|---|---|---|"]
    post = {}
    for r in readers:
        ks = [k for k in rk[r] if k[1] in d["view"] and cfl_phrase(d["view"][k[1]])]
        post[r] = len(ks)
        for b in BINS:
            c = Counter(five(by[b][k]) for k in ks)
            L.append(f"| {r} | {len(ks)} | {b} | {c['K']} | {c['X']} | {c['F']} | {c['F?']} | {c['L']} |")
    L += ["", "b1 read such a phrase as \"some bound exists\", not as an unfixed parameter (its first gap); the rules "
          "did not settle this.", ""]

    # Closing
    L += ["## Not claimed", "",
          "Not claimed: that bin F claims would verify, or that a bin L layer is feasible. Bins are about the claim as "
          "read, not about our roadmap.", "",
          "No prediction of the proportions was recorded before binning."]
    return "\n".join(L) + "\n"


def main(argv: list[str]) -> int:
    try:
        text = page(load())
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    if "--write" in argv:
        PAGE.write_text(text)
        print(f"wrote {rel(PAGE)} (sha256 {sha(PAGE)})")
        return 0
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
