"""Paper 2 cross-family reader: reading the sessions' outputs and the STEP 5 measures, written in STEP 0 before any
reader call (entry benchmark/prereg/20261211T110633Z-p2-cross-family-reader-step0.md).

Input: one clean-room output per set, `benchmark/crossfamily/out/set<N>/readings.json` (written by the reader in
its sandbox, committed by the office's --save-as with its `.clean.json` manifest), or `out/set<N>/rerun/` if the
first session failed mechanically (no output file, or its manifest check fails; `session_check`). A set 3 or 4
session whose manifest prompt_sha256 differs from the primary manifest's is VOID: kept, reported, not measured.
`load_output` checks the output with the pinned schema's `validate_file` and sorts every id of the set into
valid / invalid / missing. Nothing is repaired and nothing is re-asked: an invalid item is kept as written and
counted, a missing id is counted.

Every measure is reported per set and side by side; no two are summed into one score and no function returns a
total over sets. Every row carries `pinned` (true only for set 4 vs r1/r2 and set 3 vs the re-read r1/r2, the only
rows a headline may use), its label and the caveat CAVEAT. Outcomes (in full / in part /
none) are those of the non-model baseline's frozen rule, `benchmark/p2_baseline/score.py` at its pinned sha256:
`outcome_v1` for the named-claims format of the primary readers A1 and second readers A2 of sets 1-3,
`outcome_layer_a` for the layer-A format typed by layer B (set 4's readers, the re-read of set 3, the cross-family
reader). Every layer-A reading is typed by the same frozen layer B (`typed`), on both sides of a pair.

  (a) outcome agreement: per id, same outcome; over the ids where both readers have an outcome (the cross-family
      reader's invalid and missing ids are left out and counted on their own line); with the 3x3 table and a 95%
      Wilson interval. Within-family reference pairs (`within_family`) are computed the same way.
  (b) kind agreement: over the ids both readers state (outcome in full or in part), the set of kinds is the same.
      Kinds: named-claims format, the `claim` of every component with one, over all readings of the item; layer-A
      format, every `layer_b.kind` that is not a missing-kind reason.
  (c) candidate reader misses: per row, ids the cross-family reader states in full and that row's reader states
      none of; (c') those it states in part and that reader none of, listed apart. Each (c) and (c') goes to the
      team check (C2); the (c') verdicts are in their own table, never added to (c).
  (d) shared refusals: per row, ids that both the cross-family reader and that row's reader state none of (set 4
      vs r1: also those r2 states none of).
A secondary typing (the non-model baseline's layer B, 221fc121...) repeats every comparison in its own rows,
pinned false, never in a headline.
Exposed ids (the 10 eval sentences the reading policy quotes) are left out of (a)-(d) and reported in their own row.
STEP 1 (entry 20261211T144559Z-p2-cross-family-reader-step1-pilot.md): files under `void/` or `limit/` (a session
ended by the Codex plan's usage limit) are kept and listed, never used (`excluded`, `kept_not_measured`); no measure
accepts set "dev" (`eval_set`): the pilot's statuses appear only in `dev_pilot_row`, labelled DEV_LABEL.

    uv run python -I benchmark/crossfamily/measures.py within          # writes within_family.txt (no model call)
    uv run python -I benchmark/crossfamily/measures.py within --check  # exit 1 if it differs
"""
from __future__ import annotations

import json
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import staging as S  # noqa: E402

FULL, PART, NONE = "in full", "in part", "none"
OUTCOMES = (FULL, PART, NONE)
NOT_READ = ("invalid", "missing")
READER_LABEL = "crossfamily"
WITHIN = S.HERE / "within_family.txt"


def _json(rel: str):
    return json.loads(S.read_text(rel))


# Row labels (entry, MEASURES and Labels). Every output row carries `pinned`, its `label` and the CAVEAT.
CAVEAT = ("model + CLI + effort (gpt-6.2-sol via Codex CLI at effort high vs claude-opus-5-5 via Claude Code at "
          "effort medium)")
