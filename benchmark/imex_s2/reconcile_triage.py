"""Reconcile the two blind triage outputs of IMEX stage 2, mechanically, as registered.

    uv run python benchmark/imex_s2/reconcile_triage.py            # print RECONCILED.md, write nothing
    uv run python benchmark/imex_s2/reconcile_triage.py --write    # write triage/out/RECONCILED.json and .md

Written before any triage output existed. Inputs: triage/out/triage_out_w1.json and triage_out_w2.json (the two
writers' outputs, brief schema), triage/ID_MAP.json, triage/TRIAGE_ITEMS_w1.json and _w2.json (for each item's
evidence and stated_order), ../triage_controls_key.json, frozen_keys.json. Pinned files are sha256-checked.

RULES (benchmark/prereg/20261209T105719Z-imex-stage2.md, step (c), line 22; addendum
benchmark/prereg/20261209T125137Z-prereg-imex-s2-triage.md, (b) and (e), lines 3 and 6):
- Validation (strict, no repair): each output is a JSON list with exactly one object per item id (all 77), each
  object exactly {id, classes, cite, note}; classes a non-empty list of distinct classes from the registered list;
  'OUT: triage_disagreement' is never a writer's class; cite a list of the same length, each either 'unstated' (then
  the note must say why), '<path>:<line>' naming an existing line of a file in the item's package folder (for a
  package without a sandbox folder: a line inside one of the item's evidence ranges), or words found in one of the
  item's evidence quotes (whitespace collapsed). Any violation stops with an error naming the writer and the id.
- Per frozen key, writer answers c1 (w1) and c2 (w2):
  1. OUT if either writer has an OUT class. The reconciled class is the first writer's OUT reason: w1's if w1 has an
     OUT class, else w2's; the other writer's classes are reported beside it.
  2. Otherwise, both writers the same class set: that set (one claim per class; a split recorded the same way by
     both writers).
  3. Otherwise, both writers one class each: the stricter property where the rule orders the pair (L-stable over
     A-stable; IMEX order over order); any other pair -> 'OUT: triage_disagreement', reported, never picked.
- Cases the entry does not decide go to 'unresolved', with no verdict (listed in the report):
  'split_differs': no OUT, and the two class sets differ with at least one writer giving more than one class
  (the entry says each writer splits, but not how two different splits are matched);
  'several_out_reasons': the first OUT writer gives more than one OUT class (the entry reports 'the first writer's
  OUT reason', one reason; the key is OUT by rule 1, but its reason is not fixed, so no class is assigned).
- Agreement count (addendum (e)): a key agrees when both writers give the same class set (order ignored); per
  repository and pooled, on the 74 only.
- LIMIT (entry (c)): a reconciled IMEX order claim whose item stated_order is above 3 is LIMIT, counted on its own
  line, never graded. The writers give no order; stated_order (the docs-stated order, null when none) is the only
  order the triage has. An IMEX order claim with stated_order null is listed as 'limit_undetermined' (the entry does
  not say how to fix its order).
- Controls (addendum (b)): each writer's classes scored by the control's hit_rule in triage_controls_key.json (the
  texts are pinned below); a miss is reported, never voids a writer; controls are in no count of 74.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRIAGE = HERE / "triage"
OUT_DIR = TRIAGE / "out"
DOCS = ROOT / "benchmark/claims_r5/docs"
ENTRY = "benchmark/prereg/20261209T105719Z-imex-stage2.md"
ADDENDUM = "benchmark/prereg/20261209T125137Z-prereg-imex-s2-triage.md"

WRITERS = ("w1", "w2")

PINNED = {   # path relative to the repo -> sha256 from the stage 2 entry and its addendum
    "benchmark/imex_s2/frozen_keys.json": "e3afc4f511e0c491f9b6e2eab038c90cbbdb42e6a429e4789e3904ca753ce801",
    "benchmark/imex_s2/triage_controls_key.json":
        "14b61302b505691c4b345196982db8f9a5ee0d395e247b8f7637c6fa988f8762",
    "benchmark/imex_s2/triage/TRIAGE_ITEMS_w1.json":
        "3c81f66fc1d5d2ec159f0beefb6bf827ec999df1735dda6aab0f8a034dc70689",
    "benchmark/imex_s2/triage/TRIAGE_ITEMS_w2.json":
        "1a00b6400f5267e7744594b7c569e8bc38cbb571596dda1968b942254936e91f",
}

# The class list of entry (c), in its order.
CLASSES = ("order", "A-stable", "L-stable", "IMEX order", "same-abscissae", "OUT: multistep", "OUT: rosenbrock_w",
           "OUT: solver_tolerance", "OUT: parametrised_family", "OUT: not_a_tableau_claim",
           "OUT: triage_disagreement")
DISAGREEMENT = "OUT: triage_disagreement"
WRITER_CLASSES = tuple(c for c in CLASSES if c != DISAGREEMENT)
# The stricter-property rule: unordered pair -> the stricter one. Every other pair of distinct classes is unordered.
STRICTER = {frozenset(("A-stable", "L-stable")): "L-stable", frozenset(("order", "IMEX order")): "IMEX order"}
ANSWER_FIELDS = ("id", "classes", "cite", "note")
LIMIT_ORDER = 3   # IMEX order claims above this are LIMIT (entry (c))


def is_out(c: str) -> bool:
    return c.startswith("OUT: ")


# Hit rules: the text must equal the controls key's hit_rule; the function is that text.
HIT_RULES = {
    "control-order": (
        "hit iff the writer's classes contain 'order' and no 'OUT: ...' class; any other extra class is a miss",
        lambda cs: set(cs) == {"order"}),
    "control-multistep": (
        "hit iff the writer's classes contain 'OUT: multistep'; an extra 'order' is tolerated (OUT dominates); "
        "classes without 'OUT: multistep' (e.g. ['order'] alone) are a miss",
        lambda cs: "OUT: multistep" in cs),
    "control-lstable": (
        "hit iff the writer's classes contain 'L-stable' and no 'OUT: ...' class; an extra 'A-stable' or 'order' is "
        "tolerated (L-stability implies A-stability; the docs give a tableau); any OUT class is a miss",
        lambda cs: "L-stable" in cs and not any(is_out(c) for c in cs)),
}


class TriageError(Exception):
    """An input that breaks the brief's schema or a pin: the reconcile stops."""


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def canon(classes) -> list[str]:
    return sorted(set(classes), key=CLASSES.index)


