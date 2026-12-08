"""Round 6 adapter queue: (repository, function, scheme) keying and the compiled pre-check before queueing
(benchmark/adapters_r6/README.md; definitions D1-D3 of benchmark/claims_r6/REACH_BASELINE.md).

    uv run python benchmark/adapters_r6/queue_r6.py replay [--out DIR]
    uv run python benchmark/adapters_r6/queue_r6.py inputs --root /tmp/r6_adapter_inputs [--clones C] [--record F]
    uv run python benchmark/adapters_r6/queue_r6.py spawn-script [--root /tmp/r6_adapter_inputs] [--out F]

KEYING (D1). A round 6 key is (repository, function, scheme) of the resolved claim, exact strings, a null scheme a
value of its own (resolve.ResolvedClaim.id is its text form). A numeric order is never part of the key (team
decision, no order-keying). The claims keyed are the IN DOMAIN claims of a round 5 format queue document
(queue_r5.build_queue: resolve + domain.classify, reused as is); every round 6 key refines exactly one round 5 key.

PRE-CHECK (D2, D3). Before a key is queued, the resolution it is built from is read: its cited files are the
step_site path and every call_path path. The key's claims are REMOVED, reason 'compiled', iff some cited file's
extension (lower-cased, so '.C' is C/C++) maps in pack_output.EXT_LANGS only to languages in pack_output.COMPILED
(run_r5.cited_languages, reused). D3s (step_site path alone, as run_r5.adapter_compiled_keys reads it) is computed
and reported beside it and decides nothing. A removed claim is not queued; it stays in every report as reader-in-
domain, not reached, reason 'compiled'.

WHICH RESOLUTION. `build` takes resolution_of(entry) -> resolution record or None. In a live round it is the
pre-queue resolution of the round 6 key, the same record the key's claims come from. On the replay (`replay`) no
round 6 resolution exists, and the final-attempt resolution.json of the round 5 key the round 6 key refines stands
in (manifest_r5.json names it with its sha256; checked here). A key with no resolution record is not queued: it is
listed under `removed` with reason 'no resolution record' (fail closed).

`replay` runs build over the round 5 records, classifies each claim by D4/D5 of REACH_BASELINE.md, compares with
REACH_BASELINE.json claim by claim and writes REPLAY_R5.json and REPLAY_R5.md. `inputs` builds the adapter-writer
input folders of the round 6 keys that would be reached and get a fresh writer (`writer_groups`: the new keys, whose
claims differ from their round 5 key's, and the keys whose round 5 adapter fails the probe-typed smoke), with
CONTRACT_R6.md, the round 6 templates, FUNCTION.txt and SCHEME.txt. `spawn-script` writes spawn_writers_r6.sh, one
`office spawn --clean` line per recorded folder. Neither starts a writer.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
R5 = ROOT / "benchmark/claims_r5"
A5 = ROOT / "benchmark/adapters_r5"
BASELINE = ROOT / "benchmark/claims_r6/REACH_BASELINE.json"
STATE = R5 / "runs/stage_b_20261208/state.json"
if str(R5) not in sys.path:
    sys.path.insert(0, str(R5))

import run_r5 as R  # noqa: E402  (loads queue_r5, manifest_r5, pack_output, resolve, report_r5)

PO, MF, QR = R.PO, R.MF, R.QR
SCHEMA = "adapters_r6/queue v1"
NULL_SCHEME = "null"            # the scheme part of a folder name when the scheme is null
PROBED_LANGS = ("python", "julia")
# benchmark/adapters_r5/CONTRACT.md "What the adapter must not choose", the fixed NOT REACHED reason
MEMBER_NOT_NAMED = "step needs a method/order the function string does not name"
REACHED, REMOVED, NOT_REACHED = "would be reached (upper bound)", "removed by the compiled pre-check", \
    "still not reached"
NO_RESOLUTION = "no resolution record"   # build(): a key whose resolution is missing is excluded, never queued


def _sha(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _dump(obj) -> str:
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def claim_sort(ck: str):
    repo, i = ck.rsplit("#", 1)
    return repo, int(i)


# ------------------------------------------------------------------------------------------------ keying (D1)

def key_of(claim) -> tuple:
    """D1: (repository, function, scheme), exact strings; None is the null scheme."""
    return (claim.repo, claim.function, claim.scheme)


def key_text(key: tuple) -> str:
    """The key's text form: resolve.ResolvedClaim.id ('repo|function|scheme', a null scheme as 'None')."""
    return f"{key[0]}|{key[1]}|{key[2]}"


def folder_of(key: tuple) -> str:
    """Input/adapter folder name of a round 6 key: '<owner>__<name>__<function slug>__<scheme slug>__<sha10>', sha10 =
    sha256 of the JSON list [repo, function, scheme] (null scheme: JSON null), so two keys never share a folder."""
    def slug(s):
        return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")[:40] or "x"
    repo, fn, sch = key
    h = hashlib.sha256(json.dumps([repo, fn, sch], ensure_ascii=False).encode("utf-8")).hexdigest()[:10]
    return f"{repo.replace('/', '__')}__{slug(fn)}__{slug(sch) if sch is not None else NULL_SCHEME}__{h}"


def rekey(queue: dict, claims: dict) -> list[dict]:
    """Round 6 entries from a round 5 format queue document and {claim key: ResolvedClaim}: one entry per distinct
    D1 key over the queue's IN DOMAIN claim keys; entries in key-text order, claim keys in (repository, position)
    order. Refuses a claim whose (repository, function) is not its round 5 entry's."""
    out: dict[tuple, dict] = {}
    for e in queue["entries"]:
        for ck in e["claim_keys"]:
            c = claims[ck]
            if (c.repo, c.function) != (e["repo"], e["function"]):
                raise SystemExit(f"{ck}: (repo, function) differs from its round 5 queue entry {e['key']}")
            k = key_of(c)
            r = out.setdefault(k, {"key": key_text(k), "folder": folder_of(k), "repo": k[0], "function": k[1],
                                   "scheme": k[2], "r5_key": e["key"], "claim_keys": []})
            if r["r5_key"] != e["key"]:
                raise SystemExit(f"{r['key']}: claims from two round 5 keys")
            r["claim_keys"].append(ck)
    for r in out.values():
        r["claim_keys"].sort(key=claim_sort)
    if len({key_text(k) for k in out}) != len(out):
        raise SystemExit("two round 6 keys share a text form (a scheme string 'None' beside a null scheme)")
    return [out[k] for k in sorted(out, key=key_text)]


# ------------------------------------------------------------------------------------------------ pre-check (D2, D3)

def cited_files(res: dict) -> list[str]:
    """D2: the step_site path, then every call_path path, in record order, without repeats."""
    out = []
    for p in [(res.get("step_site") or {}).get("path")] + [h.get("path") for h in res.get("call_path") or []]:
        if p and p not in out:
            out.append(p)
    return out


def is_compiled(path: str) -> bool:
    langs = R.cited_languages(path)
    return bool(langs) and all(x in PO.COMPILED for x in langs)


def is_probed(path: str) -> bool:
    langs = R.cited_languages(path)
    return bool(langs) and all(x in PROBED_LANGS for x in langs)


def precheck(res: dict | None) -> dict:
    """D3 (primary: every cited file) and D3s (step_site path only, reported, decides nothing) on one resolution.
    None (no resolution given) removes nothing and says so."""
    if res is None:
        return {"resolution": False, "removed": False, "compiled_files": [], "cited_files": [],
                "d3s": {"removed": False, "compiled_files": []}}
    files = cited_files(res)
    site = (res.get("step_site") or {}).get("path")
    comp = [f for f in files if is_compiled(f)]
    site_comp = [site] if site and is_compiled(site) else []
    return {"resolution": True, "removed": bool(comp), "compiled_files": comp, "cited_files": files,
            "d3s": {"removed": bool(site_comp), "compiled_files": site_comp}}


def build(queue: dict, claims: dict, resolution_of) -> dict:
    """The round 6 queue: rekey, then the pre-check on each key's resolution (resolution_of(entry)). Keys the
    pre-check removes are listed under `removed` with reason 'compiled' and are not queued. Fail closed: a key with
    no resolution record (resolution_of gives None, or anything but a non-empty dict) cannot be pre-checked, so it is
    listed under `removed` with reason NO_RESOLUTION and is not queued either."""
    ents, removed = [], []
    for e in rekey(queue, claims):
        res = resolution_of(e)
        if not isinstance(res, dict) or not res:
            removed.append(dict(e, precheck=precheck(None), reason=NO_RESOLUTION))
            continue
        e = dict(e, precheck=precheck(res))
        if e["precheck"]["removed"]:
            removed.append(dict(e, reason="compiled"))
        else:
            ents.append(e)
    return {"schema": SCHEMA, "key": "(repository, function, scheme) of the resolved claim (D1); no order",
            "entries": ents, "removed": removed,
            "counts": {"entries": len(ents), "removed_keys": len(removed),
                       "claims_queued": sum(len(e["claim_keys"]) for e in ents),
                       "claims_removed": sum(len(e["claim_keys"]) for e in removed)}}