PINNED_LABEL = "brief pinned to the primary's (same prompt sha256)"
UNPINNED_LABEL = "brief not pinned to the primary's"
UNPINNED_NO_MANIFEST_LABEL = "primary had no manifest; brief not pinned to the primary's"
SECONDARY_LABEL = "secondary typing, for side-by-side with the rule baseline; not a headline"
VOID_LABEL = "VOID: prompt sha256 differs from the primary's; kept, reported, not measured"


def typed(readings: dict, secondary: bool = False) -> dict:
    """STEP 4: the frozen layer B (the version that typed set 4's readers r1 and r2), `apply(readings)`. It sets
    `layer_b` on every claim, replacing any the reader wrote. secondary: the non-model baseline's layer B instead
    (ruling O1; its rows print apart, pinned false)."""
    return S.layer_b(secondary).apply(json.loads(json.dumps(readings)))


# ------------------------------------------------------------------ one session's output

def primary_prompt_sha256(s: str) -> str | None:
    """Sets 3, 4: the prompt_sha256 of the primary manifest the session must equal (set 3: the re-read r1's, which
    r2's equals); sets 1, 2, dev: None (no primary manifest)."""
    m = S.SETS[s].get("manifest")
    return json.loads(S.read_text(m))["prompt_sha256"] if m else None


def session_check(s: str, rerun: bool = False, root: Path = S.ROOT) -> dict:
    """One session's post-run check. usable: the output file exists and `manifest_errors` is empty (otherwise the
    session failed mechanically). void (sets 3, 4): its manifest's prompt_sha256 differs from the primary's: the
    session is kept and reported, never measured."""
    path = root / S.save_as(s, rerun)
    mp = path.with_name(path.name + ".clean.json")
    errs = manifest_errors(s, root, rerun) if path.is_file() else ["no output file"]
    want = primary_prompt_sha256(s)
    void = False
    if want is not None and mp.is_file():
        void = json.loads(mp.read_text(encoding="utf-8")).get("prompt_sha256") != want
    return {"set": s, "rerun": rerun, "path": str(path.relative_to(root)), "present": path.is_file(),
            "manifest_errors": errs, "void": void, "usable": path.is_file() and not errs and not void,
            "label": VOID_LABEL if void else None}


def output_path(s: str, root: Path = S.ROOT) -> tuple[Path | None, bool]:
    """(path of the output used, whether it is the re-run's). The first session's output is used if it is usable;
    otherwise (no output file, a failed manifest check, VOID) the one mechanical re-run's, if usable; otherwise None:
    the set is not read and every id is missing. Both sessions are kept in the repository either way. A path under
    an EXCLUDED folder (`void/`, `limit/`) is never used."""
    for rerun in (False, True):
        c = session_check(s, rerun, root)
        if c["usable"]:
            p = root / c["path"]
            assert not excluded(p, root), f"{c['path']}: under an excluded folder"
            return p, rerun
    return None, False


# STEP 1 entry (20261211T144559Z-p2-cross-family-reader-step1-pilot.md): folders whose files are kept and recorded but never measured, anywhere under a
# set's out/ folder. `void/`: STEP 0. `limit/`: the partial output of a session that ended because the Codex plan's
# usage limit was hit (not a mechanical failure; it does not spend the set's one re-run; the same command is rerun
# after the reset).
EXCLUDED = ("void", "limit")
LIMIT_LABEL = "usage limit hit: partial output kept, never measured; not a mechanical failure"


def excluded(path: Path, root: Path = S.ROOT) -> bool:
    """True iff `path` lies under a `void/` or `limit/` folder (relative to root)."""
    return any(part in EXCLUDED for part in path.relative_to(root).parts[:-1])


def kept_not_measured(s: str, root: Path = S.ROOT) -> dict[str, list[str]]:
    """folder name ("void", "limit") -> the files under set s's out/ folder in such a folder, recorded only."""
    base = root / S.out_dir(s)
    out = {k: [] for k in EXCLUDED}
    if base.is_dir():
        for p in sorted(base.rglob("*")):
            if p.is_file():
                for k in EXCLUDED:
                    if k in p.relative_to(base).parts[:-1]:
                        out[k].append(p.relative_to(root).as_posix())
                        break
    return out


