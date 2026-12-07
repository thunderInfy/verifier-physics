"""Round 5 stage B adapter queue (benchmark/ARTIFACT_PREREG.md s15, 15.B3 and the 2026-12-06 s15 CLARIFICATION,
ADAPTER BLINDNESS; the 5-step sequence of benchmark/adapters_r5/README.md): which (repository, function string)
pairs get a clean-room adapter writer, their input folders, the spawn lines, and the per-key after-steps.

    uv run python benchmark/adapters_r5/queue_r5.py build --out benchmark/adapters_r5/QUEUE.json
    uv run python benchmark/adapters_r5/queue_r5.py inputs --queue QUEUE.json --root /tmp/r5_adapter_inputs \
        [--clones /tmp/harvest/clones]
    uv run python benchmark/adapters_r5/queue_r5.py spawn-script --queue QUEUE.json --root /tmp/r5_adapter_inputs \
        > spawn_writers.sh
    uv run python benchmark/adapters_r5/queue_r5.py post --queue QUEUE.json --root /tmp/r5_adapter_inputs --key K \
        [--rewrite] [--clones C]

BUILD. The claims are those of the PRIMARY slot claim files (benchmark/claims_r5/slot_inputs.primary(), which checks
each file's sha256 against SLOTS.json and refuses a pending slot): per repository (REPOS.md order) writer w1 = writer A, w2 = writer B, a slot without a PRIMARY file is
a void writer. Each file is loaded with claims_v0.load (schema, R5-3, quote check against the repository's bundle);
a refused file is an outcome, not a stop (15.A3 and the CLARIFICATION reading): it is the writer's authentic output,
refused at load, so the slot contributes 0 loaded claims and is passed to resolve_repo as a void writer (None;
resolve_repo has no separate 'refused' value). QUEUE.json lists it under `refused_slots` (repo, slot, path, sha256,
the loader's refusal reason, first line verbatim). The writers are resolved with
resolve.resolve_repo (15.A4 matching, conservative resolution, the R5-2 closed-list fill) and every resolved claim is
classified with domain.classify (15.A5, 15.B2; repository language from REPOS.md, no spike line). Claim key =
report_r5.claim_key(repo, i), i the claim's position in the repository's resolved claims: the key report_r5 reads
the stage B outcome under.

NEEDS AN ADAPTER: every resolved claim that is IN DOMAIN (15.A5: method_class explicit_rk or low_storage_rk, function
non-null, a probed language). Order is NOT a condition: reach (15.B3 RESOLUTION 'recorded per claim', P4, and the
STAGE A INPUTS line (c): 'the share of in-domain claims whose function the blind adapter resolves to a step map') is
taken over every in-domain claim, and report_r5.repo_block refuses an IN DOMAIN claim without a stage B outcome. Each
claim key records `stage_b` = order non-null (15.A5 'Stage B population'; list-filled orders included, with their
order_source). Every other claim is listed under `no_adapter` with its 15.A5 reason code(s). A claim that is neither
(an IN DOMAIN claim with no function string, an unknown repository class) is refused: the build raises.

KEY = manifest_r5.key_of(repo, function): '<owner>__<name>__<slug of the function>__<sha256(function)[:10]>'. It is
the folder name manifest_r5.collect requires for benchmark/adapters_r5/adapters/<key>/ ('folder name is not
key_of(repo, function)' is a check problem), so the queue uses it rather than a second key format. One entry per
distinct (repository, function string): every claim key mapping to it is listed (dedupe across claims and slots).
Entries are in key order; claim keys in (REPOS.md order, position) order.

The queue file is never handed to a writer (ADAPTER BLINDNESS): the writer's folder is make_adapter_inputs.py's,
which holds the function string only.

PINNED QUEUE. Once a dated preregistration entry (benchmark/prereg/index.py entries()) names
'<queue path relative to the repository root> sha256 <hex>', that file is immutable: every command refuses a queue
file whose bytes differ from the latest sha256 an entry names, and build / inputs refuse any write that would change
it (writing the same bytes is a no-op). The per-key after-steps therefore record nothing in QUEUE.json: `post
--rewrite` writes benchmark/adapters_r5/adapters/<key>/REWRITE.json (see post()).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shlex
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
R5 = ROOT / "benchmark/claims_r5"
ADAPTERS = HERE / "adapters"
SCHEMA = "adapters_r5/queue v1"
SLOTS = ("w1", "w2")             # w1 -> writer A, w2 -> writer B (resolve.resolve_repo's order)
DEFAULT_CLONES = "/tmp/harvest/clones"
WRITER_BRIEF = "benchmark/adapters_r5/ADAPTER_WRITER_BRIEF.md"
REWRITE_BRIEF = "benchmark/adapters_r5/REWRITE_BRIEF.md"
OUTPUT = "adapter_r5.json"
REWRITE_OUTPUT = "adapter_r5_rewrite.json"
REWRITE_SUFFIX = "__rewrite"
REWRITE_RECORD = "REWRITE.json"
REWRITE_SCHEMA = "adapters_r5/rewrite v1"
# the s15 CLARIFICATION's rewrite rule (ADAPTER BLINDNESS, 15.B3), looked up in the dated entries and cited verbatim
REWRITE_RULE = ("On failure, one fresh clean-room session rewrites the adapter seeing only the traceback, never the "
                "failing code; a second failure is UNKNOWN (adapter).")

NEEDS = ("IN DOMAIN (15.A5: method_class explicit_rk or low_storage_rk, function non-null, probed language; "
         "domain.classify); order not required: reach is over every in-domain claim (15.B3, P4, STAGE A INPUTS (c))")


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _r5_modules():
    """claims_v0, resolve, domain, report_r5 and inputs_hash from benchmark/claims_r5 (they import each other by
    plain module name, so their directory goes on sys.path, as they do themselves)."""
    for p in (str(R5), str(ROOT / "benchmark/stepmap")):
        if p not in sys.path:
            sys.path.insert(0, p)
    import claims_v0
    import domain
    import inputs_hash
    import report_r5
    import resolve
    return claims_v0, resolve, domain, report_r5, inputs_hash


MF = _load("manifest_r5_for_queue_r5", HERE / "manifest_r5.py")
MK = _load("make_adapter_inputs_for_queue_r5", HERE / "make_adapter_inputs.py")
PI = _load("prereg_index_for_queue_r5", ROOT / "benchmark/prereg/index.py")


def prereg_entries():
    """(name, text) of every dated preregistration entry, in order (benchmark/prereg/index.py; tests replace it)."""
    return list(PI.entries())


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _dump(obj) -> str:
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def _write_atomic(path: Path, text: str):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


# ------------------------------------------------------------------------------------------------ PRIMARY slots

SI = _load("slot_inputs_for_queue_r5", R5 / "slot_inputs.py")


def primary(r5: Path = R5) -> list[tuple[str, str, str]]:
    """(repo, slot, path) of every filled PRIMARY slot: slot_inputs.primary(r5) (benchmark/claims_r5/slot_inputs.py,
    the pinned reader, run on the given claims root). It refuses a pending PRIMARY slot, a missing file or a sha256
    that differs from SLOTS.json; the refusal stops the build (SystemExit naming the slot)."""
    try:
        return [tuple(x) for x in SI.primary(str(r5))]
    except SI.SlotInputError as e:
        raise SystemExit(f"slot_inputs.primary refused: {e}") from None


def _rel(p: Path) -> str:
    """The path as recorded in QUEUE.json: relative to the repository root when under it (so the file does not depend
    on where the checkout is), else absolute."""
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def _abs(path: str, r5: Path) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    for base in (ROOT, r5):
        if (base / p).exists():
            return base / p
    return ROOT / p


# ------------------------------------------------------------------------------------------------ build

def build_queue(r5: Path = R5, evidence: bool = True, slots: list | None = None, repos: list | None = None,
                classes: dict | None = None, spike_lines: dict | None = None) -> dict:
    """The queue document. slots / repos / classes default to primary(r5), REPOS.md order and REPOS.md classes;
    evidence=False skips the quote check (tests on synthetic claims only)."""
    C, RS, D, RP, IH = _r5_modules()
    if slots is None:
        slots = primary(r5)
    repos = repos if repos is not None else IH.repos(r5)
    classes = classes if classes is not None else D.repo_classes(str(r5 / "REPOS.md"))
    by_repo: dict[str, dict] = {}
    files, refused = [], []
    for repo, slot, path in slots:
        if repo not in repos:
            raise SystemExit(f"{repo}: a PRIMARY slot for a repository not in REPOS.md")
        if slot not in SLOTS:
            raise SystemExit(f"{repo}: unknown slot {slot!r}")
        if slot in by_repo.setdefault(repo, {}):
            raise SystemExit(f"{repo} {slot}: two PRIMARY files")
        p = _abs(path, r5)
        try:
            cf = C.load(str(p), writer=slot, repo=repo,
                        evidence_checker=C.check_evidence if evidence else None,
                        bundle_dir=str(IH.bundle_dir(repo, r5)) if evidence else None)
        except C.Refused as e:
            # 15.A3 + CLARIFICATION: the refused file is the writer's authentic output, refused at load. The slot
            # contributes 0 loaded claims; resolve_repo has no 'refused' value, so it is passed as void (None).
            by_repo[repo][slot] = None
            refused.append({"repo": repo, "slot": slot, "path": _rel(p), "sha256": sha256_bytes(p.read_bytes()),
                            "reason": (str(e).splitlines() or [""])[0]})
            continue
        by_repo[repo][slot] = cf.claims
        files.append({"repo": repo, "slot": slot, "path": _rel(p), "sha256": sha256_bytes(p.read_bytes()),
                      "claims": len(cf.claims)})
    entries: dict[str, dict] = {}
    no_adapter, repo_rows = [], []
    for repo in repos:
        ws = by_repo.get(repo, {})
        rr = RS.resolve_repo(repo, ws.get("w1"), ws.get("w2"))
        n_need = 0
        for i, c in enumerate(rr.claims):
            ck = RP.claim_key(repo, i)
            cls = classes.get(repo)
            if cls is None:
                raise SystemExit(f"{ck}: repository has no class in REPOS.md; cannot classify")
            try:
                dom = D.classify(c, cls, spike_lines)
            except (ValueError, AssertionError) as e:
                raise SystemExit(f"{ck}: cannot classify: {e}") from None
            if dom.status == D.IN_DOMAIN:
                if not isinstance(c.function, str) or not c.function.strip():
                    raise SystemExit(f"{ck}: IN DOMAIN with no function string; cannot queue")
                key = MF.key_of(repo, c.function)
                e = entries.setdefault(key, {"key": key, "repo": repo, "function": c.function,
                                             "function_sha256": sha256_bytes(c.function.encode("utf-8")),
                                             "claims": [], "inputs_manifest_sha256": None})
                if (e["repo"], e["function"]) != (repo, c.function):
                    raise SystemExit(f"key collision: {key} for {(repo, c.function)} and "
                                     f"{(e['repo'], e['function'])}")
                e["claims"].append({"claim_key": ck, "stage_b": c.order is not None,
                                    "order_source": c.order_source, "provenance": c.provenance})
                n_need += 1
            elif dom.status == D.OUT_OF_DOMAIN:
                no_adapter.append({"claim_key": ck, "repo": repo, "function": c.function,
                                   "reason": f"OUT OF DOMAIN: {dom.reason}", "reasons": list(dom.reasons),
                                   "text": dom.text})
            else:
                raise SystemExit(f"{ck}: unknown domain status {dom.status!r}")
        repo_rows.append({"repo": repo, "class": classes.get(repo), "resolution": rr.status,
                          "slots": sorted(s for s, v in ws.items() if v is not None),
                          "refused_slots": sorted(s for s, v in ws.items() if v is None),
                          "claims": len(rr.claims), "need_adapter": n_need})
    files.sort(key=lambda f: (repos.index(f["repo"]), f["slot"]))
    refused.sort(key=lambda f: (repos.index(f["repo"]), f["slot"]))
    ents = [entries[k] for k in sorted(entries)]
    for e in ents:
        e["claim_keys"] = [x["claim_key"] for x in e["claims"]]
    return {"schema": SCHEMA,
            "what": "round 5 stage B adapter queue: one clean-room adapter writer per (repository, function string) "
                    "of an IN DOMAIN claim of the PRIMARY slot claim files (benchmark/adapters_r5/queue_r5.py)",
            "needs_adapter_rule": NEEDS, "key": "manifest_r5.key_of(repo, function)",
            "slot_files": files, "refused_slots": refused, "repositories": repo_rows,
            "counts": {"entries": len(ents), "claims_need_adapter": sum(len(e["claims"]) for e in ents),
                       "claims_no_adapter": len(no_adapter), "refused_slots": len(refused)},
            "entries": ents, "no_adapter": no_adapter}


# ------------------------------------------------------------------------------------------------ pinned queue

def queue_pin(path, root: Path | None = None) -> str | None:
    """The sha256 the latest dated entry names for this file ('<path relative to root> sha256 <hex>'), or None when
    no entry names it (or the file is outside root; root defaults to the repository root ROOT)."""
    try:
        rel = Path(path).resolve().relative_to(Path(ROOT if root is None else root).resolve()).as_posix()
    except ValueError:
        return None
    named = re.compile(re.escape(rel) + r" sha256 ([0-9a-f]{64})\b")
    pins = [m.group(1) for _, t in prereg_entries() for m in named.finditer(t)]
    return pins[-1] if pins else None


def check_pinned(path, root: Path | None = None) -> str | None:
    """Refuse a pinned queue file whose bytes on disk are not the pinned ones; -> the pinned sha256 (or None)."""
    pin = queue_pin(path, root)
    if pin is None:
        return None
    p = Path(path)
    have = sha256_bytes(p.read_bytes()) if p.exists() else None
    if have != pin:
        state = "is missing" if have is None else f"has sha256 {have}"
        raise SystemExit(f"{path} is pinned by a preregistration entry (sha256 {pin}) but the file on disk {state}; "
                         f"it is never rewritten here")
    return pin


def save_queue(path, doc: dict, root: Path | None = None):
    """Write the queue document unless the file is pinned. A pinned file must be intact on disk (check_pinned) and
    the write must leave its bytes unchanged, which is then a no-op; anything else is refused and nothing written."""
    text = _dump(doc)
    pin = check_pinned(path, root)
    if pin is not None:
        new = sha256_bytes(text.encode("utf-8"))
        if new == pin:
            return
        raise SystemExit(f"{path} is pinned by a preregistration entry (sha256 {pin}); this write would change it "
                         f"(to sha256 {new}). QUEUE.json is immutable once pinned: per-key records go under "
                         f"benchmark/adapters_r5/adapters/<key>/")
    _write_atomic(Path(path), text)


def load_queue(path, root: Path | None = None) -> dict:
    """The queue document; a pinned queue file must match its pinned sha256 (check_pinned)."""
    check_pinned(path, root)
    q = json.loads(Path(path).read_text(encoding="utf-8"))
    if q.get("schema") != SCHEMA:
        raise SystemExit(f"{path} is not a {SCHEMA} file")
    return q


def entry(q: dict, key: str) -> dict:
    for e in q["entries"]:
        if e["key"] == key:
            return e
    raise SystemExit(f"no queue entry {key}")


# ------------------------------------------------------------------------------------------------ inputs

def _folder_state(folder: Path, e: dict, rewrite: bool = False) -> tuple[str, str | None]:
    """('missing' | 'partial' | 'ok', MANIFEST sha256). 'partial' = a folder without MANIFEST.json (written last by
    make_adapter_inputs.py, so an interrupted build). Refuses a complete folder that is not this entry's."""
    if not folder.exists() or not any(folder.iterdir()):
        return "missing", None
    mp = folder / "MANIFEST.json"
    if not mp.exists():
        return "partial", None
    bad = MK.check_folder(folder)
    man = json.loads(mp.read_text(encoding="utf-8"))
    fn = (folder / "FUNCTION.txt").read_text(encoding="utf-8") if (folder / "FUNCTION.txt").exists() else None
    if bad or man.get("repo") != e["repo"] or fn != e["function"] or bool(man.get("rewrite")) != rewrite:
        raise SystemExit(f"{folder} exists and is not an intact input folder of {e['key']} "
                         f"(differ: {bad}); remove it by hand to rebuild")
    return "ok", sha256_bytes(mp.read_bytes())


