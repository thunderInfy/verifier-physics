"""Score round 2 of the reading-policy measurement (benchmark/READING_POLICY_PREREG.md, section 9).

Usage: python3 -I benchmark/policy_dev/score_round2.py R1.json R2.json LENGTHS1.json LENGTHS2.json [--out DIR]

One command for everything section 9 asks of the round-2 score. It was written and frozen on 2026-11-29, before
any round-2 reader existed, and is one of the four files whose sha256 the prereg records. It computes

  - the bar, unchanged (prereg sections 2-3, by `compare` of compare.py), on S minus the 18 items minus the six
    items the revision newly prints as examples;
  - the same numbers on (a) S minus the 18 only and (b) the round-1 bar items that are in round 2's S;
  - the secondary endpoint (section 9, point 4): do the two readers send a claim to the same layer-B entry;
  - the field-length check (section 9, point 3): each reader's sidecar of field lengths against stripped_all.jsonl.

Writes DIR/round2_report.md and DIR/round2.json (DIR defaults to this directory) and prints the result line.

It refuses to run (exit code 2, nothing written) when compare.py would refuse (validator, policy hash), or when
one of the four frozen files does not have the sha256 recorded in the prereg. A missing or malformed sidecar does
not stop the scoring: it is reported, with every item counted as a mismatch.

`--demo-policy-hash HASH` scores files that were read under an earlier policy hash (round 1's). Its output is
marked as a demonstration and is not a result. Round 2 is scored without it.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parent
BENCH = D.parent
PREREG = BENCH / "READING_POLICY_PREREG.md"
ROUND1_RECORD = D / "agreement.json"
FROZEN = ("benchmark/policy_dev/compare.py", "benchmark/reading_schema.py", "benchmark/reading_layer_b.py",
          "benchmark/policy_dev/score_round2.py")
STRIPPED_FIELDS = ("id", "sentence", "scheme", "hypotheses", "location")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cmp = _load("policy_dev_compare", D / "compare.py")
schema = cmp.schema
layer_b = _load("reading_layer_b", BENCH / "reading_layer_b.py")
Refusal = cmp.Refusal
MISSING_KINDS = (layer_b.CLASS_MISSING, layer_b.INSTANCE_MISSING)


# ------------------------------------------------------------------ what the prereg fixes

def _block(name: str, prereg=PREREG) -> str:
    text = Path(prereg).read_text()
    return text.split(f"<!-- {name}:begin -->", 1)[1].split(f"<!-- {name}:end -->", 1)[0]


def new_example_ids(prereg=PREREG) -> list:
    """The items the revision newly prints as examples (prereg section 8, marked block)."""
    return sorted(tok for tok in _block("new-examples", prereg).split("`")[1::2])


def recorded_scorer_hashes(prereg=PREREG) -> dict:
    """{repository path: sha256} of the frozen files, from the marked block of prereg section 9."""
    out = {}
    for line in _block("scorer-hashes", prereg).splitlines():
        tok = line.split("`")
        if len(tok) >= 4:
            out[tok[1]] = tok[3]
    return out


def scorer_hashes() -> dict:
    return {rel: cmp.sha256_file(BENCH.parent / rel) for rel in FROZEN}


def check_frozen(prereg=PREREG) -> dict:
    """The four frozen files must have the recorded hashes. Returns them, or refuses."""
    now, recorded = scorer_hashes(), recorded_scorer_hashes(prereg)
    bad = [rel for rel in FROZEN if recorded.get(rel) != now[rel]]
    if bad:
        raise Refusal("these files do not have the sha256 recorded in section 9 of the prereg: " + ", ".join(bad))
    return now


def round1_bar_ids(record=ROUND1_RECORD) -> list:
    """The items of the round-1 bar subset, from the committed round-1 record."""
    rows = json.loads(Path(record).read_text())["items"]
    return [r["id"] for r in rows if r["in_S"] and not r["excluded"]]


# ------------------------------------------------------------------ field lengths (section 9, point 3)

def field_length(value) -> int:
    """Length of one stripped field as a reader reports it: the number of characters of a string; for a field
    that is not a string (a list or an object), the number of characters of json.dumps(value, ensure_ascii=False)
    with Python's default separators."""
    return len(value) if isinstance(value, str) else len(json.dumps(value, ensure_ascii=False))