# ------------------------------------------------------------------------------------------------ round 5 records

def r5_resolutions(manifest: dict, root: Path = ROOT) -> dict:
    """{round 5 key: final-attempt resolution.json}, each checked against the sha256 manifest_r5.json records."""
    out = {}
    for key, e in sorted(manifest["entries"].items()):
        att = e["attempts"][e["final_attempt"] - 1]
        p = root / att["resolution"]
        if _sha(p) != att["resolution_sha256"]:
            raise SystemExit(f"{key}: {att['resolution']} differs from the sha256 manifest_r5.json records")
        out[key] = json.loads(p.read_text(encoding="utf-8"))
    return out


def resolved_claims(repos: list) -> dict:
    """{claim key: ResolvedClaim} for every repository (resolve.resolve_repo, keys as report_r5.claim_key)."""
    out = {}
    for e in repos:
        rr = R.RS.resolve_repo(e["repo"], e.get("writer_a"), e.get("writer_b"))
        for i, c in enumerate(rr.claims):
            out[R.RP.claim_key(e["repo"], i)] = c
    return out


# ------------------------------------------------------------------------------------------------ D4 / D5

def classify(ck: str, entry: dict, r5_members: list, outcome: dict, res: dict) -> tuple[str, str]:
    """D4/D5 of REACH_BASELINE.md for one claim of a round 6 entry. -> (class, cause)."""
    if entry["precheck"]["removed"]:
        return REMOVED, "compiled: " + ", ".join(entry["precheck"]["compiled_files"])
    if outcome.get("reached"):
        return REACHED, "reached in round 5"
    reason = res.get("reason") or ""
    checks = [
        (outcome.get("cause") == MF.NOT_REACHED, f"round 5 cause {outcome.get('cause')!r} is not NOT REACHED "
                                                 "(resolution)"),
        (reason.startswith(MEMBER_NOT_NAMED), "NOT REACHED (resolution), reason other than member not named"),
        (r5_members != entry["claim_keys"], "NOT REACHED (resolution), member not named; (function, scheme) keying "
                                            "leaves the key's claims unchanged"),
        (entry["scheme"] is not None, "NOT REACHED (resolution), member not named; null scheme"),
        (any(is_probed(f) for f in entry["precheck"]["cited_files"]), "no cited file in a probed language"),
    ]
    fail = next((why for ok, why in checks if not ok), None)
    return (NOT_REACHED, fail) if fail else (REACHED, "member not named in round 5; the (function, scheme) key "
                                                      "names it")


def replay_doc(queue: dict, manifest: dict, state: dict, repos: list, resolutions: dict) -> dict:
    """The replay: build() with the round 5 resolution standing in, then D4/D5 per claim. Pure on parsed records."""
    claims = resolved_claims(repos)
    q6 = build(queue, claims, lambda e: resolutions[e["r5_key"]])
    outcomes = R.outcomes_of(queue, state["keys"])
    r5_members = {e["key"]: sorted(e["claim_keys"], key=claim_sort) for e in queue["entries"]}
    rows = []
    for e in q6["entries"] + q6["removed"]:
        for ck in e["claim_keys"]:
            o = outcomes[ck]
            cls, cause = classify(ck, e, r5_members[e["r5_key"]], o, resolutions[e["r5_key"]])
            pc = e["precheck"]
            e_s = dict(e, precheck=dict(pc, removed=pc["d3s"]["removed"], compiled_files=pc["d3s"]["compiled_files"]))
            cls_s, _ = classify(ck, e_s, r5_members[e["r5_key"]], o, resolutions[e["r5_key"]])
            rows.append({"claim": ck, "r5_key": e["r5_key"], "r6_key": e["key"], "r6_folder": e["folder"],
                         "r5_key_claims": r5_members[e["r5_key"]], "r6_key_claims": e["claim_keys"],
                         "r5_reached": bool(o.get("reached")), "r5_out_of_domain": o.get("out_of_domain"),
                         "r5_cause": o.get("cause"), "d3": {"removed": pc["removed"],
                                                            "compiled_files": pc["compiled_files"]},
                         "d3s": pc["d3s"], "class": cls, "cause": cause, "class_d3s": cls_s})
    rows.sort(key=lambda r: claim_sort(r["claim"]))
    return {"queue": q6, "rows": rows}


def d3s_partition(rows: list) -> dict:
    """{claim: class} under D3s (step_site only): the same D4/D5 with D3s's removal in place of D3's."""
    return {r["claim"]: r["class_d3s"] for r in rows}


def partition(cls_of: dict, claims) -> dict:
    out = {REACHED: [], REMOVED: [], NOT_REACHED: []}
    for ck in sorted(claims, key=claim_sort):
        out[cls_of[ck]].append(ck)
    return out


def figures(part: dict, n: int) -> dict:
    """M1a, M1b and the compiled share over a population of n claims partitioned as part."""
    k_r, k_c = len(part[REACHED]), len(part[REMOVED])
    return {"n": n, "reached_upper_bound": k_r, "removed_compiled": k_c, "still_not_reached": len(part[NOT_REACHED]),
            "M1a": {"k": k_r, "n": n}, "M1b": {"k": k_r, "n": n - k_c}, "compiled_share": {"k": k_c, "n": n}}


def compare(rows: list, baseline: dict) -> dict:
    """Claim-by-claim agreement with REACH_BASELINE.json: class, round 6 key, D3 removal and files, for the 23
    in-domain claims and the 13 adapter-stage reclassified claims (whose baseline class is their D3 removal)."""
    mine = {r["claim"]: r for r in rows}
    theirs = {r["claim"]: r for r in baseline["claims"]}
    recl = {r["claim"]: r for r in baseline["reclassified_claims"]}
    diffs = []
    for ck in sorted(set(theirs) | set(recl) | set(mine), key=claim_sort):
        m, t = mine.get(ck), theirs.get(ck) or recl.get(ck)
        if m is None or t is None:
            diffs.append({"claim": ck, "why": "missing from " + ("the replay" if m is None else "the baseline")})
            continue
        want = t["replay"] if ck in theirs else REMOVED if t["precheck"]["removed"] else None
        for what, a, b in (("class", m["class"], want), ("r6_key", m["r6_key"], t["r6_key"]),
                           ("D3 removed", m["d3"]["removed"], t["precheck"]["removed"]),
                           ("D3 files", m["d3"]["compiled_files"], t["precheck"]["compiled_files"]),
                           ("r6 key claims", m["r6_key_claims"], t["r6_key_claims"])):
            if a != b:
                diffs.append({"claim": ck, "why": f"{what}: replay {a!r}, baseline {b!r}"})
    vs = baseline["variant_step_site_only"]["headline"]
    return {"claims_compared": len(set(theirs) | set(recl)), "disagreements": diffs, "agree": not diffs,
            "baseline_d3s_counts": {"reached": vs["would_be_reached"]["claims"],
                                    "removed": vs["removed_by_precheck"]["claims"],
                                    "not_reached": vs["still_not_reached"]["claims"]}}


def new_keys(rows: list) -> list[dict]:
    """Round 6 keys that would be reached and whose claims differ from their round 5 key's: each needs its own
    adapter session (no round 5 adapter was written for that key)."""
    out = {}
    for r in rows:
        if r["class"] == REACHED and r["r6_key_claims"] != r["r5_key_claims"]:
            out.setdefault(r["r6_key"], {"r6_key": r["r6_key"], "folder": r["r6_folder"], "r5_key": r["r5_key"],
                                         "claims": r["r6_key_claims"], "r5_reached": r["r5_reached"]})
    return [out[k] for k in sorted(out)]


def split_keys(rows: list) -> list[dict]:
    """Round 5 keys whose claims fall into two or more round 6 keys that would be reached (open question 5)."""
    by: dict[str, set] = {}
    for r in rows:
        if r["class"] == REACHED:
            by.setdefault(r["r5_key"], set()).add(r["r6_key"])
    return [{"r5_key": k, "r6_keys": sorted(v), "sessions": len(v)} for k, v in sorted(by.items()) if len(v) > 1]


# ------------------------------------------------------------------------------------------------ writer groups

SMOKE_FROZEN = HERE / "SMOKE_R5_FROZEN.json"
WRITER_BRIEF = "benchmark/adapters_r6/ADAPTER_WRITER_BRIEF_R6.md"
REWRITE_BRIEF = "benchmark/adapters_r6/REWRITE_BRIEF_R6.md"
OUTPUT = "adapter_r6.json"
REWRITE_OUTPUT = "adapter_r6_rewrite.json"
SPAWN_SCRIPT = HERE / "spawn_writers_r6.sh"
KEEP, FRESH = "keep_r5_adapter", "fresh_writer"


