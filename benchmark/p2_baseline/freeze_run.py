"""Paper 2 non-model baseline, STEP 3 (freeze): the frozen translator run on dev and on the synthetic probe ONLY.

Plan entry benchmark/prereg/20261211T032608Z-paper2-nonmodel-baseline-plan.md (R1a, R2b, R4b, R5, R6, O2, O3).
This script never reads an eval sentence: its translator inputs are benchmark/p2_baseline/dev_sentences.json and
benchmark/p2_baseline/probe/probe.json (with the key field `answer` removed before the translator sees an item).
It reads the primary reader's dev readings (R4a) for the rate-A denominator and the dev class tag (R4b).

Writes, under benchmark/p2_baseline/freeze/:
  dev_readings.json, dev_refusals.json        the translator's output on the 138 dev sentences, as it writes it
  probe_readings.json, probe_refusals.json    the same on the 20 probe sentences
  report.txt                                  every number of the freeze entry (below), deterministic

Typing (R1a): each baseline claim gets the layer-B entry of benchmark/reading_layer_b.py `apply(readings)`, the
call that made the set 4 typed files (no sentence argument). Scoring: score.py `outcome_layer_a` (O1).

    uv run python -I benchmark/p2_baseline/freeze_run.py           # write the files
    uv run python -I benchmark/p2_baseline/freeze_run.py --check   # exit 1 if any file differs
"""
from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
B = ROOT / "benchmark"
OUT = HERE / "freeze"
DEV = HERE / "dev_sentences.json"
PROBE = HERE / "probe" / "probe.json"
TRANSLATOR_INPUT_FIELDS = ("id", "sentence", "scheme", "hypotheses", "location")
REFUSAL_REASONS = ("class-of-schemes", "no-kind", "unparsed", "out-of-scope")   # R1, closed; never summed
# the layer-A fields compared between a baseline claim and a probe key claim (plus the layer-B kind)
CLAIM_FIELDS = ("scope", "class_family", "instance_name", "class_params", "property", "property_params",
                "quantifier", "polarity", "direction", "hypotheses")
# Per-item verdicts on the probe (freeze/probe_adjudication.md gives the reason for each; drafted by a worker, to
# be checked by the team, no specialist). Written after the run, as the adjudication rule requires: every probe item
# where the baseline's output and the key disagree. The freeze relabel entry split the freeze entry's "key-wrong"
# (same 5 items) into two labels:
#   key-field-error: the key has a field the sentence does not print; the baseline matched the corrected key.
#   kind-unreachable-under-frozen-layer-B: a spec-correct in-full sentence our frozen pipeline cannot type, a gap in
#     OUR registry / layer B, not an error in the key. Reported next to no-kind as "our omissions", never summed
#     with class-of-schemes.
# Both, and ambiguous, leave the rate-B denominator. The second field: True if the baseline's output is what the
# corrected key gives (meaningful for the two non-baseline-wrong labels only).
KEY_FIELD = "key-field-error"
UNREACHABLE = "kind-unreachable-under-frozen-layer-B"
ADJUDICATION = {
    "probe:01": ("baseline-wrong", False), "probe:02": ("baseline-wrong", False),
    "probe:03": (UNREACHABLE, True), "probe:04": ("baseline-wrong", False),
    "probe:05": (UNREACHABLE, True), "probe:06": ("baseline-wrong", False),
    "probe:07": (UNREACHABLE, True), "probe:08": ("baseline-wrong", False),
    "probe:09": ("baseline-wrong", False), "probe:10": ("baseline-wrong", False),
    "probe:11": ("baseline-wrong", False), "probe:12": ("baseline-wrong", False),
    "probe:13": ("baseline-wrong", False), "probe:14": ("baseline-wrong", False),
    "probe:15": ("baseline-wrong", False), "probe:16": (KEY_FIELD, True),
    "probe:17": ("baseline-wrong", False), "probe:18": ("baseline-wrong", False),
    "probe:19": ("baseline-wrong", False), "probe:20": (UNREACHABLE, True),
}
VERDICTS = (KEY_FIELD, UNREACHABLE, "baseline-wrong", "ambiguous")
OUT_OF_DENOMINATOR = (KEY_FIELD, UNREACHABLE, "ambiguous")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def modules():
    tr = _load("p2_translator", HERE / "translator.py")
    sc = _load("p2_score", HERE / "score.py")
    lb = _load("p2_reading_layer_b", B / "reading_layer_b.py")
    dv = _load("p2_make_dev_view", HERE / "make_dev_view.py")
    rd = _load("p2_run_dev", B / "outside" / "run_dev.py")
    return tr, sc, lb, dv, rd