def expected_lengths(items_path) -> dict:
    out = {}
    for row in Path(items_path).read_text().splitlines():
        if row.strip():
            item = json.loads(row)
            out[item["id"]] = {f: field_length(item[f]) for f in STRIPPED_FIELDS}
    return out


def check_lengths(sidecar_path, reader: str, items_path) -> dict:
    """Compare one reader's sidecar {"reader": <label>, "lengths": {<id>: {<field>: <int>, ...}, ...}} with the
    items file. Every mismatch is listed. An unreadable or malformed sidecar counts every item as a mismatch."""
    want = expected_lengths(items_path)
    out = {"reader": reader, "file": str(sidecar_path), "readable": True, "n_items": len(want),
           "problems": [], "mismatches": []}
    try:
        obj = json.loads(Path(sidecar_path).read_text())
        got = obj["lengths"]
        if not isinstance(got, dict):
            raise ValueError("`lengths` is not an object")
    except (OSError, ValueError, KeyError, TypeError) as err:
        out["readable"] = False
        out["problems"].append(f"sidecar cannot be read: {err}")
        out["mismatches"] = [{"id": i, "field": "*", "expected": None, "reported": None} for i in want]
        out["n_items_with_mismatch"] = len(want)
        return out
    if obj.get("reader") != reader:
        out["problems"].append(f"sidecar names reader {obj.get('reader')!r}, the readings file {reader!r}")
    for i in got:
        if i not in want:
            out["mismatches"].append({"id": i, "field": "*", "expected": None, "reported": "item not in the input"})
    for i, fields in want.items():
        row = got.get(i)
        if not isinstance(row, dict):
            out["mismatches"].append({"id": i, "field": "*", "expected": fields, "reported": None})
            continue
        for f, n in fields.items():
            v = row.get(f)
            if isinstance(v, bool) or not isinstance(v, int) or v != n:
                out["mismatches"].append({"id": i, "field": f, "expected": n, "reported": v})
        for f in row:
            if f not in fields:
                out["mismatches"].append({"id": i, "field": f, "expected": None, "reported": row[f]})
    out["n_items_with_mismatch"] = len({m["id"] for m in out["mismatches"]})
    return out


# ------------------------------------------------------------------ secondary endpoint (section 9, point 4)

def _entry_key(entry: dict) -> str:
    """The key under which two lookup results are the same entry: their canonical JSON."""
    return json.dumps(entry, sort_keys=True, ensure_ascii=False)


def secondary_item(a: dict, b: dict, lookup=None) -> list:
    """The outcomes one item contributes, from the two item forms (`item_form`, canonical order).

    Both readers give a reason code: nothing (the item is outside the endpoint, as it is outside the bar).
    One gives a reason code: the other reader's number of claims (at least 1), all `disagree`.
    Different numbers of claims: max(n1, n2), all `disagree`.
    Equal numbers n: n outcomes. `lookup` is applied to every claim on both sides, and the two lists of results
    are matched as multisets (key: the canonical JSON of the returned dict). The number of agreements is the
    size of the multiset intersection, so it does not depend on the order of the claims; the other claims are
    `disagree`. A matched entry is `agree_kind` if it is a kind, `agree_miss` if it is a missing-kind entry.
    Two misses with a different `why` have different keys and do not match.

    The list is in the canonical order of reader 1's claims: a claim of reader 1 whose entry reader 2 still has
    unmatched gives an agreement, any other gives `disagree`.

    The first draft paired the claims by position in the canonical order. The position of a claim depends on the
    other claims of the item and on fields the lookup never reads, so two claims sent to the same entry could be
    compared with the wrong partner and counted as disagreements. Corrected on 2026-11-29, before this file was
    frozen by a merge and before any round-2 reader existed."""
    lookup = layer_b.lookup if lookup is None else lookup
    ra, rb = "reason" in a, "reason" in b
    if ra and rb:
        return []
    if ra or rb:
        return ["disagree"] * max(1, len((b if ra else a)["claims"]))
    na, nb = len(a["claims"]), len(b["claims"])
    if na != nb:
        return ["disagree"] * max(na, nb)
    left = Counter(_entry_key(lookup(cb)) for cb in b["claims"])
    out = []
    for ca in a["claims"]:
        la = lookup(ca)
        key = _entry_key(la)
        if left[key] > 0:
            left[key] -= 1
            out.append("agree_miss" if la["kind"] in MISSING_KINDS else "agree_kind")
        else:
            out.append("disagree")
    return out