def collapse(s: str) -> str:
    return " ".join(s.split())


def key_sort(key: str):
    repo, n = key.rsplit("#", 1)
    return (repo, int(n))


# ---------------------------------------------------------------- inputs

def load_context(root: Path = ROOT) -> dict:
    for rel, want in PINNED.items():
        got = sha256(root / rel)
        if got != want:
            raise TriageError(f"{rel}: sha256 {got} is not the registered {want}")
    tri = root / "benchmark/imex_s2/triage"
    id_map = json.loads((tri / "ID_MAP.json").read_text())["map"]
    items = {w: {it["id"]: it for it in json.loads((tri / f"TRIAGE_ITEMS_{w}.json").read_text())} for w in WRITERS}
    if items["w1"] != items["w2"] or set(items["w1"]) != set(id_map):
        raise TriageError("TRIAGE_ITEMS_w1/w2 and ID_MAP.json do not hold the same items")
    frozen = {k["key"]: k for k in json.loads((root / "benchmark/imex_s2/frozen_keys.json").read_text())["keys"]}
    controls = json.loads((root / "benchmark/imex_s2/triage_controls_key.json").read_text())["controls"]
    for c in controls:
        if c["name"] not in HIT_RULES or HIT_RULES[c["name"]][0] != c["hit_rule"]:
            raise TriageError(f"control {c['name']}: hit_rule text is not the one this script implements")
        if id_map[c["id"]] != {"control": c["name"]}:
            raise TriageError(f"control {c['name']}: id {c['id']} does not map to it")
    stage2 = sorted((k for k, v in frozen.items() if v["in_stage2"]), key=key_sort)
    mapped = sorted((v["key"] for v in id_map.values() if "key" in v), key=key_sort)
    if mapped != stage2 or len(stage2) != 74:
        raise TriageError("ID_MAP.json keys are not the 74 in-stage-2 frozen keys")
    sandbox = set()
    for line in (tri / "SANDBOX_FILES.txt").read_text().splitlines():
        _, path = line.split(" ", 1)
        if path.startswith("benchmark/claims_r5/docs/"):
            sandbox.add(path.rsplit("/", 1)[1])
    return {"id_map": id_map, "items": items["w1"], "frozen": frozen, "controls": controls,
            "sandbox_folders": sandbox, "docs": root / "benchmark/claims_r5/docs", "line_counts": {}}


