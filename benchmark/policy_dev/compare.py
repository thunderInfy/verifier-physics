"""Score the agreement of two readers under benchmark/READING_POLICY.md.

Usage: python3 -I benchmark/policy_dev/compare.py R1.json R2.json [--out DIR]

Implements sections 2-4 of benchmark/READING_POLICY_PREREG.md and nothing else. It was written before any reading
existed. Writes DIR/agreement_report.md and DIR/agreement.json (DIR defaults to this directory) and prints the
result line. Standard library only; the compared form is `item_form` of benchmark/reading_schema.py.

Round 1 was scored with this script on 2026-11-28 and its two output files in this directory are the record of
that round. Since the amendment of 2026-11-29 (prereg section 9) the command line refuses to overwrite them, and
`item_form` breaks ties of its sort key by the canonical JSON of the claim (a total order). Round 2 is scored by
score_round2.py, which calls `compare` below.

It refuses to run (exit code 2, nothing written) when
  - either file fails the validator against the ids of stripped_all.jsonl (every item, once, in that order),
  - either file names a policy_sha256 other than the pinned one (the last entry of the prereg's hash list),
  - benchmark/READING_POLICY.md itself no longer has the pinned hash.

Where the prereg leaves a detail open, the stricter reading is implemented; each such choice is listed in
README.md of this directory ("choices made before any reading existed") and marked `choice N` below.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

D = Path(__file__).resolve().parent
BENCH = D.parent
ITEMS = D / "stripped_all.jsonl"
POLICY = BENCH / "READING_POLICY.md"
PREREG = BENCH / "READING_POLICY_PREREG.md"

# Prereg section 3: the items the policy prints as worked examples or reason-code examples.
EXCLUDED_18 = (
    "barsukow_uzh_notes:01", "barsukow_uzh_notes:13", "barsukow_uzh_notes:14",
    "borges_costa_don_2006_wenoz:03",
    "gottlieb_shu_1998_tvdrk:09",
    "gottlieb_shu_tadmor_2001_ssp:12",
    "henrick_aslam_powers_2005_mapped:03",
    "jiang_shu_1995_weno:01",
    "kurganov_tadmor_2000_central:07",
    "mfa_oslo_notes:02", "mfa_oslo_notes:04", "mfa_oslo_notes:14", "mfa_oslo_notes:16", "mfa_oslo_notes:19",
    "tadmor_1987_viscosity:02",
    "zhang_shu_2010_maxprinciple:01", "zhang_shu_2010_maxprinciple:15", "zhang_shu_2010_maxprinciple:16",
)
MIN_ITEMS = 30                    # below this the bar subset is "not measurable"
BAR_FULL = Fraction(80, 100)      # full-form agreement, at least
BAR_KAPPA = Fraction(7, 10)       # kappa on property and on class_family, at least
KAPPA_FIELDS = ("property", "class_family")
WORD_ORDERS = ("high", "arbitrary")  # the two closed words an `order` may be (policy rule 5.2)
NOT_DEFINED = "not defined"
NOT_MEASURABLE = "not measurable"


class Refusal(Exception):
    """The inputs are not what the prereg allows to be compared."""


def _load_schema():
    spec = importlib.util.spec_from_file_location("reading_schema", BENCH / "reading_schema.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


schema = _load_schema()
FIELDS = schema.FORM_FIELDS


def sha256_file(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pinned_policy_hash(prereg=PREREG) -> str:
    """The policy in force: the last entry of the prereg's hash list."""
    block = Path(prereg).read_text().split("<!-- policy-hashes:begin -->", 1)[1]
    block = block.split("<!-- policy-hashes:end -->", 1)[0]
    lines = [ln for ln in block.splitlines() if ln.strip()]
    return lines[-1].split("`")[1]


def item_ids(items_path=ITEMS) -> list[str]:
    return [json.loads(r)["id"] for r in Path(items_path).read_text().splitlines() if r.strip()]


# ------------------------------------------------------------------ forms, full and closed (prereg 2 and 4)