def secondary(pairs, lookup=None) -> dict:
    """Counts of the secondary endpoint over a list of (item form of R1, item form of R2)."""
    counts = {"agree_kind": 0, "agree_miss": 0, "disagree": 0}
    for a, b in pairs:
        for outcome in secondary_item(a, b, lookup):
            counts[outcome] += 1
    n = sum(counts.values())
    agree = counts["agree_kind"] + counts["agree_miss"]
    return {**counts, "n": n, "n_agree": agree, "rate": (agree / n if n else None)}


# ------------------------------------------------------------------ the score

SUBSETS = (
    ("bar", "S minus the 18 items minus the six new example items (THE BAR of round 2)"),
    ("S_minus_18_only", "(a) S minus the original 18 items only (reported, not the bar)"),
    ("round1_bar_in_S", "(b) the 219 round-1 bar items that are in round 2's S (reported, not the bar)"),
)


def score(r1_path, r2_path, l1_path, l2_path, items_path=None, pinned=None, new_examples=None,
          round1_bar=None, excluded_18=None) -> dict:
    """Everything the round-2 report holds. The keyword arguments exist so that the tests can run on synthetic
    items; the command line passes none of them except `pinned` in demonstration mode."""
    items_path = cmp.ITEMS if items_path is None else items_path
    ids = cmp.item_ids(items_path)
    e18 = list(cmp.EXCLUDED_18 if excluded_18 is None else excluded_18)
    new = list(new_example_ids() if new_examples is None else new_examples)
    r1bar = set(round1_bar_ids() if round1_bar is None else round1_bar)
    excluded = {
        "bar": e18 + new,
        "S_minus_18_only": e18,
        "round1_bar_in_S": [i for i in ids if i not in r1bar],
    }
    runs = {k: cmp.compare(r1_path, r2_path, items_path=items_path, excluded=ex, pinned=pinned)
            for k, ex in excluded.items()}
    base = runs["bar"]

    r1, r2 = (json.loads(Path(p).read_text()) for p in (r1_path, r2_path))
    forms = [(schema.item_form(a), schema.item_form(b)) for a, b in zip(r1["items"], r2["items"])]
    in_s = [("claims" in a) or ("claims" in b) for a, b in forms]

    out = {
        "prereg": "benchmark/READING_POLICY_PREREG.md, sections 2-4 and 9",
        "demonstration": pinned is not None,
        "policy_sha256": base["policy_sha256"],
        "items_file_sha256": base["items_file_sha256"],
        "readings": base["readings"],
        "n_items": base["n_items"],
        "n_S": base["sets"]["S"]["n"],
        "excluded_18": sorted(e18),
        "new_examples": sorted(new),
        "thresholds": base["thresholds"],
        "decision": base["decision"],
        "all_items": base["sets"]["all"],
        "subsets": {},
    }
    for key, _title in SUBSETS:
        run, ex = runs[key], set(excluded[key])
        stats, bar = run["sets"]["S_minus_18"], run["bar"]
        mask = [s and i not in ex for s, i in zip(in_s, ids)]
        out["subsets"][key] = {
            "n": stats["n"], "full": stats["full"], "closed": stats["closed"], "free_text": stats["free_text"],
            "measurable": bar["measurable"], "conditions": bar["conditions"], "result": bar["result"],
            "closed_part_conditions": bar["closed_part_conditions"],
            "secondary": secondary([p for p, m in zip(forms, mask) if m]),
            "ids": [i for i, m in zip(ids, mask) if m],
        }
    out["result"] = out["subsets"]["bar"]["result"]
    out["field_lengths"] = [check_lengths(p, r["reader"], items_path)
                            for p, r in ((l1_path, r1), (l2_path, r2))]
    out["items"] = [
        {"id": i, "in_S": s, "agree_full": a == b, "secondary": secondary_item(a, b)}
        for i, s, (a, b) in zip(ids, in_s, forms)
    ]
    return out


