"""Run the closed-implication sensitivity check (RULES.md) on the key's targets. Resumable.

    python implication/run.py --targets key/key.json --out implication/

For each target (an item of kind `target`): the reference is fresh-writer's references.json entry for the target's
unit key, `a` comes from the unit's spec (equiv.Specs, as N2 reads it), and abstract.build gives either a class
decided before Lean (`not shown: abstraction failed`, `not shown: edit inside the scheme`) or three obligations.
The obligations go to faithful/prover.py (imported, unchanged: the 4000000 budget, one retry at 8000000 for heartbeat
errors, a failed batch run solo) in chunks; every decided obligation is appended to `records.jsonl` keyed by its
statement's sha256, so a rerun sends only what is not yet decided. Then implication.json, IMPLICATION.md and
SHA256SUMS are written from the records alone.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = HERE.parent
sys.path.insert(0, str(SR / "harness"))
sys.path.insert(0, str(SR / "faithful"))
sys.path.insert(0, str(HERE))
import abstract as A  # noqa: E402
import prover as P  # noqa: E402

CHUNK = 24                      # obligations per prover call (a failed batch is rerun solo by the prover)
FIELDS = ("item_id", "run", "atom", "stratum", "truth", "slot", "unit_key")


def load_targets(path: Path) -> list[dict]:
    key = json.loads(Path(path).read_text())
    return sorted((i for i in key["items"] if i.get("kind") == "target"), key=lambda i: i["item_id"])


def default_inputs():
    """(references by unit key, spec_of) as the harness reads them."""
    import equiv
    refs = json.loads((equiv.DATA / "references.json").read_text())["references"]
    return refs, equiv.Specs()


def a_of(spec: dict | None) -> tuple[Fraction | None, str | None]:
    if spec is None:
        return None, "no spec for the unit"
    import normalize as NZ
    return NZ.spec_a(spec)


def plan(targets: list[dict], refs: dict, spec_of) -> list[dict]:
    """One entry per target: its fields, and either a decided class or the three obligations."""
    out = []
    for it in targets:
        ref = refs.get(it["unit_key"])
        e = {k: it.get(k) for k in FIELDS}
        if ref is None:
            e |= {"class": A.ABSTRACTION_FAILED, "reason": "no reference for the unit key"}
        else:
            a, _why = a_of(spec_of(it["unit_key"]))
            e |= A.build(it["statement"], ref["statement"], ref, a)
        out.append(e)
    return out


def read_records(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    out = {}
    for line in path.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            out[r["sha256"]] = r
    return out


def prove_all(entries: list[dict], out: Path, runner=None, pin: dict | None = None) -> dict[str, dict]:
    """Decide every obligation not yet in records.jsonl; returns {statement sha256: record}."""
    rec_path = out / "records.jsonl"
    have = read_records(rec_path)
    todo, seen = [], set()
    for e in entries:
        for kind, text in e.get("obligations", {}).items():
            h = A.sha256(text)
            if h not in have and h not in seen:
                seen.add(h)
                todo.append({"name": A.lean_name(e["item_id"], kind), "item": e["item_id"], "statement": text,
                             "proof": A.BATTERY})
    if not todo:
        return have
    kw = {} if runner is None else {"runner": runner}
    prove = P.make_prove(out / "prover-cache.json", log_dir=out / "log", pin=pin, **kw)
    for i in range(0, len(todo), CHUNK):
        chunk = todo[i:i + CHUNK]
        n0 = len(prove.records)
        prove(chunk)
        with rec_path.open("a") as f:
            for r in prove.records[n0:]:
                line = {"sha256": A.sha256(r["statement"]), "name": r["name"], "reason": r["reason"],
                        "heartbeats": r["heartbeats"], "decided_by": r["decided_by"], "batch": r["batch"],
                        "pin": r["pin"]}
                have[line["sha256"]] = line
                f.write(json.dumps(line, ensure_ascii=False, sort_keys=True) + "\n")
        print(f"  {min(i + CHUNK, len(todo))}/{len(todo)} obligations decided", flush=True)
    return have


def results(entries: list[dict], records: dict[str, dict]) -> list[dict]:
    out = []
    for e in entries:
        r = {k: e[k] for k in FIELDS}
        if "obligations" not in e:
            r |= {"class": e["class"], "reason": e["reason"], "closed_equivalent": False, "obligations": None}
        else:
            obl = {}
            for kind in A.OBLIGATIONS:
                text = e["obligations"][kind]
                rec = records[A.sha256(text)]
                obl[kind] = {"statement": text, "sha256": A.sha256(text), "reason": rec["reason"],
                             "heartbeats": rec["heartbeats"], "decided_by": rec["decided_by"]}
            cls, flag = A.classify({k: obl[k]["reason"] for k in A.OBLIGATIONS})
            r |= {"class": cls, "reason": None, "closed_equivalent": flag, "obligations": obl}
        out.append(r)
    return out


def scheme_of(unit_key: str) -> str:
    """The scheme file a unit key names: `schemes/x.json #0` -> x; `benchmark/... ["../../schemes/x.json", {...}] #0`
    -> x."""
    body = unit_key.rsplit(" #", 1)[0]
    if " " in body:
        try:
            body = json.loads(body.split(" ", 1)[1])[0]
        except (ValueError, IndexError, TypeError):
            pass
    return Path(str(body)).name.removesuffix(".json")


def failure_side(reason: str | None) -> str:
    """Which side an abstraction failure is on, from its reason."""
    r = reason or ""
    if r.startswith("plant"):
        return "plant: site binder not as the reference's"
    if r.startswith("the reference has no scheme site"):
        return "reference: no scheme site"
    if r.startswith("no reference"):
        return "reference: none for the unit key"
    return "other"


def report(rows: list[dict], pin: dict | None, claim_of=None) -> str:
    """IMPLICATION.md: one row per class, the abstraction failures by side / claim kind / scheme, the proved count as a
    lower bound over the abstractable targets, counts by run x atom and by stratum, and the list of proved / vacuous
    targets. `claim_of(unit_key)` gives the reference's claim kind (references.json); it only labels rows here."""
    claim_of = claim_of or (lambda _uk: None)
    lines = ["# Closed-implication sensitivity check: results", "",
             "Generated by `implication/run.py` from `implication.json`; do not edit. The rule is `RULES.md`; the",
             "record line is PREREG.md, Record (2026-12-17). A target in no class but `match-rule-ambiguous: proved`",
             "is only not shown to be implied; nothing here says it changes the meaning.", ""]
    n = len(rows)
    failed = [r for r in rows if r["class"] == A.ABSTRACTION_FAILED]
    n_abs = n - len(failed)
    k = sum(r["class"] == A.PROVED for r in rows)
    lines.extend([
        "## Summary", "",
        f"At least {k} of the {n_abs} abstractable targets (A = {n} minus the {len(failed)} abstraction-failed ones),",
        f"of {n} in all, are implied under the match rule's no-unfolding constraint. This is a lower bound: a target",
        "not shown is only not shown.", "",
        "| class | targets |", "|---|---|"])
    c_all = Counter(r["class"] for r in rows)
    lines.extend(f"| {cls} | {c_all[cls]} |" for cls in A.CLASSES)
    lines.extend([f"| all | {n} |", ""])

    lines.extend([f"## `{A.ABSTRACTION_FAILED}` ({len(failed)})", "",
                  "By side (which statement could not be abstracted), the reference's claim kind and the scheme file of",
                  "the unit key. No Lean call is made for these targets.", "",
                  "| side | claim kind | scheme | run / atom | targets | items |", "|---|---|---|---|---|---|"])
    groups: dict[tuple, list[dict]] = {}
    for r in failed:
        g = (failure_side(r["reason"]), str(claim_of(r["unit_key"])), scheme_of(r["unit_key"]))
        groups.setdefault(g, []).append(r)
    for g in sorted(groups):
        sel = groups[g]
        ra = ", ".join(f"{key} {c}" for key, c in sorted(Counter(f"{r['run']} / {r['atom']}" for r in sel).items()))
        lines.append(f"| {g[0]} | {g[1]} | {g[2]} | {ra} | {len(sel)} | "
                     + " ".join(r["item_id"] for r in sel) + " |")
    by_side = Counter(failure_side(r["reason"]) for r in failed)
    lines.append("| all | | | | " + str(len(failed)) + " | "
                 + "; ".join(f"{s}: {c}" for s, c in sorted(by_side.items())) + " |")
    lines.append("")

    def table(title: str, keyf) -> None:
        groups = sorted({keyf(r) for r in rows})
        lines.extend([f"## Counts by {title}", "", "| " + title + " | " + " | ".join(A.CLASSES) + " | "
                      + A.FLAG + " | all |", "|" + "---|" * (len(A.CLASSES) + 3)])
        for g in groups + ["all"]:
            sel = [r for r in rows if g == "all" or keyf(r) == g]
            c = Counter(r["class"] for r in sel)
            flag = sum(r["closed_equivalent"] for r in sel)
            lines.append(f"| {g} | " + " | ".join(str(c[k]) for k in A.CLASSES) + f" | {flag} | {len(sel)} |")
        lines.append("")

    table("run x atom", lambda r: f"{r['run']} / {r['atom']}")
    table("stratum", lambda r: str(r["stratum"]))
    for cls in (A.PROVED, A.VACUOUS):
        sel = [r for r in rows if r["class"] == cls]
        lines.extend([f"## `{cls}` ({len(sel)})", ""])
        lines.extend(f"- {r['item_id']} ({r['run']}, {r['atom']}, stratum {r['stratum']}, slot {r['slot']})"
                     + (f", {A.FLAG}" if r["closed_equivalent"] else "") for r in sel)
        lines.append("")
    if pin is not None:
        lines.extend(["## Pin", "", "```", json.dumps(pin, indent=1, sort_keys=True), "```", ""])
    return "\n".join(lines)


