"""Round 5 stage A slot table under three readings (ARTIFACT_PREREG.md s15 AUDIT PRIMARY CORRECTED).

Builds SLOTS.json and SLOTS.md from committed files only, so it can be re-run at the end of stage A:
- REPOS.md: the repositories (second column of the table).
- audit_primary/SESSIONS.json: every round-5 writer session (repo, slot, orig|rerun, started, where it sits, and the
  PRIMARY verdict of the corrected office audit).
- audit_secondary/SUMMARY.json: SECONDARY verdicts of access_audit.py as pinned.
- out/*/*/claims.json.clean.json, out_void/INDEX.json, out_pending/INDEX.json and out_pending/<dir>/audit.txt: what
  happened during stage A (AS-RUN).

Readings per repository and writer slot (sessions in start order: the original, then its reruns):
- PRIMARY: the earliest session whose PRIMARY verdict is PASS fills the slot, else the slot is void.
- AS-RUN: the session merged into out/ fills the slot. For sessions not merged yet (out_pending/), the flag stored in
  their audit.txt at session end stands in (old format: any call naming a path outside /work; new format: outside
  /work or network > 0); the earliest unflagged one fills the slot, marked not merged. Without a filler the slot is
  void if a rerun was run, else 'flagged, no rerun'.
- SECONDARY: the earliest session whose SECONDARY verdict is PASS fills the slot, else void; if no session passes and
  one has no SECONDARY verdict yet, 'no verdict'.
A slot with no session at all is 'pending' under every reading. A repository with both slots void is 'stage A void'.

Every reading of every slot carries `source` (out | out_void | out_pending: where the filling session's output sits),
`path` (its claims.json, relative to the root, '/'-separated) and `sha256` (of that file); all three are null when
the slot is not filled. Nothing is moved: where an output sits records which audit voided what.

CLI: slots.py [--root benchmark/claims_r5]   (writes <root>/SLOTS.json and <root>/SLOTS.md)
"""
import argparse
import glob
import hashlib
import json
import os
import re
import sys

SLOTS = ("w1", "w2")
READINGS = ("PRIMARY", "AS-RUN", "SECONDARY")
SOURCES = ("out", "out_void", "out_pending")
OLD_FLAG = re.compile(r"^Clean-room audit for \S+: \d+ tool calls, (\d+) naming a path outside /work\.")
NEW_FLAG = re.compile(r"^Clean-room audit for \S+: \d+ tool calls; (\d+) touch a path outside /work, (\d+) use the network")


def file_sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _load(path):
    with open(path) as f:
        return json.load(f)


def read_repos(root):
    repos = []
    with open(os.path.join(root, "REPOS.md")) as f:
        for line in f:
            m = re.match(r"^\| *\d+ *\| *([^|/ ]+/[^| ]+) *\|", line)
            if m:
                repos.append(m.group(1))
    return repos


def stored_flag(text):
    """True if the audit text stored at session end flagged the session (either instrument format)."""
    first = text.split("\n", 1)[0]
    m = NEW_FLAG.match(first)
    if m:
        return int(m.group(1)) > 0 or int(m.group(2)) > 0
    m = OLD_FLAG.match(first)
    if m:
        return int(m.group(1)) > 0
    raise ValueError("unrecognised audit first line: " + first[:120])