def build_inputs(q: dict, root: Path, builder, save=None, log=print) -> dict:
    """For each entry: build its input folder <root>/<key>/ with builder(repo, function, out) (default:
    make_adapter_inputs.build) and record the MANIFEST.json sha256 in the entry. Resumable: a folder whose MANIFEST
    sha256 equals the recorded one is skipped; an intact folder of the entry with nothing recorded (a crash between
    the build and the save) is adopted; an interrupted build (no MANIFEST.json) is removed and rebuilt; a recorded
    sha256 that differs from the folder's is refused. save(q) is called after every key.
    A key whose build fails (the builder raises) is an outcome, not a stop: the entry gets `inputs_failed` = the
    error's first line, its partial folder is removed, and the run goes on; a later run retries it (and clears
    `inputs_failed` once it builds)."""
    root.mkdir(parents=True, exist_ok=True)
    for e in q["entries"]:
        folder = root / e["key"]
        state, sha = _folder_state(folder, e)
        if state == "ok":
            if e["inputs_manifest_sha256"] not in (None, sha):
                raise SystemExit(f"{e['key']}: MANIFEST sha256 {sha} != recorded {e['inputs_manifest_sha256']}")
            if e["inputs_manifest_sha256"] == sha:
                log(f"{e['key']}: inputs ok (skipped)")
                continue
            log(f"{e['key']}: intact folder adopted")
        else:
            if state == "partial":
                shutil.rmtree(folder)
            try:
                builder(e["repo"], e["function"], folder)
                sha = sha256_bytes((folder / "MANIFEST.json").read_bytes())
            except (Exception, SystemExit) as ex:  # noqa: BLE001 - every builder failure is recorded per key
                msg = (str(ex).splitlines() or [""])[0] or type(ex).__name__
                e["inputs_failed"] = {"error": f"{type(ex).__name__}: {msg}"}
                if folder.exists():
                    shutil.rmtree(folder)
                log(f"{e['key']}: inputs FAILED: {e['inputs_failed']['error']}")
                if save:
                    save(q)
                continue
            log(f"{e['key']}: inputs built")
        e.pop("inputs_failed", None)
        e["inputs_manifest_sha256"] = sha
        if save:
            save(q)
    return q


