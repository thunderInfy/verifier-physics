"""Build the inputs of the IMEX stage 2 blind triage (step (c) of the stage 2 entry). Builds only: runs no writer.

    uv run python benchmark/imex_s2/make_triage_inputs.py           # (re)write benchmark/imex_s2/triage/*
    uv run python benchmark/imex_s2/make_triage_inputs.py --check   # exit 1 if any output differs

ITEMS. The 74 keys of frozen_keys.json with in_stage2 true. Each key's claim is the resolved round 5 claim the key
names: the PRIMARY slot claim files (benchmark/claims_r5/slot_inputs.primary, sha256-checked against SLOTS.json),
loaded with claims_v0.load and its quote check against the repository's docs bundle, resolved with
resolve.resolve_repo; key = report_r5.claim_key(repo, i), i the position in the resolved claims. This is the same
path benchmark/adapters_r5/queue_r5.py build_queue takes, and each key's function string is checked against the
pinned QUEUE.json entry. An item carries only what the round 5 writers stated about the claim (repository, function,
scheme, the order they stated) and the verbatim doc text they cited (file, line range, quote; exact duplicates
across the two writers kept once). Everything we added from round 5 on is dropped: the key and its '#n', the 15.A5
code and the method_class it is read from, the list-filled order (an order the writers did not state is null),
provenance, notes, resolution and fill notes, field tags of the evidence, language, queue status, verdicts.
ITEM_FIELDS / EVIDENCE_FIELDS below are the allowlist; build() asserts every item has exactly those fields.

CONTROLS. Three items with a known class: resolved round 5 claims whose keys are not among the 89 frozen keys, built
the same way and under the same schema (CONTROLS below). For one of them, lines of its docs file that state the
property but that the round 5 writers did not cite are added verbatim to its evidence (quote-checked). Their sources,
any added evidence, expected classes and hit rules go to triage_controls_key.json, which is never a sandbox input.

IDS. The 77 items are numbered T001..T077 in an order drawn with random.Random(ID_SEED) from (frozen key order, then
the controls), so an id says nothing about the key or about being a control. Each writer's file holds the items in
its own order: random.Random(seed).shuffle of the id-sorted list, seeds WRITER_SEEDS. ID_MAP.json (id -> key or
control) is not a sandbox input.

SANDBOX. Per writer: the brief, that writer's items file, and the docs bundles of the six stage 2 repositories
(benchmark/claims_r5/docs/<owner>__<name>/), listed in SANDBOX_FILES.txt. INPUT_HASHES.json: sha256 of each file;
for a folder, the sha256 of its listing, one line '<sha256 of the file>  <path relative to the folder>' per regular
file, sorted by path, each line ending in a newline.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "triage"
FROZEN = HERE / "frozen_keys.json"
FROZEN_SHA256 = "e3afc4f511e0c491f9b6e2eab038c90cbbdb42e6a429e4789e3904ca753ce801"   # the stage 2 entry's pin
QUEUE = ROOT / "benchmark/adapters_r5/QUEUE.json"
QUEUE_SHA256 = "22165813db14755deb0e52e7d15fb074f1fd8d24f711334b9cb449a6460c5283"
BRIEF = "benchmark/imex_s2/triage/TRIAGE_BRIEF.md"
DOCS = "benchmark/claims_r5/docs"

ITEM_FIELDS = ("id", "repo", "function", "scheme", "stated_order", "evidence")
EVIDENCE_FIELDS = ("file", "lines", "quote")

ID_SEED = 0
WRITER_SEEDS = {"w1": 1, "w2": 2}

# Controls: (name, source, expected class, hit rule, why). Each is a resolved round 5 claim built like the 74 items,
# its key outside the 89 frozen keys. 'add_evidence' rows are lines of the same claim's docs file that the round 5
# writers did not cite; they are added verbatim (each passes check_evidence against the repository's docs bundle)
# so that the property is stated in the item's own evidence, and are listed in the controls key.
MOOSE_LSD2 = "framework/doc/content/source/timeintegrators/LStableDirk2.md"
CONTROLS = (
    {"name": "control-order", "key": "mberto79/XCALibre.jl#3", "expected": ["order"],
     "hit": "hit iff the writer's classes contain 'order' and no 'OUT: ...' class; any other extra class is a miss",
     "why": "IN DOMAIN stage B claim (QUEUE.json entry RK2, stage_b true, both writers, order docs-stated 2), not "
            "among the 89 frozen keys: explicit 2-stage SSP Runge-Kutta, 2nd order"},
    {"name": "control-multistep", "key": "idaholab/moose#4", "expected": ["OUT: multistep"],
     "hit": "hit iff the writer's classes contain 'OUT: multistep'; an extra 'order' is tolerated (OUT dominates); "
            "classes without 'OUT: multistep' (e.g. ['order'] alone) are a miss",
     "why": "stage B OUT OF DOMAIN claim whose reported code is multistep (QUEUE.json no_adapter): BDF2, 'a linear, "
            "two-step, second-order method'; its docs bundle (idaholab__moose) is not in the sandbox, so the "
            "writers see the quotes only"},
    {"name": "control-lstable", "key": "idaholab/moose#23", "expected": ["L-stable"],
     "add_evidence": ({"file": MOOSE_LSD2, "lines": [22, 22], "quote": "The method is L-stable:"},
                      {"file": MOOSE_LSD2, "lines": [29, 32],
                       "quote": "This method is more expensive than Crank-Nicolson, but has the advantage of being "
                                "L-stable (the same type of stability as the implicit Euler method) so may be more "
                                "suitable for \"stiff\" problems."}),
     "hit": "hit iff the writer's classes contain 'L-stable' and no 'OUT: ...' class; an extra 'A-stable' or "
            "'order' is tolerated (L-stability implies A-stability; the docs give a tableau); any OUT class is a "
            "miss",
     "why": "round 5 claim on LStableDirk2 (writer B only; QUEUE.json no_adapter, method_class other), not among the "
            "89 frozen keys (frozen moose keys are #0, #3, #8, #9, #15, #26). Its docs file states 'The method is "
            "L-stable:' (line 22) and again at lines 29-32; the round 5 writer cited lines 1, 5 and 29 only, so "
            "those two lines are added verbatim as evidence. Its docs bundle (idaholab__moose) is not in the "
            "sandbox, so the writers see the quotes only (as for control-multistep); since every real item's "
            "bundle is in the sandbox, the two moose controls are identifiable as the only items without a "
            "folder: they test reading, not blindness"},
)


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def dump(obj) -> str:
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def _r5():
    """claims_v0, resolve, report_r5, inputs_hash and queue_r5's primary() (benchmark/adapters_r5/queue_r5.py)."""
    sys.path.insert(0, str(ROOT / "benchmark/adapters_r5"))
    import queue_r5
    C, RS, _D, RP, IH = queue_r5._r5_modules()
    return C, RS, RP, IH, queue_r5