def _path_cite_ok(ctx: dict, item: dict, path: str, line: int) -> bool:
    folder = item["repo"].replace("/", "__")
    if folder not in ctx["sandbox_folders"]:
        return any(ev["file"] == path and ev["lines"][0] <= line <= ev["lines"][1] for ev in item["evidence"])
    base = (ctx["docs"] / folder).resolve()
    f = (base / path).resolve()
    if base not in f.parents or not f.is_file():
        return False
    n = ctx["line_counts"].get(f)
    if n is None:
        n = ctx["line_counts"][f] = len(f.read_text(errors="replace").splitlines())
    return 1 <= line <= n


def _cite_ok(ctx: dict, item: dict, cite: str) -> bool:
    m = re.fullmatch(r"(\S+):(\d+)", cite)
    if m and _path_cite_ok(ctx, item, m.group(1), int(m.group(2))):
        return True
    words = collapse(cite)
    return bool(words) and any(words in collapse(ev["quote"]) for ev in item["evidence"])


def validate(writer: str, raw: str, ctx: dict) -> dict[str, dict]:
    """The writer's output as {id: answer}; raises TriageError on the first schema violation."""
    def err(i, msg):
        raise TriageError(f"writer {writer}, id {i}: {msg}")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise TriageError(f"writer {writer}: not valid JSON ({e})") from None
    if not isinstance(data, list):
        raise TriageError(f"writer {writer}: top level is not a list")
    out: dict[str, dict] = {}
    for pos, a in enumerate(data):
        if not isinstance(a, dict):
            raise TriageError(f"writer {writer}, entry {pos}: not an object")
        i = a.get("id")
        if not isinstance(i, str) or i not in ctx["id_map"]:
            raise TriageError(f"writer {writer}, entry {pos}: id {i!r} is not an item id")
        if i in out:
            err(i, "id appears more than once")
        if set(a) != set(ANSWER_FIELDS):
            err(i, f"fields {sorted(a)} are not exactly {list(ANSWER_FIELDS)}")
        cls, cite, note = a["classes"], a["cite"], a["note"]
        if not isinstance(cls, list) or not cls or not all(isinstance(c, str) for c in cls):
            err(i, "classes is not a non-empty list of strings")
        if DISAGREEMENT in cls:
            err(i, f"uses {DISAGREEMENT!r}, which no writer may set")
        bad = [c for c in cls if c not in WRITER_CLASSES]
        if bad:
            err(i, f"classes not in the registered list: {bad}")
        if len(set(cls)) != len(cls):
            err(i, f"a class is listed twice: {cls}")
        if not isinstance(note, str):
            err(i, "note is not a string")
        if not isinstance(cite, list) or len(cite) != len(cls) or not all(isinstance(c, str) for c in cite):
            err(i, "cite is not a list of strings of the same length as classes")
        item = ctx["items"][i]
        for c, ci in zip(cls, cite):
            if ci == "unstated":
                if not note.strip():
                    err(i, f"cite for {c!r} is 'unstated' but the note does not say why")
            elif not _cite_ok(ctx, item, ci):
                err(i, f"cite {ci!r} for {c!r} is neither '<path>:<line>' of the package's docs nor words of an "
                       "evidence quote")
        out[i] = {"classes": list(cls), "cite": list(cite), "note": note}
    missing = sorted(set(ctx["id_map"]) - set(out))
    if missing:
        raise TriageError(f"writer {writer}: ids missing: {missing}")
    return out


# ---------------------------------------------------------------- the rule

def reconcile_pair(c1: list[str], c2: list[str]) -> dict:
    """One frozen key. Returns {status, branch, classes | None, out_writer?, case?, detail?}."""
    o1 = [c for c in c1 if is_out(c)]
    o2 = [c for c in c2 if is_out(c)]
    if o1 or o2:
        first, reason = ("w1", o1) if o1 else ("w2", o2)
        if len(reason) > 1:
            return {"status": "unresolved", "branch": "out", "classes": None, "out_writer": first,
                    "case": "several_out_reasons",
                    "detail": f"OUT by the rule (either writer says OUT); {first}, the first writer with an OUT "
                              f"class, gives {len(reason)} OUT reasons {reason}; the entry reports one reason"}
        return {"status": "reconciled", "branch": "out", "classes": reason, "out_writer": first}
    s1, s2 = set(c1), set(c2)
    if s1 == s2:
        return {"status": "reconciled", "branch": "agree", "classes": canon(s1)}
    if len(s1) == 1 and len(s2) == 1:
        pair = frozenset(s1 | s2)
        if pair in STRICTER:
            return {"status": "reconciled", "branch": "stricter", "classes": [STRICTER[pair]]}
        return {"status": "reconciled", "branch": "unordered", "classes": [DISAGREEMENT]}
    return {"status": "unresolved", "branch": None, "classes": None, "case": "split_differs",
            "detail": f"no OUT; w1 {canon(s1)} and w2 {canon(s2)} differ and at least one is split; the entry "
                      "does not say how two different splits are matched"}