def default_builder(clones: str):
    def b(repo, function, out, traceback=None):
        return MK.build(clones, repo, function, Path(out), traceback)
    return b


# ------------------------------------------------------------------------------------------------ spawn lines

def adapters_rel(key: str, name: str) -> str:
    return f"benchmark/adapters_r5/adapters/{key}/{name}"


def spawn_line(key: str, folder: Path, rewrite: bool = False) -> str:
    """One `office spawn --clean` line. --file is the absolute input folder: the office copies an absolute --file from
    disk to /work/<basename> (a repo path keeps its repo path under /work); either way the brief has the session find
    the folder holding FUNCTION.txt."""
    title = f"R5 adapter {key}" + (" (rewrite)" if rewrite else "")
    return " ".join(["office", "spawn", "--clean", "--title", shlex.quote(title),
                     "--task-file", REWRITE_BRIEF if rewrite else WRITER_BRIEF,
                     "--file", shlex.quote(str(folder)), "--output", OUTPUT,
                     "--save-as", shlex.quote(adapters_rel(key, REWRITE_OUTPUT if rewrite else OUTPUT))])


def spawn_script(q: dict, root: Path) -> str:
    """The script that starts every writer whose input folder is recorded and intact; a key recorded as inputs_failed
    gets a comment line and no writer. Refuses a queue with a key whose inputs are not built (run `inputs` first) or whose folder differs from the recorded MANIFEST sha256."""
    if not root.is_absolute():
        raise SystemExit("--root must be an absolute path (the office copies an absolute --file from disk)")
    lines = ["#!/bin/sh", "# Round 5 stage B: one clean-room adapter writer per queue key (benchmark/adapters_r5/"
             "queue_r5.py spawn-script).", "# Run from the physics repository checkout; --task-file is read from "
             "there, --file from disk.", "set -e"]
    for e in q["entries"]:
        if e.get("inputs_failed"):
            lines.append(f"# {e['key']}: no writer: inputs failed ({e['inputs_failed']['error']})")
            continue
        state, sha = _folder_state(root / e["key"], e)
        if state != "ok" or e["inputs_manifest_sha256"] is None:
            raise SystemExit(f"{e['key']}: inputs not built; run `queue_r5.py inputs` first")
        if sha != e["inputs_manifest_sha256"]:
            raise SystemExit(f"{e['key']}: folder MANIFEST sha256 {sha} != recorded {e['inputs_manifest_sha256']}")
        lines.append(spawn_line(e["key"], root / e["key"]))
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------------------------------------ post