def _json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def _dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=1) + "\n"     # the translator's own output format


def translator_inputs(items: list[dict]) -> list[dict]:
    return [{k: it[k] for k in TRANSLATOR_INPUT_FIELDS} for it in items]


def run_translator(tr, items):
    readings, refusals = tr.translate(translator_inputs(items))
    return readings, refusals


# --- dev: primary reader (R4a) ---------------------------------------------------------------------------------------

def primary_dev(dv) -> dict[str, dict]:
    """id -> the primary reader's item for the 138 dev ids (dev_readings for (i), heldout_readings for (ii),
    outside_v2/readings for (iii))."""
    src = {}
    for p in (B / "outside" / "heldout_readings.json", B / "outside" / "dev_readings.json",
              B / "outside_v2" / "readings.json"):
        src.update({e["id"]: e for e in _json(p)["items"]})
    return {i: src[i] for i in dv.dev_ids()}


def reader_class_tag(item: dict, rd) -> bool:
    """R4b, sets 1-3 form, applied to a dev item: an unformalised entry whose primary reason is scheme-class."""
    return any(rd.primary(u["reasons"]) == "scheme-class" for u in item.get("unformalized") or [])


# --- helpers ---------------------------------------------------------------------------------------------------------

def refusal_rows(refusals: list[dict]) -> list[str]:
    lines = []
    for scope in ("whole", "part"):
        c = Counter(r["reason"] for r in refusals if r["scope"] == scope)
        for reason in REFUSAL_REASONS:
            lines.append(f"  {scope:5s} {reason:16s} {c[reason]}")
    return lines


def untyped_claims(typed: dict, lb) -> list[tuple[str, int, str]]:
    out = []
    for it in typed["items"]:
        for k, c in enumerate(it.get("claims", [])):
            if c["layer_b"]["kind"] in (lb.CLASS_MISSING, lb.INSTANCE_MISSING):
                out.append((it["id"], k, c["layer_b"]["why"]))
    return out


def sidecar_errors(sentences: list[dict], readings: dict, refusals: list[dict]) -> list[str]:
    """The O2 checks: reasons in the closed list; a reason item has exactly one whole refusal and no claims; a part
    refusal belongs to an id with claims; every span is a substring of its sentence."""
    errs = []
    text = {s["id"]: s["sentence"] for s in sentences}
    items = {it["id"]: it for it in readings["items"]}
    for r in refusals:
        if r["reason"] not in REFUSAL_REASONS:
            errs.append(f"{r['id']}: reason {r['reason']} not in the closed list")
        if r["scope"] not in ("whole", "part"):
            errs.append(f"{r['id']}: scope {r['scope']}")
        if r["scope"] == "part" and not items[r["id"]].get("claims"):
            errs.append(f"{r['id']}: part refusal on an id without claims")
        if r["span"] not in text[r["id"]]:
            errs.append(f"{r['id']}: span not a substring of the sentence")
    for i, it in items.items():
        whole = [r for r in refusals if r["id"] == i and r["scope"] == "whole"]
        if "reason" in it and (len(whole) != 1 or it.get("claims")):
            errs.append(f"{i}: reason item without exactly one whole refusal")
        if "claims" in it and whole:
            errs.append(f"{i}: whole refusal on an id with claims")
    return errs


