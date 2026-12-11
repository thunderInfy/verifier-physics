"""Paper 2 non-model baseline: the O1 rule (plan entry 20261211T032608Z, R5 and OPEN O1). It sorts one sentence's
reading into "in full", "in part" or "none". It is one function per reading format, applied the same way to a
model reader and, later, to the baseline (whose output is in the layer-A format, typed by layer B).

Written from the definitions below BEFORE it was run on any reading; `report()` is what was run afterwards.

Definitions used (sources):
- Paper (papers/workshop-formalization-bottleneck/main.tex, section "Expressivity gaps"): of the clean sentences of
  sets 1-3 "the primary reader stated none in full and \\rn{blind.stated} in part or as a special case"; the sets
  table: "Stated: by the primary reader, none in full". So "stated" = in full + in part, and a special case
  (a narrowed reading) is "in part".
- Plan R5: "stated" means at least one claim that carries a kind: for sets 1-3 a named claim, for set 4 (and the
  baseline) a claim layer B typed.
- Plan O1: sets 1-3, readings with a `narrowing` note, relations other than `same`, or an unformalised entry are in
  part; set 4: direction and layer B.
- benchmark/outside/README.md ("Readings"): a reading is a conjunction of named claims with relation `same`,
  `necessary` or `sufficient` (and a `bridge` where the named claim is not literally the property); a reading may
  narrow the sentence, recorded in `narrowing` and (later sets) `narrowed`; each reading is scored against one
  expected field (`alone`, `with_hypotheses`) or `both`; a field without a reading has an item-level
  `unformalized` entry.
- benchmark/READING_POLICY.md: layer A records every determinate part of a sentence as a claim ("a reading is never
  left out"); an item is either claims or one layer-A reason code; layer B gives each claim a kind or one of the
  reasons `class_kind_missing`, `claim-kind-missing`; the lookup accepts no equivalence.

Rule, sets 1-3 format (`outcome_v1`): an item is
- "none" if no reading has a component with a `claim` (a named kind);
- "in full" if it has such a component and ALL of: (1) the readings cover both expected fields (a reading with
  field `both`, or readings for `alone` and for `with_hypotheses`); (2) the item has no item-level `unformalized`
  entry; and for every reading (3) every component carries a `claim` (no `unformalized` component), (4) every
  component's relation is `same`, (5) its `narrowing` is empty or absent and its `narrowed` list is empty or absent,
  (6) `states_sentence` is not false, (7) `instance_from_justification` is not true (the instance came from the
  justification, not from the sentence);
- "in part" otherwise.
Rule, layer-A format (`outcome_layer_a`), with each claim's layer-B result (`layer_b.kind`): an item is
- "none" if it is a reason item or no claim has a kind (kind not in REASONS_B);
- "in full" if every claim has a kind and every claim's direction is `sufficient` or `none` (a kind states the
  hypotheses as premises of the property, one direction; a typed `necessary` or `equivalent` claim would state
  only that direction);
- "in part" otherwise.
`reasons_v1` / `reasons_layer_a` list which of these conditions made a stated item "in part".
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
B = ROOT / "benchmark"
REASONS_B = ("class_kind_missing", "claim-kind-missing")
FULL, PART, NONE = "in full", "in part", "none"


# --- the rule ------------------------------------------------------------------------------------------------------

def _named(comp: dict) -> bool:
    return bool(comp.get("claim"))


def reasons_v1(item: dict) -> list[str]:
    """Sets 1-3 format: the conditions (1)-(7) that fail for this item; [] if none fails."""
    rs = item.get("readings") or []
    why = []
    fields = {r.get("field") for r in rs}
    if not ("both" in fields or {"alone", "with_hypotheses"} <= fields):
        why.append("field not covered")
    if item.get("unformalized"):
        why.append("item-level unformalised entry")
    for r in rs:
        comps = r.get("formalization") or []
        if any(not _named(c) for c in comps):
            why.append("unformalised component")
        if any(_named(c) and c.get("relation") != "same" for c in comps):
            why.append("relation other than same")
        if r.get("narrowing") or r.get("narrowed"):
            why.append("narrowing")
        if r.get("states_sentence") is False:
            why.append("states_sentence false")
        if r.get("instance_from_justification") is True:
            why.append("instance from justification")
    return list(dict.fromkeys(why))


def outcome_v1(item: dict) -> str:
    """Sets 1-3 format (benchmark/outside/README.md): in full / in part / none."""
    if not any(_named(c) for r in item.get("readings") or [] for c in r.get("formalization") or []):
        return NONE
    return PART if reasons_v1(item) else FULL


def _typed(claim: dict) -> bool:
    return claim.get("layer_b", {}).get("kind") not in (None, *REASONS_B)


def reasons_layer_a(item: dict) -> list[str]:
    """Layer-A format, typed by layer B: the conditions that fail for this item; [] if none fails."""
    if "reason" in item:
        return ["reason item"]
    cs = item.get("claims") or []
    why = []
    if any(not _typed(c) for c in cs):
        why.append("claim without a kind")
    if any(_typed(c) and c.get("direction") not in ("sufficient", "none") for c in cs):
        why.append("direction")
    return why


def outcome_layer_a(item: dict) -> str:
    """Layer-A format (benchmark/READING_POLICY.md), each claim carrying `layer_b`: in full / in part / none."""
    if "reason" in item or not any(_typed(c) for c in item.get("claims") or []):
        return NONE
    return PART if reasons_layer_a(item) else FULL


# --- the run on the existing primary reader outputs (plan R4a) -----------------------------------------------------

def _json(p: Path):
    return json.loads(p.read_text())


def _ids():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import make_dev_view as g
    return g


def primary_outcomes() -> dict[str, dict[str, tuple[str, list[str]]]]:
    """Per eval set (R4) and the dev split (R2): id -> (outcome, reasons) for the primary reader (R4a)."""
    g = _ids()
    ev = g.eval_ids()
    v1 = {e["id"]: e for e in _json(B / "outside" / "heldout_readings.json")["items"]}
    v1.update({e["id"]: e for e in _json(B / "outside" / "dev_readings.json")["items"]})
    v2 = {e["id"]: e for e in _json(B / "outside_v2" / "readings.json")["items"]}
    v3 = {e["id"]: e for e in _json(B / "outside_v3" / "readings.json")["items"]}
    v4 = {e["id"]: e for e in _json(B / "later_readings" / "layer_b_v4_r1.json")["items"]}
    old = {**v1, **v2, **v3}
    out = {}
    for s, src in (("1", old), ("2", old), ("3", old)):
        out[s] = {i: (outcome_v1(src[i]), reasons_v1(src[i])) for i in ev[s]}
    out["4"] = {i: (outcome_layer_a(v4[i]), reasons_layer_a(v4[i])) for i in ev["4"]}
    out["dev"] = {i: (outcome_v1(old[i]), reasons_v1(old[i])) for i in g.dev_ids()}
    return out


def report() -> str:
    o = primary_outcomes()
    g = _ids()
    lines = []
    for s in ("1", "2", "3", "4", "dev"):
        c = Counter(v[0] for v in o[s].values())
        lines.append(f"set {s}: {len(o[s])} sentences; in full {c[FULL]}, in part {c[PART]}, none {c[NONE]}")
    c13 = Counter(v[0] for s in "123" for v in o[s].values())
    lines.append(f"sets 1-3: {sum(c13.values())} sentences; in full {c13[FULL]}, in part {c13[PART]}, "
                 f"stated {c13[FULL] + c13[PART]}, none {c13[NONE]}")
    lines.append("stated sentences of sets 1-4, with the conditions that make each 'in part':")
    for s in ("1", "2", "3", "4"):
        for i, (k, why) in o[s].items():
            if k != NONE:
                lines.append(f"  set {s} {i}: {k}; {'; '.join(why) or '-'}")
    exposed = set(g.POLICY_QUOTED)
    dev = {i: v for i, v in o["dev"].items() if i not in exposed}
    a = [i for i, v in dev.items() if v[0] != NONE]
    b = [i for i, v in dev.items() if v[0] == FULL]
    lines.append(f"dev split (R6 denominators, exposed sentences excluded: {len(o['dev']) - len(dev)}): "
                 f"rate A denominator (primary stated in full or in part) {len(a)}; "
                 f"rate B denominator (primary stated in full) {len(b)}"
                 + ("; rate B has no denominator" if not b else ""))
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.write(report())