def writer_groups(rows: list, smoke: dict) -> dict:
    """Item 4 of the 2026-12-08 probe-ran entry of PREREG_R6_SAMPLE.md, over the round 6 keys that would be reached:
    a key whose claims equal its round 5 key's and whose frozen round 5 adapter passes the probe-typed smoke
    (SMOKE_R5_FROZEN.json) keeps that adapter unchanged (KEEP); every other key gets a fresh round 6 writer (FRESH):
    no round 5 adapter was written for it (its claims differ from its round 5 key's), or the round 5 adapter fails
    the typed smoke."""
    smoked = {a["key"]: a for a in smoke["adapters"]}
    keys: dict = {}
    for r in rows:
        if r["class"] == REACHED:
            keys.setdefault(r["r6_key"], {"r6_key": r["r6_key"], "folder": r["r6_folder"], "r5_key": r["r5_key"],
                                          "claims": r["r6_key_claims"], "r5_reached": r["r5_reached"],
                                          "same_claims": r["r6_key_claims"] == r["r5_key_claims"]})
    out = {KEEP: [], FRESH: []}
    for k in sorted(keys):
        e = keys[k]
        a = smoked.get(e["r5_key"])
        if e["same_claims"] and a is not None and a["smoke"] == "pass":
            out[KEEP].append(dict(e, r5_adapter=a["adapter"], r5_adapter_sha256=a["adapter_sha256"],
                                  why="its round 5 adapter (same claims) passes the probe-typed smoke"))
            continue
        if not e["same_claims"]:
            why = "no round 5 adapter for this key: its claims differ from its round 5 key's"
            if a is not None:
                why += f" (the round 5 key's adapter: typed smoke {a['smoke']})"
        elif a is None:
            why = "its round 5 key has no adapter in the frozen manifest"
        else:
            why = f"its round 5 adapter fails the probe-typed smoke ({a['smoke']})"
        out[FRESH].append(dict(e, why=why))
    return out


def inputs_list(root: Path = ROOT) -> dict:
    m = json.loads((root / MF.MANIFEST_REL).read_text())
    files = [R.QUEUE, R.MANIFEST, STATE, BASELINE] + [root / e["attempts"][e["final_attempt"] - 1]["resolution"]
                                                       for e in m["entries"].values()]
    return {os.path.relpath(p, root): _sha(p) for p in sorted(map(str, files))}


def replay() -> dict:
    queue = QR.load_queue(R.QUEUE)
    manifest = json.loads(Path(R.MANIFEST).read_text())
    state = json.loads(STATE.read_text())
    d = replay_doc(queue, manifest, state, R.load_repos(), r5_resolutions(manifest))
    rows = d["rows"]
    cls = {r["claim"]: r["class"] for r in rows}
    in_domain = [r["claim"] for r in rows if r["r5_out_of_domain"] is None]
    s_cls = d3s_partition(rows)
    pops = {"in_domain_after_r5_adapter_stage": in_domain, "reader_in_domain_at_queue_time": [r["claim"] for r in rows]}
    out = {"what": "round 6 queue builder and compiled pre-check (benchmark/adapters_r6/queue_r6.py) replayed over "
                   "the round 5 records, the round 5 final-attempt resolutions standing in for round 6 ones",
           "inputs": inputs_list(), "queue": d["queue"], "claims": rows, "populations": {}}
    for name, cks in pops.items():
        p, ps = partition(cls, cks), partition(s_cls, cks)
        out["populations"][name] = {"claims": len(cks), "partition": p, "figures": figures(p, len(cks)),
                                    "d3s_partition": {k: len(v) for k, v in ps.items()},
                                    "d3s_figures": figures(ps, len(cks))}
    out["baseline_comparison"] = compare(rows, json.loads(BASELINE.read_text()))
    out["new_keys"] = new_keys(rows)
    out["split_keys"] = split_keys(rows)
    return out


# ------------------------------------------------------------------------------------------------ report

def _cell(x) -> str:
    return str(x).replace("|", "\\|")


def _frac(f) -> str:
    return f"{f['k']} of {f['n']}"


def render_md(doc: dict, json_sha: str) -> str:
    P = doc["populations"]
    a, q = P["in_domain_after_r5_adapter_stage"], P["reader_in_domain_at_queue_time"]
    cmp_ = doc["baseline_comparison"]
    L = ["# Round 6 queue builder and pre-check: replay on the round 5 records", "",
         "Generated by `benchmark/adapters_r6/queue_r6.py replay`; do not edit by hand.",
         f"PIN: sha256 of `REPLAY_R5.json` = `{json_sha}`.", "",
         "This is a structural check, not a measurement of reach. The round 5 final-attempt resolutions stand in "
         "for the pre-queue resolutions a live round 6 reads (REACH_BASELINE.md D2), so the pre-check's agreement "
         "with the round 5 adapter-stage reclassifications is near-circular (open question 1) and is not evidence "
         "that a pre-queue resolution cites the same files. 'Reached' is an UPPER BOUND (D4) and no verdict: 4 of "
         "round 5's 7 reached claims ended UNKNOWN (adapter construction failed).", "",
         "## Partition against REACH_BASELINE.json", "",
         f"- Claims compared (23 in domain + 13 reclassified at round 5 adapter stage): {cmp_['claims_compared']}.",
         f"- Agreement claim by claim (class, round 6 key, its claims, D3 removal and files): "
         f"{'AGREE' if cmp_['agree'] else 'DISAGREE'}; disagreements: {len(cmp_['disagreements'])}."]
    for x in cmp_["disagreements"]:
        L.append(f"  - {x['claim']}: {x['why']}")
    L += ["", "| population | n | would be reached (upper bound) | removed (compiled) | still not reached |",
          "|---|---|---|---|---|"]
    for name, p in P.items():
        f = p["figures"]
        L.append(f"| {name} | {f['n']} | {f['reached_upper_bound']} | {f['removed_compiled']} | "
                 f"{f['still_not_reached']} |")
    L += ["", "## Figures (replay; 'reached' is the upper bound)", "",
          "On the 23 claims in domain after round 5 adapter-stage resolution (REACH_BASELINE's population):", "",
          f"- M1a (upper bound) = reached / reader-in-domain claims = {_frac(a['figures']['M1a'])}",
          f"- M1b (upper bound) = reached / claims surviving the pre-check = {_frac(a['figures']['M1b'])}",
          f"- compiled share of reader-in-domain claims = {_frac(a['figures']['compiled_share'])}", "",
          "On the 36 claims IN DOMAIN at round 5 queue time (what the reader classified; in a live round the "
          "pre-check sees these, the 13 adapter-stage reclassifications included):", "",
          f"- M1a (upper bound) = {_frac(q['figures']['M1a'])}",
          f"- M1b (upper bound) = {_frac(q['figures']['M1b'])}",
          f"- compiled share = {_frac(q['figures']['compiled_share'])}", "",
          "Variant D3s (step_site path only; reported, decides nothing): on the 23, "
          f"{a['d3s_partition'][REACHED]} would be reached, {a['d3s_partition'][REMOVED]} removed, "
          f"{a['d3s_partition'][NOT_REACHED]} still not reached (M1a {_frac(a['d3s_figures']['M1a'])}, M1b "
          f"{_frac(a['d3s_figures']['M1b'])}, compiled share {_frac(a['d3s_figures']['compiled_share'])}); "
          f"REACH_BASELINE D3s: {cmp_['baseline_d3s_counts']['reached']} / {cmp_['baseline_d3s_counts']['removed']} "
          f"/ {cmp_['baseline_d3s_counts']['not_reached']}. On the 36: {q['d3s_partition'][REACHED]} / "
          f"{q['d3s_partition'][REMOVED]} / {q['d3s_partition'][NOT_REACHED]}.", "",
          "## Per claim", "",
          "| claim | round 6 key (repo\\|function\\|scheme) | D3 | D3s | class | cause |", "|---|---|---|---|---|---|"]
    for r in doc["claims"]:
        d3 = ("removed: " + ", ".join(r["d3"]["compiled_files"])) if r["d3"]["removed"] else "kept"
        d3s = ("removed: " + ", ".join(r["d3s"]["compiled_files"])) if r["d3s"]["removed"] else "kept"
        tag = "" if r["r5_out_of_domain"] is None else " (reclassified at round 5 adapter stage)"
        L.append("| " + " | ".join(_cell(v) for v in (r["claim"] + tag, r["r6_key"], d3, d3s, r["class"],
                                                      r["cause"])) + " |")
    L += ["", "## Round 6 keys", "",
          f"Queued: {doc['queue']['counts']['entries']} keys ({doc['queue']['counts']['claims_queued']} claims); "
          f"removed by the pre-check: {doc['queue']['counts']['removed_keys']} keys "
          f"({doc['queue']['counts']['claims_removed']} claims).", "",
          "New keys (would be reached; their claims differ from their round 5 key's, so no round 5 adapter was "
          "written for this (function, scheme) key; a key reached in round 5 had one adapter for the shared "
          "function string, written blind to the scheme):", ""]
    for k in doc["new_keys"]:
        L.append(f"- `{k['r6_key']}` ({', '.join(k['claims'])}; from round 5 key `{k['r5_key']}`, "
                 f"{'reached' if k['r5_reached'] else 'not reached'} in round 5) -> folder `{k['folder']}`")
    L += ["", "Round 5 keys that split into several round 6 keys that would be reached (one adapter session each; "
              "open question 5):", ""]
    for s in doc["split_keys"]:
        L.append(f"- `{s['r5_key']}` -> {s['sessions']} sessions: " + ", ".join(f"`{k}`" for k in s["r6_keys"]))
    L += ["", "## Inputs (sha256)", ""] + [f"- `{p}` `{s}`" for p, s in doc["inputs"].items()]
    return "\n".join(L) + "\n"