def closed_claim(f: dict) -> dict:
    """A claim form with its free text masked (prereg 4): every `other:<text>` value becomes `other:*`, every
    symbol string `*`, every `changes` object `*`. Nothing is re-sorted afterwards (choice 5)."""
    def other(v):
        if isinstance(v, str) and v.startswith("other:"):
            return "other:*"
        if isinstance(v, list):
            return [other(x) for x in v]
        if isinstance(v, dict):
            return {k: other(x) for k, x in v.items()}
        return v

    g = other(json.loads(json.dumps(f)))
    # choice 4: a symbol string is a string in a slot that holds "an integer or a symbol". Integers stay as
    # they are, and so do the two closed words of `order`.
    for k in schema.CLASS_PARAMS_SYMBOLIC:
        if isinstance(g["class_params"].get(k), str):
            g["class_params"][k] = "*"
    order = g["property_params"].get("order")
    if isinstance(order, str) and order not in WORD_ORDERS:
        g["property_params"]["order"] = "*"
    for alt in g["alternative"]:
        if "changes" in alt:
            alt["changes"] = "*"
    return g


def closed_form(form: dict) -> dict:
    if "reason" in form:
        return form
    return {"claims": [closed_claim(f) for f in form["claims"]]}


def field_agrees(a: dict, b: dict, field: str) -> bool:
    """Per-field rule of prereg 2 on two item forms. Both reason codes: the field's value is the code
    (choice 1). One reason code and one form, or a different number of claims: disagreement."""
    if "reason" in a or "reason" in b:
        return a == b
    if len(a["claims"]) != len(b["claims"]):
        return False
    return [c[field] for c in a["claims"]] == [c[field] for c in b["claims"]]


def category(form: dict, field: str) -> str:
    """Kappa category of an item for one field: `reason:<code>`, or the list of the field's values over the
    claims in the canonical order, written as JSON so that two different lists never share a category."""
    if "reason" in form:
        return "reason:" + form["reason"]
    return json.dumps([c[field] for c in form["claims"]], sort_keys=True, ensure_ascii=False)


def decision(form: dict) -> str:
    return "reason:" + form["reason"] if "reason" in form else "form"


# ------------------------------------------------------------------ statistics

def kappa(pairs) -> dict:
    """Cohen's kappa of a list of (category of R1, category of R2), in exact arithmetic.
    kappa = (p_o - p_e) / (1 - p_e), p_o = share of equal pairs, p_e = sum over categories of
    (share of R1 in it) * (share of R2 in it). Not defined when there is no item or p_e = 1."""
    n = len(pairs)
    if n == 0:
        return {"n": 0, "p_o": None, "p_e": None, "kappa": None, "kappa_exact": None, "defined": False}
    c1, c2 = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    p_o = Fraction(sum(a == b for a, b in pairs), n)
    p_e = sum(Fraction(c1[k] * c2[k], n * n) for k in c1)
    out = {"n": n, "p_o": str(p_o), "p_e": str(p_e), "categories": len(set(c1) | set(c2))}
    if p_e == 1:
        return {**out, "kappa": None, "kappa_exact": None, "defined": False}
    k = (p_o - p_e) / (1 - p_e)
    return {**out, "kappa": float(k), "kappa_exact": str(k), "defined": True}


def _count(flags) -> dict:
    flags = list(flags)
    n, a = len(flags), sum(flags)
    return {"n_agree": a, "n": n, "rate": (a / n if n else None)}


def view_stats(pairs) -> dict:
    """Full-form and per-field agreement and the two field kappas over a list of (form of R1, form of R2)."""
    return {
        "full_form": _count(a == b for a, b in pairs),
        "fields": {f: _count(field_agrees(a, b, f) for a, b in pairs) for f in FIELDS},
        "kappa": {f: kappa([(category(a, f), category(b, f)) for a, b in pairs]) for f in KAPPA_FIELDS},
    }