def classify(obj, ids: list[str]) -> dict:
    """Sort the set's ids by the output object `obj` (None: no output file, or not JSON).

    valid:    the id occurs exactly once among the items and the pinned schema's `validate_item` finds no error;
    invalid:  it occurs exactly once and has errors: kept as written with its errors, never repaired;
    missing:  it occurs zero times, or more than once (`duplicate`: no copy is used); never re-asked.
    Items whose id is not one of the set's are `extra` (kept, not used). `file_errors` is the whole file's
    `validate_file(obj, ids)` (policy hash, reader label, every id once in order, and every item), recorded as is."""
    v = S.schema()
    out = {"file_errors": None, "status": {}, "invalid": {}, "duplicate": [], "extra": [], "valid_items": {}}
    if not isinstance(obj, dict) or not isinstance(obj.get("items"), list):
        out["file_errors"] = ["no readings object with an items list"] if obj is not None else ["no output"]
        out["status"] = {i: "missing" for i in ids}
        return out
    out["file_errors"] = v.validate_file(obj, ids)
    want = set(ids)
    by: dict[str, list] = {}
    for it in obj["items"]:
        i = it.get("id") if isinstance(it, dict) else None
        if isinstance(i, str) and i in want:
            by.setdefault(i, []).append(it)
        else:
            out["extra"].append(it)
    for i in ids:
        got = by.get(i, [])
        if len(got) != 1:
            out["status"][i] = "missing"
            if got:
                out["duplicate"].append(i)
            continue
        errs = v.validate_item(got[0])
        if errs:
            out["status"][i] = "invalid"
            out["invalid"][i] = {"item": got[0], "errors": errs}
        else:
            out["status"][i] = "valid"
            out["valid_items"][i] = got[0]
    return out