def write_replay(out_dir: Path = HERE) -> dict:
    doc = replay()
    jp = Path(out_dir) / "REPLAY_R5.json"
    jp.write_text(_dump(doc), encoding="utf-8")
    (Path(out_dir) / "REPLAY_R5.md").write_text(render_md(doc, _sha(jp)), encoding="utf-8")
    return doc


# ------------------------------------------------------------------------------------------------ inputs (new keys)

def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def mk_r6():
    """make_adapter_inputs.py loaded as its own module instance with the round 6 template and contract paths (the
    round 5 module and its files are not touched)."""
    MK = _load("make_adapter_inputs_for_r6", A5 / "make_adapter_inputs.py")
    MK.TEMPLATES = {"python": HERE / "templates/adapter_template.py", "julia": HERE / "templates/adapter_template.jl"}
    MK.CONTRACT_MD = HERE / "CONTRACT_R6.md"
    MK.SCHEMA = "adapters_r6/inputs v1"
    return MK


def write_inputs(out: Path, repo: str, commit: str, tree: str, files: dict, function: str, scheme,
                 traceback: str | None = None) -> dict:
    """The round 6 input folder: make_adapter_inputs.write_folder (round 6 templates and CONTRACT_R6.md), plus
    SCHEME.txt (the claim's scheme string, exactly; the word null for a null scheme), MANIFEST.json rewritten last
    with SCHEME.txt listed. With traceback (a rewrite folder), TRACEBACK.txt as round 5's rewrite folders have it."""
    MK = mk_r6()
    man = MK.write_folder(out, repo, commit, tree, files, function, MK.template_languages(files), traceback)
    data = (NULL_SCHEME if scheme is None else scheme).encode("utf-8")
    MK._write(out / "SCHEME.txt", data)
    man["files"] = sorted(man["files"] + [{"path": "SCHEME.txt", "sha256": MK.sha256_bytes(data),
                                           "bytes": len(data)}], key=lambda f: f["path"].encode("utf-8"))
    man["scheme_null"] = scheme is None
    MK._write(out / "MANIFEST.json", _dump(man).encode("utf-8"))
    return man


def build_inputs(keys: list[dict], root: Path, clones: str, log=print) -> list[dict]:
    """One folder <root>/<folder> per new key (refuses an existing non-empty folder that is not intact)."""
    MK = mk_r6()
    rec = []
    for k in keys:
        repo, fn, sch = k["repo"], k["function"], k["scheme"]
        out = root / k["folder"]
        if (out / "MANIFEST.json").exists():
            bad = MK.check_folder(out)
            if bad:
                raise SystemExit(f"{out}: not intact ({bad}); remove it by hand to rebuild")
            log(f"{k['folder']}: intact, kept")
        else:
            arch = MK.archives()[repo]
            h, files, _ = MK.read_subtree(os.path.join(clones, MK.repo_dir(repo)), arch["commit"])
            if h != arch["tree_sha256"]:
                raise SystemExit(f"{repo}: tree sha256 {h} != population_archives.json: refused")
            write_inputs(out, repo, arch["commit"], h, files, fn, sch)
            log(f"{k['folder']}: built")
        man = (out / "MANIFEST.json").read_bytes()
        rec.append({"r6_key": k["r6_key"], "folder": k["folder"], "repo": repo, "function": fn, "scheme": sch,
                    "claims": k["claims"], "r5_key": k["r5_key"], "inputs_manifest_sha256": hashlib.sha256(man).hexdigest(),
                    "src_files": json.loads(man)["src_files"]})
    return rec


def keys_for_inputs(doc: dict, smoke: dict) -> list[dict]:
    """The FRESH group of writer_groups: one input folder each, built the same way whether the key is new or existed
    in round 5 with an adapter that fails the typed smoke (fresh folder, no round 5 adapter, no traceback)."""
    by = {e["key"]: e for e in doc["queue"]["entries"]}
    return [{"r6_key": k["r6_key"], "folder": k["folder"], "r5_key": k["r5_key"], "claims": k["claims"],
             "repo": by[k["r6_key"]]["repo"], "function": by[k["r6_key"]]["function"],
             "scheme": by[k["r6_key"]]["scheme"]} for k in writer_groups(doc["claims"], smoke)[FRESH]]


def inputs_record(doc: dict, smoke: dict, rec: list) -> dict:
    g = writer_groups(doc["claims"], smoke)
    return {
        "schema": "adapters_r6/inputs record v2",
        "what": "adapter-writer input folders of the round 6 keys that get a fresh writer (queue_r6.py inputs); "
                "no writer started",
        "contract": {"CONTRACT_R6.md": _sha(HERE / "CONTRACT_R6.md"),
                     "templates/adapter_template.jl": _sha(HERE / "templates/adapter_template.jl"),
                     "templates/adapter_template.py": _sha(HERE / "templates/adapter_template.py")},
        "from": {"REPLAY_R5.json": _sha(HERE / "REPLAY_R5.json"), "SMOKE_R5_FROZEN.json": _sha(SMOKE_FROZEN)},
        "groups": {KEEP: [{f: k[f] for f in ("r6_key", "r5_key", "claims", "r5_adapter", "r5_adapter_sha256", "why")}
                          for k in g[KEEP]],
                   FRESH: [{f: k[f] for f in ("r6_key", "r5_key", "claims", "why")} for k in g[FRESH]]},
        "split_keys": doc["split_keys"], "keys": rec}


# ------------------------------------------------------------------------------------------------ spawn lines

def adapters_rel(folder: str, name: str) -> str:
    return f"benchmark/adapters_r6/adapters/{folder}/{name}"


def spawn_line(folder: str, root: Path, rewrite: bool = False) -> str:
    """One `office spawn --clean` line, in the form of adapters_r5/spawn_writers.sh."""
    title = f"R6 adapter {folder}" + (" (rewrite)" if rewrite else "")
    return " ".join(["office", "spawn", "--clean", "--title", shlex.quote(title),
                     "--task-file", REWRITE_BRIEF if rewrite else WRITER_BRIEF,
                     "--file", shlex.quote(str(root / folder)), "--output", OUTPUT,
                     "--save-as", shlex.quote(adapters_rel(folder, REWRITE_OUTPUT if rewrite else OUTPUT))])


def spawn_script(record: dict, root: Path, check: bool = True) -> str:
    """The script that starts one writer per key of the INPUTS_R6.json record (the FRESH group). With check, every
    folder under root must be intact and its MANIFEST.json sha256 equal the record's."""
    if not root.is_absolute():
        raise SystemExit("--root must be an absolute path (the office copies an absolute --file from disk)")
    lines = ["#!/bin/sh",
             "# Round 6: one clean-room adapter writer per key of the fresh-writer group (benchmark/adapters_r6/",
             "# queue_r6.py spawn-script; PREREG_R6_SAMPLE.md, 2026-12-08 probe-ran entry, item 4).",
             "# Run from the physics repository checkout; --task-file is read from there, --file from disk.",
             "set -e"]
    MK = mk_r6() if check else None
    for k in record["keys"]:
        if check:
            out = root / k["folder"]
            if not (out / "MANIFEST.json").exists() or MK.check_folder(out):
                raise SystemExit(f"{out}: inputs not built or not intact; run `queue_r6.py inputs` first")
            sha = _sha(out / "MANIFEST.json")
            if sha != k["inputs_manifest_sha256"]:
                raise SystemExit(f"{k['folder']}: folder MANIFEST sha256 {sha} != recorded "
                                 f"{k['inputs_manifest_sha256']}")
        lines.append(spawn_line(k["folder"], root))
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------------------------------------ post (round 6 smoke)
#
# For each key of INPUTS_R6.json (the fresh-writer group): verify the packed record adapters/<folder>/adapter_r6.json,
# unpack adapter.jl and resolution.json next to it, run smoke_r6.smoke (Float64 call + probe-typed call) against the
# pinned clone as `smoke_r6.py frozen` does, and run the static and observed checks of the 2026-12-08 addition "LSRK
# wrapper convention" of PREREG_R6_SAMPLE.md. A failed key gets a rewrite input folder under REWRITE_ROOT, built as
# round 5 built its rewrite folders (fresh subtree read, TRACEBACK.txt, never the failed adapter).

