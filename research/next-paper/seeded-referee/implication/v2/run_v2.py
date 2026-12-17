"""Run implication rule v2 (v2/RULES.md; PREREG.md, Amendment 5) on the key's targets, beside v1. Resumable.

    python implication/v2/run_v2.py --targets key/key.json --out implication/v2/

For each target: printing.plan gives v1's decision (abstract.build, unchanged; checked against v1's
implication.json), the printed statements, the Lean checks the printing needs (`original ↔ printed` for each
statement it changes, and the P4 elaboration check) and v1's abstraction and matcher on the printed statements. The
checks go to faithful/prover.py (unchanged budgets) and are kept in `printing-records.jsonl`; a target whose checks
are all proved takes v2's path (its obligations, v1's battery, through v1's run.prove_all into `records.jsonl`);
every other target keeps v1's class, with the reason. Then implication.json, IMPLICATION.md and SHA256SUMS.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1 = HERE.parent
SR = V1.parent
sys.path.insert(0, str(SR / "harness"))
sys.path.insert(0, str(SR / "faithful"))
sys.path.insert(0, str(V1))
sys.path.insert(0, str(HERE))
import abstract as A  # noqa: E402  (v1, unchanged)
import printing as PR  # noqa: E402
import prover as P  # noqa: E402

if "implication_run" in sys.modules:     # v1's run.py, unchanged; loaded under one name so tests share it
    R = sys.modules["implication_run"]
else:
    import importlib.util
    _spec = importlib.util.spec_from_file_location("implication_run", V1 / "run.py")
    R = importlib.util.module_from_spec(_spec)
    sys.modules["implication_run"] = R
    _spec.loader.exec_module(R)

LABEL = "v2 (revised after v1's class counts)"       # written into implication.json's "label"; kept as committed
LABEL_INLINE = "v2, revised after v1's class counts"  # the same label inside parentheses in IMPLICATION.md
CHECKS = ("reference", "plant", "binder")


class V1Mismatch(Exception):
    """v1's decision recomputed here is not the one in v1's implication.json."""


def plan(targets: list[dict], refs: dict, spec_of) -> list[dict]:
    out = []
    for it in targets:
        e = {k: it.get(k) for k in R.FIELDS}
        ref = refs.get(it["unit_key"])
        if ref is None:
            e["plan"] = {"v1": {"class": A.ABSTRACTION_FAILED, "reason": "no reference for the unit key"},
                         "printing": None, "checks": {}, "v2": None, "reason": PR.PREPARE_FAILED}
        else:
            a, _why = R.a_of(spec_of(it["unit_key"]))
            e["plan"] = PR.plan(it["statement"], ref["statement"], ref, a)
        out.append(e)
    return out


def check_v1(entries: list[dict], v1: dict) -> dict[str, dict]:
    """v1's rows by item id, after checking that v1's decision recomputed here is the recorded one."""
    rows = {r["item_id"]: r for r in v1["targets"]}
    for e in entries:
        r, b = rows.get(e["item_id"]), e["plan"]["v1"]
        if r is None:
            raise V1Mismatch(f"{e['item_id']}: no row in v1's implication.json")
        if "class" in b:
            same = r["obligations"] is None and (r["class"], r["reason"]) == (b["class"], b["reason"])
        else:
            same = r["obligations"] is not None and all(
                r["obligations"][k]["sha256"] == A.sha256(b["obligations"][k]) for k in A.OBLIGATIONS)
        if not same:
            raise V1Mismatch(f"{e['item_id']}: v1's decision recomputed is not the one in v1's implication.json")
    return rows


def prove_checks(entries: list[dict], out: Path, runner=None, pin: dict | None = None) -> dict[str, dict]:
    """Decide every printing check not yet in printing-records.jsonl; {statement sha256: record}."""
    rec_path = out / "printing-records.jsonl"
    have = R.read_records(rec_path)
    todo, seen = [], set()
    for e in entries:
        for kind, text in e["plan"]["checks"].items():
            h = A.sha256(text)
            if h not in have and h not in seen:
                seen.add(h)
                todo.append({"name": A.lean_name(e["item_id"], f"print_{kind}"), "item": e["item_id"],
                             "statement": text, "proof": PR.tactic_of(kind)})
    if not todo:
        return have
    kw = {} if runner is None else {"runner": runner}
    prove = P.make_prove(out / "printing-cache.json", log_dir=out / "printing-log", pin=pin, **kw)
    for i in range(0, len(todo), R.CHUNK):
        chunk = todo[i:i + R.CHUNK]
        n0 = len(prove.records)
        prove(chunk)
        with rec_path.open("a") as f:
            for r in prove.records[n0:]:
                line = {"sha256": A.sha256(r["statement"]), "name": r["name"], "reason": r["reason"],
                        "heartbeats": r["heartbeats"], "decided_by": r["decided_by"], "batch": r["batch"],
                        "pin": r["pin"]}
                have[line["sha256"]] = line
                f.write(json.dumps(line, ensure_ascii=False, sort_keys=True) + "\n")
        print(f"  {min(i + R.CHUNK, len(todo))}/{len(todo)} printing checks decided", flush=True)
    return have


def decide_all(entries: list[dict], checks: dict[str, dict]) -> None:
    for e in entries:
        p = e["plan"]
        reasons = {k: checks[A.sha256(t)]["reason"] for k, t in p["checks"].items()}
        e["check_reasons"] = reasons
        e["applied"], e["printing_reason"] = PR.decide(p, reasons)


def results(entries: list[dict], v1_rows: dict[str, dict], records: dict[str, dict]) -> list[dict]:
    out = []
    for e in entries:
        p, v1 = e["plan"], v1_rows[e["item_id"]]
        r = {k: e[k] for k in R.FIELDS}
        r["v1_class"] = v1["class"]
        r["printing"] = {"applied": e["applied"], "reason": e["printing_reason"],
                         "steps": {s: p["printing"][s]["steps"] for s in ("reference", "plant")}
                         if p["printing"] else None,
                         "printed": {s: p["printing"][s]["printed"] for s in ("reference", "plant")}
                         if p["printing"] else None,
                         "checks": {k: {"statement": t, "sha256": A.sha256(t), "tactic": PR.tactic_of(k),
                                        "reason": e["check_reasons"][k]} for k, t in p["checks"].items()}}
        if not e["applied"]:
            r |= {"class": v1["class"], "reason": v1["reason"], "closed_equivalent": v1["closed_equivalent"],
                  "obligations": v1["obligations"]}
        elif "class" in p["v2"]:
            r |= {"class": p["v2"]["class"], "reason": p["v2"]["reason"], "closed_equivalent": False,
                  "obligations": None}
        else:
            obl = {}
            for kind in A.OBLIGATIONS:
                text = p["v2"]["obligations"][kind]
                rec = records[A.sha256(text)]
                obl[kind] = {"statement": text, "sha256": A.sha256(text), "reason": rec["reason"],
                             "heartbeats": rec["heartbeats"], "decided_by": rec["decided_by"]}
            cls, flag = A.classify({k: obl[k]["reason"] for k in A.OBLIGATIONS})
            r |= {"class": cls, "reason": None, "closed_equivalent": flag, "obligations": obl}
        out.append(r)
    return out


def _md(s: str) -> str:
    return s.replace("|", "\\|")


def report(rows: list[dict], pin: dict | None, claim_of=None) -> str:
    """v1's layout (run.report, unchanged, on v2's classes), relabelled, then the v1 -> v2 transitions, the printing
    checks, and the printed statements of the proved and vacuous targets."""
    body = R.report(rows, None, claim_of)                 # v1's layout; the pin goes at the end, below
    body = body[body.index("## Summary"):]
    body = body.replace("are implied under the match rule's no-unfolding constraint.",
                        f"are implied under the match rule's no-unfolding constraint ({LABEL_INLINE}).", 1)
    lines = [f"# Closed-implication sensitivity check, {LABEL}: results", "",
             "Generated by `implication/v2/run_v2.py` from `v2/implication.json`; do not edit. The rule is",
             "`v2/RULES.md`; the record line is PREREG.md, Amendment 5 (2026-12-17). This is a second SENSITIVITY",
             "set, printed beside v1's (`implication/IMPLICATION.md`), never instead of them; no confirmatory row,",
             "bar or decision reads it. A target in no class but `match-rule-ambiguous: proved` is only not shown",
             "to be implied; nothing here says it changes the meaning.", ""]
    out = "\n".join(lines) + "\n" + body
    ext = []
    ext.extend([f"## v1 class -> {LABEL} class", "", "| v1 class | v2 class | targets | items |", "|---|---|---|---|"])
    trans: dict[tuple, list[str]] = {}
    for r in rows:
        trans.setdefault((r["v1_class"], r["class"]), []).append(r["item_id"])
    for (c1, c2) in sorted(trans, key=lambda k: (A.CLASSES.index(k[0]), A.CLASSES.index(k[1]))):
        ids = trans[(c1, c2)]
        ext.append(f"| {c1} | {c2} | {len(ids)} | {' '.join(ids)} |")
    ext.extend([f"| all | | {len(rows)} | |", ""])

    ext.extend(["## Printing checks", "",
                f"Equivalence tactic: `{PR.EQUIV_TACTIC}`; P4 elaboration check: `{PR.ELAB_TACTIC}`.", "",
                "| check | proved | not proved | not needed |", "|---|---|---|---|"])
    for k in CHECKS:
        got = [A.proved(r["printing"]["checks"][k]["reason"]) for r in rows if k in r["printing"]["checks"]]
        ext.append(f"| {k} | {sum(got)} | {len(got) - sum(got)} | {len(rows) - len(got)} |")
    ext.extend(["", "| printing pass | targets |", "|---|---|"])
    c = Counter("applied" if r["printing"]["applied"] else f"not applied: {r['printing']['reason']}" for r in rows)
    ext.extend(f"| {k} | {v} |" for k, v in sorted(c.items()))
    ext.extend(["", "| step | reference changed | plant changed |", "|---|---|---|"])
    for s in PR.STEPS:
        n_ref = sum(bool(r["printing"]["steps"]) and s in r["printing"]["steps"]["reference"] for r in rows)
        n_pl = sum(bool(r["printing"]["steps"]) and s in r["printing"]["steps"]["plant"] for r in rows)
        ext.append(f"| {s} | {n_ref} | {n_pl} |")
    ext.append("")

    ext.extend(["## Per target", "", "| item | v1 class | v2 class | steps (reference; plant) | printing |",
                "|---|---|---|---|---|"])
    for r in rows:
        st = r["printing"]["steps"]
        steps = "-" if not st else f"{' '.join(st['reference']) or '-'}; {' '.join(st['plant']) or '-'}"
        pr = "applied" if r["printing"]["applied"] else r["printing"]["reason"]
        ext.append(f"| {r['item_id']} | {r['v1_class']} | {r['class']} | {steps} | {pr} |")
    ext.append("")

    for cls in (A.PROVED, A.VACUOUS):
        sel = [r for r in rows if r["class"] == cls]
        ext.extend([f"## Printed statements, `{cls}` ({len(sel)})", ""])
        for r in sel:
            ext.extend([f"- {r['item_id']}", f"  - plant: `{_md(r['printing']['printed']['plant'])}`",
                        f"  - reference: `{_md(r['printing']['printed']['reference'])}`"])
        ext.append("")
    if pin is not None:
        ext.extend(["## Pin", "", "```", json.dumps(pin, indent=1, sort_keys=True), "```", ""])
    return out.rstrip("\n") + "\n\n" + "\n".join(ext)


def write_outputs(out: Path, rows: list[dict], pin: dict | None, claim_of=None) -> None:
    rules = HERE / "RULES.md"
    data = {"rule": "implication/v2/RULES.md", "label": LABEL,
            "rules_sha256": A.sha256(rules.read_text()) if rules.exists() else None,
            "battery": A.BATTERY, "equivalence_tactic": PR.EQUIV_TACTIC, "elaboration_tactic": PR.ELAB_TACTIC,
            "pin": pin, "target_ids": [r["item_id"] for r in rows], "targets": rows}
    P.write_json_atomic(out / "implication.json", data)
    (out / "IMPLICATION.md").write_text(report(rows, pin, claim_of))
    files = [(out / "IMPLICATION.md", "v2/IMPLICATION.md"), (out / "implication.json", "v2/implication.json")]
    files += [(HERE / n, f"v2/{n}") for n in ("RULES.md", "printing.py", "run_v2.py")]
    files += [(V1 / n, n) for n in ("RULES.md", "abstract.py", "run.py")]
    sums = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {name}" for p, name in files if p.exists()]
    (out / "SHA256SUMS").write_text("\n".join(sums) + "\n")


def main(argv: list[str] | None = None, runner=None, inputs=None, pin: dict | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--targets", required=True, type=Path, help="key/key.json")
    ap.add_argument("--out", required=True, type=Path, help="output directory (implication/v2/)")
    ap.add_argument("--v1", type=Path, default=V1 / "implication.json", help="v1's implication.json")
    args = ap.parse_args(argv)
    t0 = time.monotonic()
    args.out.mkdir(parents=True, exist_ok=True)
    refs, spec_of = inputs if inputs is not None else R.default_inputs()
    entries = plan(R.load_targets(args.targets), refs, spec_of)
    v1_rows = check_v1(entries, json.loads(args.v1.read_text()))
    pin = P.pin() if pin is None else pin
    checks = prove_checks(entries, args.out, runner=runner, pin=pin)
    decide_all(entries, checks)
    v2 = [{"item_id": e["item_id"], "obligations": e["plan"]["v2"]["obligations"]} for e in entries
          if e["applied"] and "obligations" in e["plan"]["v2"]]
    records = R.prove_all(v2, args.out, runner=runner, pin=pin)
    rows = results(entries, v1_rows, records)
    write_outputs(args.out, rows, pin, claim_of=lambda uk: (refs.get(uk) or {}).get("claim"))
    c = Counter(r["class"] for r in rows)
    print(json.dumps(dict(c), ensure_ascii=False, indent=1))
    print(f"wall time {time.monotonic() - t0:.0f} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