def load_output(s: str, root: Path = S.ROOT) -> dict:
    """Set s's output, classified. `readings` is a layer-A readings file of the VALID items only, in the set's
    order, under the policy's sha256 and the label READER_LABEL (what typing and the measures read); the reader's
    own file is not changed."""
    path, rerun = output_path(s, root)
    ids = S.set_ids()[s]
    obj, parse_error = None, None
    sessions = [session_check(s, r, root) for r in (False, True)]
    if path is not None:
        try:
            obj = json.loads(path.read_bytes().decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as e:
            parse_error = str(e)
    c = classify(obj, ids)
    readings = {"policy_sha256": S.PINS[S.POLICY], "reader": READER_LABEL,
                "items": [c["valid_items"][i] for i in ids if i in c["valid_items"]]}
    assert not S.schema().validate_file(readings), "the valid items fail the validator"
    counts = Counter(c["status"].values())
    return {"set": s, "path": str(path.relative_to(root)) if path else None, "rerun": rerun,
            "present": path is not None, "sessions": sessions, "kept_not_measured": kept_not_measured(s, root),
            "parse_error": parse_error, "file_errors": c["file_errors"], "status": c["status"],
            "counts": {k: counts.get(k, 0) for k in ("valid", "invalid", "missing")},
            "invalid": c["invalid"], "duplicate": c["duplicate"], "extra": c["extra"], "readings": readings}


def manifest_errors(s: str, root: Path = S.ROOT, rerun: bool = False) -> list[str]:
    """The office's manifest next to the session's output (the first session's, or the re-run's): engine codex, the
    model and effort of the entry, the staged files and their sha256, the brief and the prompt as `staging` gives
    them for set s."""
    path = root / S.save_as(s, rerun)
    mp = path.with_name(path.name + ".clean.json")
    if not mp.is_file():
        return [f"{mp.relative_to(root)}: missing"]
    m = json.loads(mp.read_text(encoding="utf-8"))
    e = []
    if m.get("engine") != "codex":
        e.append(f"engine {m.get('engine')!r} != 'codex'")
    if m.get("codex_model") != S.MODEL:
        e.append(f"codex_model {m.get('codex_model')!r} != {S.MODEL!r}")
    if m.get("effort") != S.EFFORT:
        e.append(f"effort {m.get('effort')!r} != {S.EFFORT!r}")
    got = [(f.get("path"), f.get("sha256")) for f in m.get("files", [])]
    want = [("/work/" + p, S.file_sha(p)) for p in S.files(s)]
    if got != want:
        e.append(f"files {got} != {want}")
    if m.get("brief_sha256") != S.file_sha(S.SETS[s]["brief"]):
        e.append("brief_sha256 differs from the set's brief")
    if m.get("prompt_sha256") != S.sha256_text(S.prompt(s)):
        e.append("prompt_sha256 differs from staging.prompt")
    if m.get("output") != S.OUTPUT:
        e.append(f"output {m.get('output')!r} != {S.OUTPUT!r}")
    return e


# ------------------------------------------------------------------ per-reader outcomes and kinds

def outcomes_v1(rel: str) -> dict[str, str]:
    sc = S.score()
    return {e["id"]: sc.outcome_v1(e) for e in _json(rel)["items"]}


def outcomes_layer_a(readings: dict, status: dict | None = None, secondary: bool = False) -> dict[str, str]:
    """id -> outcome for a layer-A readings file typed here by the frozen layer B (or the secondary one); ids of
    `status` that are not valid get their status ("invalid" / "missing") instead."""
    sc = S.score()
    out = {e["id"]: sc.outcome_layer_a(e) for e in typed(readings, secondary)["items"]}
    for i, st in (status or {}).items():
        if st != "valid":
            out[i] = st
    return out


def kinds_v1(item: dict) -> frozenset:
    return frozenset(c["claim"] for r in item.get("readings") or [] for c in r.get("formalization") or []
                     if c.get("claim"))


def kinds_layer_a(item: dict) -> frozenset:
    return frozenset(c["layer_b"]["kind"] for c in item.get("claims") or []
                     if c.get("layer_b", {}).get("kind") not in (None, "class_kind_missing", "claim-kind-missing"))


# ------------------------------------------------------------------ the measures

def wilson(k: int, n: int, z: float = 1.959964) -> tuple:
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 4), round(c + h, 4))


def agreement(a: dict, b: dict, ids: list[str]) -> dict:
    """(a): same outcome, over the ids where both have one of the three outcomes."""
    both = [i for i in ids if a.get(i) in OUTCOMES and b.get(i) in OUTCOMES]
    same = sum(a[i] == b[i] for i in both)
    table = {x: {y: sum(a[i] == x and b[i] == y for i in both) for y in OUTCOMES} for x in OUTCOMES}
    left = Counter(a.get(i, "absent") for i in ids if i not in both) + Counter(
        b.get(i, "absent") for i in ids if i not in both)
    stated_same = sum((a[i] != NONE) == (b[i] != NONE) for i in both)
    return {"n": len(both), "same": same, "wilson95": wilson(same, len(both)), "table": table,
            "same_stated_or_not": stated_same, "left_out": dict(left)}


def kind_agreement(ka: dict, kb: dict, oa: dict, ob: dict, ids: list[str]) -> dict:
    """(b): same set of kinds, over the ids both state."""
    both = [i for i in ids if oa.get(i) in (FULL, PART) and ob.get(i) in (FULL, PART)]
    same = [i for i in both if ka[i] == kb[i]]
    return {"n": len(both), "same": len(same), "differ": [i for i in both if ka[i] != kb[i]]}


def candidates(x: dict, primary: dict, ids: list[str]) -> dict:
    """(c), (c') and (d)."""
    return {"c_in_full_primary_none": [i for i in ids if x.get(i) == FULL and primary.get(i) == NONE],
            "c2_in_part_primary_none": [i for i in ids if x.get(i) == PART and primary.get(i) == NONE],
            "d_both_none": [i for i in ids if x.get(i) == NONE and primary.get(i) == NONE]}


