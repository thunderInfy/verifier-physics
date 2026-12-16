"""Build the referee brief and the referee bundles of P2 arm S (PREREG-S section 10), or refuse.

Usage:
  uv run python research/next-paper/seeded-referee/harness/referee_bundles.py --prompt --out <file>
  uv run python research/next-paper/seeded-referee/harness/referee_bundles.py --bundle
      --run research/next-paper/seeded-referee/runs/<run> --stage <writer run>=<its staged folder> [...]
      --out /tmp/rb/<neutral name> [--arm-s]

The bundle briefs are made from the seeded-referee study's brief, `seeded-referee/referee-prompt.md` (sha256
SEEDED_PROMPT_SHA256, the one its PREREG section 11 fixes; refused otherwise). `--arm-s` makes them from arm S's brief
instead (below), only to re-run arm S's own records.

--prompt writes <file> (never under the frozen fresh-writer/ tree, whose `referee-prompt.md` --bundle checks the
brief against, read only): arm 10.ii's `prompt.md` (sha256 checked: PROMPT_SHA256) with section
10's diff applied (DIFF: one line added after line 7, naming common/functions.md (revision 9, A''); lines 11-13 and
18-23; nothing else), after checking that the input's match rule is
`build_10ii.MATCH_RULE`, whose sha256 is section 10's (MATCH_RULE_SHA256; the sha of the rule's one-line text, as
10.ii's key.json `design.match_rule_sha256`), and that the output's match-rule paragraph is byte-identical to the
input's. Prints the output's sha256.

--bundle reads each writer run of <run>/writer/<name>/ (stage-manifest.json, statements.json, equiv.json; see
SCORING.md) and its staged folder (the stager's --out: common/, tasks.md, schema.md; the spec bytes and task line of
every id are checked against the manifest's input sha, the library and excerpts against the stager's plan, and
common/functions.md, when the stage holds it, against the stager's plan too: stage_writer.functions_md()). Every
unit (one stage-manifest id: one writer input, PREREG-S section 3) that has an elaborated statement with a reference
is bundled: section 10's labels, and the units routed to the located reads, whose final label is always one of them.
Not bundled, and listed in the bundle manifest with their label: MISSING, ELAB_FAIL, HARNESS_ERROR, NO_REFERENCE and
the units of a FAILED writer run. Units are put in the order of sha256(SEED_R + "\\n" + <run> + "/" + <writer id>)
(the writer id qualified by its run: ids restart at w01 in every writer run, OPEN 28) and cut, in that order, into
bundles of at most build_10ii.SIZE_LIMIT bytes (every staged byte plus the brief). A duplicate group (one statement,
several unit keys) is one statement file; the map lists all its keys, and the scorer copies the verdict to
each of them. A file is bundled if any key of its group has a bundled label; the keys that do not are listed.

Each bundle, staged at <out>/<bundle id>/ (outside the repository): common/ = the writer's library and two excerpts,
common/functions.md if the writer's stage holds it (revision 9, A''), and the spec of each bundled unit as
common/specs/<file id>.json; bundles/x/statements/<file id>.lean =
build_10ii.render of the fresh statement (10.ii's format). Its brief, referee-prompt.md with the count and the table
of this bundle, is written to <run>/briefs/<bundle id>.md. Bundle ids `r` + 6 digits and file ids `s` + 6 digits come
from sha256 of SEED_R with the unit's run and writer id (file) or the bundle's file ids (bundle): they carry neither
the run, the writer id nor the stage order, and never match a 10.ii or G1-enc bundle id.

The referee sees the definitions the writer saw, no more: a revision 9 stage holds common/functions.md and so does
each bundle built from it; a stage without it (before revision 9, e.g. pilot 1) gives bundles without it, and the
build still succeeds (the brief names the file either way: it is one file for every bundle). The writer runs of one
--bundle call must agree on it (all with or all without; else refused). The bundle manifest records it
(`functions_md`, at the top level and per bundle).

The scan (refusal on any hit), over every staged path and byte and the brief (common/functions.md included): 10.ii's (stage_10ii.BUNDLE_ID and
stage_run.BUNDLE_ID, build_v2.FORBIDDEN outside a library identifier, build_10ii.EXTRA_FORBIDDEN), the harness labels
(LABEL_TOKENS), writer ids, the run names and every bundle id; and, on every byte except the fresh statement itself
and the parts render derives from it (which are what the referee must read), stage_writer.WRITER_FORBIDDEN and the
full text of every store and reference statement.

Writes <run>/bundles.json (the bundle manifest: seed, the builder's and its inputs' sha256, bundles, the units not
bundled) and <run>/bundle-map.json (bundle id, file id -> run, writer id, unit keys; score.MAP_FORMAT), never
inside harness/, and prints the `office spawn --clean` commands of both raters (not run here), each with --save-as
<run>/referees/<bundle id>/<rater>/review.json and followed by its save path and copy-in step (OPEN 34).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shlex
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score as SC  # noqa: E402
import stage_writer as SW  # noqa: E402

B = SW.B                                   # arm 10.ii's build_10ii.py (render, MATCH_RULE, SIZE_LIMIT, lib_files)
STAGE10 = SW.STAGE10
stage_run = SW.stage_run
ROOT = SW.ROOT
FW = SC.FW                                 # the frozen arm S tree (read only; CHANGES.md)
PROMPT_IN = B.HERE / "prompt.md"
PROMPT_OUT = FW / "referee-prompt.md"      # arm S's committed brief, read only: --prompt needs --out outside FW
PROMPT_SHA256 = "27d360c396a3b2a46045c776d1f8f3df08a582b5ec45a3310244c583a591ea1f"     # PREREG-S sections 10, 15
# The seeded-referee study's brief (its PREREG section 11: arm S's brief plus the `site` field), the default of
# --bundle. Arm S's brief (PROMPT_OUT) stays reachable only for re-running arm S's own records (`--arm-s`).
SEEDED_PROMPT = HERE.parent / "referee-prompt.md"
SEEDED_PROMPT_SHA256 = "6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516"   # PREREG section 11
MATCH_RULE_SHA256 = "8671ad85c65b3b625ab585fcbd5231240dc15bcff29a9316a21a70d4818ee822"  # section 10
MATCH_RULE_HEAD = "**Match rule** (both parts, and the verdict). "
SEED_R = "P2 arm S referee bundles, 2026-12-15"
SIZE_LIMIT = B.SIZE_LIMIT
TITLE = STAGE10.TITLE                      # "Lean statement review"
OUTPUT = STAGE10.OUTPUT                    # "review.json"
NEUTRAL = stage_run.NEUTRAL                # "x": the bundle folder every session sees
LABEL_TOKENS = ["MISMATCH", "MATCH", "OS-PROVED", "OS-FALSE", "OS-UNDECIDED", "BINDER-ORDER", "POLE-ONLY",
                "LAM-CONVENTION", "LC-PROVED", "LC-FALSE", "LC-UNDECIDED", "HARNESS_ERROR", "ELAB_FAIL", "STRUCTURE_DIFFERS", "UNDECIDED", "OUR_BUG",
                "NO_REFERENCE", "AMBIGUOUS"]
WRITER_ID = re.compile(r"(?<![A-Za-z0-9])w\d{2,3}(?![A-Za-z0-9])")
OUR_ID = re.compile(r"(?<![A-Za-z0-9])[rs]\d{6}(?![A-Za-z0-9])")
COMMON = ("common/lib/PhysVerify/Scheme.lean", "common/claimkinds-excerpt.md", "common/spec-format-excerpt.md")
FUNCTIONS = "common/functions.md"          # revision 9, A'': bundled when the writer's stage holds it

# PREREG-S section 10, the whole diff against 10.ii's prompt.md (verbatim; test_scoring checks it against PREREG-S)
DIFF = """\
@@ prompt.md l.7-7 @@
 the files, and you must quote the lines it rests on.