def free_text_stats(full_pairs, closed_pairs) -> dict:
    """Prereg 4, free-text part: among the items that agree on the closed part, how many still differ, and in
    which field. Also, per field, among the items whose closed value of that field agrees, how many agree on
    its full value."""
    both = list(zip(full_pairs, closed_pairs))
    agree_closed = [fp for fp, cp in both if cp[0] == cp[1]]
    out = {
        "n_agree_closed": len(agree_closed),
        "n_still_differ": sum(a != b for a, b in agree_closed),
        "differ_in_field": {f: sum(not field_agrees(a, b, f) for a, b in agree_closed) for f in FIELDS},
        "fields": {},
    }
    for f in FIELDS:
        sub = [fp for fp, cp in both if field_agrees(cp[0], cp[1], f)]
        out["fields"][f] = _count(field_agrees(a, b, f) for a, b in sub)
    return out


def meets_bar(stats: dict) -> dict:
    """The three conditions of prereg 3 on one set's statistics. An undefined kappa does not meet its
    condition (choice 3). Exact comparisons, no rounding."""
    full = stats["full_form"]
    ok_full = full["n"] > 0 and Fraction(full["n_agree"], full["n"]) >= BAR_FULL
    ok = {"full_form": ok_full}
    for f in KAPPA_FIELDS:
        k = stats["kappa"][f]
        ok[f] = bool(k["defined"]) and Fraction(k["kappa_exact"]) >= BAR_KAPPA
    ok["all"] = all(ok.values())
    return ok


# ------------------------------------------------------------------ the comparison

def load_readings(path, ids, pinned) -> dict:
    try:
        obj = json.loads(Path(path).read_text())
    except (OSError, ValueError) as err:
        raise Refusal(f"{path}: cannot be read as JSON ({err})")
    errors = schema.validate_file(obj, ids)
    if errors:
        shown = "\n  ".join(errors[:20])
        raise Refusal(f"{path}: fails benchmark/reading_schema.py with {len(errors)} error(s):\n  {shown}")
    if obj["policy_sha256"] != pinned:
        raise Refusal(f"{path}: policy_sha256 {obj['policy_sha256']} is not the pinned policy hash {pinned}")
    return obj


def compare(r1_path, r2_path, items_path=None, excluded=None, pinned=None) -> dict:
    """Every number of the report. `items_path` and `excluded` are arguments so that the tests can run on
    synthetic items; the command line always uses stripped_all.jsonl and the 18 items of the prereg.
    score_round2.py calls this with the round-2 exclusion lists (prereg section 9). `pinned` is given only to
    re-run an earlier round's files under the policy hash they were read under (a demonstration, never a
    result); then the policy file on disk is not checked."""
    items_path = ITEMS if items_path is None else items_path
    excluded = EXCLUDED_18 if excluded is None else excluded
    if pinned is None:
        pinned = pinned_policy_hash()
        if sha256_file(POLICY) != pinned:
            raise Refusal("benchmark/READING_POLICY.md does not have the pinned hash (last entry of the "
                          "prereg's list)")
    ids = item_ids(items_path)
    r1, r2 = load_readings(r1_path, ids, pinned), load_readings(r2_path, ids, pinned)
    excluded = set(excluded)

    full = [(schema.item_form(a), schema.item_form(b)) for a, b in zip(r1["items"], r2["items"])]
    closed = [(closed_form(a), closed_form(b)) for a, b in full]
    in_s = [("claims" in a) or ("claims" in b) for a, b in full]
    sets = {
        "all": [True] * len(ids),
        "S": in_s,
        "S_minus_18": [s and i not in excluded for s, i in zip(in_s, ids)],
    }

    out = {
        "prereg": "benchmark/READING_POLICY_PREREG.md, sections 2-4",
        "policy_sha256": pinned,
        "items_file_sha256": sha256_file(items_path),
        "readings": [{"reader": r["reader"], "sha256": sha256_file(p)} for r, p in ((r1, r1_path), (r2, r2_path))],
        "n_items": len(ids),
        "excluded_listed": sorted(excluded),
        "excluded_in_S": sorted(i for s, i in zip(in_s, ids) if s and i in excluded),
        "thresholds": {"full_form": float(BAR_FULL), "kappa": float(BAR_KAPPA), "min_items": MIN_ITEMS},
        "decision": {
            "counts": [dict(sorted(Counter(decision(p[k]) for p in full).items())) for k in (0, 1)],
            "agreement": _count(decision(a) == decision(b) for a, b in full),
            "kappa": kappa([(decision(a), decision(b)) for a, b in full]),
        },
        "sets": {},
    }
    for name, mask in sets.items():
        fp = [p for p, m in zip(full, mask) if m]
        cp = [p for p, m in zip(closed, mask) if m]
        out["sets"][name] = {"n": len(fp), "full": view_stats(fp), "closed": view_stats(cp),
                             "free_text": free_text_stats(fp, cp)}

    bar_set = out["sets"]["S_minus_18"]
    measurable = bar_set["n"] >= MIN_ITEMS
    conditions = meets_bar(bar_set["full"])
    out["bar"] = {
        "set": "S_minus_18", "n": bar_set["n"], "measurable": measurable, "conditions": conditions,
        "result": NOT_MEASURABLE if not measurable else ("passed" if conditions["all"] else "failed"),
        # Prereg 4, for placing the single revision if the bar fails: the same conditions on the closed part.
        "closed_part_conditions": meets_bar(bar_set["closed"]),
    }
    out["items"] = [
        {"id": i, "in_S": s, "excluded": i in excluded,
         "agree_full": fa == fb, "agree_closed": ca == cb,
         "fields_differ_full": [f for f in FIELDS if not field_agrees(fa, fb, f)],
         "fields_differ_closed": [f for f in FIELDS if not field_agrees(ca, cb, f)]}
        for i, s, (fa, fb), (ca, cb) in zip(ids, in_s, full, closed)
    ]
    return out