INPUTS_RECORD = HERE / "INPUTS_R6.json"
ADAPTERS = HERE / "adapters"
PREREG_R6 = ROOT / "benchmark/claims_r6/PREREG_R6_SAMPLE.md"
SMOKE_JSON, SMOKE_MD = HERE / "SMOKE_R6.json", HERE / "SMOKE_R6.md"
REWRITE_ROOT = Path("/tmp/r6_rewrite_inputs")
REWRITE_SCRIPT = HERE / "spawn_rewrites_r6.sh"
AB_JL = HERE / "smoke_lsrk_ab.jl"
SMOKE_TIMEOUT = 1200        # s: a smoke call longer than 20 minutes is a FAIL (timeout)
SMOKE_LOG, AB_LOG = "smoke_r6.json", "lsrk_ab_r6.json"
POST_SCHEMA = "adapters_r6/smoke r6 v1"
LSRK_FUNCTIONS = ("LSRK144NiegemannDiehlBusch", "LSRK54CarpenterKennedy", "LSRKEulerMethod")
EXPLICIT_FUNCTIONS = ("ExplicitAlgorithm",)
WRAPPER_HEAD = "CTS.IncrementingODEFunction{true}"
WRAPPER_PARAMS = ("du", "u", "p", "τ", "α", "β")
WRAPPER_CANON = WRAPPER_HEAD + "((du, u, p, τ, α, β) -> (du .= α .* f(τ, u) .+ β .* du; nothing))"
TEXP_PARAMS = ("du", "u", "p", "τ")
TEXP_CANON = "(du, u, p, τ) -> (du .= f(τ, u); nothing)"
TEXP_STATEMENT = "du .= f(τ, u)"
PROVENANCE_INFERRED = "provenance inferred from output plus static check, not observed"
AB_METHOD = ("observed: a method overlay, added by the harness in the Julia process only, on the code's 6-argument "
             "call of IncrementingODEFunction (src/problems.jl line 85) records each (alpha, beta) step_u! passes "
             "(src/solvers/lsrk.jl line 64) and then calls o.f exactly as the code's method does; the adapter and "
             "the repository files are not edited (benchmark/adapters_r6/smoke_lsrk_ab.jl). Observation is "
             "possible because every call reaches the wrapper through that one method, so the 2N-recurrence "
             "fallback is not used")
_ID = r"[^\W\d][\w!′]*"
_KEYWORDS = ("let", "for", "local", "global", "function", "do", "begin", "while", "macro", "struct", "const",
             "where", "if", "try")


def smoke_mod():
    return _load("smoke_r6_for_queue_r6", HERE / "smoke_r6.py")


# ---------------------------------------------------------------- record verification and unpack

def verify_record(doc: dict, want_manifest_sha: str) -> list[str]:
    """Problems of a packed writer output (empty list = sound): the schema pack_output.py writes, the input folder's
    MANIFEST sha256 equal to INPUTS_R6.json's for the key, and an adapter that matches its own record (file named by
    the resolution, sha256 of its source)."""
    bad = []
    if doc.get("schema") != PO.OUT_SCHEMA:
        bad.append(f"schema {doc.get('schema')!r} != {PO.OUT_SCHEMA!r}")
    if doc.get("inputs_manifest_sha256") != want_manifest_sha:
        bad.append(f"inputs_manifest_sha256 {doc.get('inputs_manifest_sha256')} != INPUTS_R6.json's "
                   f"{want_manifest_sha}")
    res, ad = doc.get("resolution"), doc.get("adapter")
    if not isinstance(res, dict):
        bad.append("no resolution record")
    elif ad is not None:
        if not isinstance(ad, dict) or not isinstance(ad.get("source"), str):
            bad.append("adapter record without a source")
        else:
            if ad.get("file") != res.get("adapter_file") or ad.get("file") not in PO.ADAPTER_OF.values():
                bad.append(f"adapter file {ad.get('file')!r} is not the resolution's {res.get('adapter_file')!r}")
            if hashlib.sha256(ad["source"].encode("utf-8")).hexdigest() != ad.get("sha256"):
                bad.append("adapter sha256 does not match its source")
    elif res.get("adapter_file"):
        bad.append("the resolution names an adapter file and the record has none")
    return bad


def _unpack_file(path: Path, data: bytes) -> str:
    if path.exists():
        if path.read_bytes() != data:
            raise SystemExit(f"{path} exists and differs from the packed record; never edited here")
        return "verified"
    path.write_bytes(data)
    return "unpacked"


def unpack_record(doc: dict, kd: Path) -> dict:
    """adapter.jl (or .py) and resolution.json next to adapter_r6.json, in the bytes round 5's unpack writes; an
    existing file must equal them byte for byte."""
    out = {"resolution.json": _unpack_file(kd / "resolution.json", _dump(doc["resolution"]).encode("utf-8"))}
    ad = doc["adapter"]
    if ad is not None:
        out[ad["file"]] = _unpack_file(kd / ad["file"], ad["source"].encode("utf-8"))
    return out


def clean_manifest_check(out: Path) -> bool | None:
    """True/False: the clean-room manifest (<output>.clean.json) records this output's sha256; None: no manifest."""
    cm = Path(str(out) + ".clean.json")
    if not cm.exists():
        return None
    return json.loads(cm.read_text(encoding="utf-8")).get("output_sha256") == _sha(out)


# ---------------------------------------------------------------- static text checks

def _match_paren(s: str, i: int) -> int:
    """Index of the bracket closing s[i] ('(' / '[' / '{'), skipping string literals; -1 if unbalanced."""
    pairs = {"(": ")", "[": "]", "{": "}"}
    stack, j, n = [], i, len(s)
    while j < n:
        c = s[j]
        if c == '"':
            j += 1
            while j < n and s[j] != '"':
                j += 2 if s[j] == "\\" else 1
        elif c in pairs:
            stack.append(pairs[c])
        elif c in ")]}":
            if not stack or stack.pop() != c:
                return -1
            if not stack:
                return j
        j += 1
    return -1


def parse_lambda(text: str) -> dict | None:
    """'(a, b, ...) -> body' (the whole text) -> {params, body}; None if the text is not one such lambda with a
    parenthesised body."""
    t = text.strip()
    if not t.startswith("("):
        return None
    e = _match_paren(t, 0)
    if e < 0:
        return None
    rest = t[e + 1:].lstrip()
    if not rest.startswith("->"):
        return None
    body = rest[2:].strip()
    if not body.startswith("(") or _match_paren(body, 0) != len(body) - 1:
        return None
    params = [x.strip() for x in t[1:e].split(",")]
    return {"params": params, "body": body}


def rename(text: str, old: list, new: tuple) -> str:
    """Rename identifiers positionally (old[i] -> new[i]) at identifier boundaries, all at once."""
    m = dict(zip(old, new))
    if not m:
        return text
    rx = re.compile(r"(?<![\w!′])(" + "|".join(re.escape(o) for o in sorted(m, key=len, reverse=True)) +
                    r")(?![\w!′])")
    return rx.sub(lambda g: m[g.group(1)], text)


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def _calls(src: str, name: str) -> list[tuple[int, int, int]]:
    """(start of the qualified head, index of '(', index of ')') of every call `[Q.]name(...)` in src."""
    out = []
    for m in re.finditer(r"(?<![\w!.])((?:\w+\.)*" + re.escape(name) + r")\s*\(", src):
        o = m.end() - 1
        out.append((m.start(), o, _match_paren(src, o)))
    return out


def wrapper_text_check(src: str) -> dict:
    """The LSRK wrapper text check: the one `IncrementingODEFunction{true}(...)` expression of the adapter, its
    lambda's six parameters renamed positionally to (du, u, p, τ, α, β), whitespace runs collapsed to one space,
    compared character for character with the addendum's expression. The call's single argument is taken with the
    whitespace around it and the argument list's trailing comma removed (both are punctuation of the call, not of the
    wrapper); `strict_match` is the comparison with them kept."""
    calls = _calls(src, "IncrementingODEFunction{true}")
    r = {"canonical": WRAPPER_CANON, "found": len(calls), "raw": None, "normalised": None, "match": False,
         "strict_normalised": None, "strict_match": False, "trailing_comma_dropped": False, "params": None,
         "problem": None}
    if len(calls) != 1:
        r["problem"] = f"{len(calls)} IncrementingODEFunction{{true}}(...) expressions (need exactly 1)"
        return r
    a, o, c = calls[0]
    if c < 0:
        r["problem"] = "unbalanced parentheses"
        return r
    raw = src[a:c + 1]
    head = src[a:o]
    arg = src[o + 1:c].strip()
    if arg.endswith(","):
        arg, r["trailing_comma_dropped"] = arg[:-1].rstrip(), True
    lam = parse_lambda(arg)
    r["raw"] = raw
    if lam is None:
        r["problem"] = "the argument is not one lambda with a parenthesised body"
        return r
    r["params"] = lam["params"]
    if len(lam["params"]) != 6:
        r["problem"] = f"the lambda has {len(lam['params'])} parameters (need 6)"
        return r
    r["normalised"] = norm_ws(head + "(" + rename(arg, lam["params"], WRAPPER_PARAMS) + ")")
    r["strict_normalised"] = norm_ws(rename(raw, lam["params"], WRAPPER_PARAMS))
    r["match"] = r["normalised"] == WRAPPER_CANON
    r["strict_match"] = r["strict_normalised"] == WRAPPER_CANON
    if not r["match"]:
        r["problem"] = "differs from the addendum's expression"
    return r