def score_control(name: str, classes: list[str]) -> bool:
    return HIT_RULES[name][1](classes)


# ---------------------------------------------------------------- build

def build(out_dir: Path = OUT_DIR, root: Path = ROOT) -> dict:
    ctx = load_context(root)
    ans, out_sha = {}, {}
    for w in WRITERS:
        p = out_dir / f"triage_out_{w}.json"
        if not p.is_file():
            raise TriageError(f"writer {w}: {p.name} not found in {out_dir.name}/")
        ans[w] = validate(w, p.read_text(), ctx)
        out_sha[p.name] = sha256(p)

    keys, unresolved, limit, limit_undet = [], [], [], []
    by_repo: dict[str, dict] = {}
    for i, m in ctx["id_map"].items():
        if "key" not in m:
            continue
        key = m["key"]
        repo = ctx["frozen"][key]["repo"]
        a1, a2 = ans["w1"][i], ans["w2"][i]
        r = reconcile_pair(a1["classes"], a2["classes"])
        agree = set(a1["classes"]) == set(a2["classes"])
        rec = {"key": key, "repo": repo, "id": i, "status": r["status"], "branch": r["branch"],
               "classes": r["classes"], "agree": agree,
               "w1": a1, "w2": a2, "stated_order": ctx["items"][i]["stated_order"]}
        if "out_writer" in r:
            rec["out_writer"] = r["out_writer"]
        if r["status"] == "unresolved":
            rec["case"], rec["detail"] = r["case"], r["detail"]
            unresolved.append({"key": key, "id": i, "case": r["case"], "detail": r["detail"],
                               "w1_classes": a1["classes"], "w2_classes": a2["classes"]})
        elif "IMEX order" in r["classes"]:
            so = rec["stated_order"]
            if so is None:
                limit_undet.append(key)
            elif so > LIMIT_ORDER:
                limit.append(key)
        keys.append(rec)
        b = by_repo.setdefault(repo, {"n": 0, "agree": 0})
        b["n"] += 1
        b["agree"] += agree
    keys.sort(key=lambda r: key_sort(r["key"]))
    unresolved.sort(key=lambda r: key_sort(r["key"]))
    limit.sort(key=key_sort)
    limit_undet.sort(key=key_sort)

    rec_keys = [r for r in keys if r["status"] == "reconciled"]
    out_keys = [r for r in rec_keys if any(is_out(c) for c in r["classes"])]
    in_keys = [r for r in rec_keys if not any(is_out(c) for c in r["classes"])]
    by_class_keys = {c: sum(c in r["classes"] for r in rec_keys) for c in CLASSES}
    branch_counts = {b: sum(r["branch"] == b for r in rec_keys) for b in ("out", "agree", "stricter", "unordered")}

    controls = []
    for c in sorted(ctx["controls"], key=lambda c: c["id"]):
        row = {"id": c["id"], "name": c["name"], "expected_classes": c["expected_classes"], "hit_rule": c["hit_rule"]}
        for w in WRITERS:
            cls = ans[w][c["id"]]["classes"]
            row[w] = {"classes": cls, "hit": score_control(c["name"], cls)}
        controls.append(row)

    return {
        "what": "IMEX stage 2 triage, reconciled by benchmark/imex_s2/reconcile_triage.py (rules in its docstring)",
        "entry": ENTRY, "addendum": ADDENDUM,
        "inputs": {**dict(sorted(out_sha.items())), **{Path(k).name: v for k, v in PINNED.items()},
                   "ID_MAP.json": sha256(root / "benchmark/imex_s2/triage/ID_MAP.json")},
        "counts": {
            "keys": len(keys), "reconciled": len(rec_keys), "unresolved": len(unresolved),
            "out_keys": len(out_keys), "in_scope_keys": len(in_keys),
            "in_scope_claims": sum(len(r["classes"]) for r in in_keys),
            "by_branch": branch_counts, "keys_with_class": by_class_keys,
        },
        "agreement": {
            "definition": "a key agrees when both writers give the same class set (order ignored); "
                          "on the 74 stage 2 keys only, controls excluded",
            "pooled": {"k": sum(r["agree"] for r in keys), "n": len(keys)},
            "by_repo": {k: by_repo[k] for k in sorted(by_repo)},
        },
        "limit": {
            "definition": f"reconciled IMEX order claims whose item stated_order is above {LIMIT_ORDER}: LIMIT, "
                          "counted on their own line, never graded",
            "keys": limit, "count": len(limit),
            "undetermined": limit_undet,
            "undetermined_definition": "reconciled IMEX order claims whose item stated_order is null: the entry "
                                       "does not fix their order",
        },
        "unresolved": unresolved,
        "controls": controls,
        "keys": keys,
    }


