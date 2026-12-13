"""Join the pinned run's claim verdicts with the rejudge at HEAD (out/units/*.json, from rejudge.py).

Usage: uv run python research/next-paper/p1-rejudge/join.py   -> out/join.json, out/table.md

Join key per claim: (unit id, claim kind, claim label, parameters, occurrence). The unit id is the store's: a spec
path, or for a benchmark reading the (spec path, override) pair, so the override's parameters are in it. The claim
kind is the claim name (scheme layer) or the `kind` field (variational, kernels). Parameters: for the variational
and kernel files, the claim object of the input file minus its prose (`why`, `expect`, `true`); for the scheme
layer, the claims block of the spec (with the override applied), which holds every claim's parameters. The
occurrence index separates claims that agree on all of these in one unit (none do in this store; it is checked).

If out/units_nolean/ exists (rejudge.py --no-lean: every Lean call answered as failed), each row also carries the
verdict at HEAD with no Lean answer at all (head_no_lean_verdict).

Inputs are read at the pinned commit (git show 1d73a80:<path>) and at HEAD. Per claim:
  input_same    the spec file is byte-identical (git blob id) at both commits
  params_same   the parameters above are equal
  premise_same  the premise fields are equal: scheme layer `pde`, `params`, `scheme`, `reconstruction`, `kind`;
                variational/kernels everything but `claims` and `name`
Category of a pinned VERIFIED (first that applies): missing (unit or claim not produced at HEAD), now REFUTED, now
UNKNOWN, now MALFORMED (ill-posed or vacuous), now other (any other verdict), premise changed, parameters changed,
survived (VERIFIED again; input_same says whether the file moved at all). A guarantee (label) that differs is
flagged as stale_label beside the category.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PIN_COMMIT = "1d73a80e0d344eefb250d34cc0ba3649686009d1"
STORE = ROOT / "papers" / "scheme-claims" / "lean_measured_b2cafbe.json"
UNITS = HERE / "out" / "units"
PROSE = {"why", "expect", "true"}
SCHEME_PREMISE = ("pde", "params", "scheme", "reconstruction", "kind")


def git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def blob(rev: str, path: str) -> str | None:
    return git("rev-parse", f"{rev}:{path}") or None


def show(rev: str, path: str) -> dict | None:
    r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def uid_file(uid: str) -> Path:
    return UNITS / f"{hashlib.sha256(uid.encode()).hexdigest()[:16]}.json"


def canon(x) -> str:
    return json.dumps(x, sort_keys=True, ensure_ascii=False)


def spec_path(uid: str, kind: str) -> tuple[str, dict]:
    if kind in ("schemes", "variational", "kernels"):
        return uid, {}
    base = {"bench": "benchmark/scheme-claims", "outside": "benchmark/outside/specs"}[kind]
    rel, override = json.loads(uid.split(" ", 1)[1])
    return os.path.normpath(f"{base}/{rel}"), override


def with_override(spec: dict | None, override: dict) -> dict | None:
    if spec is None:
        return None
    s = dict(spec)
    for k, v in override.items():          # as physverify.schemes.bench._spec does
        s[k] = {**s[k], **v} if isinstance(v, dict) and isinstance(s.get(k), dict) else v
    return s


def keyed(claims: list, kind: str, spec: dict | None) -> list[tuple]:
    """(join key, claim record) per claim, in order."""
    out, seen = [], Counter()
    for i, c in enumerate(claims):
        if kind in ("variational", "kernels"):
            raw = spec["claims"][i] if spec and i < len(spec.get("claims", [])) else None
            ck = c.get("kind")
            params = {k: v for k, v in raw.items() if k not in PROSE} if raw else None
        else:
            ck = c["claim"]
            params = (spec or {}).get("claims")
        base = (ck, c["claim"], canon(params))
        out.append(((*base, seen[base]), c))
        seen[base] += 1
    return out


def premise(spec: dict | None, kind: str):
    if spec is None:
        return None
    if kind in ("variational", "kernels"):
        return {k: v for k, v in spec.items() if k not in ("claims", "name")}
    return {k: spec.get(k) for k in SCHEME_PREMISE}


def main() -> None:
    store = json.loads(STORE.read_text())
    head = git("rev-parse", "HEAD")
    rows, notdone = [], []
    for uid, rec in store["specs"].items():
        kind = rec["kind"]
        path, override = spec_path(uid, kind)
        old_spec, new_spec = with_override(show(PIN_COMMIT, path), override), with_override(show(head, path), override)
        b_old, b_new = blob(PIN_COMMIT, path), blob(head, path)
        f = uid_file(uid)
        if not f.is_file():
            notdone.append(uid)
            continue
        new = json.loads(f.read_text())
        new_claims = new.get("claims", []) if new.get("present_at_head") else []
        old_k = keyed(rec["claims"], kind, old_spec)
        new_k = dict(keyed(new_claims, kind, new_spec))
        nl = UNITS.parent / "units_nolean" / uid_file(uid).name
        nl_k = dict(keyed(json.loads(nl.read_text()).get("claims", []), kind, new_spec)) if nl.is_file() else None
        # claims that agree on kind, label and position but not on parameters: matched for the report as a params
        # change (the join key differs only in its parameters)
        new_by_label = {}
        for k, c in new_k.items():
            new_by_label.setdefault((k[0], k[1], k[3]), (k, c))
        for k, c in old_k:
            hit = new_k.get(k)
            params_same = hit is not None
            if hit is None and (k[0], k[1], k[3]) in new_by_label:
                hit = new_by_label[(k[0], k[1], k[3])][1]
            row = {"unit": uid, "unit_kind": kind, "spec_path": path, "claim_kind": k[0], "claim": k[1],
                   "params": json.loads(k[2]), "occurrence": k[3],
                   "pinned": {x: c.get(x) for x in ("verdict", "guarantee", "lean_check") if x in c},
                   "head": ({x: hit.get(x) for x in ("verdict", "guarantee", "lean_check", "lean") if x in hit}
                            if hit else None),
                   "unit_present_at_head": bool(new.get("present_at_head")), "unit_error": new.get("error"),
                   "head_pending_theorems": len(new.get("pending", [])),
                   "spec_blob": {"pin": b_old, "head": b_new}, "input_same": b_old == b_new and b_old is not None,
                   "params_same": params_same,
                   "premise_same": premise(old_spec, kind) == premise(new_spec, kind) and new_spec is not None}
            row["category"] = category(row)
            row["head_no_lean_verdict"] = (nl_k[k]["verdict"] if k in nl_k else "missing") if nl_k is not None else None
            row["stale_label"] = bool(hit) and hit.get("guarantee") != c.get("guarantee")
            rows.append(row)
    ver = [r for r in rows if r["pinned"]["verdict"] == "VERIFIED"]
    table = Counter(r["category"] for r in ver)
    out = {"pin_store": str(STORE.relative_to(ROOT)), "pin_commit": PIN_COMMIT, "head": head,
           "units_pinned": len(store["specs"]), "units_not_rejudged": notdone,
           "claims_pinned": sum(len(s["claims"]) for s in store["specs"].values()), "claims_joined": len(rows),
           "verified_pinned": sum(c["verdict"] == "VERIFIED" for s in store["specs"].values() for c in s["claims"]),
           "verified_joined": len(ver), "table_verified": dict(table),
           "verified_survived_input_unchanged": sum(r["category"] == "survived" and r["input_same"] for r in ver),
           "verified_stale_label": sum(r["stale_label"] for r in ver),
           "no_lean_rejudged_units": sum((UNITS.parent / "units_nolean" / uid_file(u).name).is_file() for u in store["specs"]),
           "verified_still_verified_with_no_lean": sum(r["head_no_lean_verdict"] == "VERIFIED" for r in ver),
           "all_verdicts_same_with_no_lean": sum(r["head_no_lean_verdict"] == r["pinned"]["verdict"] for r in rows),
           "all_verdicts_transition": Counter(f"{r['pinned']['verdict']} -> {(r['head'] or {}).get('verdict', 'missing')}"
                                             for r in rows),
           "rows": rows}
    (HERE / "out" / "join.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1, default=str))


def category(r: dict) -> str:
    if not r["unit_present_at_head"] or r["head"] is None:
        return "missing"
    v = r["head"]["verdict"]
    if v != r["pinned"]["verdict"]:
        return {"REFUTED": "now REFUTED", "UNKNOWN": "now UNKNOWN", "MALFORMED": "now MALFORMED"}.get(v, f"now {v}")
    if not r["premise_same"]:
        return "premise changed"
    if not r["params_same"]:
        return "parameters changed"
    return "survived"


if __name__ == "__main__":
    main()