+`/work/common/functions.md` gives the functions a spec may use, `abs`, `min` / `max` and `minmod`, as the spec format defines them.
@@ prompt.md l.11-13 @@
 A physics checker reads a spec file (JSON) that describes a numerical scheme for a scalar conservation law and makes
-claims about it. For each of the 29 units below, the checker wrote a Lean 4 statement which is supposed to say
-what the spec claims about the named claim kind, or, where the checker found the claim false, to say that it is
+claims about it. For each of the {N} units below, a writer was given the spec and the named claim kind and wrote a
+Lean 4 statement which is supposed to say what the spec claims about the named claim kind, or, where the checker
+found the claim false, to say that it is
@@ prompt.md l.18-23 @@
 These statements are written as real expressions: the update H of the scheme is a function of the five stencil
 values `w 0, ..., w 4` (or of five states `qm2, ..., qp2`, or, in a `MonotoneOn3` statement, of the three
 stencil values `um1 u0 up1`), `lam` is a real variable, and a predicate of the library (`NonnegComb`, `Conserves`,
-`TVD`, `LocalMaxPrinciple`, `MonotoneOn3` in `Scheme.lean`) says what holds. A consistency
-statement is an identity between two real expressions. A statement that begins with `¬` is a negation: it says
+`TVD`, `LocalMaxPrinciple`, `MonotoneOn3`, `MonotoneVec` in `Scheme.lean`) says what holds. A consistency
+statement is an identity between two real expressions. An entropy statement is an inequality `0 ≤ Q` for a real
+expression Q of two states `uL uR` and `lam`. A statement that begins with `¬` is a negation: it says
 that what follows fails.