def load_sessions(root):
    sessions = _load(os.path.join(root, "audit_primary", "SESSIONS.json"))["sessions"]
    sec_path = os.path.join(root, "audit_secondary", "SUMMARY.json")
    sec = _load(sec_path)["sessions"] if os.path.exists(sec_path) else {}
    kept = {}
    for p in glob.glob(os.path.join(root, "out", "*", "*", "claims.json.clean.json")):
        parts = p.split(os.sep)
        kept[_load(p)["worker"]] = (parts[-3].replace("__", "/", 1), parts[-2])
    void_p = os.path.join(root, "out_void", "INDEX.json")
    void = {s["id"]: s for s in _load(void_p)["sessions"]} if os.path.exists(void_p) else {}
    pend_p = os.path.join(root, "out_pending", "INDEX.json")
    pend = {s["id"]: s for s in _load(pend_p)["sessions"]} if os.path.exists(pend_p) else {}
    out = []
    for s in sessions:
        sid = s["id"]
        where = [w for w, hit in (("out", sid in kept), ("out_void", sid in void), ("out_pending", sid in pend)) if hit]
        if len(where) != 1:
            raise ValueError(f"{sid}: found in {where or 'none'} of out/, out_void/, out_pending/")
        where = where[0]
        if where != s["where"]:
            raise ValueError(f"{sid}: SESSIONS.json says {s['where']}, files say {where}")
        if where == "out" and kept[sid] != (s["repo"], s["slot"]):
            raise ValueError(f"{sid}: out/ location {kept[sid]} != {(s['repo'], s['slot'])}")
        if where == "out_pending":
            with open(os.path.join(root, "out_pending", pend[sid]["dir"], "audit.txt")) as f:
                as_run = "flagged" if stored_flag(f.read()) else "kept"
        else:
            as_run = "kept" if where == "out" else "void"
        if where == "out":
            rel = "/".join(("out", s["repo"].replace("/", "__", 1), s["slot"], "claims.json"))
        else:
            rel = "/".join((where, (void if where == "out_void" else pend)[sid]["dir"], "claims.json"))
        out.append({"id": sid, "repo": s["repo"], "slot": s["slot"], "kind": s["kind"], "started": s["started"],
                    "where": where, "as_run": as_run, "primary": s["verdict"],
                    "secondary": sec.get(sid, {}).get("verdict"), "path": rel,
                    "sha256": file_sha256(os.path.join(root, *rel.split("/")))})
    return out


NO_FILE = {"source": None, "path": None, "sha256": None}


def _fill(ss, ok, none_state):
    for s in ss:
        if ok(s):
            return {"state": "filled", "id": s["id"], "kind": s["kind"],
                    "source": s["where"], "path": s["path"], "sha256": s["sha256"]}
    return {"state": none_state(ss), "id": None, "kind": None, **NO_FILE}


def slot_readings(ss):
    """ss: the sessions of one repository slot."""
    ss = sorted(ss, key=lambda s: (s["started"], s["id"]))
    if not ss:
        return {r: {"state": "pending", "id": None, "kind": None, **NO_FILE} for r in READINGS}
    prim = _fill(ss, lambda s: s["primary"] == "PASS", lambda _: "void")
    asrun = _fill(ss, lambda s: s["as_run"] == "kept",
                  lambda xs: "void" if any(x["kind"] == "rerun" for x in xs) else "flagged, no rerun")
    if asrun["id"]:
        asrun["merged"] = next(s for s in ss if s["id"] == asrun["id"])["where"] == "out"
    sec = _fill(ss, lambda s: s["secondary"] == "PASS",
                lambda xs: "no verdict" if any(x["secondary"] is None for x in xs) else "void")
    return {"PRIMARY": prim, "AS-RUN": asrun, "SECONDARY": sec}


def _key(r):
    return r["id"] or r["state"]


def repo_status(slot_rs):
    filled = sum(r["state"] == "filled" for r in slot_rs)
    states = [r["state"] for r in slot_rs]
    if all(s == "void" for s in states):
        return "stage A void"
    if all(s == "pending" for s in states):
        return "pending"
    return f"{filled} of 2 slots filled"


def build(root):
    repos = read_repos(root)
    sessions = load_sessions(root)
    unknown = sorted({s["repo"] for s in sessions} - set(repos))
    if unknown:
        raise ValueError(f"sessions for repositories not in REPOS.md: {unknown}")
    table = []
    for repo in repos:
        row = {"repo": repo, "slots": {}}
        for slot in SLOTS:
            ss = [s for s in sessions if s["repo"] == repo and s["slot"] == slot]
            rd = slot_readings(ss)
            keys = {r: _key(rd[r]) for r in READINGS}
            row["slots"][slot] = {
                "sessions": [{k: s[k] for k in ("id", "kind", "where", "primary", "as_run", "secondary")}
                             for s in sorted(ss, key=lambda s: (s["started"], s["id"]))],
                "readings": rd,
                "differ": len(set(keys.values())) > 1,
                "differ_from_primary": [r for r in READINGS[1:] if keys[r] != keys["PRIMARY"]],
            }
        row["status"] = {r: repo_status([row["slots"][s]["readings"][r] for s in SLOTS]) for r in READINGS}
        row["status_differ"] = len(set(row["status"].values())) > 1
        table.append(row)
    prim = [r["slots"][s]["readings"]["PRIMARY"] for r in table for s in SLOTS]
    by_source = {src: sum(p["source"] == src for p in prim) for src in SOURCES}
    by_source.update({st: sum(p["state"] == st for p in prim) for st in ("void", "pending")})
    return {"readings": list(READINGS), "n_sessions": len(sessions), "repos": table, "primary_by_source": by_source,
            "n_slots_differ": sum(r["slots"][s]["differ"] for r in table for s in SLOTS),
            "n_repos_status_differ": sum(r["status_differ"] for r in table)}