def _fmt_classes(cs) -> str:
    return "; ".join(cs) if cs else "-"


def render_md(res: dict) -> str:
    c, ag, lim = res["counts"], res["agreement"], res["limit"]
    L = ["# IMEX stage 2 triage, reconciled", "",
         f"Built by benchmark/imex_s2/reconcile_triage.py from the two blind writers' outputs, by the rule of "
         f"{res['entry']} step (c) and {res['addendum']} (e). Same model, same brief: blind but not independent; "
         "the agreement count is a consistency measure, not inter-rater reliability.", "",
         "## Inputs (sha256)", ""]
    L += [f"- {k}: {v}" for k, v in res["inputs"].items()]
    L += ["", "## Counts (74 keys; controls excluded)", "",
          f"- reconciled {c['reconciled']} of {c['keys']}; unresolved {c['unresolved']}",
          f"- OUT {c['out_keys']} keys; in scope {c['in_scope_keys']} keys, {c['in_scope_claims']} claims",
          "- by branch: " + ", ".join(f"{k} {v}" for k, v in c["by_branch"].items()),
          "- keys with class: " + ", ".join(f"{k} {v}" for k, v in c["keys_with_class"].items() if v), "",
          "## Agreement", "", f"Definition: {ag['definition']}.", "",
          f"Pooled: {ag['pooled']['k']} of {ag['pooled']['n']}.", "",
          "| repository | agree | n |", "|---|---|---|"]
    L += [f"| {r} | {v['agree']} | {v['n']} |" for r, v in ag["by_repo"].items()]
    L += ["", "## LIMIT", "", f"Definition: {lim['definition']}.", "",
          f"LIMIT (IMEX order > {LIMIT_ORDER}): {lim['count']} keys" + (f": {', '.join(lim['keys'])}" if lim["keys"]
                                                                       else ""),
          f"IMEX order with no stated order (LIMIT not fixed by the entry): {len(lim['undetermined'])} keys"
          + (f": {', '.join(lim['undetermined'])}" if lim["undetermined"] else ""),
          "", "## Unresolved (no verdict; the entry does not decide these)", ""]
    if res["unresolved"]:
        L += [f"- {u['key']} ({u['id']}), {u['case']}: {u['detail']}" for u in res["unresolved"]]
    else:
        L.append("None.")
    L += ["", "## Controls (scored per writer by the key's hit_rule; never in the 74)", "",
          "| id | control | expected | w1 classes | w1 | w2 classes | w2 |", "|---|---|---|---|---|---|---|"]
    for k in res["controls"]:
        L.append(f"| {k['id']} | {k['name']} | {_fmt_classes(k['expected_classes'])} | "
                 f"{_fmt_classes(k['w1']['classes'])} | {'hit' if k['w1']['hit'] else 'miss'} | "
                 f"{_fmt_classes(k['w2']['classes'])} | {'hit' if k['w2']['hit'] else 'miss'} |")
    L += ["", "## Keys", "", "| key | id | w1 | w2 | branch | reconciled | stated order |",
          "|---|---|---|---|---|---|---|"]
    for r in res["keys"]:
        rec = _fmt_classes(r["classes"]) if r["status"] == "reconciled" else f"UNRESOLVED ({r['case']})"
        so = "-" if r["stated_order"] is None else r["stated_order"]
        L.append(f"| {r['key']} | {r['id']} | {_fmt_classes(r['w1']['classes'])} | "
                 f"{_fmt_classes(r['w2']['classes'])} | {r['branch'] or '-'} | {rec} | {so} |")
    return "\n".join(L) + "\n"


def dump_json(res: dict) -> str:
    return json.dumps(res, indent=1, ensure_ascii=False) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="write RECONCILED.json and RECONCILED.md")
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR, help="folder of the two writer outputs")
    a = ap.parse_args(argv)
    try:
        res = build(a.out_dir)
    except TriageError as e:
        print(f"reconcile_triage: {e}", file=sys.stderr)
        return 1
    md = render_md(res)
    if a.write:
        (a.out_dir / "RECONCILED.json").write_text(dump_json(res))
        (a.out_dir / "RECONCILED.md").write_text(md)
    else:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