"""
TABLE_HEAD = "| tag | spec | claim kind |\n|---|---|---|\n"


Refused = SC.Refused


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- the brief (--prompt)

def parse_diff(diff: str = DIFF) -> list[tuple[int, int, list[tuple[str, str]]]]:
    """[(first line, last line, [(op, text)])] of a diff whose hunks are headed `@@ prompt.md l.A-B @@`."""
    hunks = []
    for line in diff.splitlines():
        m = re.fullmatch(r"@@ prompt\.md l\.(\d+)-(\d+) @@", line)
        if m:
            hunks.append((int(m.group(1)), int(m.group(2)), []))
        elif line[:1] in (" ", "-", "+"):
            hunks[-1][2].append((line[0], line[1:]))
        else:
            raise Refused(f"diff line not understood: {line!r}")
    return hunks


def apply_diff(text: str, diff: str = DIFF) -> str:
    """The diff applied, refusing unless every context and removed line is the input's line at its place and the
    hunk's old lines are exactly its header's range."""
    lines = text.split("\n")
    out, at = [], 0
    for a, b, ops in parse_diff(diff):
        old = [t for op, t in ops if op != "+"]
        if b - a + 1 != len(old):
            raise Refused(f"hunk l.{a}-{b} has {len(old)} old lines")
        if lines[a - 1:b] != old:
            raise Refused(f"hunk l.{a}-{b}: the input's lines are not the diff's")
        out += lines[at:a - 1] + [t for op, t in ops if op != "-"]
        at = b
    return "\n".join(out + lines[at:])


def match_rule_paragraph(text: str) -> str:
    """The brief's match-rule paragraph: from the line that starts with MATCH_RULE_HEAD to the next blank line."""
    paras = [p for p in text.split("\n\n") if p.startswith(MATCH_RULE_HEAD)]
    if len(paras) != 1:
        raise Refused(f"{len(paras)} match-rule paragraphs")
    return paras[0]


def check_match_rule(paragraph: str) -> str:
    """The rule's one-line text (the paragraph unwrapped, its head removed); refuses unless it is
    build_10ii.MATCH_RULE with section 10's sha256."""
    rule = " ".join(paragraph.split("\n"))[len(MATCH_RULE_HEAD):]
    if rule != B.MATCH_RULE:
        raise Refused("the brief's match rule is not build_10ii.MATCH_RULE")
    if sha256(rule.encode()) != MATCH_RULE_SHA256:
        raise Refused(f"match rule sha256 {sha256(rule.encode())} is not section 10's {MATCH_RULE_SHA256}")
    key = json.loads((B.HERE / "key.json").read_text())["design"]
    if key["match_rule"] != rule or key["match_rule_sha256"] != MATCH_RULE_SHA256:
        raise Refused("10.ii key.json's match rule differs")
    return rule


def referee_prompt() -> bytes:
    raw = PROMPT_IN.read_bytes()
    if sha256(raw) != PROMPT_SHA256:
        raise Refused(f"10.ii prompt.md sha256 {sha256(raw)} is not {PROMPT_SHA256} (PREREG-S section 15)")
    text = raw.decode()
    para = match_rule_paragraph(text)
    check_match_rule(para)
    out = apply_diff(text)
    if match_rule_paragraph(out) != para:
        raise Refused("the output's match-rule paragraph is not byte-identical to the input's")
    if out.count("{N}") != 1:
        raise Refused("the output must hold exactly one {N}")
    return out.encode()