def _same_unpack(output: Path, inputs: Path, att: Path, tmp: Path) -> list[str]:
    """Files of a committed attempt that a fresh unpack of the same output would write differently."""
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    fresh = tmp / att.name
    MF.unpack(output, inputs, fresh)
    # the files unpack writes; smoke logs (and any other later file) are not unpack's and are left alone
    names = sorted(p.name for p in fresh.iterdir())
    diff = [n for n in names if not (att / n).exists() or (att / n).read_bytes() != (fresh / n).read_bytes()]
    shutil.rmtree(tmp)
    return diff


def _unpack_or_verify(output: Path, inputs: Path, att: Path, log) -> str:
    if att.exists():
        diff = _same_unpack(output, inputs, att, Path(str(att) + ".verify"))
        if diff:
            raise SystemExit(f"{att} exists and differs from a fresh unpack of {output}: {diff}; never edited here")
        log(f"{att.name}: already unpacked (verified)")
        return "verified"
    MF.unpack(output, inputs, att)
    log(f"{att.name}: unpacked")
    return "unpacked"


def _smoke_if_needed(att: Path, repo: str, smoke, log) -> str | None:
    res = json.loads((att / "resolution.json").read_text(encoding="utf-8"))
    if not res.get("adapter_file"):
        log(f"{att.name}: {res['status']}, no adapter ({res.get('no_adapter_reason') or res.get('reason')}): "
            f"no smoke check")
        return None
    sj = att / "smoke.json"
    if sj.exists():
        st = json.loads(sj.read_text())["result"]["status"]
        log(f"{att.name}: smoke.json exists ({st}); not re-run")
        return st
    log_ = smoke(str(att / res["adapter_file"]), str(sj), repo)
    st = log_["result"]["status"]
    log(f"{att.name}: smoke {st}")
    return st


