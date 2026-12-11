"""Paper 2 cross-family reader, STEP 3-5 record (STEP 3 entry 20261211T160247Z-p2-cross-family-reader-step3-runs.md).

Reads the four eval sessions' outputs as committed by the office (`out/set<N>/readings.json` with their manifests),
types every layer-A reading with the frozen layer B of STEP 0 (and the secondary one, in its own rows), runs the
measures of `measures.py` unchanged, and writes

  out/REPORT_STEP5.md                     the full STEP 5 report (no interpretation, no total across sets)
  typed/set<N>.<typing>.json              STEP 4: the valid cross-family items of set N as `measures.load_output`
                                          assembles them, typed by the frozen layer B ("primary", 52ebb6cf...) or
                                          the secondary one ("secondary", 221fc121...)

Nothing here decides "lower" or "agrees": the report prints the counts, the Wilson intervals and whether two
intervals overlap, which is the input STEP 0's rule reads; the predictions are not compared here (that is the result
entry, after the team's C2 check).

    uv run python -I benchmark/crossfamily/report_step5.py            # writes the files
    uv run python -I benchmark/crossfamily/report_step5.py --check    # exit 1 if any file differs
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measures as M  # noqa: E402
import staging as S  # noqa: E402

REPORT = S.HERE / "out" / "REPORT_STEP5.md"
TYPED = S.HERE / "typed"
TYPINGS = (("primary", False), ("secondary", True))

NAMES = {"set1_A1": "set 1 A1 (primary)", "set1_A2": "set 1 A2 (second reader)",
         "set2_A1": "set 2 A1 (primary)", "set2_A2": "set 2 A2 (second reader)",
         "set3_A1": "set 3 A1 (paper's primary)", "set3_A2": "set 3 A2 (second reader)",
         "v3_r1": "set 3 re-read r1", "v3_r2": "set 3 re-read r2",
         "v4_r1": "set 4 r1 (primary)", "v4_r2": "set 4 r2 (second reader)"}
REF_FILE = {**{f"set{s}_A1": M.PRIMARY_V1[s] for s in ("1", "2", "3")},
            **{f"set{s}_A2": M.SECOND_V1[s] for s in ("1", "2", "3")}, **M.LAYER_A}
WITHIN_PAIRS = (("1", "set1_A1", "set1_A2"), ("2", "set2_A1", "set2_A2"), ("3", "set3_A1", "set3_A2"),
                ("3", "v3_r1", "v3_r2"), ("3", "set3_A1", "v3_r1"), ("4", "v4_r1", "v4_r2"))


def _dump(obj) -> str:
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def loaded() -> dict[str, dict]:
    return {s: M.load_output(s) for s in S.EVAL_SETS}


def typed_files(L: dict) -> dict[Path, str]:
    """STEP 4: path -> text of every typed cross-family file."""
    return {TYPED / f"set{s}.{name}.json": _dump(M.typed(L[s]["readings"], sec))
            for s in S.EVAL_SETS for name, sec in TYPINGS}


def overlap(a: tuple, b: tuple) -> bool | None:
    if None in a or None in b:
        return None
    return max(a[0], b[0]) <= min(a[1], b[1])


def _iv(w: tuple) -> str:
    return f"{w[0]}-{w[1]}"


def _table(t: dict, row: str, col: str) -> list[str]:
    out = [f"| {row} \\ {col} | " + " | ".join(M.OUTCOMES) + " |", "|---|---|---|---|"]
    for x in M.OUTCOMES:
        out.append(f"| {x} | " + " | ".join(str(t[x][y]) for y in M.OUTCOMES) + " |")
    return out


def _ids(xs: list[str]) -> str:
    return ", ".join(f"`{i}`" for i in xs) if xs else "(none)"


def session_block(L: dict) -> list[str]:
    out = ["## STEP 3: the sessions", "",
           "One session per set; no re-run (no set failed mechanically). Per set: the office's manifest, "
           "`measures.manifest_errors`, `measures.session_check` (VOID rule for sets 3-4) and `measures.load_output`.",
           "", "| set | worker | output sha256 (= manifest output_sha256) | codex_model | effort | codex_version | "
           "brief sha256 | prompt sha256 | staged / started / ended (UTC) | repo_main | tool calls (outside paths) |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in S.EVAL_SETS:
        rel = S.save_as(s)
        m = json.loads(S.read_text(rel + ".clean.json"))
        out.append(f"| {s} | {m['worker']} | `{S.file_sha(rel)}` ({'equal' if m['output_sha256'] == S.file_sha(rel) else 'DIFFERS'}) "
                   f"| {m['codex_model']} | {m['effort']} | {m['codex_version']} | `{m['brief_sha256']}` | "
                   f"`{m['prompt_sha256']}` | {m['staged_at']} / {m['started']} / {m['ended']} | `{m['repo_main']}` "
                   f"| {m['tool_calls']} ({m['tool_calls_naming_outside_paths']}) |")
    out += ["", "| set | manifest_errors | void | usable | output used | rerun | parse error | valid | invalid | "
            "missing | duplicate | extra | validate_file errors | kept, not measured (void/, limit/) |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in S.EVAL_SETS:
        o, c = L[s], L[s]["sessions"][0]
        k = o["counts"]
        out.append(f"| {s} | {c['manifest_errors']} | {c['void']} | {c['usable']} | `{o['path']}` | {o['rerun']} | "
                   f"{o['parse_error']} | {k['valid']} | {k['invalid']} | {k['missing']} | {len(o['duplicate'])} | "
                   f"{len(o['extra'])} | {o['file_errors']} | {o['kept_not_measured']} |")
    out.append("")
    for s in S.EVAL_SETS:
        o = L[s]
        if o["invalid"]:
            out.append(f"Set {s} invalid items, the validator's errors in full:")
            for i, v in o["invalid"].items():
                out.append(f"- `{i}`: {v['errors']}")
            out.append("")
    out += ["The reader's own `about.gaps`, as written (reported, not used):", ""]
    for s in S.EVAL_SETS:
        obj = json.loads(S.read_text(S.save_as(s)))
        gaps = (obj.get("about") or {}).get("gaps") or []
        out.append(f"- set {s}: {len(gaps)} gaps")
        out += [f"  - {g}" for g in gaps]
    out.append("")
    return out


def session_rows_block(rows: list[dict]) -> list[str]:
    out = ["## Session rows and exposed ids (own row, not measured)", ""]
    for r in rows:
        if r["kind"] != "session":
            continue
        out.append(f"- set {r['set']} [pinned: {str(r['pinned']).lower()}; {r['label']}]: items {r['items']}, "
                   f"exposed {r['exposed']}, status {r['status']}, cross-family outcomes (exposed left out) "
                   f"{r['outcomes']}")
        if r["exposed_row"]:
            out.append(f"  - exposed ids, cross-family outcome (primary typing): "
                       + "; ".join(f"`{i}` {o}" for i, o in r["exposed_row"].items()))
    out.append(f"\n    measured difference: {M.CAVEAT}\n")
    return out


def comparison_block(r: dict) -> list[str]:
    a, k = r["agreement"], r["kinds"]
    vs = NAMES[r["vs"]]
    out = [f"### set {r['set']} vs {vs}, typing {r['typing']}", "",
           f"pinned: {str(r['pinned']).lower()}. Label: {r['label']}", "",
           f"- (a) same outcome {a['same']}/{a['n']} (Wilson 95% {_iv(a['wilson95'])}); same stated-or-not "
           f"{a['same_stated_or_not']}/{a['n']}; left out (not in both): {a['left_out']}", ""]
    out += _table(a["table"], "cross-family", vs)
    out += ["", f"- (b) same set of kinds where both state: {k['same']}/{k['n']}; differ: {_ids(k['differ'])}",
            f"- (c) cross-family in full, {vs} none: {len(r['c_in_full_primary_none'])}: "
            f"{_ids(r['c_in_full_primary_none'])}",
            f"- (c') cross-family in part, {vs} none: {len(r['c2_in_part_primary_none'])}: "
            f"{_ids(r['c2_in_part_primary_none'])}",
            f"- (d) both none: {len(r['d_both_none'])}: {_ids(r['d_both_none'])}"]
    if "d_all_three_none" in r:
        out.append(f"- (d) cross-family, r1 and r2 all none: {len(r['d_all_three_none'])}")
    if r["exposed_row"]:
        out.append(f"- exposed ids (own row, not measured), {vs}'s outcome: "
                   + "; ".join(f"`{i}` {o}" for i, o in r["exposed_row"].items()))
    out += ["", f"    measured difference: {r['caveat']}", ""]
    return out


def within_block(L: dict, secondary: bool) -> list[str]:
    """STEP 0 (a): the within-family rate for a set is the second reader vs the primary on the same ids; the
    cross-family rate is computed on those same ids too. Printed with both Wilson intervals and whether they overlap
    (the input of STEP 0's rule); no word about which is lower."""
    ids, ex = S.set_ids(), set(S.exposed())
    R = M.reference_readers(secondary)
    out = []
    for s, a, b in WITHIN_PAIRS:
        xo = M.outcomes_layer_a(L[s]["readings"], L[s]["status"], secondary)
        on = [i for i in ids[s] if i not in ex and i in R[a][0] and i in R[b][0]]
        w = M.agreement(R[a][0], R[b][0], on)
        out.append(f"- set {s}, ids where {NAMES[a]} and {NAMES[b]} both read ({len(on)} ids, exposed left out): "
                   f"within-family {NAMES[a]} vs {NAMES[b]} same outcome {w['same']}/{w['n']} "
                   f"(Wilson 95% {_iv(w['wilson95'])})")
        for ref in (a, b):
            c = M.agreement(xo, R[ref][0], on)
            label = "; ".join(lab for s2, r2, _, lab in M.comparisons() if (s2, r2) == (s, ref))
            if secondary:
                label = f"{M.SECONDARY_LABEL}; {label}"
            pin = M.pinned(s, ref) and not secondary
            out.append(f"  - cross-family vs {NAMES[ref]} on these ids [pinned: {str(pin).lower()}; {label}]: "
                       f"same outcome {c['same']}/{c['n']} (Wilson 95% {_iv(c['wilson95'])}); left out "
                       f"{c['left_out']}; Wilson intervals overlap the within-family one: {overlap(c['wilson95'], w['wilson95'])}")
    out += ["", f"    measured difference: {M.CAVEAT}", ""]
    return out


def candidates_block(L: dict, rows: list[dict]) -> list[str]:
    """Every (c) and (c') id of every comparison row, once each, with the rows that list it, its sentence (and the
    rest of its view row), the cross-family reading and every compared reader's reading side by side."""
    ids = S.set_ids()
    views = {s: {i: json.loads(line) for i, line in S.view_lines(S.SETS[s]["view"]).items()} for s in S.EVAL_SETS}
    out = ["## Candidates for the team check (C2)", "",
           "Each id once, with every row that lists it. (c): cross-family in full, that row's reader none; (c'): "
           "cross-family in part, that row's reader none; the (c') ids are a separate table and are never added to "
           "(c). Verdicts are the team's (C2), not this report's.", ""]
    lists = {}
    for key, title in (("c_in_full_primary_none", "(c)"), ("c2_in_part_primary_none", "(c')")):
        where: dict[tuple, list[str]] = {}
        for r in rows:
            if r["kind"] != "comparison":
                continue
            for i in r[key]:
                where.setdefault((r["set"], i), []).append(
                    f"vs {NAMES[r['vs']]} ({r['typing']}; pinned {str(r['pinned']).lower()})")
        lists[title] = where
        out += [f"### {title} ids: {len(where)} distinct", "", "| set | id | rows that list it |", "|---|---|---|"]
        for (s, i), w in sorted(where.items(), key=lambda kv: (kv[0][0], ids[kv[0][0]].index(kv[0][1]))):
            out.append(f"| {s} | `{i}` | {'; '.join(w)} |")
        out.append("")
        out.append("Count per row: " + "; ".join(
            f"set {r['set']} vs {NAMES[r['vs']]} ({r['typing']}): {len(r[key])}" for r in rows
            if r["kind"] == "comparison"))
        out.append("")
    R = {name: M.reference_readers(sec) for name, sec in TYPINGS}
    raw = {ref: {e["id"]: e for e in json.loads(S.read_text(rel))["items"]} for ref, rel in REF_FILE.items()}
    refs_of = {s: [ref for s2, ref, _, _ in M.comparisons() if s2 == s] for s in S.EVAL_SETS}
    out += ["### The candidates side by side", ""]
    every = sorted(set(lists["(c)"]) | set(lists["(c')"]), key=lambda k: (k[0], ids[k[0]].index(k[1])))
    for s, i in every:
        tags = [t for t in ("(c)", "(c')") if (s, i) in lists[t]]
        v = views[s][i]
        out += [f"#### set {s} `{i}` {' '.join(tags)}", "", f"Sentence: {v['sentence']}", "",
                f"Location: {v.get('location')}", "", f"Scheme field: {v.get('scheme')}", "",
                f"Hypotheses field: {v.get('hypotheses')}", ""]
        xo = {name: M.outcomes_layer_a(L[s]["readings"], L[s]["status"], sec).get(i) for name, sec in TYPINGS}
        xk = {name: sorted(M.kinds_layer_a(next(e for e in M.typed(L[s]["readings"], sec)["items"] if e["id"] == i)))
              for name, sec in TYPINGS}
        out += [f"Cross-family reader: outcome primary typing {xo['primary']}, secondary {xo['secondary']}; kinds "
                f"primary {xk['primary']}, secondary {xk['secondary']}. As written:", "", "```json",
                _dump(L[s]["status"][i] == "valid" and next(e for e in L[s]["readings"]["items"] if e["id"] == i)
                      ).rstrip("\n"), "```", ""]
        for ref in refs_of[s]:
            if i not in raw[ref]:
                out += [f"{NAMES[ref]}: did not read this id.", ""]
                continue
            o = {name: R[name][ref][0].get(i) for name, _ in TYPINGS}
            k = {name: sorted(R[name][ref][1].get(i, ())) for name, _ in TYPINGS}
            out += [f"{NAMES[ref]} (`{REF_FILE[ref]}`): outcome primary typing {o['primary']}, secondary "
                    f"{o['secondary']}; kinds primary {k['primary']}, secondary {k['secondary']}. As written:", "",
                    "```json", _dump(raw[ref][i]).rstrip("\n"), "```", ""]
    out += [f"    measured difference: {M.CAVEAT}", ""]
    return out


def report(L: dict | None = None) -> str:
    L = L or loaded()
    rows = M.cross_report({s: (L[s]["readings"], L[s]["status"]) for s in S.EVAL_SETS})
    head = [
        "# Paper 2 cross-family reader: STEP 3-5 report", "",
        "Generated by `benchmark/crossfamily/report_step5.py` (do not edit; `--check` reproduces it). Entries: STEP 0 "
        "`benchmark/prereg/20261211T110633Z-p2-cross-family-reader-step0.md`, STEP 1 "
        "`20261211T144559Z-p2-cross-family-reader-step1-pilot.md`, STEP 3 `20261211T160247Z-p2-cross-family-reader-"
        "step3-runs.md`.", "",
        f"Every block: measured difference \"{M.CAVEAT}\", never the family alone. Agreement is not correctness. "
        "No specialist read any sentence or checked any reading. Two model families are not independent readers: "
        "same policy, brief and items, trained on overlapping text, and on sets 1-3 the primary read in another "
        "format. In full on layer A is an upper bound. Correctness exists only through the team check of C2. "
        "Only rows marked `pinned: true` may appear in a headline; sets 3 and 4 are side by side, never summed; "
        "unpinned rows are never pooled. No number here is a total across sets. The predictions (STEP 2) are not "
        "compared here.", "",
        "Inputs: outputs and manifests as committed by the office (sha256 below); outcome rule "
        f"`{S.SCORE}` {S.PINS[S.SCORE]}; primary typing `{S.LAYER_B}`; secondary typing `{S.LAYER_B_SECONDARY}`; "
        f"`benchmark/crossfamily/measures.py` {S.file_sha('benchmark/crossfamily/measures.py')}.", ""]
    body = session_block(L) + session_rows_block(rows)
    for name, sec in TYPINGS:
        body += [f"## STEP 5 comparison rows, {name} typing", ""]
        if sec:
            body += [f"Every row here: {M.SECONDARY_LABEL}; pinned false.", ""]
        for r in rows:
            if r["kind"] == "comparison" and r["typing"] == name:
                body += comparison_block(r)
        body += [f"### (a) on the within-family pair's ids, {name} typing", ""] + within_block(L, sec)
    body += candidates_block(L, rows)
    body += ["## measures.report_text, verbatim", "", "```", M.report_text(rows).rstrip("\n"), "```", ""]
    return "\n".join(head + body)


def outputs() -> dict[Path, str]:
    L = loaded()
    return {REPORT: report(L), **typed_files(L)}


def main(argv: list[str]) -> int:
    files = outputs()
    if "--check" in argv:
        bad = [p for p, t in files.items() if not p.is_file() or p.read_text(encoding="utf-8") != t]
        for p in bad:
            print(f"{p.relative_to(S.ROOT)} differs")
        return 1 if bad else 0
    for p, t in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(t, encoding="utf-8")
        print(p.relative_to(S.ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