def seeded_prompt() -> bytes:
    """The seeded-referee brief, refused unless its sha256 is the one PREREG section 11 fixes."""
    raw = SEEDED_PROMPT.read_bytes()
    if sha256(raw) != SEEDED_PROMPT_SHA256:
        raise Refused(f"{SEEDED_PROMPT.name} sha256 {sha256(raw)} is not {SEEDED_PROMPT_SHA256} (PREREG section 11)")
    return raw


def brief_prompt(arm_s: bool = False) -> bytes:
    """The prompt the bundle briefs are made from: the seeded-referee brief, or (arm_s, only to re-run arm S's own
    records) arm S's brief, which must be what --prompt writes and what is committed at PROMPT_OUT."""
    if not arm_s:
        return seeded_prompt()
    prompt = referee_prompt()
    on_disk = PROMPT_OUT.read_bytes() if PROMPT_OUT.is_file() else None
    if on_disk != prompt:
        raise Refused(f"{PROMPT_OUT} is not what --prompt writes; run --prompt and commit it first")
    return prompt


def bundle_brief(prompt: str, rows: list[tuple[str, str]]) -> bytes:
    """referee-prompt.md with this bundle's count and table (file id, its spec, claim kind), sorted by file id."""
    n = len(rows)
    text = prompt.replace("{N}", str(n), 1)
    for old, new in (("## The 29 units", f"## The {n} units"),
                     ("Give all 29 units, in the order of the table above.",
                      f"Give all {n} units, in the order of the table above.")):
        if text.count(old) != 1:
            raise Refused(f"the brief does not hold {old!r} once")
        text = text.replace(old, new)
    i = text.index(TABLE_HEAD) + len(TABLE_HEAD)
    j = text.index("\n\n", i)
    table = "\n".join(f"| {fid} | common/specs/{fid}.json | {claim} |" for fid, claim in sorted(rows))
    text = text[:i] + table + text[j:]
    if "{N}" in text or text.count(f"{n} units") != 3:
        raise Refused("the bundle brief's count is not in its three places")
    return text.encode()


# ---------------------------------------------------------------- the writer runs and their staged folders

def task_rows(tasks: str) -> dict[str, list[str]]:
    rows = {}
    for line in tasks.splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("| w") and len(c) == 6:
            rows[c[0]] = c
    return rows


def check_stage(run: SC.WriterRun, stage: Path) -> list[str]:
    """The staged folder is the one this run's manifest describes: every id's spec bytes and visible task line give
    the manifest's input sha (select_pilot.input_sha256's rule); the library and excerpts are the stager's plan."""
    bad = []
    tasks = (stage / "tasks.md").read_text() if (stage / "tasks.md").is_file() else ""
    rows = task_rows(tasks)
    for wid in run.manifest["ids"]:
        p = stage / "common" / "specs" / f"{wid}.json"
        if not p.is_file() or wid not in rows:
            bad.append(f"{stage}: no spec or task line for {wid}")
            continue
        want = run.manifest["input_sha256"].get(wid)
        got = sha256(p.read_bytes() + b"\n" + " | ".join(rows[wid][2:]).encode())
        if want is None or got != want:
            bad.append(f"{stage}: {wid}'s spec and task line do not give the manifest's input sha")
    plan = {f"common/{k}": v for k, v in B.lib_files().items()}
    plan["common/claimkinds-excerpt.md"] = B.build_v2.md_excerpt(*SW.CLAIMKINDS)
    plan["common/spec-format-excerpt.md"] = B.build_v2.md_excerpt(*B.SPECFORMAT)
    for rel, data in plan.items():
        if not (stage / rel).is_file() or (stage / rel).read_bytes() != data:
            bad.append(f"{stage}: {rel} is not the stager's")
    if has_functions(stage) and (stage / FUNCTIONS).read_bytes() != SW.functions_md():
        bad.append(f"{stage}: {FUNCTIONS} is not the stager's (stage_writer.functions_md)")
    return bad