def repo_smoke(adapter, out, repo):
    S = _load("smoke_for_queue_r5", HERE / "smoke.py")
    return S.smoke(adapter, out, repo=repo)


def fixture_smoke(src: str):
    def run(adapter, out, repo):
        S = _load("smoke_for_queue_r5", HERE / "smoke.py")
        return S.smoke(adapter, out, fixture=True, src=src)
    return run


def rewrite_rule() -> tuple[str, str]:
    """(entry name, rule sentence) of the dated entry that limits a key to one rewrite; refuses if no entry holds it."""
    hits = [name for name, t in prereg_entries() if REWRITE_RULE in " ".join(t.split())]
    if not hits:
        raise SystemExit(f"no preregistration entry holds the rewrite rule {REWRITE_RULE!r}")
    return hits[0], REWRITE_RULE


def rewrite_record(key: str, rin: Path, line: str) -> dict:
    """The REWRITE.json document of a built rewrite input folder (without its timestamp)."""
    tb = rin / "TRACEBACK.txt"
    if not tb.exists():
        raise SystemExit(f"{rin}: a rewrite input folder without TRACEBACK.txt")
    return {"schema": REWRITE_SCHEMA, "key": key, "inputs": str(rin),
            "inputs_manifest_sha256": sha256_bytes((rin / "MANIFEST.json").read_bytes()),
            "traceback_sha256": sha256_bytes(tb.read_bytes()), "spawn": line}