# ------------------------------------------------------------------ the report

def _frac(c: dict) -> str:
    if not c["n"]:
        return "0/0"
    return f"{c['n_agree']}/{c['n']} ({100 * c['rate']:.1f}%)"


def _kappa(k: dict) -> str:
    return f"{k['kappa']:.3f}" if k["defined"] else NOT_DEFINED


def result_line(out: dict) -> str:
    bar = out["bar"]
    if not bar["measurable"]:
        return (f"RESULT: {NOT_MEASURABLE} (the bar subset, S minus the 18 listed items, has {bar['n']} items; "
                f"fewer than {MIN_ITEMS})")
    return f"RESULT: {bar['result'].upper()} (bar subset: S minus the 18 listed items, {bar['n']} items)"


SET_TITLES = {
    "S_minus_18": "S minus the 18 listed items (the bar subset)",
    "S": "S with the 18 items left in (reported, not the bar)",
    "all": "All items (reported, not the bar)",
}


def report(out: dict) -> str:
    r = out["readings"]
    bar, b = out["bar"], out["sets"]["S_minus_18"]
    lines = [
        "# Reading policy: agreement of two readers",
        "",
        "Written by `benchmark/policy_dev/compare.py` from the rules of `benchmark/READING_POLICY_PREREG.md`,",
        "sections 2-4. Every number is also in `agreement.json`.",
        "",
        f"- policy sha256: `{out['policy_sha256']}`",
        f"- reader 1: `{r[0]['reader']}`, file sha256 `{r[0]['sha256']}`",
        f"- reader 2: `{r[1]['reader']}`, file sha256 `{r[1]['sha256']}`",
        f"- items: {out['n_items']}; S (at least one reader gave a form): {out['sets']['S']['n']}; "
        f"of the 18 listed items, {len(out['excluded_in_S'])} are in S; bar subset: {bar['n']}",
        "",
        "## The bar",
        "",
        result_line(out),
        "",
        "| condition on the bar subset | value | threshold | met |",
        "|---|---|---|---|",
    ]
    met = (lambda ok: "yes" if ok else "no") if bar["measurable"] else (lambda ok: NOT_MEASURABLE)
    lines.append(f"| full-form agreement | {_frac(b['full']['full_form'])} | at least 80% | "
                 f"{met(bar['conditions']['full_form'])} |")
    for f in KAPPA_FIELDS:
        lines.append(f"| kappa on `{f}` | {_kappa(b['full']['kappa'][f])} | at least 0.7 | "
                     f"{met(bar['conditions'][f])} |")
    lines += [
        "",
        f"A subset of fewer than {MIN_ITEMS} items is \"{NOT_MEASURABLE}\", not \"passed\". A kappa that is "
        f"{NOT_DEFINED} does not meet its condition.",
        "",
        "Closed part alone on the bar subset (prereg section 4; this places the revision if the bar fails, it is "
        "not the bar): "
        + (NOT_MEASURABLE if not bar["measurable"] else
           ("meets the three thresholds" if bar["closed_part_conditions"]["all"]
            else "does not meet the three thresholds")) + ".",
        "",
        "## Form or reason code, over all items",
        "",
        f"- reader 1: " + ", ".join(f"{c} {n}" for c, n in out["decision"]["counts"][0].items()),
        f"- reader 2: " + ", ".join(f"{c} {n}" for c, n in out["decision"]["counts"][1].items()),
        f"- same decision: {_frac(out['decision']['agreement'])}; kappa {_kappa(out['decision']['kappa'])}",
    ]
    for name in ("S_minus_18", "S", "all"):
        s = out["sets"][name]
        ft = s["free_text"]
        lines += [
            "",
            f"## {SET_TITLES[name]}: {s['n']} items",
            "",
            "| | full form (strict) | closed part | free text: agree, among items whose closed value agrees |",
            "|---|---|---|---|",
            f"| **whole form** | {_frac(s['full']['full_form'])} | {_frac(s['closed']['full_form'])} | "
            f"{ft['n_agree_closed'] - ft['n_still_differ']}/{ft['n_agree_closed']} |",
        ]
        for f in FIELDS:
            lines.append(f"| `{f}` | {_frac(s['full']['fields'][f])} | {_frac(s['closed']['fields'][f])} | "
                         f"{ft['fields'][f]['n_agree']}/{ft['fields'][f]['n']} |")
        for f in KAPPA_FIELDS:
            lines.append(f"| kappa `{f}` | {_kappa(s['full']['kappa'][f])} | {_kappa(s['closed']['kappa'][f])} | |")
        differ = ", ".join(f"`{f}` {n}" for f, n in ft["differ_in_field"].items() if n) or "none"
        lines += [
            "",
            f"Free-text part: of the {ft['n_agree_closed']} items that agree on the closed part, "
            f"{ft['n_still_differ']} still differ in the full form. Fields in which they differ: {differ}.",
        ]
    lines += [
        "",
        "## How to read this",
        "",
        "- Full form: the compared forms (`item_form`) are equal as JSON. Any `other:` text, symbol string or",
        "  `changes` object that is not string-identical is a disagreement.",
        "- Closed part: the same after every `other:<text>` is replaced by `other:*`, every symbol string by `*`",
        "  and every `changes` object by `*`.",
        "- Per field: the list of the field's values over the item's claims in the canonical order. A different",
        "  number of claims, or one reason code against one form, is a disagreement in every field.",
        "- Kappa categories: that list for the field, or `reason:<code>`. Kappa is not defined when the expected",
        "  agreement is 1.",
        "- The choices made where the prereg is silent are listed in `benchmark/policy_dev/README.md`.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    args = list(argv)
    out_dir = D
    if "--out" in args:
        i = args.index("--out")
        out_dir = Path(args[i + 1])
        del args[i:i + 2]
    if len(args) != 2 or args[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    if out_dir.resolve() == D and (D / "agreement.json").exists():
        # agreement.json and agreement_report.md in this directory are the round-1 record (prereg section 9)
        print("REFUSED: this directory holds the round-1 record; give --out DIR, or use score_round2.py for round 2")
        return 2
    try:
        out = compare(args[0], args[1])
    except Refusal as err:
        print(f"REFUSED: {err}")
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "agreement.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    (out_dir / "agreement_report.md").write_text(report(out))
    print(result_line(out))
    print(f"wrote {out_dir / 'agreement_report.md'} and {out_dir / 'agreement.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