def has_functions(stage: Path) -> bool:
    """Whether the writer's stage holds common/functions.md (revision 9 on; absent before, e.g. pilot 1)."""
    return (stage / FUNCTIONS).is_file()


def order_key(run: str, wid: str) -> str:
    return sha256(f"{SEED_R}\n{run}/{wid}".encode())


def _digits(text: str) -> str:
    return f"{int(sha256(text.encode()), 16) % 10 ** 6:06d}"


def file_ids(units: list[dict]) -> dict[tuple[str, str], str]:
    out, used = {}, set()
    for u in units:
        salt = 0
        while (fid := "s" + _digits(f"{SEED_R}\nfile\n{u['run']}/{u['id']}\n{salt}")) in used:
            salt += 1
        used.add(fid)
        out[(u["run"], u["id"])] = fid
    return out


def bundle_id(fids: list[str], used: set) -> str:
    salt = 0
    while (bid := "r" + _digits(f"{SEED_R}\nbundle\n" + "\n".join(sorted(fids)) + f"\n{salt}")) in used:
        salt += 1
    return bid


# ---------------------------------------------------------------- one bundle

def render_unit(fid: str, claim: str, stmt: str) -> bytes:
    return B.render({"tag": fid, "claim": claim}, [(fid, stmt)])


def writer_spans(stmt: str) -> list[str]:
    """The writer-derived text of a statement file: the statement, its decoding, its pieces (and their heads)."""
    spans = [stmt, B.decode(stmt)]
    try:
        for _, t in B.pieces(stmt):
            spans += [t, t[:B.LONG_HEAD]]
    except AssertionError:
        pass
    return sorted({s for s in spans if s.strip()}, key=len, reverse=True)


def plan_bundle(members: list[dict], fids: dict, common: dict[str, bytes], specs: dict, refs: dict,
                prompt: str) -> tuple[dict[str, bytes], bytes, dict[str, list[str]]]:
    """({staged path: bytes}, brief, {staged path: writer spans}) of one bundle."""
    files = dict(common)
    spans = {}
    rows = []
    for u in members:
        fid = fids[(u["run"], u["id"])]
        claim = refs[u["key"]]["claim"]
        files[f"common/specs/{fid}.json"] = specs[(u["run"], u["id"])]
        rel = f"bundles/{NEUTRAL}/statements/{fid}.lean"
        files[rel] = render_unit(fid, claim, u["statement"])
        spans[rel] = writer_spans(u["statement"])
        rows.append((fid, claim))
    return files, bundle_brief(prompt, rows), spans


def scan_bundle(files: dict[str, bytes], brief: bytes, spans: dict[str, list[str]], secrets: list[str],
                names: list[str], ids: list[str], own: set[str]) -> list[str]:
    """Every staged path and byte and the brief (see the module docstring). `own`: the file ids this bundle may
    name; `ids`: every bundle and file id of the run; `names`: the run names."""
    allowed = B.build_v2.lib_identifiers()
    hits = []
    items = [("brief", brief.decode(), [])] + [(rel, data.decode("utf-8", errors="replace"), spans.get(rel, []))
                                               for rel, data in sorted(files.items())]
    items += [(f"path {rel}", rel, []) for rel in files]
    for name, text, sp in items:
        raw = text.encode()
        for rx in (STAGE10.BUNDLE_ID, stage_run.BUNDLE_ID):
            hits += [f"{name}: bundle id {m.group().decode()!r}" for m in rx.finditer(raw)]
        hits += stage_run.scan_forbidden(name, text, allowed)
        hits += [f"{name}: forbidden {t!r}" for t in B.EXTRA_FORBIDDEN if t in text]
        hits += [f"{name}: label {t!r}" for t in LABEL_TOKENS if re.search(rf"(?<![A-Za-z_-]){re.escape(t)}"
                                                                           rf"(?![A-Za-z_-])", text)]
        hits += [f"{name}: writer id {m.group()!r}" for m in WRITER_ID.finditer(text)]
        hits += [f"{name}: run name {r!r}" for r in names if re.search(rf"(?<![A-Za-z0-9]){re.escape(r)}"
                                                                       rf"(?![A-Za-z0-9])", text)]
        hits += [f"{name}: id {m.group()!r} of another bundle" for m in OUR_ID.finditer(text)
                 if m.group() in ids and m.group() not in own]
        masked = text
        for s in sp:
            masked = masked.replace(s, "\0")
        hits += [f"{name}: forbidden {t!r} (outside the fresh statement)" for t in SW.WRITER_FORBIDDEN if t in masked]
        hits += [f"{name}: holds a store or reference statement" for s in secrets if s in masked]
    return hits