def project(claim: dict) -> dict:
    p = {k: claim.get(k) for k in CLAIM_FIELDS}
    p["hypotheses"] = sorted(p["hypotheses"] or [])
    p["kind"] = claim["layer_b"]["kind"]
    p["negated"] = bool(claim["layer_b"].get("negated", False))
    return p


def claim_diff(base: list[dict], key: list[dict]) -> list[str]:
    """Field differences between the baseline's claims and the key's, claim by claim in order (both sides are
    projected on CLAIM_FIELDS + kind + negated). [] = the same reading."""
    if len(base) != len(key):
        return [f"claim count {len(base)} vs key {len(key)}"]
    out = []
    for n, (b, k) in enumerate(zip(map(project, base), map(project, key))):
        for f in b:
            if b[f] != k[f]:
                out.append(f"claim {n} {f}: {json.dumps(b[f], ensure_ascii=False, sort_keys=True)} vs key "
                           f"{json.dumps(k[f], ensure_ascii=False, sort_keys=True)}")
    return out


# --- the run ---------------------------------------------------------------------------------------------------------

def build() -> dict[str, str]:
    tr, sc, lb, dv, rd = modules()
    dev = _json(DEV)
    probe = _json(PROBE)["items"]
    files, rep = {}, []

    # dev
    dev_r, dev_f = run_translator(tr, dev)
    files["dev_readings.json"], files["dev_refusals.json"] = _dump(dev_r), _dump(dev_f)
    dev_t = lb.apply(dev_r)
    dev_text = {s["id"]: s["sentence"] for s in dev}
    dev_t_s = lb.apply(dev_r, dev_text)
    base = {it["id"]: sc.outcome_layer_a(it) for it in dev_t["items"]}
    prim_items = primary_dev(dv)
    prim = {i: sc.outcome_v1(e) for i, e in prim_items.items()}
    exposed = set(dv.POLICY_QUOTED)
    ids = [i for i in dv.dev_ids() if i not in exposed]

    rep.append("FREEZE RUN (dev split and synthetic probe only; no eval sentence is read)")
    rep.append("")
    rep.append(f"dev: {len(dev)} sentences; exposed (R2b) among them: {len(dev) - len(ids)}")
    c = Counter(base[i] for i in ids)
    rep.append(f"baseline on dev (layer B typed, score.py outcome_layer_a): in full {c[sc.FULL]}, "
               f"in part {c[sc.PART]}, none {c[sc.NONE]}")
    n_claims = sum(len(it.get("claims", [])) for it in dev_r["items"])
    rep.append(f"baseline claims on dev: {n_claims}; refusal rows (each reason its own row, never summed):")
    rep.extend(refusal_rows(dev_f))
    un = untyped_claims(dev_t, lb)
    rep.append(f"  claims layer B leaves untyped (R1a; reported apart from the translator's no-kind): {len(un)}")
    for i, k, why in un:
        rep.append(f"    {i} claim {k}: {why}")
    kinds = Counter(c["layer_b"]["kind"] for it in dev_t["items"] for c in it.get("claims", []))
    rep.append("  layer-B kinds of the baseline's dev claims: "
               + ", ".join(f"{k} {n}" for k, n in sorted(kinds.items(), key=lambda kv: (-kv[1], kv[0]))))
    moved = [it["id"] for it, it2 in zip(dev_t["items"], dev_t_s["items"])
             if [c["layer_b"] for c in it.get("claims", [])] != [c["layer_b"] for c in it2.get("claims", [])]]
    rep.append(f"  dev items whose typing changes if the sentence is passed to layer B (amendment (c)): "
               f"{len(moved)}{': ' + ', '.join(moved) if moved else ''}")
    errs = sidecar_errors(dev, dev_r, dev_f)
    rep.append(f"  O2 sidecar checks on dev: {len(errs)} errors" + "".join(f"\n    {e}" for e in errs))

    a_den = [i for i in ids if prim[i] != sc.NONE]
    a_num = [i for i in a_den if base[i] != sc.NONE]
    rep.append("")
    rep.append(f"R6 rate A: of the {len(a_den)} dev sentences the primary reader stated in full or in part, the "
               f"baseline states at least in part {len(a_num)}/{len(a_den)} = {100 * len(a_num) / len(a_den):.1f}%; "
               f"floor 50% (a judgment threshold, not calibrated): {'MET' if 2 * len(a_num) >= len(a_den) else 'NOT MET'}")
    rep.append("  per sentence (id: primary reader / baseline):")
    for i in a_den:
        rep.append(f"    {i}: {prim[i]} / {base[i]}")
    b_den = [i for i in ids if prim[i] == sc.FULL]
    if b_den:
        b_num = [i for i in b_den if base[i] == sc.FULL]
        rep.append(f"C3 (dev rate B): {len(b_num)}/{len(b_den)}")
    else:
        rep.append("C3 (dev rate B): no such sentences (the primary reader stated no dev sentence in full); "
                   "rate B comes from the probe")
    extra = [i for i in ids if prim[i] == sc.NONE and base[i] != sc.NONE]
    rep.append(f"dev sentences the baseline states and the primary reader stated none of: {len(extra)}"
               + "".join(f"\n    {i}: {base[i]}" for i in extra))

    # 2x2: wording proxy (class-of-schemes refusal) vs the primary reader's class tag (R4b form) on dev
    refused_class = {r["id"] for r in dev_f if r["reason"] == "class-of-schemes"}
    tag = {i: reader_class_tag(prim_items[i], rd) for i in ids}
    cell = Counter((i in refused_class, tag[i]) for i in ids)
    rep.append("")
    rep.append(f"2x2 on dev ({len(ids)} sentences): baseline refuses as class-of-schemes (rows) vs primary reader's "
               f"class tag, R4b form: an unformalised entry with primary reason scheme-class (columns)")
    rep.append(f"  refuses class yes: tag yes {cell[True, True]}, tag no {cell[True, False]}")
    rep.append(f"  refuses class no:  tag yes {cell[False, True]}, tag no {cell[False, False]}")
    rep.append("  both: " + ", ".join(i for i in ids if i in refused_class and tag[i]))
    rep.append("  baseline class, reader not: " + (", ".join(i for i in ids if i in refused_class and not tag[i])
                                                    or "none"))
    rep.append("  reader class, baseline not: " + (", ".join(
        f"{i} ({next((r['reason'] for r in dev_f if r['id'] == i and r['scope'] == 'whole'), base[i])})"
        for i in ids if tag[i] and i not in refused_class) or "none"))
    n_entries = sum(rd.primary(u["reasons"]) == "scheme-class" for i in ids
                    for u in prim_items[i].get("unformalized") or [])
    rep.append(f"  primary reader scheme-class entries on dev: {n_entries} (in {sum(tag.values())} sentences)")
    rep.append(f"  the class-of-schemes refusal catches {cell[True, True]}/{sum(tag.values())} of the reader's class "
               f"sentences and flags {cell[True, False]} the reader does not tag (freeze relabel entry): a poor proxy "
               f"for class scope; the eval class count is reported only next to these two dev numbers")

    # probe
    pr_r, pr_f = run_translator(tr, probe)
    files["probe_readings.json"], files["probe_refusals.json"] = _dump(pr_r), _dump(pr_f)
    pr_t = lb.apply(pr_r)
    errs = sidecar_errors(probe, pr_r, pr_f)
    rep.append("")
    rep.append(f"PROBE (synthetic, written from the spec, not outside text): {len(probe)} sentences")
    rep.append(f"  O2 sidecar checks on the probe: {len(errs)} errors" + "".join(f"\n    {e}" for e in errs))
    rep.append("  refusal rows (never summed):")
    rep.extend(refusal_rows(pr_f))
    un = untyped_claims(pr_t, lb)
    rep.append(f"  claims layer B leaves untyped: {len(un)}" + "".join(f"\n    {i} claim {k}: {w}" for i, k, w in un))
    agree = []
    rep.append("  per item: baseline outcome | key outcome | key kind re-derived by layer B | same reading as key")
    for it, bt in zip(probe, pr_t["items"]):
        key = it["answer"]
        kout = sc.outcome_layer_a(key)
        relook = [lb.lookup(c)["kind"] for c in key.get("claims", [])]
        stated = [c["layer_b"]["kind"] for c in key.get("claims", [])]
        bout = sc.outcome_layer_a(bt)
        d = claim_diff(bt.get("claims", []), key.get("claims", [])) if "claims" in bt else ["refused"]
        same = bout == sc.FULL and not d
        if same:
            agree.append(it["id"])
        refs = "; ".join(f"{r['scope']} {r['reason']} ({r['rule']})" for r in pr_f if r["id"] == it["id"])
        rep.append(f"  {it['id']}: {bout}{' [' + refs + ']' if refs else ''} | {kout} | "
                   f"{'same as key' if relook == stated else 'key says ' + str(stated) + ', layer B ' + str(relook)}"
                   f" | {'yes' if same else 'no'}")
        for line in d if d != ["refused"] else []:
            rep.append(f"      {line}")
    rep.append(f"  raw rate B (in full and the same reading as the key, before adjudication): "
               f"{len(agree)}/{len(probe)}")
    disagree = [it["id"] for it in probe if it["id"] not in agree]
    assert sorted(ADJUDICATION) == sorted(disagree), "every disagreement needs exactly one verdict"
    v = Counter(ADJUDICATION[i][0] for i in disagree)
    assert set(v) <= set(VERDICTS)
    den = len(probe) - sum(v[k] for k in OUT_OF_DENOMINATOR)
    rep.append(f"  adjudication (drafted by a worker, to be checked by the team, no specialist): "
               + ", ".join(f"{k} {v[k]}" for k in VERDICTS))
    rep.append(f"  rate B on the probe (synthetic, written from the spec, not outside text): in full and correct "
               f"{len(agree)}/{den}; {', '.join(OUT_OF_DENOMINATOR)} items left out of the denominator ("
               + " + ".join(str(v[k]) for k in OUT_OF_DENOMINATOR) + ")")
    no_kind = sum(r["reason"] == "no-kind" for r in pr_f)
    rep.append(f"  our omissions on the probe (gaps in our registry / layer B, never summed with class-of-schemes), "
               f"each its own row: translator no-kind {no_kind}; {UNREACHABLE} {v[UNREACHABLE]}: "
               + ", ".join(i for i in disagree if ADJUDICATION[i][0] == UNREACHABLE))
    fixed = [i for i in disagree if ADJUDICATION[i][0] in OUT_OF_DENOMINATOR and ADJUDICATION[i][1]]
    pr_out = {bt["id"]: sc.outcome_layer_a(bt) for bt in pr_t["items"]}
    rep.append("  items left out of the denominator where the baseline's outcome is the corrected key's: "
               + ", ".join(f"{i} ({ADJUDICATION[i][0]}, {pr_out[i]})" for i in fixed))
    half = 2 * len(agree) < den
    rep.append(f"  fewer than half of the {den} remaining probe items stated in full: "
               f"{'yes: reading (a) in-full clause UNDERPOWERED' if half else 'no'}")
    files["report.txt"] = "\n".join(rep) + "\n"
    return files


def main(argv: list[str]) -> int:
    files = build()
    if "--check" in argv:
        bad = [n for n, t in files.items() if not (OUT / n).exists() or (OUT / n).read_text(encoding="utf-8") != t]
        print("freeze outputs are up to date" if not bad else "differ: " + ", ".join(bad))
        return 1 if bad else 0
    OUT.mkdir(exist_ok=True)
    for n, t in files.items():
        (OUT / n).write_text(t, encoding="utf-8")
    sys.stdout.write(files["report.txt"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
