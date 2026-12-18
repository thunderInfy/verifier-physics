"""The partial-domain lists of the key-path batch (benchmark/differential/fix1/PARTIAL_DOMAIN.md).

usage: uv run python benchmark/differential/fix1/partial_domain.py           write PARTIAL_DOMAIN.md and partial_domain.json
       uv run python benchmark/differential/fix1/partial_domain.py --check   compare with the committed files

The rule (2026-12-01, docs/spec-format.md amendment; `physverify.schemes.undefined_state`): a for-all claim on a
spec that writes a denominator which is exactly 0 at a rational state the claim quantifies over is MALFORMED,
with that state as the witness; before, it was UNKNOWN ("the claim as stated is not decided").

(a) Every committed scheme spec whose verdict COULD move under a different reading of the domain: those that
    write a denominator involving a state variable (`schemes.reached`), whether or not it vanishes and whether
    or not a verdict moves now. Scanned: every JSON and JSON-lines file git tracks, except the paths of the
    later sets and their readings (FORBIDDEN, which this script does not open) and the test fixtures under
    tests/ (they include specs broken on purpose for the checker's own tests), each object with a `scheme`
    block and a `pde` block (or a class-only spec's `named_claims`) at any depth. Per spec: file, where in
    the file, its named claims, the denominators, whether one is 0 at a rational state (and that state), and
    every named claim's verdict before the rule (`undefined_state` returning None, which is the code before it)
    and after it.
(b) The emptying spellings of the differential runs that the rule moves from UNKNOWN to MALFORMED: the
    `times uR/uR` spellings of the judged run (benchmark/differential/fix1, seed 20261202) and of the full run
    (benchmark/differential, full_rows.jsonl, seed 20261201). IN-SAMPLE: the rule was chosen after these cases
    were seen, so they are no test of it.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent))

FORBIDDEN = ("set3", "set-3", "set4", "set-4", "readings", "outside_v3", "outside_v4", "void")
OUT_MD, OUT_JSON = HERE / "PARTIAL_DOMAIN.md", HERE / "partial_domain.json"


def tracked() -> list[str]:
    files = subprocess.run(["git", "ls-files", "*.json", "*.jsonl"], cwd=ROOT, capture_output=True, text=True,
                           check=True).stdout.split()
    return sorted(f for f in files if not f.startswith("tests/") and not any(w in f for w in FORBIDDEN))


def specs_in(obj, where=""):
    """(where, spec) for every scheme spec object in a parsed JSON value."""
    if isinstance(obj, dict):
        if isinstance(obj.get("scheme"), dict) and isinstance(obj.get("pde"), dict):
            yield where or "/", obj
            return
        for k, v in obj.items():
            yield from specs_in(v, f"{where}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from specs_in(v, f"{where}[{i}]")


def verdicts(spec: dict, rule: bool) -> dict:
    from physverify import schemes
    saved = schemes.undefined_state
    if not rule:
        schemes.undefined_state = lambda s: None
    try:
        rep = schemes.check(spec)
    except Exception as ex:                                   # noqa: BLE001 (recorded, not hidden)
        return {"(raises)": f"{type(ex).__name__}: {ex}"[:120]}
    finally:
        schemes.undefined_state = saved
    if spec.get("named_claims"):
        return {v["claim"]: v["verdict"] for v in rep["claims"]}
    # no named claim: the exact rows (check -> status), which is what a claim named later would rest on
    return {"row " + r["check"]: r["status"] for r in rep["checks"]
            if r["status"] in ("VERIFIED", "REFUTED", "MALFORMED", "UNKNOWN")}


def list_a() -> dict:
    from physverify import schemes
    files = tracked()
    out, scanned = [], 0
    for f in files:
        text = (ROOT / f).read_text()
        try:
            values = [json.loads(text)] if f.endswith(".json") else [json.loads(l) for l in text.splitlines() if l.strip()]
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        for i, value in enumerate(values):
            for where, spec in specs_in(value, "" if f.endswith(".json") else f"line {i + 1}"):
                scanned += 1
                try:
                    reached = schemes.reached(spec)
                except Exception:                             # noqa: BLE001 (a spec the reader cannot read)
                    continue
                if not reached:
                    continue
                zero = schemes.undefined_state(spec)
                out.append({"file": f, "where": where, "claims": list(spec.get("named_claims", [])),
                            "denominators": reached,
                            "vanishes": None if zero is None else {"denominator": zero[0],
                                                                   "state": {k: str(q) for k, q in zero[1].items()}},
                            "before": verdicts(spec, False), "after": verdicts(spec, True)})
    return {"specs": scanned, "rows": out}


def list_b() -> list[dict]:
    """The emptying spellings `times uR/uR` of the two runs, with the checker's verdict at the run and now."""
    import gen
    from physverify import schemes
    out = []
    # (run, file of the stored rows, the key of the checker's column there, seed)
    runs = (("judged run (fix1, seed 20261202)", HERE / "after_fix1.jsonl", "checker_after", 20261202),
            ("full run (seed 20261201)", HERE.parent / "full_rows.jsonl", "checker", 20261201))
    for run, path, key, seed in runs:
        cases = {c["id"]: c for c in gen.cases(seed)}
        stored = {}
        for line in path.read_text().splitlines():
            r = json.loads(line)
            if key in r and r["id"] in cases:
                stored[r["id"]] = r[key]["verdict"] if isinstance(r[key], dict) else r[key]
        for cid, c in cases.items():
            spelling = json.dumps(c.get("perturbed", "")) + json.dumps(c.get("axes", ""))
            if "uR/uR" not in spelling:
                continue
            spec = {**c["spec"], "named_claims": [c["kind"]]}       # as the runs ask it (full.py: one named claim)
            now, before = verdicts(spec, True), verdicts(spec, False)
            out.append({"run": run, "id": cid, "kind": c.get("kind"), "spelling": "times uR/uR",
                        "stored": stored.get(cid), "before": before, "after": now})
    return out