# ---------------------------------------------------------------- --bundle

def load_runs(run_dir: Path, stages: dict[str, Path]) -> tuple[list, list[dict], dict, dict]:
    wdir = run_dir / "writer"
    runs = [SC.WriterRun(d) for d in sorted(wdir.iterdir()) if d.is_dir()] if wdir.is_dir() else []
    if not runs:
        raise Refused(f"{run_dir}: no writer run under writer/")
    if set(stages) != {r.name for r in runs}:
        raise Refused(f"--stage must name every writer run of {run_dir}: {[r.name for r in runs]}")
    pop, refs = SC.population(), json.loads(SC.REFS.read_text())["references"]
    units, specs, bad = [], {}, []
    for r in runs:
        bad += check_stage(r, stages[r.name])
        us, _ = SC.resolve_run(r, pop, refs, {})
        units += us
        for u in us:
            p = stages[r.name] / "common" / "specs" / f"{u['id']}.json"
            if p.is_file():
                specs[(r.name, u["id"])] = p.read_bytes()
    if bad:
        raise Refused("\n".join(bad))
    return runs, units, specs, refs


def build(run_dir: Path, stages: dict[str, Path], arm_s: bool = False) -> dict:
    """The bundles of a run, in memory: {"bundles": [(id, files, brief, members)], "map", "manifest"}. The briefs
    come from the seeded-referee brief; arm_s=True (only to re-run arm S's own records) from arm S's."""
    prompt = brief_prompt(arm_s)
    runs, units, specs, refs = load_runs(run_dir, stages)
    stage0 = stages[runs[0].name]
    with_fn = {r.name: has_functions(stages[r.name]) for r in runs}
    if len(set(with_fn.values())) != 1:
        raise Refused(f"the writer runs' stages disagree on {FUNCTIONS} (present: {with_fn}); bundle them apart")
    functions = with_fn[runs[0].name]
    common = {rel: (stage0 / rel).read_bytes() for rel in COMMON + ((FUNCTIONS,) if functions else ())}
    ok = lambda u: u["label"] not in SC.NOT_BUNDLED + ("RUN_FAILED",)  # noqa: E731
    keep, seen = [], set()
    for u in units:                        # one statement file per stage-manifest id: bundled if any key of it is
        ident = (u["run"], u["id"])
        if ident not in seen and any(ok(x) for x in units if (x["run"], x["id"]) == ident):
            seen.add(ident)
            keep.append(u)
    left = [{"run": u["run"], "writer_id": u["id"], "unit_key": u["key"], "label": u["label"], "notes": u["notes"]}
            for u in units if not ok(u)]
    keep.sort(key=lambda u: order_key(u["run"], u["id"]))
    fids = file_ids(keep)
    secrets = sorted({r[f] for r in refs.values() for f in ("statement", "source_statement") if r.get(f)})
    names = sorted(r.name for r in runs)          # the writer run names (SCORING.md: not ordinary words)
    groups, cur = [], []
    ptext = prompt.decode()
    def fits(us):
        files, brief, _ = plan_bundle(us, fids, common, specs, refs, ptext)
        return sum(map(len, files.values())) + len(brief) <= SIZE_LIMIT

    for u in keep:
        if fits(cur + [u]):
            cur = cur + [u]
            continue
        if not fits([u]):
            raise Refused(f"{u['run']}/{u['id']} alone exceeds {SIZE_LIMIT} bytes")
        groups.append(cur)
        cur = [u]
    if cur:
        groups.append(cur)
    used: set = set()
    bids = []
    for g in groups:
        bids.append(bundle_id([fids[(u["run"], u["id"])] for u in g], used | set(fids.values())))
        used.add(bids[-1])
    all_ids = sorted(set(fids.values()) | set(bids))
    out, bad = [], []
    mp = {"format": SC.MAP_FORMAT, "seed": SEED_R, "builder_sha256": sha256(Path(__file__).read_bytes()),
          "bundles": {}}
    order = {(u["run"], u["id"]): i for i, u in enumerate(keep)}
    for bid, g in zip(bids, groups):
        files, brief, spans = plan_bundle(g, fids, common, specs, refs, ptext)
        own = {fids[(u["run"], u["id"])] for u in g}
        bad += [f"{bid}: {h}" for h in scan_bundle(files, brief, spans, secrets, names, all_ids, own)]
        size = sum(map(len, files.values())) + len(brief)
        if size > SIZE_LIMIT:
            bad.append(f"{bid}: {size} bytes > {SIZE_LIMIT}")
        mp["bundles"][bid] = {"brief_sha256": sha256(brief), "files": {
            fids[(u["run"], u["id"])]: {"run": u["run"], "writer_id": u["id"],
                                        "unit_keys": list(u["group"]),
                                        "order": order[(u["run"], u["id"])]} for u in g}}
        out.append({"id": bid, "files": files, "brief": brief, "members": g, "bytes": size})
    if bad:
        raise Refused("\n".join(bad))
    mp_bytes = SC.dump(mp)
    manifest = {
        "format": "P2 arm S referee bundle manifest, v1", "seed": SEED_R, "size_limit": SIZE_LIMIT,
        "builder_sha256": mp["builder_sha256"], "score_py_sha256": sha256(Path(SC.__file__).read_bytes()),
        "build_10ii_sha256": sha256((B.HERE / "build_10ii.py").read_bytes()),
        "referee_prompt_sha256": sha256(prompt), "map_sha256": sha256(mp_bytes),
        "order": "sha256(SEED_R + '\\n' + <run> + '/' + <writer id>), ascending; cut greedily at the size limit",
        "bundled": "every unit with an elaborated statement and a reference (PREREG-S section 10's labels and the "
                   "units routed to the located reads); not bundled: MISSING, ELAB_FAIL, HARNESS_ERROR, NO_REFERENCE "
                   "and the units of a FAILED writer run",
        "inputs": {r.name: {**r.input_shas(), "stage_listing": stage_run.listing_sha(stages[r.name].parent,
                                                                                     stages[r.name].name)}
                   for r in runs},
        "functions_md": {"present": functions, "sha256": sha256(common[FUNCTIONS]) if functions else None,
                         "rule": "bundled iff the writer's stage holds it (revision 9, A'')"},
        "bundles": [{"id": b["id"], "files": len(b["members"]), "bytes": b["bytes"],
                     "brief_sha256": sha256(b["brief"]), "functions_md": FUNCTIONS in b["files"],
                     "staged_sha256": {rel: sha256(d) for rel, d in sorted(b["files"].items())}} for b in out],
        "not_bundled": left}
    return {"bundles": out, "map": mp_bytes, "manifest": SC.dump(manifest)}