def static_ab_check(src: str) -> dict:
    """The static provenance check on the wrapper lambda: six distinct plain parameters; the body has no numeric
    literal; the 5th and 6th parameters are read in the body and never assigned (no `=`, `.=` or op-assignment to
    them), and nothing in the body can shadow them (no nested lambda, no block keyword, no macro)."""
    r = {"ok": False, "problems": []}
    calls = _calls(src, "IncrementingODEFunction{true}")
    if len(calls) != 1 or calls[0][2] < 0:
        r["problems"].append(f"{len(calls)} IncrementingODEFunction{{true}}(...) expressions (need exactly 1)")
        return r
    _a, o, c = calls[0]
    arg = src[o + 1:c].strip()
    arg = arg[:-1].rstrip() if arg.endswith(",") else arg
    lam = parse_lambda(arg)
    if lam is None:
        r["problems"].append("the argument is not one lambda with a parenthesised body")
        return r
    ps, body = lam["params"], lam["body"]
    if len(ps) != 6 or not all(re.fullmatch(_ID, p) for p in ps) or len(set(ps)) != 6:
        r["problems"].append(f"parameters {ps} are not six distinct plain identifiers")
        return r
    if re.search(r"(?<![\w!′.])(\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+)", body):
        r["problems"].append("numeric literal in the body")
    for p in ps[4:]:
        uses = re.findall(r"(?<![\w!′])" + re.escape(p) + r"(?![\w!′])", body)
        if not uses:
            r["problems"].append(f"{p} (parameter {ps.index(p) + 1}) is not read in the body")
        if re.search(r"(?<![\w!′])" + re.escape(p) + r"\s*(?:\.?[-+*/^÷%]?=)(?!=)", body):
            r["problems"].append(f"{p} (parameter {ps.index(p) + 1}) is assigned in the body")
    if "->" in body:
        r["problems"].append("nested lambda in the body (may shadow a parameter)")
    kw = [k for k in _KEYWORDS if re.search(r"(?<![\w!])" + k + r"(?![\w!])", body)]
    if kw:
        r["problems"].append(f"block keyword(s) {kw} in the body (may shadow a parameter)")
    if "@" in body:
        r["problems"].append("macro in the body")
    r["ok"] = not r["problems"]
    r["params"], r["body"] = ps, body
    return r


def texp_text_check(src: str) -> dict:
    """ExplicitAlgorithm keys: the T_exp! lambda, parameters renamed positionally to (du, u, p, τ), whitespace
    collapsed, must be exactly TEXP_CANON, i.e. its one statement is `du .= f(τ, u)` (then `nothing`): pure argument
    adaptation."""
    r = {"canonical": TEXP_CANON, "statement": TEXP_STATEMENT, "found": 0, "raw": None, "normalised": None,
         "match": False, "problem": None}
    hits = list(re.finditer(r"(?<![\w!])T_exp!\s*=\s*(?=\()", src))
    r["found"] = len(hits)
    if len(hits) != 1:
        r["problem"] = f"{len(hits)} `T_exp! = (...) -> (...)` definitions (need exactly 1)"
        return r
    i = hits[0].end()
    pe = _match_paren(src, i)
    m = re.compile(r"\s*->\s*").match(src, pe + 1) if pe > 0 else None
    be = _match_paren(src, m.end()) if m and src[m.end():m.end() + 1] == "(" else -1
    if be < 0:
        r["problem"] = "T_exp! is not a lambda with a parenthesised body"
        return r
    raw = src[i:be + 1]
    lam = parse_lambda(raw)
    r["raw"] = raw
    if lam is None or len(lam["params"]) != 4:
        r["problem"] = "T_exp! is not a 4-parameter lambda"
        return r
    r["normalised"] = norm_ws(rename(raw, lam["params"], TEXP_PARAMS))
    r["match"] = r["normalised"] == TEXP_CANON
    if not r["match"]:
        r["problem"] = "differs from pure argument adaptation"
    return r


# ---------------------------------------------------------------- the observed (alpha, beta) call

def ab_call(adapter: str, alg: str, work: str, repo: str, timeout: int = SMOKE_TIMEOUT) -> dict:
    """smoke_lsrk_ab.jl under sb.sh with the repository's environment, the same command line as the probe-typed
    call (smoke_r6.typed_command) with this runner in its place and the algorithm name appended."""
    S = smoke_mod()
    H = S.S5._harvest()
    if os.path.exists(work):
        shutil.rmtree(work)
    os.makedirs(work)
    copy = os.path.join(work, os.path.basename(adapter))
    Path(copy).write_bytes(Path(adapter).read_bytes())
    out = os.path.join(work, "ab_result.json")
    cmd = list(S.typed_command("julia", copy, out, repo=repo, H=H))
    cmd[cmd.index(S.RUN_JL)] = str(AB_JL)
    cmd.append(alg)
    t = time.monotonic()
    with open(os.path.join(work, "sandbox.log"), "a") as lf:
        st, tail = H._timed_sb(work, timeout, tuple(cmd), lf)
    r = {"wall_s": round(time.monotonic() - t, 2), "sandbox_exit": st}
    if not os.path.exists(out):
        r.update(ok=False, observed=False, reason=f"timeout after {timeout} s" if st == "timeout" else
                 "the observer wrote no result", traceback=tail[-4000:] if st != "timeout" else None)
        return r
    r.update(json.loads(Path(out).read_text(encoding="utf-8")))
    r["ok"] = bool(r.get("ok")) and st == "ok"
    return r


# ---------------------------------------------------------------- one key

def first_line(tb) -> str | None:
    return smoke_mod().first_line(tb)


def kind_of(function: str) -> str:
    return "lsrk" if function in LSRK_FUNCTIONS else "explicit" if function in EXPLICIT_FUNCTIONS else "other"


def check_traceback(reasons: list, checks: dict) -> str:
    """The TRACEBACK.txt of a key whose smoke calls passed and a check failed: what failed, never the adapter's text."""
    L = ["Round 6 smoke check: the Float64 call and the probe-typed call passed; the adapter failed these checks:"]
    for x in reasons:
        if x == "wrapper-text":
            L.append("wrapper-text: the adapter's IncrementingODEFunction{true}(...) expression, its lambda's six "
                     "parameters renamed to (du, u, p, τ, α, β), is not character for character " + WRAPPER_CANON +
                     " (the only wrapper PREREG_R6_SAMPLE.md, 2026-12-08 addition 'LSRK wrapper convention', "
                     "permits for a LowStorageRungeKutta2N method): " + str(checks["wrapper_text"]["problem"]))
        elif x == "alpha-beta-static":
            L.append("alpha-beta-static: " + "; ".join(checks["alpha_beta_static"]["problems"]))
        elif x == "alpha-beta":
            ab = checks["alpha_beta"]
            st = sorted({m["stage"] for m in ab.get("mismatches") or []})
            L.append("alpha-beta: " + str(ab.get("reason")) + (f" (stages {st})" if st else ""))
        elif x == "texp-text":
            L.append("texp-text: the T_exp! wrapper, parameters renamed to (du, u, p, τ), is not " + TEXP_CANON +
                     ": " + str(checks["texp_text"]["problem"]))
    return "\n".join(L) + "\n"