def render(a: dict, b: list[dict]) -> str:
    rows = a["rows"]
    moved = [r for r in rows if r["before"] != r["after"]]
    vanish = [r for r in rows if r["vanishes"]]
    lines = [
        "# Partial domain: the specs and cases the rule of 2026-12-01 can move",
        "",
        "Generated by `benchmark/differential/fix1/partial_domain.py` (never edited by hand; "
        "`tests/test_partial_domain_lists.py` checks it against the script). The rule: a for-all claim on a spec "
        "that writes a denominator which is exactly 0 at a rational state the claim quantifies over is "
        "`MALFORMED`, with that state as the witness (`physverify.schemes.undefined_state`); before, `UNKNOWN`. "
        "\"Before\" is the checker with `undefined_state` returning None, which is the code before the rule.",
        "",
        "## (a) Committed specs that write a denominator in a state variable",
        "",
        "The JSON and JSON-lines files tracked by git, outside the paths of the later sets and their readings "
        "(not opened) and the test fixtures under `tests/` (not scanned: they include specs broken on purpose "
        f"for the checker's own tests), hold {a['specs']} scheme spec objects (an object with a `scheme` and a `pde` "
        f"block; the other checkers' files, such as the update maps of `physverify.variational`, are not under "
        f"the rule). Of these, {len(rows)} write a denominator involving a state variable; in {len(vanish)} it is "
        f"exactly 0 at a rational state; the answers move in {len(moved)} (a named claim's verdict, or, for a "
        f"spec that names none, the status of its exact rows, written `row <check>`).",
        "",
        "| File | Where | Named claims | Denominators | 0 at | Before | After |",
        "|---|---|---|---|---|---|---|",
    ]
    show = lambda d: ", ".join(f"{k} {v}" for k, v in d.items()) or "(none named)"
    for r in rows:
        z = r["vanishes"]
        at = "no rational zero found" if not z else f"{z['denominator']}: " + ", ".join(f"{k} = {v}" for k, v in z["state"].items())
        lines.append(f"| `{r['file']}` | `{r['where']}` | {', '.join(r['claims']) or '-'} | "
                     f"{', '.join(f'`{d}`' for d in r['denominators'])} | {at} | {show(r['before'])} | {show(r['after'])} |")
    lines += [
        "",
        "## (b) The emptying spellings `times uR/uR` of the differential runs: IN-SAMPLE",
        "",
        "IN-SAMPLE: these cases (seed 20261201 of the full run, and the judged run's) were seen before the rule "
        "was chosen; they are no test of it. \"At the run\" is the verdict the run stored for the checker of its "
        "column (the judged run: the branch's checker before this rule; the full run: main at the time).",
        "",
        "| Run | Case | Kind | At the run | Before (now, rule off) | After (now) |",
        "|---|---|---|---|---|---|",
    ]
    for r in b:
        lines.append(f"| {r['run']} | `{r['id']}` | `{r['kind']}` | {r['stored']} | {show(r['before'])} | {show(r['after'])} |")
    moved_b = sum(1 for r in b if any(v == "MALFORMED" for v in r["after"].values())
                  and not any(v == "MALFORMED" for v in r["before"].values()))
    lines += ["", f"{len(b)} spellings; {moved_b} move from UNKNOWN to MALFORMED.", ""]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    a, b = list_a(), list_b()
    data = {"a": a, "b": b}
    md = render(a, b)
    if "--check" in argv:
        ok = json.loads(OUT_JSON.read_text()) == json.loads(json.dumps(data)) and OUT_MD.read_text() == md
        print("same" if ok else "differs")
        return 0 if ok else 1
    OUT_JSON.write_text(json.dumps(data, indent=1) + "\n")
    OUT_MD.write_text(md)
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