RATER_FLAGS = {"codex": stage_run.CODEX_FLAGS, "claude": stage_run.CLAUDE_FLAGS}   # in score.RATERS order
assert tuple(RATER_FLAGS) == SC.RATERS


def save_path(run_dir: Path, bid: str, rater: str) -> str | None:
    """(OPEN 34) The repository path of a rater's review.json for bundle `bid`, `<run>/referees/<bid>/<rater>/
    review.json`, as the clean room's --save-as takes it; None if the run folder is outside the repository."""
    p = run_dir / "referees" / bid / rater / OUTPUT
    return str(p.relative_to(ROOT)) if ROOT in p.parents else None


COPY_IN_SOURCE = (f"state/clean/<id>/{OUTPUT} (<id> = the clean worker's id) and the public form of "
                  "state/clean/<id>/manifest.json (optional: state/clean/<id>/audit.txt as review.audit.txt)")


def spawn_commands(out: Path, bid: str, brief: Path, run_dir: Path) -> list[str]:
    """Per rater: the spawn command (with --save-as when the run folder is in the repository), its save path and its
    copy-in step (OPEN 34; SCORING.md, "Referee copy-in")."""
    files = f"--file {shlex.quote(str(out / bid / 'common'))} --file {shlex.quote(str(out / bid / 'bundles'))}"
    tail = f"--title {shlex.quote(TITLE)} --output {OUTPUT} --task-file {shlex.quote(str(brief))} {files}"
    lines = []
    for rater, flags in RATER_FLAGS.items():
        sp = save_path(run_dir, bid, rater)
        dest = run_dir / "referees" / bid / rater
        src = COPY_IN_SOURCE      # (v4) always the office's state/clean/<id>/, never the clean worker's worktree
        lines += [f"office spawn {flags} {tail}" + (f" --save-as {shlex.quote(sp)}" if sp else ""),
                  f"#   save path: {sp or '(none: the run folder is outside the repository; no --save-as)'}",
                  f"#   copy-in (the office's save-as commit fails: research/ is gitignored): copy {src} to "
                  f"{dest}/{OUTPUT} and {dest}/review.clean.json, check sha256({OUTPUT}) = the manifest's "
                  f"output_sha256, then git add -f {dest} and commit (SCORING.md, Referee copy-in)"]
    return lines