def smoke_key(k: dict, adapters: Path = ADAPTERS, smoke=None, ab=None, log=print) -> dict:
    """Verify, unpack, smoke and check one key of INPUTS_R6.json. Resumable: an existing smoke or observation log next
    to the record is read, not re-run. -> the key's row of SMOKE_R6.json (without the rewrite part)."""
    kd = adapters / k["folder"]
    out = kd / OUTPUT
    row = {"key": k["folder"], "r6_key": k["r6_key"], "claims": k["claims"], "function": k["function"],
           "scheme": k["scheme"], "kind": kind_of(k["function"]), "record": adapters_rel(k["folder"], OUTPUT)}
    if not out.exists():
        raise SystemExit(f"{out}: no writer output")
    doc = json.loads(out.read_text(encoding="utf-8"))
    bad = verify_record(doc, k["inputs_manifest_sha256"])
    if bad:
        raise SystemExit(f"{out}: refused: {bad}")
    cm = clean_manifest_check(out)
    if cm is False:
        raise SystemExit(f"{out}: its .clean.json manifest records another output sha256")
    row.update(record_sha256=_sha(out), clean_manifest_output_sha256_ok=cm, unpacked=unpack_record(doc, kd))
    ad = doc["adapter"]
    if ad is None:
        row.update(adapter=None, overall="NO ADAPTER", fail_reasons=[], first_error=None,
                   no_adapter_reason=doc["resolution"].get("no_adapter_reason"))
        return row
    adapter = kd / ad["file"]
    row.update(adapter=adapters_rel(k["folder"], ad["file"]), adapter_sha256=ad["sha256"])
    src = ad["source"]
    sj = kd / SMOKE_LOG
    if sj.exists():
        lg = json.loads(sj.read_text(encoding="utf-8"))
        log(f"{k['folder']}: {SMOKE_LOG} exists ({lg['result']['status']}); not re-run")
    else:
        work = os.path.join("/tmp/adapters_r6_post", k["folder"])
        lg = (smoke or (lambda a, o, repo, work: smoke_mod().smoke(a, o, repo=repo, work=work,
                                                                    timeout=SMOKE_TIMEOUT)))(
            str(adapter), str(sj), k["repo"], work)
        log(f"{k['folder']}: smoke {lg['result']['status']} ({lg['result'].get('failed_call')})")
        flog = os.path.join(work, "float", "adapter_construction_errors.txt")
        lg["float_construction_logged"] = os.path.exists(flog) and any(x.strip() for x in open(flog))
        sj.write_text(_dump(lg), encoding="utf-8")
    res = lg["result"]
    typed = lg.get("typed") or {}
    row["smoke_log"] = adapters_rel(k["folder"], SMOKE_LOG)
    row["float"] = lg["float"]["result"]["status"] if lg.get("float") else res["status"]
    row["typed"] = typed.get("status") or ("not run" if res["status"] == "not run" else None)
    row["failed_call"] = res.get("failed_call")
    row["construction_log_gained"] = {"float": lg.get("float_construction_logged"),
                                      "typed": typed.get("construction_logged")}
    row["probe_stopped"] = typed.get("probe_stopped")
    row["wall_s"] = {"float": (lg.get("float") or {}).get("wall_s"), "typed": typed.get("wall_s")}
    reasons, checks = [], {}
    if res["status"] == "not run":
        reasons.append("not run (environment)")
    elif res["status"] != "pass":
        tb = res.get("traceback") or ""
        reasons.append("timeout" if tb.startswith("timeout after") else res.get("failed_call") or "smoke")
    if row["kind"] == "lsrk":
        checks["wrapper_text"] = wrapper_text_check(src)
        checks["alpha_beta_static"] = static_ab_check(src)
        if not checks["wrapper_text"]["match"]:
            reasons.append("wrapper-text")
        if not checks["alpha_beta_static"]["ok"]:
            reasons.append("alpha-beta-static")
        if res["status"] == "pass":
            aj = kd / AB_LOG
            if aj.exists():
                abr = json.loads(aj.read_text(encoding="utf-8"))
                log(f"{k['folder']}: {AB_LOG} exists (ok={abr.get('ok')}); not re-run")
            else:
                abr = (ab or ab_call)(str(adapter), k["function"], os.path.join("/tmp/adapters_r6_post",
                                                                                k["folder"], "ab"), k["repo"])
                aj.write_text(_dump(abr), encoding="utf-8")
                log(f"{k['folder']}: alpha-beta observation ok={abr.get('ok')}")
            checks["alpha_beta"] = dict(abr, method=AB_METHOD, provenance="observed",
                                        log=adapters_rel(k["folder"], AB_LOG))
            if not abr.get("ok"):
                reasons.append("alpha-beta")
        else:
            checks["alpha_beta"] = {"ok": None, "method": AB_METHOD, "reason": "not run: a smoke call failed"}
    elif row["kind"] == "explicit":
        checks["texp_text"] = texp_text_check(src)
        if not checks["texp_text"]["match"]:
            reasons.append("texp-text")
    row["checks"] = checks
    row["fail_reasons"] = reasons
    row["overall"] = "PASS" if not reasons else "NOT RUN" if reasons == ["not run (environment)"] else "FAIL"
    if res["status"] == "fail":
        row["first_error"] = first_line(res.get("traceback"))
        row["traceback"] = res.get("traceback")
    elif reasons:
        row["traceback"] = check_traceback(reasons, checks)
        row["first_error"] = first_line(row["traceback"].split("\n", 1)[1])
    else:
        row["first_error"], row["traceback"] = None, None
    return row


# ---------------------------------------------------------------- rewrite folders

def build_rewrite_inputs(k: dict, traceback: str, root: Path, clones: str, log=print) -> dict:
    """<root>/<folder>: the round 6 input folder of the key (fresh subtree read, tree sha256 checked, round 6
    templates, CONTRACT_R6.md, FUNCTION.txt, SCHEME.txt) with TRACEBACK.txt, as round 5's rewrite folders
    (make_adapter_inputs.build(..., traceback=...)). An existing intact folder with this traceback is kept; one that
    differs is refused."""
    MK = mk_r6()
    out = root / k["folder"]
    if (out / "MANIFEST.json").exists():
        bad = MK.check_folder(out)
        tb = out / "TRACEBACK.txt"
        if bad or not tb.exists() or tb.read_bytes() != traceback.encode("utf-8"):
            raise SystemExit(f"{out}: exists and is not this key's rewrite folder ({bad or 'TRACEBACK.txt differs'});"
                             " remove it by hand to rebuild")
        log(f"{k['folder']}: rewrite inputs intact, kept")
    else:
        if out.exists():
            shutil.rmtree(out)          # an interrupted build (MANIFEST.json is written last)
        arch = MK.archives()[k["repo"]]
        h, files, _ = MK.read_subtree(os.path.join(clones, MK.repo_dir(k["repo"])), arch["commit"])
        if h != arch["tree_sha256"]:
            raise SystemExit(f"{k['repo']}: tree sha256 {h} != population_archives.json: refused")
        write_inputs(out, k["repo"], arch["commit"], h, files, k["function"], k["scheme"], traceback=traceback)
        log(f"{k['folder']}: rewrite inputs built")
    man = (out / "MANIFEST.json").read_bytes()
    return {"inputs": str(out), "inputs_manifest_sha256": hashlib.sha256(man).hexdigest(),
            "traceback_sha256": hashlib.sha256(traceback.encode("utf-8")).hexdigest(),
            "spawn": spawn_line(k["folder"], root, rewrite=True)}


# ---------------------------------------------------------------- post

def post(record: dict, adapters: Path = ADAPTERS, root: Path = REWRITE_ROOT, clones: str | None = None,
         smoke=None, ab=None, builder=None, log=print) -> dict:
    """SMOKE_R6.json's document: one row per key of the INPUTS_R6.json record, run sequentially; a FAIL row gets its
    rewrite folder (builder(key record, traceback) -> rewrite part; default build_rewrite_inputs under root)."""
    builder = builder or (lambda k, tb: build_rewrite_inputs(k, tb, root, clones or QR.DEFAULT_CLONES, log=log))
    rows = []
    for k in record["keys"]:
        row = smoke_key(k, adapters, smoke=smoke, ab=ab, log=log)
        if row["overall"] == "FAIL":
            row["rewrite"] = builder(k, row["traceback"])
        rows.append(row)
    S = smoke_mod()
    runners = [HERE / "queue_r6.py", HERE / "smoke_r6.py", Path(S.RUN_JL), AB_JL]
    failed = [r["key"] for r in rows if r["overall"] == "FAIL"]
    return {"schema": POST_SCHEMA,
            "what": "round 6 smoke of the fresh writers' adapters (queue_r6.py post): record check, unpack, "
                    "smoke_r6.smoke (Float64 call + probe-typed call, timeout 1200 s per call), the LSRK checks of "
                    "PREREG_R6_SAMPLE.md's 2026-12-08 addition 'LSRK wrapper convention' and the T_exp! check",
            "inputs": {os.path.relpath(p, ROOT): _sha(p) for p in [INPUTS_RECORD, PREREG_R6] + runners},
            "wrapper_canonical": WRAPPER_CANON, "texp_canonical": TEXP_CANON,
            "wrapper_comparison": "the call's argument without surrounding whitespace and the argument list's "
                                  "trailing comma; whitespace runs collapsed to one space; nothing else "
                                  "(strict_match keeps them)",
            "alpha_beta_method": AB_METHOD,
            "counts": {"keys": len(rows), "pass": sum(r["overall"] == "PASS" for r in rows), "fail": len(failed),
                       "other": sum(r["overall"] not in ("PASS", "FAIL") for r in rows)},
            "failed": failed, "rows": rows}


def _yn(x) -> str:
    return {True: "yes", False: "no", None: "n/a"}.get(x, str(x))


