"""Round-1 runner on the ORIGINAL harvested T artifacts: both checkers on every typed original, stop rules, report.

    uv run python benchmark/artifact_harvest/run_round1.py run --records DIR --clones DIR --out DIR \
        [--S 6] [--jobs 2] [--zero-boxes]
    uv run python benchmark/artifact_harvest/run_round1.py report --out DIR [--S 6]      # DIR/report_S<S>.md

Implements benchmark/ARTIFACT_PREREG.md sections 3.2 (verdicts and labels), 4 (typed input to the second method),
5.5 (blinding of order) and 8 (stop rules) for the originals. Mutants, B1, B2 and answer keys are not here.

INPUTS. `--records DIR`: the adjudicated records, one JSON file per collector chunk (any `*.json` under DIR except
`*.clean.json` manifests; the chunk is the file's stem, or its directory's name for a file called
adjudicated.json). `--clones DIR`: one git clone per repository, DIR/<owner>__<name>. Source text is read ONLY by
`git -C <clone> show <record.commit>:<path>` (loader.GitSource); if any record's commit is missing from its clone
the run refuses to start (exit 2) before anything is loaded or run.

LOADING. Every artifact goes through benchmark/artifact_harvest/loader.py (guards G1-G11 and the s3.3 mapping, at
the run's S); all of them, with every guard's outcome, are written to DIR/loader_S<S>.jsonl. The items are the
typed originals: active and inactive, tables and step code (an embedded pair gives two items, <artifact>.b and
<artifact>.bhat).

BLINDING (s5.5). Each item runs under an opaque id, the first 16 hex digits of sha256(SALT + item id), SALT =
"20261203:round1:originals:id:"; the map opaque id -> item, artifact, repository, chunk is a separate file,
DIR/id_map.json. Items are processed in the order of random.Random("20261203:round1:originals").shuffle of the
sorted opaque ids. A results line carries the opaque id, never the artifact id.

PER ITEM. For p = 1..5: benchmark/crosscheck_rk/run.py `run_item` (imported, not copied) with property
{"order": p}: the typed input of run.typed_input (typed_entry at S; exact entries as "p/q", box entries as the
written decimal, both kernels' readings asserted per entry), our verdict (physverify/rk_box.py `order`, every
certificate re-checked by physverify/rk_box_recheck.py inside it, s3.2), the second method as a subprocess
(secondmethod/secondmethod_rk.py) with run.SECOND_TIMEOUT (900 s) wall per call (TIMEOUT: its own row), the label
of run.label, the re-check of a second-method cover certificate. SSP coefficient: on an all-exact typed input, ours
is physverify/schemes/ssp.py `coefficient`; when it is exact C, the second method is asked {"ssp_coefficient":
"C"}; when ours only encloses C (algebraic), the second method is not asked (row "SSP not exact"); a Shu-Osher
input refused by ssp.shu_osher_K is KERNEL-REACH (s5.4). On any box entry: KERNEL-REACH, its own row.
`--S` (default 6; 4 and 10 are sensitivity runs, separate files). `--zero-boxes` re-runs, after the main run, every
item with an all-zero decimal of at least S places off the structural zeros, with those entries read as their
half-ulp boxes (run.long_zeros), and lists the verdicts that move (DIR/zero_boxes_S<S>.json). `--jobs` <= 2.

STOP RULES (s8), on EVERY item (SEEN, inactive, all): both checkers decide and disagree (on any p or on the SSP
coefficient), which includes our VERIFIED where the second method REFUTES, or a cover certificate our re-check does
not confirm (run.stop_reason) -> the item's line is written, then DIR/STOP_S<S>.json, exit 3, as run.py does.

RESUMABLE. DIR/results_S<S>.jsonl, one line per item (opaque id, S, typed input, per p both verdicts with reasons
cut to 300 characters and wall seconds, labels, SSP, wall seconds, tags: step_code, inactive, SEEN, repository,
adjudicator ambiguous); items already there are skipped.

REPORT (`report`). Markdown tables: every loader row per repository and pooled, tables vs step_code, active vs
inactive; refusals by each guard and by each guard ALONE; G11 alone, its per-exclusion hit counts (i), (d), (ii),
(iii), no_code, base used, inactive-mode counts; the exponent-rewrite, suffix and integer-quotient counts and the
integer-quotient list under the fixed heading; (G12) how many loader refusals had the adjudicator's `ambiguous`
flag absent; verdicts per p (ours x second) in separate tables for T in tables / T in step code and active /
inactive, with SEEN labelled; TIMEOUT, KERNEL-REACH and UNKNOWN rows. Counts only: no rate is pooled over rows the
prereg keeps separate. Also (round-1 follow-up):
  - refusal causes: every refusal row's cause tag (loader.py CAUSES) counted per repository, and every cause that
    applies to a refused artifact; a fixed sentence says the literal-form refusals come from our pinned parser, not
    from the repository;
  - per repository: via_name entries, G13 refusals, literal inside call (loader 4a), sign lost (4b), B2 refusals
    split into factor hidden in name and stage vector (none expected), occurrence reused, shared keyword
    defaults, shared group multipliers, padding zeros, out-of-shape nonzero, entries computed by per-file name
    resolution (requirement 14: computed entries whose text is a bare name), and invented off-schema fields
    (distinct unknown fields of the adjudicated records from G1, with their names);
  - requirement 17: every entry that is the sole argument of a call (loader WRAPPERS) with the wrapper, repository
    and the adjudicator's computed flag, or one sentence if there is none; precision-narrowing wrappers are also
    listed under the heading "Intended table, not what the code computes", beside the integer quotients;
  - requirement 16, documentation vs code, recomputed (the adjudicator's flag is not trusted). Pairing: an artifact
    with a non-null `doc_code_mismatch` is paired with the one other artifact of the same repository whose
    artifact_id occurs as a string anywhere in that object (keys included), or failing that, whose file and lines
    contain a "file:line" written there; a flag with no single partner, or a pair that is not one inactive (doc)
    and one active (code) artifact, is counted and not compared. A pair of different forms is counted and not
    compared. The doc side went through the same guards: doc failing G2 (or the schema) -> "doc not typable",
    counted, not compared; per position, a value that did not map (LaTeX, prose, \\tfrac) -> "doc not typable" (or
    "code not typable"), counted. Typed values after the s3.3 mapping are compared per position: exact-equal,
    consistent by overlap only (a box against a point or a box; never called agreement) and mismatch are counted
    apart; each mismatch is a FINDING about the repository, listed by repository, files, scheme (artifact ids and
    lines; the label field is not read) and position. The adjudicator's flag count and the mechanical count (pairs
    with a mismatch) are printed side by side.
The exploratory agreement rows of requirement 14 are in agreement_exploratory.py (labelled, the headline unchanged).
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import random
import re
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for _p in (str(ROOT), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import loader as LO                                       # noqa: E402
from physverify.schemes import ssp                        # noqa: E402


def _load_run():
    name = "crosscheck_rk_run"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "benchmark" / "crosscheck_rk" / "run.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


RUN = _load_run()
SECOND_TIMEOUT = RUN.SECOND_TIMEOUT
SALT = "20261203:round1:originals:id:"
ORDER_SEED = "20261203:round1:originals"
ORDERS = (1, 2, 3, 4, 5)
DECIDED = ("VERIFIED", "REFUTED")
INTEGER_QUOTIENT_HEADING = ("Integer quotients: the code computes 0 (integer division); the verdict is about the "
                            "table the author wrote, read rationally, not about what the code computes")


def opaque(item_id: str) -> str:
    return hashlib.sha256((SALT + item_id).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- loading

def record_files(records: Path) -> list:
    out = []
    for p in sorted(Path(records).rglob("*.json")):
        if p.name.endswith(".clean.json"):
            continue
        chunk = p.parent.name if p.name == "adjudicated.json" else p.stem
        out.append((chunk, p))
    return out


def load_all(records, clones, S):
    """[(loader result)] for every artifact of every record; raises SystemExit(2) on a missing commit."""
    recs = []
    for chunk, p in record_files(records):
        rec = json.loads(p.read_text())
        clone = Path(clones) / str(rec.get("repository", "")).replace("/", "__")
        src = LO.GitSource(clone, rec.get("commit", ""))
        if not clone.is_dir() or not src.has_commit():
            print(f"refusing to start: commit {rec.get('commit')} of {rec.get('repository')} ({p}) is not in {clone}",
                  file=sys.stderr)
            raise SystemExit(2)
        recs.append((chunk, rec, src))
    out = []
    for chunk, rec, src in recs:
        out += LO.load_record(rec, src, chunk, S)
    return out


def items_of(loaded):
    """[(opaque id, item, tags)] in the seeded order, and the id map."""
    rows, idmap = [], {}
    for a in loaded:
        if a["row"] != "typed":
            continue
        for it in a["items"]:
            oid = opaque(it["id"])
            tags = {"step_code": a["step_code"], "inactive": a["inactive"], "seen": a["seen"],
                    "repository": a["repository"], "ambiguous": a["ambiguous"]}
            rows.append((oid, it, tags))
            idmap[oid] = {"item": it["id"], "artifact": a["artifact_id"], "repository": a["repository"],
                          "chunk": a["chunk"]}
    if len(idmap) != len(rows):
        raise SystemExit("opaque id collision")
    rows.sort(key=lambda r: r[0])
    random.Random(ORDER_SEED).shuffle(rows)
    return rows, idmap


# ---------------------------------------------------------------- one item

def _ssp(form, typed, halfs):
    if halfs:
        return {"ours": {"verdict": "KERNEL-REACH", "reason": "SSP coefficient on a box: not decided"},
                "second": {"verdict": "KERNEL-REACH", "reason": "not asked (box input)"}, "row": "KERNEL-REACH"}
    t0 = time.monotonic()
    try:
        c = ssp.coefficient({form: typed})
    except ssp.Unsupported as e:
        row = "KERNEL-REACH" if form == "shu_osher" and "of alpha sums to" in str(e) else "UNKNOWN"
        return {"ours": {"verdict": row if row == "KERNEL-REACH" else "UNKNOWN", "reason": str(e)[:RUN.CUT],
                         "seconds": round(time.monotonic() - t0, 3)},
                "second": {"verdict": "NOT RUN", "reason": "our side refused the input"}, "row": row}
    secs = round(time.monotonic() - t0, 3)
    if c["C"] is None:
        return {"ours": {"verdict": "UNKNOWN", "reason": f"C in [{c['lo']}, {c['hi']}], not exact", "seconds": secs},
                "second": {"verdict": "NOT RUN", "reason": "no exact C to ask about"}, "row": "SSP not exact"}
    claim = LO.frac_text(Fraction(c["C"]))
    ours = {"verdict": "VERIFIED", "reason": f"ssp.coefficient: C = {claim} exactly", "seconds": secs, "C": claim}
    second, full = RUN.run_second(form, typed, {"ssp_coefficient": claim})
    if full:
        second["C_exact"] = ((full.get("certificate") or {}).get("C_exact"))
    return {"ours": ours, "second": second, "claim": claim, "row": "decided" if second["verdict"] in DECIDED
            else second["verdict"]}


def run_one(args):
    """(opaque id, record line, stop reason or None)."""
    oid, item, tags, S = args
    t0 = time.monotonic()
    base = {**item, "id": oid}
    rec = {"id": oid, "S": S, "form": item["form"], "stages": item["stages"], "tags": tags, "orders": {}}
    stop = None
    typed, halfs, any_dec, all_short = RUN.typed_input(base, S)
    rec["typed"] = typed
    rec["max_half_width"] = str(max(halfs)) if halfs else "0"
    for p in ORDERS:
        r = RUN.run_item({**base, "property": {"order": p}}, S, raw_runs=(S == 6))
        keep = {k: r[k] for k in ("ours", "second", "label", "semantics") if k in r}
        for k in ("ours_raw", "second_raw", "cover_recheck", "shu_osher_K"):
            if r.get(k) is not None:
                keep[k] = r[k]
        for who in ("ours", "second"):
            keep[who] = {k: keep[who].get(k) for k in ("verdict", "reason", "seconds", "text", "method")
                         if keep[who].get(k) is not None}
        rec["orders"][str(p)] = keep
        why = RUN.stop_reason({**base, "variant": "original"}, r)
        if why and stop is None:
            stop = f"order {p}: {why}"
    rec["ssp"] = _ssp(item["form"], typed, halfs)
    so, ss = rec["ssp"]["ours"]["verdict"], rec["ssp"]["second"]["verdict"]
    if stop is None and so in DECIDED and ss in DECIDED and so != ss:
        stop = f"SSP coefficient: DISAGREEMENT: ours {so}, second {ss}"
    rec["wall_seconds"] = round(time.monotonic() - t0, 3)
    rec["stop"] = stop
    return oid, rec, stop


def zero_boxes(work, S, out_dir):
    """--zero-boxes: re-run items with long all-zero decimals off the structural zeros read as boxes."""
    res = {"S": S, "items_with_any": 0, "entries_boxed": 0, "runs": {}, "changed": []}
    results = {json.loads(x)["id"]: json.loads(x) for x in
               (out_dir / f"results_S{S}.jsonl").read_text().splitlines() if x.strip()}
    for oid, item, tags in work:
        z = [x for x in RUN.long_zeros({**item, "id": oid}, S) if not x[3]]
        if not z:
            continue
        res["items_with_any"] += 1
        res["entries_boxed"] += len(z)
        typed = RUN.typed_input({**item, "id": oid}, S)[0]
        for name, (k, i, j), txt, _ in z:
            if k == "A":
                typed["A"][i][j] = txt.strip()
            elif k == "b":
                typed["b"][i] = txt.strip()
            else:
                typed[k][i][j] = txt.strip()
        runs = {}
        for p in ORDERS:
            o = RUN.run_ours(item["form"], typed, {"order": p})[0]["verdict"]
            s2 = RUN.run_second(item["form"], typed, {"order": p})[0]["verdict"]
            base = results.get(oid, {}).get("orders", {}).get(str(p), {})
            runs[p] = {"ours": o, "second": s2, "ours_typed": base.get("ours", {}).get("verdict"),
                       "second_typed": base.get("second", {}).get("verdict")}
            for who in ("ours", "second"):
                if runs[p][who] != runs[p][who + "_typed"]:
                    res["changed"].append(f"{oid} p={p} ({who}): typed {runs[p][who + '_typed']} -> zeros boxed "
                                          f"{runs[p][who]}")
        res["runs"][oid] = {"boxed": [n for n, *_ in z], "orders": runs}
    (out_dir / f"zero_boxes_S{S}.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    return res


def cmd_run(a):
    if a.jobs < 1 or a.jobs > 2:
        print("--jobs must be 1 or 2 (s4: at most two checker processes at once)", file=sys.stderr)
        return 2
    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    loaded = load_all(a.records, a.clones, a.S)
    with open(out_dir / f"loader_S{a.S}.jsonl", "w") as fh:
        for r in loaded:
            fh.write(json.dumps(r, sort_keys=True, default=str) + "\n")
    work, idmap = items_of(loaded)
    (out_dir / "id_map.json").write_text(json.dumps(idmap, indent=1, sort_keys=True) + "\n")
    res_path = out_dir / f"results_S{a.S}.jsonl"
    stopf = out_dir / f"STOP_S{a.S}.json"
    done = set()
    if res_path.exists():
        done = {json.loads(x)["id"] for x in res_path.read_text().splitlines() if x.strip()}
    todo = [(oid, it, tags, a.S) for oid, it, tags in work if oid not in done]
    print(f"S={a.S}: {len(loaded)} artifacts loaded, {len(work)} typed items, {len(todo)} to run "
          f"({len(work) - len(todo)} done)", flush=True)
    with open(res_path, "a") as fh:
        def handle(oid, rec, why):
            fh.write(json.dumps(rec, sort_keys=True) + "\n")
            fh.flush()
            if why:
                stopf.write_text(json.dumps({"id": oid, "why": why, "record": rec}, indent=1, sort_keys=True))
                print(f"STOP at {oid}: {why}", flush=True)
                return True
            return False
        if a.jobs == 1:
            for w in todo:
                if handle(*run_one(w)):
                    return 3
        else:
            import multiprocessing as mp
            with mp.get_context("fork").Pool(a.jobs) as pool:
                for oid, rec, why in pool.imap(run_one, todo):
                    if handle(oid, rec, why):
                        pool.terminate()
                        return 3
    if a.zero_boxes:
        zb = zero_boxes([(o, i, t) for o, i, t in work], a.S, out_dir)
        print(f"zero boxes: {zb['items_with_any']} items, {len(zb['changed'])} verdicts moved", flush=True)
    print("done", flush=True)
    return 0


# ---------------------------------------------------------------- report

def _table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(out)


def _rows_by(loaded, key, title):
    groups = sorted({key(a) for a in loaded}, key=str)
    head = ["row"] + [str(g) for g in groups] + ["all"]
    body = []
    for row in LO.ROWS:
        body.append([row] + [sum(1 for a in loaded if a["row"] == row and key(a) == g) for g in groups]
                    + [sum(1 for a in loaded if a["row"] == row)])
    body.append(["total"] + [sum(1 for a in loaded if key(a) == g) for g in groups] + [len(loaded)])
    return f"### Loader rows by {title}\n\n" + _table(head, body)


GUARDS = ("G1", "G2", "G10", "sign", "call", "G11", "G8", "G13", "hidden_factor", "reuse", "shape", "mapping")
INTENDED_TABLE_HEADING = "Intended table, not what the code computes"
LITERAL_FORM_NOTE = ("The 'typed_entry refused the literal form' causes come from OUR pinned parser "
                     "(physverify/typed_entry.py and the s3.3 reading rule), not from the repository: the code is "
                     "valid in its language. They stay refusals in round 1 (typed_entry is pinned); the rows show "
                     "what each form costs.")


def _repos(loaded):
    return sorted({str(a["repository"]) for a in loaded})


def _cause_section(loaded):
    ref = [a for a in loaded if a["row"] not in ("typed", "not_type_T")]
    repos = _repos(loaded)
    causes = sorted({a.get("cause") or "(none)" for a in ref})
    body = [[c] + [sum(1 for a in ref if (a.get("cause") or "(none)") == c and str(a["repository"]) == r)
                   for r in repos] + [sum(1 for a in ref if (a.get("cause") or "(none)") == c)] for c in causes]
    body.append(["total refusals"] + [sum(1 for a in ref if str(a["repository"]) == r) for r in repos] + [len(ref)])
    every = Counter(c for a in ref for c in dict.fromkeys(a.get("all_causes") or []))
    lines = [f"| {c} | {n} |" for c, n in sorted(every.items())]
    return ("### Refusal causes (each refusal row has one cause, the first of its row; per repository)\n\n"
            + _table(["cause"] + repos + ["all"], body)
            + "\n\n" + LITERAL_FORM_NOTE
            + "\n\nEvery cause that applies to a refused artifact (an artifact counts once under each; guards of "
              "later rows included):\n\n| cause | artifacts |\n|---|---|\n" + ("\n".join(lines) or "| (none) | 0 |"))


def _unknown_fields(loaded):
    """{repo: set of (key, field)}: distinct invented off-schema fields of the adjudicated records (G1)."""
    out = defaultdict(set)
    for a in loaded:
        for p in (a.get("guards", {}).get("G1", {}).get("problems") or []):
            m = re.search(r"unknown field '([^']*)'", p)
            if not m:
                continue
            where = p.split(":")[0]
            if where in ("record", "counts", "unmatched") or where.startswith("matching["):
                key = (a.get("chunk"), where)
            elif where.startswith("region"):
                key = (a.get("chunk"), where)
            else:
                key = (a.get("chunk"), a.get("artifact_id"), where)
            out[str(a["repository"])].add((key, m[1]))
    return out


def _b2(hf, kind):
    """The artifact's B2 refusals include one of this kind ('hidden' or 'stage'); results without kinds count as
    'hidden'."""
    if hf.get("pass", True):
        return False
    return kind in (hf.get("kinds") or ["hidden"])


def _per_repo_section(loaded):
    t = [a for a in loaded if a["row"] != "not_type_T" and a.get("guards", {}).get("G1") is not None]
    uf = _unknown_fields(loaded)
    body = []
    for r in _repos(loaded):
        m = [a for a in t if str(a["repository"]) == r]
        gd = lambda a, k: a["guards"].get(k, {})                                     # noqa: E731
        body.append([r, sum(gd(a, "G13").get("via_name_entries", 0) for a in m),
                     sum(not gd(a, "G13").get("pass", True) for a in m),
                     sum(not gd(a, "call").get("pass", True) for a in m),
                     sum(not gd(a, "sign").get("pass", True) for a in m),
                     sum(_b2(gd(a, "hidden_factor"), "hidden") for a in m),
                     sum(_b2(gd(a, "hidden_factor"), "stage") for a in m),
                     sum(bool(gd(a, "reuse").get("problems")) for a in m),
                     sum(bool(gd(a, "reuse").get("shared_default")) for a in m),
                     sum(gd(a, "reuse").get("shared_group_occurrences", 0) for a in m),
                     sum(gd(a, "shape").get("padding_zeros", 0) for a in m),
                     sum(not gd(a, "shape").get("pass", True) for a in m),
                     sum(a.get("computed_by_name", 0) for a in m),
                     len(uf.get(r, ())), ", ".join(sorted({f for _, f in uf.get(r, ())})) or "-"])
    return ("### Per repository: G13, literal inside call, sign lost, hidden factors, occurrence reuse, padding, name "
            "resolution, off-schema fields\n\n"
            + _table(["repository", "via_name entries", "G13 refused (artifacts)",
                      "literal inside call (artifacts)", "sign lost (artifacts)",
                      "B2 factor hidden in name (artifacts)", "B2 stage vector (artifacts; none expected)",
                      "occurrence reused (artifacts)", "shared keyword default (artifacts)",
                      "group multipliers shared (occurrences)", "padding zeros", "out-of-shape nonzero (artifacts)",
                      "entries computed by per-file name resolution", "invented off-schema fields", "their names"],
                     body)
            + "\n\n'Entries computed by per-file name resolution' (requirement 14) are entries with `computed: true` "
              "whose text is a bare name: name resolution stays per FILE, so a name bound in another file is "
              "recorded as computed. B2 counts an artifact under 'factor hidden in name' if a non-stage chain name "
              "hides a factor, and under 'stage vector' if a stage vector's binding off the stage lines does "
              "(loader.py B2, stage-vector exemption).")


def _typed_value(reading, S):
    try:
        return LO.typed_of(reading, S)
    except (ValueError, ZeroDivisionError):
        return None


def _compare(x, y):
    if x[0] == "exact" and y[0] == "exact":
        return "exact-equal" if x[1] == y[1] else "mismatch"
    lo1, hi1 = (x[1], x[1]) if x[0] == "exact" else (x[1], x[2])
    lo2, hi2 = (y[1], y[1]) if y[0] == "exact" else (y[1], y[2])
    return "consistent by overlap only" if lo1 <= hi2 and lo2 <= hi1 else "mismatch"


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield str(k)
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)


def doc_code_pairs(loaded):
    """Requirement 16 pairing (see the module docstring): (pairs [(doc, code)], counts of what could not pair)."""
    by_repo = defaultdict(list)
    for a in loaded:
        by_repo[str(a["repository"])].append(a)
    pairs, notes = {}, Counter()
    for r, arts in by_repo.items():
        ids = {a["artifact_id"]: a for a in arts}
        for a in arts:
            if a.get("doc_code_mismatch") is None:
                continue
            partners = set()
            for s in _strings(a["doc_code_mismatch"]):
                if s in ids and s != a["artifact_id"]:
                    partners.add(s)
            if not partners:
                for s in _strings(a["doc_code_mismatch"]):
                    for m in re.finditer(r"([\w./+-]+):(\d+)", s):
                        for b in arts:
                            if b is a or b.get("file") != m[1] or not b.get("lines"):
                                continue
                            if b["lines"][0] <= int(m[2]) <= b["lines"][1]:
                                partners.add(b["artifact_id"])
            if len(partners) != 1:
                notes["flag with no single partner artifact"] += 1
                continue
            b = ids[partners.pop()]
            key = (r,) + tuple(sorted((a["artifact_id"], b["artifact_id"])))
            if key in pairs:
                continue
            doc = [x for x in (a, b) if x.get("inactive")]
            code = [x for x in (a, b) if not x.get("inactive")]
            if len(doc) != 1 or len(code) != 1:
                notes["pair not (inactive doc, active code)"] += 1
                pairs[key] = None
                continue
            pairs[key] = (doc[0], code[0])
    return [p for p in pairs.values() if p], notes


def _doc_code_section(loaded, S):
    flags = sum(1 for a in loaded if a.get("doc_code_mismatch") is not None)
    pairs, notes = doc_code_pairs(loaded)
    tally, findings = Counter(), []
    pairs_with_mismatch = 0
    for doc, code in pairs:
        if doc.get("form") != code.get("form"):
            tally["pairs: forms differ (not compared)"] += 1
            continue
        if not doc["guards"].get("G2", {}).get("pass") or not doc.get("mapping"):
            tally["pairs: doc not typable (G2 or schema; not compared)"] += 1
            continue
        if not code["guards"].get("G2", {}).get("pass") or not code.get("mapping"):
            tally["pairs: code not typable (not compared)"] += 1
            continue
        dr, cr = doc["mapping"]["readings"], code["mapping"]["readings"]
        hit = False
        for pos in sorted(set(dr) | set(cr)):
            if pos not in dr or pos not in cr:
                tally["positions: doc not typable" if pos in cr else "positions: code not typable"] += 1
                continue
            x, y = _typed_value(dr[pos], S), _typed_value(cr[pos], S)
            if x is None or y is None:
                tally["positions: doc not typable" if x is None else "positions: code not typable"] += 1
                continue
            res = _compare(x, y)
            tally[f"positions: {res}"] += 1
            if res == "mismatch":
                hit = True
                findings.append([code["repository"], f"{doc['file']} / {code['file']}",
                                 f"{doc['artifact_id']} (doc, lines {doc['lines']}) / {code['artifact_id']} "
                                 f"(code, lines {code['lines']})", pos, f"`{dr[pos]}`", f"`{cr[pos]}`"])
        pairs_with_mismatch += hit
    tally.update(notes)
    s = ("### Documentation vs code (requirement 16): recomputed, the adjudicator's flag is not trusted\n\n"
         + _table(["what", "count"], [["adjudicator's doc_code_mismatch flags (artifacts)", flags],
                                      ["pairs compared or tried", len(pairs)],
                                      ["pairs with a mechanical mismatch", pairs_with_mismatch]]
                  + [[k, v] for k, v in sorted(tally.items())])
         + "\n\nExact-equal and consistent-by-overlap-only (a box against a point or a box) are counted apart; "
           "overlap is never called agreement. Scheme: artifact ids and lines (the label field is not read).\n\n"
           "#### Findings about the repositories (decided values on both sides that differ)\n\n")
    s += _table(["repository", "files (doc / code)", "scheme", "pos", "doc", "code"], findings) if findings \
        else "(none)"
    return s


def _wrappers(loaded):
    return [(a, w) for a in loaded if a["row"] != "not_type_T" for w in (a.get("wrappers") or [])]


def _wrapper_section(loaded):
    ws = _wrappers(loaded)
    s = ("### Entries that are the sole argument of a call (requirement 17; report only, no verdict changes)\n\n")
    if not ws:
        return s + "No entry is the sole argument of a call (no type-wrapper shape such as TF(0.5) or Float32(..))."
    return s + _table(["repository", "artifact", "loader row", "pos", "text", "wrapper", "precision-narrowing",
                       "adjudicator computed", "file:line"],
                      [[a["repository"], a["artifact_id"], a["row"], w["pos"], f"`{w['text']}`", f"`{w['wrapper']}`",
                        "yes" if w["narrowing"] else "no", w["computed"], f"{w['file']}:{w['line']}"]
                       for a, w in ws])


def _guard_section(loaded):
    t = [a for a in loaded if a["row"] != "not_type_T"]
    body = []
    for g in GUARDS:
        fail = [a for a in t if not a["guards"].get(g, {"pass": True})["pass"]]
        alone = [a for a in fail if all(a["guards"].get(h, {"pass": True})["pass"] for h in GUARDS if h != g)]
        body.append([g, len(fail), len(alone)])
    g3 = [a for a in t if a["guards"].get("G3", {}).get("applies")]
    body.append(["G3 (bare units; within G2)", sum(not a["guards"]["G3"]["pass"] for a in g3),
                 f"{len(g3)} artifacts with bare units"])
    return ("### Guards (type-T artifacts; every guard evaluated on every artifact)\n\n"
            + _table(["guard", "refused by it", "refused by it ALONE"], body))


def _g11_section(loaded):
    t = [a for a in loaded if a["row"] != "not_type_T" and "G11" in a["guards"]]
    hits = Counter()
    for a in t:
        hits.update(a["guards"]["G11"]["hits"])
    body = []
    for mode in ("active", "inactive"):
        m = [a for a in t if a["guards"]["G11"]["mode"] == mode]
        h = Counter()
        for a in m:
            h.update(a["guards"]["G11"]["hits"])
        alone = sum(1 for a in m if not a["guards"]["G11"]["pass"]
                    and all(a["guards"].get(g, {"pass": True})["pass"] for g in GUARDS if g != "G11"))
        body.append([mode, len(m), sum(not a["guards"]["G11"]["pass"] for a in m), alone,
                     sum(a["guards"]["G11"]["no_code"] for a in m), h["i"], h["d"], h["ii"], h["iii"]])
    bases = Counter(str(a["guards"]["G11"]["base"]) for a in t)
    return ("### G11 literal coverage\n\n"
            + _table(["mode", "artifacts", "refused by G11", "G11 alone", "no_code", "hits (i) comments",
                      "hits (d) strings", "hits (ii) LHS subscripts", "hits (iii) shape/type"], body)
            + "\n\nBase used for RHS subscripts: " + ", ".join(f"{k}: {v}" for k, v in sorted(bases.items()))
            + " (None = no RHS subscript integer in the artifact)")


def _mapping_section(loaded):
    t = [a for a in loaded if a["row"] != "not_type_T" and a.get("mapping")]
    kinds = Counter()
    iq = []
    for a in t:
        for n in a["mapping"]["notes"]:
            kinds[n["kind"]] += 1
            if n["kind"] == "integer_quotient":
                iq.append([a["artifact_id"], a["row"], n["pos"], f"`{n['text']}`", f"{n['file']}:{n['line']}"])
    zeros = sum(a["mapping"]["structural_zeros_filled"] for a in t)
    pad = sum(a["guards"].get("shape", {}).get("padding_zeros", 0) for a in t)
    s = ("### Mapping (s3.3)\n\n"
         + _table(["what", "count"], [["exponent rewrites", kinds["rewrite"]], ["suffixes stripped", kinds["suffix"]],
                                      ["integer quotients", kinds["integer_quotient"]],
                                      ["structural zeros filled (Butcher A on/above the diagonal)", zeros],
                                      ["padding zeros (recorded zeros at out-of-shape positions)", pad]])
         + f"\n\n#### {INTENDED_TABLE_HEADING}\n\n##### {INTEGER_QUOTIENT_HEADING}\n\n")
    s += _table(["artifact", "loader row", "pos", "text", "file:line"], iq) if iq else "(none)"
    nw = [(a, w) for a, w in _wrappers(loaded) if w["narrowing"]]
    s += ("\n\n##### Precision-narrowing wrappers: the code computes the value rounded to a narrower float; the "
          "verdict is about the table the author wrote, not about what the code computes\n\n")
    s += _table(["artifact", "loader row", "pos", "text", "wrapper", "adjudicator computed", "file:line"],
                [[a["artifact_id"], a["row"], w["pos"], f"`{w['text']}`", f"`{w['wrapper']}`", w["computed"],
                  f"{w['file']}:{w['line']}"] for a, w in nw]) if nw else "(none)"
    return s


def _g12_section(loaded):
    ref = [a for a in loaded if a["row"] not in ("typed", "not_type_T")]
    c = Counter(str(a["ambiguous_field"]) for a in ref)
    return ("### G12: loader refusals by the adjudicator's `ambiguous` flag\n\n"
            + _table(["ambiguous", "refusals"], [["absent", c["absent"]], ["false", c["False"]],
                                                ["true", c["True"]]])
            + f"\n\nRefusals with the flag ABSENT: {c['absent']}; absent or false (not marked ambiguous): "
              f"{c['absent'] + c['False']} of {len(ref)}.")


def _verdict_section(results):
    out = ["### Verdicts on the typed originals (not confirmatory; SEEN labelled)"]
    groups = [("T in tables", lambda r: not r["tags"]["step_code"]), ("T in step code", lambda r: r["tags"]["step_code"])]
    for gname, gf in groups:
        for act, af in (("active", lambda r: not r["tags"]["inactive"]), ("inactive", lambda r: r["tags"]["inactive"])):
            sel = [r for r in results if gf(r) and af(r)]
            out.append(f"\n#### {gname}, {act}: {len(sel)} items "
                       f"({sum(bool(r['tags']['seen']) for r in sel)} SEEN)\n")
            if not sel:
                continue
            body = []
            for p in ORDERS:
                c = Counter((r["orders"][str(p)]["ours"]["verdict"], r["orders"][str(p)]["second"]["verdict"],
                             "SEEN" if r["tags"]["seen"] else "not SEEN") for r in sel)
                for (o, s2, seen), n in sorted(c.items()):
                    body.append([p, seen, o, s2, n])
            out.append(_table(["p", "SEEN", "ours", "second", "items"], body))
            sc = Counter((r["ssp"]["ours"]["verdict"], r["ssp"]["second"]["verdict"], r["ssp"]["row"]) for r in sel)
            out.append("\nSSP coefficient:\n\n" + _table(["ours", "second", "row", "items"],
                                                         [[o, s2, row, n] for (o, s2, row), n in sorted(sc.items())]))
    special = Counter()
    for r in results:
        for p in ORDERS:
            o = r["orders"][str(p)]
            for who in ("ours", "second"):
                v = o[who]["verdict"]
                if v in ("TIMEOUT", "UNKNOWN", "ERROR", "MALFORMED"):
                    special[(v, who)] += 1
        if r["ssp"]["row"] == "KERNEL-REACH":
            special[("KERNEL-REACH", "ssp")] += 1
    out.append("\n### TIMEOUT, KERNEL-REACH, UNKNOWN rows (item x p for orders; items for SSP)\n\n"
               + _table(["row", "who", "count"], [[v, w, n] for (v, w), n in sorted(special.items())] or
                        [["(none)", "", 0]]))
    return "\n".join(out)


def report(out_dir: Path, S: int) -> str:
    loaded = [json.loads(x) for x in (out_dir / f"loader_S{S}.jsonl").read_text().splitlines() if x.strip()]
    rp = out_dir / f"results_S{S}.jsonl"
    results = [json.loads(x) for x in rp.read_text().splitlines() if x.strip()] if rp.exists() else []
    stopf = out_dir / f"STOP_S{S}.json"
    parts = [f"# Round 1, originals: loader and checkers (S = {S})",
             "Originals are never confirmatory (prereg s1.5). Counts only; no rate is pooled across rows the "
             "prereg keeps separate.",
             f"Artifacts: {len(loaded)}; typed items run: {len(results)}. "
             + (f"**STOPPED** ({json.loads(stopf.read_text())['why']})" if stopf.exists() else "No stop."),
             _rows_by(loaded, lambda a: a["repository"], "repository"),
             _rows_by(loaded, lambda a: "step_code" if a["step_code"] else "tables", "T in tables vs T in step code"),
             _rows_by(loaded, lambda a: "inactive" if a["inactive"] else "active", "active vs inactive"),
             _guard_section(loaded), _cause_section(loaded), _per_repo_section(loaded), _g11_section(loaded),
             _mapping_section(loaded), _wrapper_section(loaded), _doc_code_section(loaded, S), _g12_section(loaded),
             _verdict_section(results)]
    text = "\n\n".join(parts) + "\n"
    (out_dir / f"report_S{S}.md").write_text(text)
    return text


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--records", required=True)
    r.add_argument("--clones", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--S", type=int, default=6)
    r.add_argument("--jobs", type=int, default=2)
    r.add_argument("--zero-boxes", action="store_true")
    rp = sub.add_parser("report")
    rp.add_argument("--out", required=True)
    rp.add_argument("--S", type=int, default=6)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        try:
            return cmd_run(a)
        except SystemExit as e:
            return e.code if isinstance(e.code, int) else 2
    print(report(Path(a.out), a.S))
    return 0


if __name__ == "__main__":
    sys.exit(main())