def write_bundles(run_dir: Path, stages: dict[str, Path], out: Path, arm_s: bool = False) -> list[str]:
    """Build, stage, re-check the staged bytes, write the manifest, the map and the briefs; the spawn commands."""
    for p in (run_dir, out):
        if SC.inside_harness(p):
            raise Refused(f"{p} is inside harness/")
    if out == ROOT or ROOT in out.parents:
        raise Refused(f"--out {out} is inside the repository; stage outside it")
    if out.exists() and any(out.iterdir()):
        raise Refused(f"--out {out} exists and is not empty")
    if STAGE10.BUNDLE_ID.search(str(out).encode()) or re.search(r"pre-?fix|target|decoy", str(out)):
        raise Refused(f"--out {out} names a bundle id or a role; use a neutral name")
    res = build(run_dir, stages, arm_s)
    cmds = []
    try:
        for b in res["bundles"]:
            for rel, data in b["files"].items():
                p = out / b["id"] / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
            staged = stage_run.files_under(out / b["id"])
            if staged != sorted(b["files"], key=str.encode) or any(
                    (out / b["id"] / rel).read_bytes() != d for rel, d in b["files"].items()):
                raise Refused(f"{b['id']}: the staged files are not the planned ones")
    except Refused:
        shutil.rmtree(out, ignore_errors=True)
        raise
    for b in res["bundles"]:
        brief = run_dir / "briefs" / f"{b['id']}.md"
        SC.write_outside_harness(brief, b["brief"])
        cmds += [f"# bundle {b['id']}: {len(b['members'])} units, {b['bytes']} bytes"] + \
            spawn_commands(out, b["id"], brief, run_dir)
    SC.write_outside_harness(run_dir / "bundle-map.json", res["map"])
    SC.write_outside_harness(run_dir / "bundles.json", res["manifest"])
    return cmds


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--prompt", action="store_true")
    g.add_argument("--bundle", action="store_true")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--run", type=Path)
    ap.add_argument("--stage", action="append", default=[], metavar="RUN=DIR")
    ap.add_argument("--arm-s", action="store_true", help="briefs from arm S's brief (only to re-run arm S's records)")
    a = ap.parse_args(argv)
    try:
        if a.prompt:
            data = referee_prompt()
            out = (a.out or PROMPT_OUT).resolve()
            SC.write_outside_harness(out, data)
            print(f"wrote {out}: sha256 {sha256(data)} (input {PROMPT_IN.name} {PROMPT_SHA256[:12]}..., match rule "
                  f"byte-identical, sha256 {MATCH_RULE_SHA256[:12]}...)")
            return 0
        if not (a.run and a.out and a.stage):
            ap.error("--bundle needs --run, --stage RUN=DIR (each writer run) and --out")
        stages = {}
        for s in a.stage:
            name, _, d = s.partition("=")
            stages[name] = Path(d).resolve()
        cmds = write_bundles(a.run.resolve(), stages, a.out.resolve(), a.arm_s)
    except Refused as ex:
        print(f"REFUSED: {ex}")
        return 1
    print(f"wrote {a.run}/bundles.json, bundle-map.json and briefs/; staged under {a.out}; scan: 0 hits")
    print("spawn (not run here; one run per rater and bundle, review.json to referees/<bundle id>/<rater>/; after each "
          "command its save path and its copy-in step):")
    print("\n".join("  " + c for c in cmds))
    return 0


if __name__ == "__main__":
    sys.exit(main())