# ------------------------------------------------------------------ the readers compared with

PRIMARY_V1 = {"1": "benchmark/outside/heldout_readings.json", "2": "benchmark/outside_v2/readings.json",
              "3": "benchmark/outside_v3/readings.json"}
SECOND_V1 = {"1": "benchmark/outside/heldout_readings_a2.json", "2": "benchmark/outside_v2/readings_a2.json",
             "3": "benchmark/outside_v3/readings_a2.json"}
LAYER_A = {"v3_r1": "benchmark/later_readings/readings_v3_r1.json",
           "v3_r2": "benchmark/later_readings/readings_v3_r2.json",
           "v4_r1": "benchmark/later_readings/readings_v4_r1.json",   # set 4's primary reader (V4_PIN.md)
           "v4_r2": "benchmark/later_readings/readings_v4_r2.json"}


REF_MANIFEST = {"v3_r1": "benchmark/later_readings/readings_v3_r1.json.clean.json",
                "v3_r2": "benchmark/later_readings/readings_v3_r2.json.clean.json",
                "v4_r1": "benchmark/later_readings/readings_v4_r1.json.clean.json",
                "v4_r2": "benchmark/later_readings/readings_v4_r2.json.clean.json"}


def reference_readers(secondary: bool = False) -> dict:
    """name -> (outcomes, kinds) for every reader the cross-family reader is compared with. Layer-A readers are
    typed by the frozen layer B, or by the secondary one; the named-claims readers are not typed."""
    out = {}
    for s in ("1", "2", "3"):
        for tag, rel in (("A1", PRIMARY_V1[s]), ("A2", SECOND_V1[s])):
            items = _json(rel)["items"]
            out[f"set{s}_{tag}"] = (outcomes_v1(rel), {e["id"]: kinds_v1(e) for e in items})
    for tag, rel in LAYER_A.items():
        r = _json(rel)
        out[tag] = (outcomes_layer_a(r, secondary=secondary),
                    {e["id"]: kinds_layer_a(e) for e in typed(r, secondary)["items"]})
    return out


DEV_LABEL = "dev pilot, plumbing only; not a measure"


def eval_set(s: str) -> str:
    """Every measure takes eval sets only (STEP 1 entry, team addition c): the dev pilot's statuses appear only in
    `dev_pilot_row`, never in a measure, headline or summary."""
    if s not in S.EVAL_SETS:
        raise ValueError(f"set {s!r} is not an eval set; the dev pilot is plumbing only, never measured")
    return s


def dev_pilot_row(root: Path = S.ROOT) -> dict:
    """The dev pilot's own row: its session check and status counts only (no outcome, no agreement), labelled
    DEV_LABEL, pinned false."""
    o = load_output("dev", root)
    return {"kind": "dev pilot", "set": "dev", "pinned": False, "label": DEV_LABEL, "caveat": CAVEAT,
            "path": o["path"], "manifest_errors": o["sessions"][0]["manifest_errors"], "counts": o["counts"],
            "duplicate": len(o["duplicate"]), "extra": len(o["extra"]), "file_errors": o["file_errors"]}


def pinned(s: str, ref: str) -> bool:
    """True iff the reader `ref` has a clean-room manifest whose prompt_sha256 equals the prompt of set s's
    cross-family session (sets 3, 4 against the re-read r1/r2 and r1/r2). Computed from the files, not asserted."""
    eval_set(s)
    m = REF_MANIFEST.get(ref)
    return m is not None and json.loads(S.read_text(m))["prompt_sha256"] == S.sha256_text(S.prompt(s))