def _untimed(rec: dict) -> dict:
    return {k: v for k, v in rec.items() if k != "recorded_utc"}


def write_rewrite_record(path: Path, rec: dict, log=print) -> dict:
    """Write REWRITE.json once. An existing record with the same content (timestamp aside) is kept as is; one that
    differs is refused, citing the rule: a key gets one rewrite, so a second rewrite record is out of scope."""
    if path.exists():
        old = json.loads(path.read_text(encoding="utf-8"))
        if _untimed(old) == _untimed(rec):
            log(f"{path}: already recorded")
            return old
        name, rule = rewrite_rule()
        diff = sorted(k for k in set(_untimed(old)) | set(_untimed(rec)) if old.get(k) != rec.get(k))
        raise SystemExit(f"{path} exists and records a different rewrite (differ: {diff}); a second rewrite is out "
                         f"of scope ({name}: '{rule}'); never overwritten here")
    doc = dict(rec, recorded_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    _write_atomic(path, _dump(doc))
    log(f"{path}: recorded")
    return doc


def post(q: dict, key: str, root: Path, adapters: Path = ADAPTERS, smoke=repo_smoke, rewrite: bool = False,
         builder=None, log=print) -> dict:
    """The after-steps of one key (README steps 2-4), idempotent; returns {'state', 'spawn'?}.
    attempt1: unpack adapters/<key>/adapter_r5.json with <root>/<key> into adapters/<key>/attempt1/ (an existing
    attempt1 is verified byte for byte against a fresh unpack, never rewritten), then the smoke check into
    attempt1/smoke.json if the attempt has an adapter and no smoke log yet.
    A failed attempt1 smoke: with rewrite=True, build <root>/<key>__rewrite (make_adapter_inputs build --traceback
    attempt1/smoke.json; resumable), write adapters/<key>/REWRITE.json (the inputs folder, its MANIFEST sha256, the
    TRACEBACK.txt sha256, the REWRITE spawn line, a UTC timestamp; never QUEUE.json, which is pinned) and return the
    spawn line. REWRITE.json is written once: a rerun with the same inputs keeps it, a differing one is refused (one
    rewrite per key, rewrite_rule()). Once adapters/<key>/adapter_r5_rewrite.json exists, the rewrite inputs must
    match REWRITE.json when there is one; the output is unpacked into attempt2/ and smoked.
    q is read, never changed. Git is left to the caller (commit each smoke log and REWRITE.json before the freeze:
    manifest_r5.py check)."""
    e = entry(q, key)
    if MF.key_of(e["repo"], e["function"]) != key:
        raise SystemExit(f"{key} is not key_of(repo, function) of its entry")
    kd = adapters / key
    inputs = root / key
    out1 = kd / OUTPUT
    if not out1.exists():
        log(f"{key}: no writer output at {out1}: waiting for the writer")
        return {"state": "waiting for writer"}
    st, sha = _folder_state(inputs, e)
    if st != "ok":
        raise SystemExit(f"{inputs}: the input folder is {st}; the output can only be unpacked with its inputs")
    if e["inputs_manifest_sha256"] not in (None, sha):
        raise SystemExit(f"{inputs}: MANIFEST sha256 {sha} != recorded {e['inputs_manifest_sha256']}")
    _unpack_or_verify(out1, inputs, kd / "attempt1", log)
    s1 = _smoke_if_needed(kd / "attempt1", e["repo"], smoke, log)
    if s1 != "fail":
        state = {None: "no adapter", "pass": "READY", "not run": "NOT RUN (environment)"}[s1]
        return {"state": state}
    rin = root / (key + REWRITE_SUFFIX)
    out2 = kd / REWRITE_OUTPUT
    rec_path = kd / REWRITE_RECORD
    if out2.exists():
        st2, sha2 = _folder_state(rin, e, rewrite=True)
        if st2 != "ok":
            raise SystemExit(f"{rin}: the rewrite input folder is {st2}")
        if rec_path.exists():
            want = json.loads(rec_path.read_text(encoding="utf-8"))["inputs_manifest_sha256"]
            if want != sha2:
                raise SystemExit(f"{rin}: MANIFEST sha256 {sha2} != {want} recorded in {rec_path}")
        _unpack_or_verify(out2, rin, kd / "attempt2", log)
        s2 = _smoke_if_needed(kd / "attempt2", e["repo"], smoke, log)
        state = {None: "no adapter (rewrite)", "pass": "READY", "fail": "UNKNOWN (adapter)",
                 "not run": "NOT RUN (environment)"}[s2]
        return {"state": state}
    if not rewrite:
        log(f"{key}: attempt1 smoke failed: PENDING REWRITE (run post --rewrite)")
        return {"state": "PENDING REWRITE"}
    st2, sha2 = _folder_state(rin, e, rewrite=True)
    if st2 != "ok":
        if st2 == "partial":
            shutil.rmtree(rin)
        if builder is None:
            raise SystemExit("--rewrite needs a builder (the clones directory)")
        builder(e["repo"], e["function"], rin, traceback=MK.traceback_of(str(kd / "attempt1" / "smoke.json")))
        log(f"{key}: rewrite inputs built")
    line = spawn_line(key, rin, rewrite=True)
    write_rewrite_record(rec_path, rewrite_record(key, rin, line), log=log)
    return {"state": "PENDING REWRITE", "spawn": line}


# ------------------------------------------------------------------------------------------------ CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--out", required=True)
    b.add_argument("--r5", default=str(R5), help="the claims_r5 directory (SLOTS.json, REPOS.md, docs/)")
    i = sub.add_parser("inputs")
    i.add_argument("--queue", required=True)
    i.add_argument("--root", required=True)
    i.add_argument("--clones", default=DEFAULT_CLONES)
    s = sub.add_parser("spawn-script")
    s.add_argument("--queue", required=True)
    s.add_argument("--root", required=True)
    p = sub.add_parser("post")
    p.add_argument("--queue", required=True)
    p.add_argument("--root", required=True)
    p.add_argument("--key", required=True)
    p.add_argument("--rewrite", action="store_true")
    p.add_argument("--clones", default=DEFAULT_CLONES)
    p.add_argument("--adapters", default=str(ADAPTERS))
    p.add_argument("--fixture-src", help="DEV ONLY: smoke.py --fixture with this --src instead of --repo")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        out = Path(a.out)
        if out.exists():
            check_pinned(out)  # before the build: a changed pinned file is refused at once
        q = build_queue(Path(a.r5))
        save_queue(out, q)
        print(json.dumps(q["counts"]))
        return 0
    q = load_queue(a.queue)
    save = (lambda doc: save_queue(Path(a.queue), doc))
    root = Path(a.root)
    if a.cmd == "inputs":
        build_inputs(q, root, default_builder(a.clones), save=save, log=lambda m: print(m, file=sys.stderr))
        save(q)
    elif a.cmd == "spawn-script":
        sys.stdout.write(spawn_script(q, root.resolve()))
    elif a.cmd == "post":
        smoke = fixture_smoke(a.fixture_src) if a.fixture_src else repo_smoke
        r = post(q, a.key, root.resolve(), Path(a.adapters), smoke=smoke, rewrite=a.rewrite,
                 builder=default_builder(a.clones), log=lambda m: print(m, file=sys.stderr))
        if "spawn" in r:
            print(r["spawn"])
        print(json.dumps({"key": a.key, "state": r["state"]}), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