# ------------------------------------------------------------------ the report

def result_line(out: dict) -> str:
    bar = out["subsets"]["bar"]
    head = "DEMONSTRATION, NOT A RESULT: " if out["demonstration"] else "RESULT (round 2): "
    where = f"bar subset: S minus the 18 and the {len(out['new_examples'])} new example items, {bar['n']} items"
    if not bar["measurable"]:
        return f"{head}{cmp.NOT_MEASURABLE} ({where}; fewer than {cmp.MIN_ITEMS})"
    return f"{head}{bar['result'].upper()} ({where})"


def _sec(s: dict) -> str:
    if not s["n"]:
        return "0 claims"
    return (f"{s['n_agree']}/{s['n']} ({100 * s['rate']:.1f}%): agree on a kind {s['agree_kind']}, "
            f"agree on a miss {s['agree_miss']}, disagree {s['disagree']}")


def report(out: dict, hashes: dict) -> str:
    r, bar = out["readings"], out["subsets"]["bar"]
    met = (lambda ok: "yes" if ok else "no") if bar["measurable"] else (lambda ok: cmp.NOT_MEASURABLE)
    lines = [
        "# Reading policy, round 2: agreement of two readers",
        "",
        "Written by `benchmark/policy_dev/score_round2.py` from `benchmark/READING_POLICY_PREREG.md`, sections 2-4",
        "and 9. Every number is also in `round2.json`.",
        "",
    ]
    if out["demonstration"]:
        lines += ["**DEMONSTRATION. These files were read under an earlier policy hash. This is not a result of "
                  "round 2 and replaces no committed result.**", ""]
    lines += [
        f"- policy sha256: `{out['policy_sha256']}`",
        f"- reader 1: `{r[0]['reader']}`, file sha256 `{r[0]['sha256']}`",
        f"- reader 2: `{r[1]['reader']}`, file sha256 `{r[1]['sha256']}`",
        f"- items: {out['n_items']}; S (at least one reader gave a form): {out['n_S']}",
        "- scorer files: " + "; ".join(f"`{k}` `{v}`" for k, v in hashes.items()),
        "",
        "## The bar",
        "",
        result_line(out),
        "",
        "| condition on the bar subset | value | threshold | met |",
        "|---|---|---|---|",
        f"| full-form agreement | {cmp._frac(bar['full']['full_form'])} | at least 80% | "
        f"{met(bar['conditions']['full_form'])} |",
    ]
    for f in cmp.KAPPA_FIELDS:
        lines.append(f"| kappa on `{f}` | {cmp._kappa(bar['full']['kappa'][f])} | at least 0.7 | "
                     f"{met(bar['conditions'][f])} |")
    lines += ["", "New example items taken out of the bar subset: " + ", ".join(f"`{i}`" for i in out["new_examples"])
              + ".", "", "## The three subsets", "",
              "| subset | items | full form | closed part | kappa `property` | kappa `class_family` | "
              "meets the three thresholds |", "|---|---|---|---|---|---|---|"]
    for key, title in SUBSETS:
        s = out["subsets"][key]
        ok = cmp.NOT_MEASURABLE if not s["measurable"] else ("yes" if s["conditions"]["all"] else "no")
        lines.append(f"| {title} | {s['n']} | {cmp._frac(s['full']['full_form'])} | "
                     f"{cmp._frac(s['closed']['full_form'])} | {cmp._kappa(s['full']['kappa']['property'])} | "
                     f"{cmp._kappa(s['full']['kappa']['class_family'])} | {ok} |")
    a = out["all_items"]
    lines += ["", f"All {out['n_items']} items (reported, not the bar): full form {cmp._frac(a['full']['full_form'])}, "
              f"closed part {cmp._frac(a['closed']['full_form'])}. Form or reason code: same decision on "
              f"{cmp._frac(out['decision']['agreement'])}, kappa {cmp._kappa(out['decision']['kappa'])}.",
              "", "## Secondary endpoint (reported beside the bar, not part of pass or fail)", "",
              "Share of scored claims that both readers send to the same layer-B entry: within an item, the "
              "`lookup` results of the two readers are matched as multisets, whatever the order of the claims.", ""]
    for key, title in SUBSETS:
        lines.append(f"- {title}: {_sec(out['subsets'][key]['secondary'])}")
    lines += ["", "## Field lengths reported by the readers", ""]
    for c in out["field_lengths"]:
        lines.append(f"- reader `{c['reader']}`: {len(c['mismatches'])} mismatch(es) in "
                     f"{c['n_items_with_mismatch']} of {c['n_items']} items"
                     + ("" if c["readable"] else " (the sidecar could not be read)")
                     + "".join(f"; {p}" for p in c["problems"]))
        for m in c["mismatches"][:400] if c["readable"] else []:
            lines.append(f"  - `{m['id']}` `{m['field']}`: expected {m['expected']}, reported {m['reported']}")
    lines += ["", f"## Per field, on the bar subset ({bar['n']} items)", "",
              "| field | full form (strict) | closed part |", "|---|---|---|"]
    for f in cmp.FIELDS:
        lines.append(f"| `{f}` | {cmp._frac(bar['full']['fields'][f])} | {cmp._frac(bar['closed']['fields'][f])} |")
    ft = bar["free_text"]
    differ = ", ".join(f"`{f}` {n}" for f, n in ft["differ_in_field"].items() if n) or "none"
    lines += ["", f"Free-text part: of the {ft['n_agree_closed']} items that agree on the closed part, "
              f"{ft['n_still_differ']} still differ in the full form. Fields in which they differ: {differ}.", ""]
    return "\n".join(lines)


def main(argv: list) -> int:
    args = list(argv)
    out_dir, pinned = D, None
    for flag in ("--out", "--demo-policy-hash"):
        if flag in args:
            i = args.index(flag)
            if i + 1 >= len(args):
                print(__doc__)
                return 2
            if flag == "--out":
                out_dir = Path(args[i + 1])
            else:
                pinned = args[i + 1]
            del args[i:i + 2]
    if len(args) != 4 or args[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    if pinned is not None and out_dir.resolve() == D:
        print("REFUSED: a demonstration is not written into benchmark/policy_dev; give --out DIR")
        return 2
    try:
        hashes = check_frozen()
        out = score(*args, pinned=pinned)
    except Refusal as err:
        print(f"REFUSED: {err}")
        return 2
    out["scorer_sha256"] = hashes
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "round2.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    (out_dir / "round2_report.md").write_text(report(out, hashes))
    print(result_line(out))
    for c in out["field_lengths"]:
        print(f"field lengths, reader {c['reader']}: {len(c['mismatches'])} mismatch(es)")
    print(f"wrote {out_dir / 'round2_report.md'} and {out_dir / 'round2.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