def comparisons() -> list[tuple[str, str, bool, str]]:
    """(set, reader compared with, pinned, label) of every comparison row, in report order. HEADLINE rows (pinned):
    set 4 vs r1 and r2, set 3 vs the re-read r1 and r2. Every other row is labelled verbatim as not pinned."""
    refs = {"1": ["set1_A1", "set1_A2"], "2": ["set2_A1", "set2_A2"],
            "3": ["v3_r1", "v3_r2", "set3_A1", "set3_A2"], "4": ["v4_r1", "v4_r2"]}
    out = []
    for s in S.EVAL_SETS:
        for ref in refs[s]:
            p = pinned(s, ref)
            label = (PINNED_LABEL if p else
                     UNPINNED_NO_MANIFEST_LABEL if (s, ref) == ("3", "set3_A1") else UNPINNED_LABEL)
            out.append((s, ref, p, label))
    return out


def within_family() -> list[dict]:
    """The within-family reference pairs of (a), each on its own ids, exposed ids left out."""
    ids = S.set_ids()
    ex = set(S.exposed())
    R = reference_readers()
    pairs = [("1", "set1_A1", "set1_A2"), ("2", "set2_A1", "set2_A2"), ("3", "set3_A1", "set3_A2"),
             ("3", "v3_r1", "v3_r2"), ("3", "set3_A1", "v3_r1"), ("4", "v4_r1", "v4_r2")]
    rows = []
    for s, a, b in pairs:
        on = [i for i in ids[s] if i not in ex and i in R[a][0] and i in R[b][0]]
        ag = agreement(R[a][0], R[b][0], on)
        kg = kind_agreement(R[a][1], R[b][1], R[a][0], R[b][0], on)
        rows.append({"set": s, "a": a, "b": b, "agreement": ag, "kinds": kg})
    return rows


def cross_report(cross: dict[str, tuple[dict, dict]]) -> list[dict]:
    """STEP 5 for the cross-family reader. cross: set -> (readings of the valid items, status of every id), as
    `load_output` gives them. Returns rows, each about ONE set and never a total over sets; every row carries
    `pinned`, `label` and `caveat`.

      kind "session":    per set, the counts (valid / invalid / missing), the cross-family outcomes, the exposed ids'
                         outcomes (their own row); pinned iff the session's prompt is a primary manifest's (sets 3, 4).
      kind "comparison": per set and reader compared with (`comparisons`), typing "primary" (the frozen layer B):
                         (a), (b), and against that reader (c), (c') and (d) (set 4 vs r1: also r2's refusals);
                         `pinned` and `label` as `comparisons` gives them.
      typing "secondary": the same comparisons with every layer-A reading typed by the non-model baseline's
                         layer B (ruling O1); pinned false, labelled SECONDARY_LABEL (and the unpinned label).
    Only pinned rows may appear in a headline, abstract or summary sentence; pinned rows of sets 3 and 4 are shown
    side by side, never summed; unpinned rows are never pooled with each other or with pinned rows."""
    for s in cross:
        eval_set(s)
    ids = S.set_ids()
    ex = set(S.exposed())
    rows = []
    for s in S.EVAL_SETS:
        readings, status = cross[s]
        xo = outcomes_layer_a(readings, status)
        exp = [i for i in ids[s] if i in ex]
        head = [i for i in ids[s] if i not in ex]
        sp = primary_prompt_sha256(s) is not None
        rows.append({"kind": "session", "set": s, "pinned": sp, "label": PINNED_LABEL if sp else UNPINNED_LABEL,
                     "caveat": CAVEAT, "items": len(ids[s]), "exposed": len(exp),
                     "status": dict(Counter(status[i] for i in ids[s])),
                     "outcomes": dict(Counter(xo[i] for i in head)),
                     "exposed_row": {i: xo.get(i) for i in exp}})
    for secondary in (False, True):
        R = reference_readers(secondary)
        X = {s: (outcomes_layer_a(cross[s][0], cross[s][1], secondary),
                 {e["id"]: kinds_layer_a(e) for e in typed(cross[s][0], secondary)["items"]}) for s in S.EVAL_SETS}
        for s, ref, p, label in comparisons():
            xo, xk = X[s]
            ro, rk = R[ref]
            head = [i for i in ids[s] if i not in ex and i in ro]
            row = {"kind": "comparison", "set": s, "vs": ref, "typing": "secondary" if secondary else "primary",
                   "pinned": p and not secondary,
                   "label": f"{SECONDARY_LABEL}; {label}" if secondary else label, "caveat": CAVEAT,
                   "agreement": agreement(xo, ro, head), "kinds": kind_agreement(xk, rk, xo, ro, head),
                   **candidates(xo, ro, head),
                   "exposed_row": {i: ro.get(i) for i in ids[s] if i in ex}}
            if ref == "v4_r1":
                r2 = R["v4_r2"][0]
                row["d_all_three_none"] = [i for i in row["d_both_none"] if r2.get(i) == NONE]
            rows.append(row)
    return rows