def _cell(r):
    if r["state"] != "filled":
        return r["state"]
    extra = "" if r.get("merged", True) else ", not merged"
    return f"{r['id']} ({r['kind']}{extra})"


def render_md(d):
    L = ["# Round 5 stage A: writer slots under three readings", "",
         "Generated by `benchmark/claims_r5/slots.py` from committed files only (do not edit by hand). PRIMARY is the "
         "corrected office audit (ARTIFACT_PREREG.md s15 AUDIT PRIMARY CORRECTED; texts in `audit_primary/`): the earliest "
         "passing session fills a slot. AS-RUN is what stage A did with the old flag (out/ kept, out_void/ voided; for "
         "sessions not merged yet, the flag stored at session end). SECONDARY is `access_audit.py` as pinned (`audit_secondary/`). "
         "Predictions, rates and STOP checks are judged on PRIMARY; the other two are reported beside it.", "",
         f"Sessions: {d['n_sessions']}. Slots where the readings differ: {d['n_slots_differ']}. Repositories whose "
         f"status differs: {d['n_repos_status_differ']}.", "",
         "PRIMARY slots by source: " + ", ".join(f"{k} {d['primary_by_source'][k]}" for k in SOURCES)
         + f" (not filled: void {d['primary_by_source']['void']}, pending {d['primary_by_source']['pending']}). "
         "Stage B reads each PRIMARY slot's claims file in place, where SLOTS.json names it (`source`, `path`, "
         "`sha256`), through `slot_inputs.py`.", "",
         "## Per slot", "",
         "| repository | slot | sessions (start order: PRIMARY / AS-RUN / SECONDARY) | PRIMARY | source | AS-RUN | SECONDARY | differ |",
         "|---|---|---|---|---|---|---|---|"]
    for row in d["repos"]:
        for slot in SLOTS:
            c = row["slots"][slot]
            ss = ", ".join(f"{s['id']} {s['kind']} {s['primary']}/{s['as_run']}/{s['secondary'] or '-'}"
                           for s in c["sessions"]) or "-"
            rd = c["readings"]
            diff = ("yes: " + ", ".join(c["differ_from_primary"])) if c["differ"] else ""
            L.append(f"| {row['repo']} | {slot} | {ss} | {_cell(rd['PRIMARY'])} | "
                     f"{rd['PRIMARY']['source'] or '-'} | {_cell(rd['AS-RUN'])} | "
                     f"{_cell(rd['SECONDARY'])} | {diff} |")
    L += ["", "## Per repository", "", "| repository | PRIMARY | AS-RUN | SECONDARY | differ |", "|---|---|---|---|---|"]
    for row in d["repos"]:
        st = row["status"]
        L.append(f"| {row['repo']} | {st['PRIMARY']} | {st['AS-RUN']} | {st['SECONDARY']} | "
                 f"{'yes' if row['status_differ'] else ''} |")
    L += ["", "AS-RUN cell values: 'kept' = merged into out/ or (not merged) unflagged at session end; 'flagged' = "
          "flagged at session end, not merged; 'void' = in out_void/. 'flagged, no rerun': the original was flagged and no rerun has been run.", ""]
    return "\n".join(L)


def write(root):
    d = build(root)
    with open(os.path.join(root, "SLOTS.json"), "w") as f:
        json.dump(d, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(os.path.join(root, "SLOTS.md"), "w") as f:
        f.write(render_md(d))
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=os.path.dirname(os.path.abspath(__file__)))
    a = ap.parse_args(argv)
    d = write(a.root)
    print(f"sessions={d['n_sessions']} slots_differ={d['n_slots_differ']} repos_status_differ={d['n_repos_status_differ']} "
          f"primary_by_source={json.dumps(d['primary_by_source'], sort_keys=True)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