def resolved_claims(repos) -> dict:
    """{claim key: resolve.ResolvedClaim} for every claim of the given repositories (build_queue's path)."""
    C, RS, RP, IH, QR = _r5()
    slots = QR.primary()
    out = {}
    for repo in sorted(repos):
        ws = {}
        for r, slot, path in slots:
            if r != repo:
                continue
            try:
                ws[slot] = C.load(str(QR._abs(path, QR.R5)), writer=slot, repo=repo,
                                  evidence_checker=C.check_evidence,
                                  bundle_dir=str(IH.bundle_dir(repo, QR.R5))).claims
            except C.Refused:
                ws[slot] = None          # a refused file is a void writer, as in build_queue
        rr = RS.resolve_repo(repo, ws.get("w1"), ws.get("w2"))
        for i, c in enumerate(rr.claims):
            out[RP.claim_key(repo, i)] = c
    return out


def item_of(c) -> dict:
    """The writers' statement of a resolved claim plus its verbatim evidence, nothing else."""
    ev, seen = [], set()
    for _writer, e in c.evidence:
        row = {"file": e.file, "lines": [e.lines[0], e.lines[1]], "quote": e.quote}
        k = (row["file"], tuple(row["lines"]), row["quote"])
        if k not in seen:
            seen.add(k)
            ev.append(row)
    if not ev:
        raise SystemExit(f"{c.repo} {c.function!r} {c.scheme!r}: no evidence text")
    return {"repo": c.repo, "function": c.function, "scheme": c.scheme,
            "stated_order": c.order if c.order_source == "docs-stated" else None, "evidence": ev}


