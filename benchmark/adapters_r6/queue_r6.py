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
in (manifest_r5.json names it with its sha256; checked here).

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
import sys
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
    pre-check removes are listed under `removed` with reason 'compiled' and are not queued."""
    ents, removed = [], []
    for e in rekey(queue, claims):
        e = dict(e, precheck=precheck(resolution_of(e)))
        (removed if e["precheck"]["removed"] else ents).append(e)
    for e in removed:
        e["reason"] = "compiled"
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


def write_inputs(out: Path, repo: str, commit: str, tree: str, files: dict, function: str, scheme) -> dict:
    """The round 6 input folder: make_adapter_inputs.write_folder (round 6 templates and CONTRACT_R6.md), plus
    SCHEME.txt (the claim's scheme string, exactly; the word null for a null scheme), MANIFEST.json rewritten last
    with SCHEME.txt listed."""
    MK = mk_r6()
    man = MK.write_folder(out, repo, commit, tree, files, function, MK.template_languages(files))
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
    a = ap.parse_args(argv)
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