def report_text(rows: list[dict]) -> str:
    """The rows as text: one block per row, each headed by its set, reader, typing, `pinned` and label; the caveat
    as every block's footer. Nothing is added across rows."""
    out = []
    for r in rows:
        eval_set(r["set"])                  # a dev pilot row prints only through dev_pilot_text
        if r["kind"] == "session":
            out.append(f"set {r['set']} session [pinned: {str(r['pinned']).lower()}; {r['label']}]: "
                       f"items {r['items']}, status {r['status']}, outcomes {r['outcomes']}, "
                       f"exposed (own row, not measured) {r['exposed_row']}")
        else:
            a, k = r["agreement"], r["kinds"]
            out.append(f"set {r['set']} vs {r['vs']}, typing {r['typing']} [pinned: {str(r['pinned']).lower()}; "
                       f"{r['label']}]: (a) same outcome {a['same']}/{a['n']} (Wilson 95% {a['wilson95'][0]}-"
                       f"{a['wilson95'][1]}), same stated-or-not {a['same_stated_or_not']}/{a['n']}, left out "
                       f"{a['left_out']}; (b) same kinds {k['same']}/{k['n']}; (c) {r['c_in_full_primary_none']}; "
                       f"(c') {r['c2_in_part_primary_none']}; (d) {len(r['d_both_none'])}")
        out.append(f"    measured difference: {r['caveat']}")
    return "\n".join(out) + "\n"


def dev_pilot_text(r: dict) -> str:
    """The dev pilot row as text, on its own, under DEV_LABEL."""
    assert r["kind"] == "dev pilot" and r["label"] == DEV_LABEL
    return (f"dev [{r['label']}; pinned: false]: {r['path']}, manifest errors {r['manifest_errors']}, "
            f"status {r['counts']}, duplicate {r['duplicate']}, extra {r['extra']}, "
            f"file errors {len(r['file_errors'] or [])}\n    measured difference: {r['caveat']}\n")


def within_text() -> str:
    lines = ["Within-family reference pairs (measure (a), (b)); no model call; exposed ids left out.",
             "outcome rule: benchmark/p2_baseline/score.py; layer-A readings typed by the frozen layer B "
             f"(sha256 {S.PINS[S.LAYER_B]}).", ""]
    for r in within_family():
        a, k = r["agreement"], r["kinds"]
        lines.append(f"set {r['set']}: {r['a']} vs {r['b']}: same outcome {a['same']}/{a['n']} "
                     f"(Wilson 95% {a['wilson95'][0]}-{a['wilson95'][1]}); same stated-or-not "
                     f"{a['same_stated_or_not']}/{a['n']}; same kinds where both state {k['same']}/{k['n']}")
        t = a["table"]
        lines.append("    table (rows " + r["a"] + ", columns " + r["b"] + ", order in full / in part / none): "
                     + "; ".join(" ".join(str(t[x][y]) for y in OUTCOMES) for x in OUTCOMES))
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if argv[:1] != ["within"]:
        print(__doc__)
        return 2
    text = within_text()
    if "--check" in argv:
        same = WITHIN.exists() and WITHIN.read_text(encoding="utf-8") == text
        print("within_family.txt is up to date" if same else "within_family.txt differs")
        return 0 if same else 1
    WITHIN.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