def write_outputs(out: Path, rows: list[dict], pin: dict | None, battery: str = A.BATTERY, claim_of=None) -> None:
    rules = HERE / "RULES.md"
    data = {"rule": "implication/RULES.md", "rules_sha256": A.sha256(rules.read_text()) if rules.exists() else None,
            "battery": battery, "pin": pin, "target_ids": [r["item_id"] for r in rows], "targets": rows}
    P.write_json_atomic(out / "implication.json", data)
    (out / "IMPLICATION.md").write_text(report(rows, pin, claim_of))
    files = [out / "IMPLICATION.md", out / "implication.json"] + [HERE / n for n in ("RULES.md", "abstract.py",
                                                                                     "run.py")]
    sums = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}" for p in files if p.exists()]
    (out / "SHA256SUMS").write_text("\n".join(sums) + "\n")


def main(argv: list[str] | None = None, runner=None, inputs=None, pin: dict | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--targets", required=True, type=Path, help="key/key.json")
    ap.add_argument("--out", required=True, type=Path, help="output directory (implication/)")
    args = ap.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    refs, spec_of = inputs if inputs is not None else default_inputs()
    entries = plan(load_targets(args.targets), refs, spec_of)
    pin = P.pin() if pin is None else pin
    records = prove_all(entries, args.out, runner=runner, pin=pin)
    rows = results(entries, records)
    write_outputs(args.out, rows, pin, claim_of=lambda uk: (refs.get(uk) or {}).get("claim"))
    c = Counter(r["class"] for r in rows)
    print(json.dumps(dict(c), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