def render_smoke_md(doc: dict, json_sha: str) -> str:
    L = ["# Round 6 smoke of the fresh writers' adapters", "",
         "Generated by `benchmark/adapters_r6/queue_r6.py post`; do not edit by hand.",
         f"PIN: sha256 of `SMOKE_R6.json` = `{json_sha}`.", "",
         "Per key: the packed record checked (schema, inputs MANIFEST sha256 = INPUTS_R6.json's, adapter sha256), "
         "adapter and resolution unpacked next to it, round 5's Float64 call and the round 6 probe-typed call "
         "(`smoke_r6.smoke`, pinned clone, round-4 sandbox, 1200 s per call). LowStorageRungeKutta2N keys also get "
         "the checks of PREREG_R6_SAMPLE.md's 2026-12-08 addition 'LSRK wrapper convention'; ExplicitAlgorithm keys "
         "the T_exp! check. No probe value is recorded.", "",
         f"Keys: {doc['counts']['keys']}; PASS {doc['counts']['pass']}; FAIL {doc['counts']['fail']}; other "
         f"{doc['counts']['other']}.", "",
         "| key | claims | Float64 call | typed call | wrapper-text | alpha-beta | overall | first error |",
         "|---|---|---|---|---|---|---|---|"]
    for r in doc["rows"]:
        c = r.get("checks") or {}
        if r["kind"] == "lsrk":
            wt = "match" if c["wrapper_text"]["match"] else "MISMATCH"
            ab = c["alpha_beta"]
            abs_ = "static ok" if c["alpha_beta_static"]["ok"] else "static FAIL"
            abv = {True: "observed ok", False: "FAIL", None: "not run"}[ab.get("ok")]
            abc = f"{abv}; {abs_}"
        elif r["kind"] == "explicit":
            wt = "n/a (T_exp! " + ("pure" if c["texp_text"]["match"] else "NOT pure") + ")"
            abc = "n/a"
        else:
            wt = abc = "n/a"
        L.append("| " + " | ".join(_cell(x) for x in (
            r["key"], ", ".join(r["claims"]), r.get("float"), r.get("typed"), wt, abc,
            r["overall"] + (f" ({', '.join(r['fail_reasons'])})" if r["fail_reasons"] else ""),
            r.get("first_error") or "")) + " |")
    L += ["", "## Construction log and probe stop", "",
          "| key | construction log gained a line (Float64 / typed) | probe stopped in the typed call |", "|---|---|---|"]
    for r in doc["rows"]:
        g = r.get("construction_log_gained") or {}
        L.append(f"| {r['key']} | {_yn(g.get('float'))} / {_yn(g.get('typed'))} | {_yn(r.get('probe_stopped'))} |")
    lsrk = [r for r in doc["rows"] if r["kind"] == "lsrk"]
    if lsrk:
        L += ["", "## LSRK checks", "",
              f"Addendum expression: `{doc['wrapper_canonical']}`.", "",
              f"Comparison: {doc['wrapper_comparison']}.", "",
              f"(alpha, beta) method: {doc['alpha_beta_method']}.", ""]
        for r in lsrk:
            c = r["checks"]
            w, s, ab = c["wrapper_text"], c["alpha_beta_static"], c["alpha_beta"]
            L += [f"### {r['key']}", "",
                  f"- wrapper-text: {'match' if w['match'] else 'MISMATCH'} (strict, trailing comma and the "
                  f"whitespace around the argument kept: {'match' if w['strict_match'] else 'mismatch'}; trailing "
                  f"comma dropped: {_yn(w['trailing_comma_dropped'])}){'; ' + w['problem'] if w['problem'] else ''}",
                  f"  - normalised: `{w['normalised']}`",
                  f"- alpha-beta-static: {'ok' if s['ok'] else 'FAIL: ' + '; '.join(s['problems'])}",
                  f"- alpha-beta: {ab.get('provenance', 'not observed')}; "
                  + ({True: "ok", False: "FAIL: " + str(ab.get("reason")), None: str(ab.get("reason"))}
                     [ab.get("ok")])]
            if ab.get("pairs"):
                exp = [(e["alpha"], e["beta"]) for e in ab.get("expected") or []]
                L.append(f"  - stages {ab.get('stages')}; step calls {ab.get('step_calls')}; coefficient type "
                         f"{ab.get('coef_type')}; observed pairs equal (1, A[stage]) at every stage: "
                         f"{_yn(not ab.get('mismatches'))}")
                for i, call in enumerate(ab["pairs"], 1):
                    L.append(f"  - step call {i}: " + ", ".join(f"({p['alpha']}, {p['beta']})" for p in call))
                L.append("  - expected: " + ", ".join(f"({a}, {b})" for a, b in exp))
            L.append("")
    exp_ = [r for r in doc["rows"] if r["kind"] == "explicit"]
    if exp_:
        L += ["## T_exp! check (ExplicitAlgorithm keys)", "", f"Canonical: `{doc['texp_canonical']}`.", ""]
        for r in exp_:
            t = r["checks"]["texp_text"]
            L.append(f"- {r['key']}: {'pure argument adaptation' if t['match'] else 'NOT pure: ' + str(t['problem'])}"
                     f"; normalised `{t['normalised']}`")
        L.append("")
    L += ["## Rewrite folders", ""]
    fails = [r for r in doc["rows"] if r["overall"] == "FAIL"]
    if not fails:
        L.append("No key failed: no rewrite folder, no spawn_rewrites_r6.sh.")
    for r in fails:
        rw = r["rewrite"]
        L.append(f"- {r['key']}: `{rw['inputs']}`, MANIFEST sha256 `{rw['inputs_manifest_sha256']}`, TRACEBACK.txt "
                 f"sha256 `{rw['traceback_sha256']}`")
    L += ["", "## Inputs (sha256)", ""] + [f"- `{p}` `{s}`" for p, s in sorted(doc["inputs"].items())]
    return "\n".join(L) + "\n"


def write_post(doc: dict, out_dir: Path = HERE):
    jp = Path(out_dir) / SMOKE_JSON.name
    jp.write_text(_dump(doc), encoding="utf-8")
    (Path(out_dir) / SMOKE_MD.name).write_text(render_smoke_md(doc, _sha(jp)), encoding="utf-8")


def rewrite_script(doc: dict, root: Path = REWRITE_ROOT, check: bool = True) -> str | None:
    """spawn_rewrites_r6.sh: one `office spawn --clean` line per FAIL row of SMOKE_R6.json (REWRITE_BRIEF_R6.md, the
    rewrite folder, output adapter_r6.json saved as adapter_r6_rewrite.json beside the first attempt). None if no key
    failed. With check, each folder must be intact and its MANIFEST sha256 equal the recorded one."""
    if not root.is_absolute():
        raise SystemExit("--root must be an absolute path (the office copies an absolute --file from disk)")
    fails = [r for r in doc["rows"] if r["overall"] == "FAIL"]
    if not fails:
        return None
    MK = mk_r6() if check else None
    lines = ["#!/bin/sh",
             "# Round 6: one clean-room rewrite per key that failed the round 6 smoke (benchmark/adapters_r6/",
             "# queue_r6.py rewrite-script, from SMOKE_R6.json); one rewrite per key. The session sees TRACEBACK.txt,",
             "# never the failed adapter. Run from the physics repository checkout.",
             "set -e"]
    for r in fails:
        rw = r.get("rewrite") or {}
        out = root / r["key"]
        if check:
            if not (out / "MANIFEST.json").exists() or MK.check_folder(out) or not (out / "TRACEBACK.txt").exists():
                raise SystemExit(f"{out}: rewrite inputs not built or not intact; run `queue_r6.py post` first")
            if _sha(out / "MANIFEST.json") != rw.get("inputs_manifest_sha256"):
                raise SystemExit(f"{r['key']}: folder MANIFEST sha256 != recorded {rw.get('inputs_manifest_sha256')}")
        lines.append(spawn_line(r["key"], root, rewrite=True))
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------------------------------------ CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("replay")
    r.add_argument("--out", default=str(HERE))
    i = sub.add_parser("inputs")
    i.add_argument("--root", required=True)
    i.add_argument("--clones", default=QR.DEFAULT_CLONES)
    i.add_argument("--record", default=str(HERE / "INPUTS_R6.json"))
    sp = sub.add_parser("spawn-script")
    sp.add_argument("--root", default="/tmp/r6_adapter_inputs")
    sp.add_argument("--record", default=str(HERE / "INPUTS_R6.json"))
    sp.add_argument("--out", default=str(SPAWN_SCRIPT))
    po = sub.add_parser("post")
    po.add_argument("--record", default=str(INPUTS_RECORD))
    po.add_argument("--root", default=str(REWRITE_ROOT))
    po.add_argument("--clones", default=QR.DEFAULT_CLONES)
    po.add_argument("--out-dir", default=str(HERE))
    rw = sub.add_parser("rewrite-script")
    rw.add_argument("--smoke", default=str(SMOKE_JSON))
    rw.add_argument("--root", default=str(REWRITE_ROOT))
    rw.add_argument("--out", default=str(REWRITE_SCRIPT))
    a = ap.parse_args(argv)
    if a.cmd == "post":
        doc = post(json.loads(Path(a.record).read_text()), root=Path(a.root), clones=a.clones,
                   log=lambda m: print(m, file=sys.stderr))
        write_post(doc, Path(a.out_dir))
        print(json.dumps({"counts": doc["counts"], "failed": doc["failed"]}, indent=1))
        return 0
    if a.cmd == "rewrite-script":
        text = rewrite_script(json.loads(Path(a.smoke).read_text()), Path(a.root))
        if text is None:
            print("no key failed the round 6 smoke: no rewrite script written")
            return 0
        Path(a.out).write_text(text, encoding="utf-8")
        print(text, end="")
        return 0
    if a.cmd == "replay":
        doc = write_replay(Path(a.out))
        print(json.dumps({k: v["figures"] for k, v in doc["populations"].items()}, indent=1))
        print("baseline agree:", doc["baseline_comparison"]["agree"])
        return 0 if doc["baseline_comparison"]["agree"] else 1
    if a.cmd == "spawn-script":
        text = spawn_script(json.loads(Path(a.record).read_text()), Path(a.root))
        Path(a.out).write_text(text, encoding="utf-8")
        print(text, end="")
        return 0
    doc = json.loads((HERE / "REPLAY_R5.json").read_text())
    smoke = json.loads(SMOKE_FROZEN.read_text())
    rec = build_inputs(keys_for_inputs(doc, smoke), Path(a.root), a.clones, log=lambda m: print(m, file=sys.stderr))
    Path(a.record).write_text(_dump(inputs_record(doc, smoke, rec)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