def check_item(it: dict):
    if tuple(it) != ITEM_FIELDS:
        raise AssertionError(f"item {it.get('id')}: fields {list(it)} != allowlist {list(ITEM_FIELDS)}")
    if not isinstance(it["evidence"], list) or not it["evidence"]:
        raise AssertionError(f"item {it['id']}: no evidence")
    for e in it["evidence"]:
        if tuple(e) != EVIDENCE_FIELDS:
            raise AssertionError(f"item {it['id']}: evidence fields {list(e)} != allowlist {list(EVIDENCE_FIELDS)}")


def folder_hash(d: Path) -> tuple[str, int, int]:
    """(sha256 of the sorted per-file listing, number of files, total bytes)."""
    lines, total, n = [], 0, 0
    for p in sorted((p for p in d.rglob("*") if p.is_file()), key=lambda p: p.relative_to(d).as_posix()):
        b = p.read_bytes()
        lines.append(f"{sha256_bytes(b)}  {p.relative_to(d).as_posix()}\n")
        total += len(b)
        n += 1
    return sha256_bytes("".join(lines).encode("utf-8")), n, total


def build() -> dict[str, str]:
    """{file name under triage/ or imex_s2/: text}."""
    fb = FROZEN.read_bytes()
    assert sha256_bytes(fb) == FROZEN_SHA256, "frozen_keys.json is not the pinned file"
    qb = QUEUE.read_bytes()
    assert sha256_bytes(qb) == QUEUE_SHA256, "QUEUE.json is not the pinned file"
    frozen = json.loads(fb)
    queue = json.loads(qb)
    keys = [k["key"] for k in frozen["keys"] if k["in_stage2"]]
    assert len(keys) == 74, len(keys)
    repos = sorted({k["repo"] for k in frozen["keys"] if k["in_stage2"]}, key=str.lower)
    frozen_all = {k["key"] for k in frozen["keys"]}

    ctl_keys = [c["key"] for c in CONTROLS]
    claims = resolved_claims({k.rpartition("#")[0] for k in keys + ctl_keys})

    q_fun = {x["claim_key"]: x["function"] for x in queue["no_adapter"]}
    q_fun.update({c["claim_key"]: e["function"] for e in queue["entries"] for c in e["claims"]})
    for k in keys + ctl_keys:
        assert q_fun[k] == claims[k].function, f"{k}: function differs from QUEUE.json"

    rows = [("key", k, item_of(claims[k])) for k in keys]
    controls_key = []
    C, _RS, _RP, IH, QR = _r5()
    for c in CONTROLS:
        assert c["key"] not in frozen_all, c["key"]
        it = item_of(claims[c["key"]])
        src = {"key": c["key"], "path": "benchmark/adapters_r5/QUEUE.json"}
        add = [dict(e) for e in c.get("add_evidence", ())]
        if add:
            repo = c["key"].rpartition("#")[0]
            problems = C.check_evidence({"doc_evidence": add}, str(IH.bundle_dir(repo, QR.R5)))
            assert not problems, problems
            assert all(e["file"] in {x["file"] for x in it["evidence"]} for e in add), "added row from another file"
            it["evidence"] = sorted(it["evidence"] + add, key=lambda e: (e["lines"], e["quote"]))
            src["added_evidence"] = add
        rows.append(("control", c["name"], it))
        controls_key.append({"name": c["name"], "source": src, "expected_classes": c["expected"],
                             "hit_rule": c["hit"], "why": c["why"]})

    order = list(range(len(rows)))
    random.Random(ID_SEED).shuffle(order)
    items, id_map = [], {}
    for n, i in enumerate(order, 1):
        kind, ref, it = rows[i]
        iid = f"T{n:03d}"
        item = {"id": iid, **it}
        check_item(item)
        items.append(item)
        id_map[iid] = {"key": ref} if kind == "key" else {"control": ref}
    for ck in controls_key:
        ck["id"] = next(i for i, v in id_map.items() if v.get("control") == ck["name"])

    out = {}
    for w, seed in WRITER_SEEDS.items():
        lst = list(items)
        random.Random(seed).shuffle(lst)
        out[f"triage/TRIAGE_ITEMS_{w}.json"] = dump(lst)
    out["triage/ID_MAP.json"] = dump({"what": "opaque triage id -> frozen key or control "
                                              "(benchmark/imex_s2/make_triage_inputs.py); NOT a sandbox input",
                                      "id_seed": ID_SEED, "writer_seeds": WRITER_SEEDS, "map": id_map})
    out["triage_controls_key.json"] = dump({"what": "IMEX stage 2 triage controls: source and expected class "
                                                    "(benchmark/imex_s2/make_triage_inputs.py); NOT a sandbox input",
                                            "controls": controls_key})

    folders = [f"{DOCS}/{r.replace('/', '__')}" for r in repos]
    listing, hashes = [], {"rule": "file: sha256 of its bytes; folder: sha256 of the listing of "
                                   "'<sha256>  <relative path>\\n' per regular file, sorted by path",
                           "files": {}, "folders": {}, "bytes": {}}
    brief_b = (ROOT / BRIEF).read_bytes()
    hashes["files"][BRIEF] = sha256_bytes(brief_b)
    for w in WRITER_SEEDS:
        p = f"benchmark/imex_s2/triage/TRIAGE_ITEMS_{w}.json"
        hashes["files"][p] = sha256_bytes(out[f"triage/TRIAGE_ITEMS_{w}.json"].encode("utf-8"))
    doc_bytes = {}
    for f in folders:
        h, n, b = folder_hash(ROOT / f)
        hashes["folders"][f] = {"sha256": h, "files": n, "bytes": b}
        doc_bytes[f] = b
    for w in WRITER_SEEDS:
        listing += [f"{w} {BRIEF}", f"{w} benchmark/imex_s2/triage/TRIAGE_ITEMS_{w}.json"] + [f"{w} {f}" for f in folders]
        ib = len(out[f"triage/TRIAGE_ITEMS_{w}.json"].encode("utf-8"))
        hashes["bytes"][w] = {"brief": len(brief_b), "items": ib, "docs": sum(doc_bytes.values()),
                              "total": len(brief_b) + ib + sum(doc_bytes.values())}
    cts = f"{DOCS}/CliMA__ClimaTimeSteppers.jl"
    n_cts = sum(1 for v in id_map.values() if v.get("key", "").startswith("CliMA/ClimaTimeSteppers.jl#"))
    hashes["bytes"]["ClimaTimeSteppers"] = {"items": n_cts, "docs": doc_bytes[cts]}
    out["triage/SANDBOX_FILES.txt"] = "\n".join(listing) + "\n"
    out["triage/INPUT_HASHES.json"] = dump(hashes)
    return out


def main(argv) -> int:
    out = build()
    if "--check" in argv:
        bad = [n for n, t in out.items() if not (HERE / n).exists() or (HERE / n).read_text(encoding="utf-8") != t]
        print("triage inputs are current" if not bad else f"differ: {bad}")
        return 1 if bad else 0
    OUT.mkdir(exist_ok=True)
    for n, t in out.items():
        (HERE / n).write_text(t, encoding="utf-8")
        print(n, sha256_bytes(t.encode("utf-8")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
