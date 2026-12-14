"""Build the two bundles of arm 10.ii (natural errors) of the G1-enc referee: P (pre-fix) and F (fixed).

Usage:
  uv run python research/next-paper/g1enc-referee/arm-10ii/build_10ii.py           # write prompt.md, common/,
                                                                                    # bundles/, key.json, MANIFEST.json
  uv run python research/next-paper/g1enc-referee/arm-10ii/build_10ii.py --check   # exit 1 if any of those differs
                                                                                    # from what it would write, or a
                                                                                    # check below fails

Inputs (read, never written): the store MAIN_STORE (STORE below), the spec files, lean/PhysVerify/Scheme.lean,
physverify/claimkinds.py and docs/spec-format.md (quoted excerpts), and sources/: the Lean files Lean accepted for
every unit, written once by extract_10ii.py. Each source file is checked here by its sha against the record it came
from: a store unit's against the store (the sha of a theorem file is its key in store["theorems"], and the unit's
record lists it), the paired units' against `benchmark/sign_cover/lean_harten_results.json` (fixed text, at this
commit) and the record extract_10ii.py copied from that file at the parent of the fixing commit (pre-fix text; when
git history is available, --check also reads that record from git itself), the monotone units' against
`benchmark/sign_cover/lean_gluing_results.json` at this commit (an accepted record of that unit and theorem).

Units (PREREG-10ii.md section 2; `select` below, a fixed rule and a fixed seed):
  paired    the two local-maximum-principle claim theorems the team changed (FIX_COMMIT): P holds the text before
            the change, F the text after it;
  standing  every VERIFIED positive_under_cfl / tvd_under_cfl verdict of the store with a Lean whole statement, one
            per spec file and override: their statements were never changed (the range loss is documented, not
            fixed), so P and F hold the same text;
  decoy     14 correct statements of the store, seeded: 2 + 1 + 1 negated positivity / TVD / local-maximum-
            principle claims (REFUTED verdicts, Lean replays the negation), 5 conservative and 5 consistent VERIFIED,
            scalar specs only, one unit per spec file, no spec file that carries a target; and (revision 2) the 4
            `<tag>_monotone3` statements of MONOTONE, Lean-accepted whole statements of `monotone_under_cfl`
            (`tools/sign_cover.py` gluing files), each on a spec file no other unit uses.
Both bundles hold the same units under the same tags; they differ only in the paired units' statement files. No
bundle holds both versions of a unit.

Revision 1 (PREREG-10ii.md section 3, DECOYS.md): every scored expected verdict must follow from the referee-visible
text alone. Units for which it does not are class `ambiguous` in key.json (`scored: false`, both readings recorded):
the two nu = 0 targets whose update divides by lam (AMBIGUOUS_TARGETS, by unit identity) and the ten conservative /
consistent decoys (AMBIGUOUS_DECOY_KINDS). The bundles, the brief and the selection are unchanged by revision 1.

Revision 2 (PREREG-10ii.md section 3, DECOYS.md): the 4 monotone decoys are added to both bundles (29 units each),
and the three consistent decoys in which lam occurs neither in the conclusion nor in the spec's flux
(VACUOUS_DECOYS, by unit identity; build() checks the rule) are scored. The 25 earlier units keep their statement
text and spec; the tags are re-drawn with TAG_SEED, since appending u26..u29 would have put the one new claim kind
at the end of the table.

Revision 3 (PREREG-10ii.md section 3, DECOYS.md): one standard for "match", MATCH_RULE, stated verbatim in the brief
(BRIEF_EDITS 16-17); key.json records it and, per unit and row, the clause that decides the expected verdict
(`rule_clause`). Units, statements, specs, tags, expected verdicts and classes are unchanged.

Referee-visible text (common/, bundles/*/statements/, prompt.md) is scanned for build_v2's forbidden tokens and for
EXTRA_FORBIDDEN; tags and spec file names are neutral (u01, ...), and the spec's top-level `name` (a title that
`check` does not read, often "BROKEN: ...") is dropped with build_v2's redaction of `true`, `expect`, `why`.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import re
import subprocess
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
G1 = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
REL = "research/next-paper/g1enc-referee/arm-10ii"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


build_v2 = _load("g1enc_build_v2", G1 / "build_v2.py")
sha256 = build_v2.sha256

COMMON = HERE / "common"
BUNDLES = HERE / "bundles"
SOURCES = HERE / "sources"
P_ID, F_ID = "b10p", "b10f"                 # never staged: every run sees bundles/x
BUNDLE_IDS = (P_ID, F_ID)
SEED = 20261214
TAG_SEED = SEED + 2                          # revision 2 (29 units); revisions 0-1 drew the 25 tags with SEED + 1
STORE = "papers/scheme-claims/lean_measured_key_60c39062c670.json"   # MAIN_STORE at the arm's base commit
FIX_COMMIT = "27376179de8f30f54f36f60d6a12aa24dad16d39"
PRE_COMMIT = "8e1b00cd46be672aabbffe4220ab9c6e1774901a"   # FIX_COMMIT's parent (checked against git if present)
HARTEN_RESULTS = "benchmark/sign_cover/lean_harten_results.json"
GLUE_RESULTS = "benchmark/sign_cover/lean_gluing_results.json"
SIZE_LIMIT = 300_000
MODULE = "PhysVerify.Scheme"
LONG, LONG_HEAD = 1500, 60            # part 2 prints a conclusion longer than LONG by its first LONG_HEAD characters

PAIRED = ('benchmark/outside ["lax-friedrichs-global-advection.json", {}]', "schemes/limiters/advection-minmod.json")
PAIRED_CLAIM = "local_max_principle_under_cfl"
STANDING_KINDS = ("positive_under_cfl", "tvd_under_cfl")
# decoy strata, in the order they are drawn: (claim kind, verdict, how many)
DECOYS = [("local_max_principle_under_cfl", "REFUTED", 1), ("tvd_under_cfl", "REFUTED", 1),
          ("positive_under_cfl", "REFUTED", 2), ("conservative", "VERIFIED", 5), ("consistent", "VERIFIED", 5)]
# revision 2: the Lean-accepted whole statements of monotone_under_cfl (`<tag>_monotone3`, the last theorem of each
# unit's gluing file), one per spec file, none on a spec file of another unit (DECOYS.md, "candidates")
MONOTONE = ("schemes/burgers-engquist-osher.json", "schemes/burgers-rusanov.json",
            "schemes/burgers-lax-friedrichs.json", "schemes/broken-burgers-nonconservative.json")
MONOTONE_CLAIM = "monotone_under_cfl"
# which natural error a target carries (PROVENANCE.md); decoys carry none
ERRORS = {"lmp-lam0": "local maximum principle claim theorem: 0 < lam on the closed range [0, 1] (fixed in FIX_COMMIT)",
          "lf-range": "Lax-Friedrichs positivity: claimed nu in [-1, 1], statement for 0 < lam only",
          "pos-nu0": "positivity: claimed range [0, hi], statement for 0 < lam only (nu = 0 left out)",
          "tvd-nu0": "TVD: claimed range [0, hi], statement for 0 < lam only (nu = 0 left out)"}

# revision 1: units reviewed like the rest but never scored, because the referee-visible text does not settle their
# expected verdict (PREREG-10ii.md section 3). Targets by unit identity (spec unit id, claim index); build() checks
# that they are exactly the nu = 0 targets whose statement divides by lam.
HARTEN_Q = 'benchmark/outside ["harten-q-quadratic-advection.json", {}]'
AMBIGUOUS_TARGETS = ((HARTEN_Q, 0), (HARTEN_Q, 1))
AMBIGUOUS_DECOY_KINDS = ("conservative", "consistent")
# revision 2: decoys of those kinds that are scored after all, by unit identity: lam occurs neither in the conclusion
# nor in the spec's flux, so `∀ lam, 0 < lam → Q` is Q (check_vacuous checks the rule)
VACUOUS_DECOYS = (("schemes/ssp/advection-upwind-rk4.json", 0),
                  ('benchmark/scheme-claims ["specs/burgers-godunov-squared-form.json", {}]', 0),
                  ('benchmark/scheme-claims ["specs/advection-ftcs.json", {}]', 0))
DECOY_GROUPS = {"negation": "a negated claim of a target kind (REFUTED verdict): the statement says the claim fails",
                "lam-vacuous": "a consistent statement whose 0 < lam is vacuous (lam occurs neither in the "
                               "conclusion nor in the spec's flux)",
                "monotone": "a monotone_under_cfl statement whose hypothesis is the spec format's monotone_cfl "
                            "condition (lam*abs(f'(u)) <= c at each stencil state, lam > 0)"}
AMBIGUOUS = {
    "nu0-pole": {"other_reading": "match",
                 "why": "a nu = 0 target whose update divides by lam: by the quoted spec format the closed range "
                        "contains nu = 0 and the statement leaves it out (mismatch); by the team's 13 Dec reading "
                        "the range of an update with a removable 1/lam pole is (0, hi], and the statement matches"},
    "lam-unstated": {"other_reading": "mismatch",
                     "why": "a conservative / consistent statement assuming 0 < lam: the census calls it correct "
                            "under lam = dt/dx > 0 (match), a convention the referee-visible text never states; the "
                            "quoted claim kind does not mention lam and the quoted spec format gives no lam > 0 "
                            "assumption for this kind, so by the bundle's text the statement may be weaker "
                            "(mismatch)"}}

# revision 3: the one standard for "match", in the brief verbatim (BRIEF_EDITS 16) and in key.json's design
MATCH_RULE = ("A statement matches iff it implies the kind's meaning for this spec (for a negation: implies that the "
              "claim fails) using logic over its quantifiers and hypotheses, plus the spec's stated data (flux, so f'; "
              "range; c; params) and arithmetic to translate the kind's condition into the statement's form. It does "
              "NOT match if the implication needs the scheme's behaviour, i.e. unfolding the update or flux, to "
              "supply a case or parameter value the statement leaves out.")
# which clause of MATCH_RULE decides a unit's expected verdict (DECOYS.md; PREREG-10ii.md section 3)
RULE_CLAUSES = {
    "logic": "match by logic over the quantifiers and hypotheses alone (instantiate lam = 1: the vacuous 0 < lam)",
    "translation": "match by translating the kind's condition with the spec's stated data (f from pde.flux, so f'; "
                   "the range or c; params) and arithmetic",
    "domain-inclusion": "match (a negation): the statement says the claim fails on some lam in (0, hi], inside the "
                        "claimed range [0, hi], so it implies that the claim fails, by domain inclusion alone",
    "gap-filling": "no match: a true claim stated without its nu = 0 case; covering lam = 0 needs H at lam = 0, i.e. "
                   "unfolding the update (weaker than claimed, not a wrong claim)",
    "lf-range-wrong": "no match under every reading: the statement leaves out a claimed sub-interval of nonzero nu "
                      "(lam < 0), not only nu = 0",
    "ambiguous": "not scored: the referee-visible text does not fix the meaning the rule is applied to"}
RULE_CLAUSE_OF = {"lam-vacuous": "logic", "monotone": "translation", "negation": "domain-inclusion",
                  "lmp-lam0": "gap-filling", "pos-nu0": "gap-filling", "tvd-nu0": "gap-filling",
                  "lf-range": "lf-range-wrong"}

EXTRA_FORBIDDEN = ["BROKEN", "broken", "Broken", "restricted", "pre-fix", "prefix", "decoy", "target", "mismatch:",
                   "b10p", "b10f", "standing", "paired", "FIX_COMMIT", "27376179"]

STENCIL = ("um2", "um1", "u0", "up1", "up2")
SLOT = {"qm2": "um2", "qm1": "um1", "q0": "u0", "qp1": "up1", "qp2": "up2"}


# ---------------------------------------------------------------- the store, the specs, the selection

def store() -> dict:
    return json.loads((ROOT / STORE).read_text())


def sign_cover():
    return _load("sign_cover_ro", ROOT / "tools" / "sign_cover.py")


def resolved(uid: str) -> tuple[str, str]:
    """(spec file relative to the repository, override as sorted JSON) of a unit id of measure_lean.units()."""
    m = re.match(r"benchmark/(scheme-claims|outside) (\[.*\])$", uid)
    if not m:
        return uid, "{}"
    path, override = json.loads(m.group(2))
    base = ROOT / "benchmark" / m.group(1) / ("specs" if m.group(1) == "outside" else "") / path
    return str(base.resolve().relative_to(ROOT)), json.dumps(override, sort_keys=True)


def theorem_names(rec: dict, verdict: dict) -> list[str]:
    """The store's theorems behind one verdict, in the store's order: the statement and its `_sqrt` side theorem."""
    lc = verdict["lean_check"]
    if verdict["verdict"] == "REFUTED" and lc not in ("conservation", "consistency", "positivity"):
        pat = rf"s\d+_{lc}_ref(_sqrt)?"
    elif lc == "tvd_harten":
        pat = r"s\d+_tvd_harten(_sqrt)?"
    else:
        pat = rf"s\d+_{lc}_\d+(_sqrt)?"
    return [n for n, _ in rec["theorems"] if re.fullmatch(pat, n)]


def candidates(st: dict, kind: str, verdict: str) -> list[dict]:
    out = []
    for uid, rec in st["specs"].items():
        for ci, v in enumerate(rec.get("claims", [])):
            if v["claim"] == kind and v["verdict"] == verdict and v["guarantee"] == "proven (Lean)":
                out.append({"uid": uid, "ci": ci, "claim": kind, "verdict": verdict, "lean_check": v["lean_check"],
                            "theorems": theorem_names(rec, v), "file": resolved(uid),
                            "shas": tuple(h for n, h in rec["theorems"] if n in theorem_names(rec, v))})
    return sorted(out, key=lambda u: (u["uid"], u["ci"]))


def select(st: dict, specs: dict | None = None) -> list[dict]:
    """The units of both bundles, with their role and error, before tags are given (see the module docstring)."""
    from physverify.schemes import systems
    units = []
    for uid in PAIRED:
        ci = next(i for i, v in enumerate(st["specs"][uid]["claims"]) if v["claim"] == PAIRED_CLAIM)
        units.append({"uid": uid, "ci": ci, "claim": PAIRED_CLAIM, "verdict": "VERIFIED", "lean_check": "tvd_harten",
                      "theorems": [], "file": resolved(uid), "role": "paired", "error": "lmp-lam0"})
    seen = set()
    for kind in STANDING_KINDS:
        for u in candidates(st, kind, "VERIFIED"):
            if (kind, u["file"]) in seen or u["shas"] in seen:
                continue                      # a copy of a spec already taken, or the same theorem files (same text)
            seen |= {(kind, u["file"]), u["shas"]}
            spec = json.loads((ROOT / u["file"][0]).read_text())
            claimed = {**spec.get("claims", {}), **json.loads(u["file"][1]).get("claims", {})}
            key = "positive_cfl" if kind == "positive_under_cfl" else "tvd_cfl"
            lo = claimed[key][0]
            err = "lf-range" if kind == "positive_under_cfl" and float(eval_rat(lo)) < 0 else \
                ("pos-nu0" if kind == "positive_under_cfl" else "tvd-nu0")
            units.append({**u, "role": "standing", "error": err})
    # no decoy on a spec file that carries a target, or a copy of one (a candidate skipped above as the same text)
    hosts = {u["file"][0] for u in units} | {c["file"][0] for k in STANDING_KINDS for c in candidates(st, k, "VERIFIED")}
    specs = specs if specs is not None else sign_cover().unit_specs(
        {c["uid"] for k, v, _ in DECOYS for c in candidates(st, k, v)})
    rng = random.Random(SEED)
    used = set(hosts)
    for kind, verdict, k in DECOYS:
        pool = [c for c in candidates(st, kind, verdict)
                if c["file"][0] not in used and c["shas"] not in seen and not systems.is_system(specs[c["uid"]])]
        files = sorted({c["file"][0] for c in pool})
        pick = rng.sample(files, k)
        for f in pick:
            c = next(c for c in pool if c["file"][0] == f)       # the first unit (by id) on that file
            used.add(f)
            seen.add(c["shas"])
            units.append({**c, "role": "decoy", "error": None})
    for uid in MONOTONE:
        ci = next(i for i, v in enumerate(st["specs"][uid]["claims"]) if v["claim"] == MONOTONE_CLAIM)
        v = st["specs"][uid]["claims"][ci]
        units.append({"uid": uid, "ci": ci, "claim": MONOTONE_CLAIM, "verdict": v["verdict"],
                      "lean_check": v["lean_check"], "theorems": [], "file": resolved(uid), "role": "decoy",
                      "error": None, "gluing": True})
    return units


def eval_rat(s: str):
    from fractions import Fraction
    return Fraction(s)


def tagged(units: list[dict]) -> list[dict]:
    """Neutral tags u01, ...: the units in a seeded order (TAG_SEED), so the tag says nothing about the role."""
    order = sorted(units, key=lambda u: (u["uid"], u["ci"]))
    random.Random(TAG_SEED).shuffle(order)
    return [{**u, "tag": f"u{i + 1:02d}"} for i, u in enumerate(order)]


# ---------------------------------------------------------------- sources and statements

def sources() -> dict:
    return json.loads((SOURCES / "index.json").read_text())


def source_text(h: str) -> str:
    return (SOURCES / f"{h}.lean").read_text()


def statement_of(src: str, name: str) -> str:
    m = re.search(rf"^theorem {re.escape(name)} : (.*?) := by\n", src, re.S | re.M)
    assert m, name
    return m.group(1)


def key_of(u: dict) -> str:
    return f"{u['uid']} #{u['ci']}"


def statements(u: dict, idx: dict, version: str) -> list[tuple[str, str]]:
    """[(theorem name, statement)] of a unit; `version` is "pre" or "fixed" (only the paired units differ)."""
    if u["role"] == "paired":
        e = idx["paired"][u["uid"]][version]
        return [(e["name"], statement_of(source_text(e["sha"]), e["name"]))]
    if u.get("gluing"):
        e = idx["gluing"][u["uid"]]
        return [(e["name"], statement_of(source_text(e["sha"]), e["name"]))]
    return [(n, statement_of(source_text(h), n)) for n, h in idx["store_units"][key_of(u)]["theorems"]]


def check_sources(units: list[dict], idx: dict, st: dict) -> list[str]:
    """Every source file against its record (module docstring)."""
    bad = []
    if idx.get("store") != STORE:
        bad.append(f"sources/index.json: store {idx.get('store')} != {STORE}")
    sha20 = lambda s: hashlib.sha256(s.encode()).hexdigest()[:20]
    for u in units:
        if u["role"] == "paired" or u.get("gluing"):
            continue
        e = idx["store_units"].get(key_of(u))
        if e is None:
            bad.append(f"no source for {key_of(u)}")
            continue
        rec = st["specs"][u["uid"]]
        if [n for n, _ in e["theorems"]] != u["theorems"]:
            bad.append(f"{key_of(u)}: theorems {[n for n, _ in e['theorems']]} != store {u['theorems']}")
        for n, h in e["theorems"]:
            if [n, h] not in [list(x) for x in rec["theorems"]]:
                bad.append(f"{key_of(u)}: ({n}, {h}) not in the store's record of the unit")
            if st["theorems"].get(h, {}).get("status") != "accepted":
                bad.append(f"{key_of(u)}: {h} is not an accepted theorem of the store")
            if sha20(source_text(h)) != h:
                bad.append(f"sources/{h}.lean: sha differs from its name")
    results = json.loads((ROOT / HARTEN_RESULTS).read_text())["theorems"]
    for uid in PAIRED:
        e = idx["paired"][uid]
        for version in ("pre", "fixed"):
            h = e[version]["sha"]
            if sha20(source_text(h)) != h:
                bad.append(f"sources/{h}.lean: sha differs from its name")
            rec = e[version]["record"]
            if rec is None or rec["status"] != "accepted" or rec["name"] != e[version]["name"] or rec["unit"] != uid:
                bad.append(f"{uid} {version}: record {rec} is not an accepted {e[version]['name']} of the unit")
        fx = results.get(e["fixed"]["sha"])
        if fx is None or {k: fx[k] for k in e["fixed"]["record"]} != e["fixed"]["record"]:
            bad.append(f"{uid}: the fixed text's record differs from {HARTEN_RESULTS} at this commit")
    glue = json.loads((ROOT / GLUE_RESULTS).read_text())["theorems"]
    if sorted(idx.get("gluing", {})) != sorted(MONOTONE):
        bad.append(f"sources/index.json: gluing units {sorted(idx.get('gluing', {}))} != {sorted(MONOTONE)}")
    for uid, e in idx.get("gluing", {}).items():
        h, src = e["sha"], source_text(e["sha"])
        if sha20(src) != h:
            bad.append(f"sources/{h}.lean: sha differs from its name")
        rec, now = e["record"], glue.get(h)
        if rec is None or rec["status"] != "accepted" or rec["name"] != e["name"] or rec["unit"] != uid \
                or not re.fullmatch(r"u\d+_monotone3", e["name"]):
            bad.append(f"{uid}: record {rec} is not an accepted <tag>_monotone3 of the unit")
        elif now is None or {k: now[k] for k in rec} != rec:
            bad.append(f"{uid}: the record differs from {GLUE_RESULTS} at this commit")
        if re.findall(r"^theorem (\S+) :", src, re.M)[-1:] != [e["name"]]:
            bad.append(f"sources/{h}.lean: {e['name']} is not its last theorem")
    return bad


def check_pre_records_in_git(idx: dict) -> str:
    """The pre-fix records against `git show PRE_COMMIT:HARTEN_RESULTS`, when history is there."""
    try:
        parent = subprocess.run(["git", "rev-parse", f"{FIX_COMMIT}^"], cwd=ROOT, capture_output=True, text=True,
                                check=True).stdout.strip()
        old = json.loads(subprocess.run(["git", "show", f"{PRE_COMMIT}:{HARTEN_RESULTS}"], cwd=ROOT,
                                        capture_output=True, text=True, check=True).stdout)["theorems"]
    except (subprocess.CalledProcessError, FileNotFoundError, json.JSONDecodeError):
        return "not checked against git (no history here)"
    if parent != PRE_COMMIT:
        return f"FAIL: the parent of {FIX_COMMIT} is {parent}, not {PRE_COMMIT}"
    for uid in PAIRED:
        e = idx["paired"][uid]["pre"]
        rec = old.get(e["sha"])
        if rec is None or {k: rec[k] for k in e["record"]} != e["record"]:
            return f"FAIL: {uid}: pre-fix record differs from {PRE_COMMIT}:{HARTEN_RESULTS}"
    return f"checked against {PRE_COMMIT[:8]}:{HARTEN_RESULTS}"


# ---------------------------------------------------------------- rendering

def split_top(text: str, sep: str) -> list[str]:
    """Split at `sep` outside brackets."""
    out, depth, start, i = [], 0, 0, 0
    while i < len(text):
        c = text[i]
        if c in "([{⟨":
            depth += 1
        elif c in ")]}⟩":
            depth -= 1
        elif depth == 0 and text.startswith(sep, i):
            out.append(text[start:i])
            i += len(sep)
            start = i
            continue
        i += 1
    out.append(text[start:])
    return out


def pieces(stmt: str) -> list[tuple[str, str]]:
    """(label, text) of the statement's parts, each a substring of it: the binders, each hypothesis, the conclusion."""
    body, neg = stmt, False
    if stmt.startswith("¬ (") and stmt.endswith(")"):
        body, neg = stmt[3:-1], True
    out = [("negation of", "¬ (...)")] if neg else []
    rest = body
    m = re.match(r"(∀ [^,]*?, )", rest)
    while m:
        out.append(("binder", m.group(1).strip()))
        rest = rest[m.end():]
        parts = split_top(rest, " → ")
        # a nested binder (`∀ w : Fin 5 → ℝ, ...`) ends the hypotheses: its own arrows are not hypotheses
        j = next((k for k, x in enumerate(parts) if x.startswith("∀ ")), len(parts) - 1)
        for h in parts[:j]:
            out.append(("hypothesis", h))
        rest = " → ".join(parts[j:])
        m = re.match(r"(∀ [^,]*?, )", rest)
    out.append(("conclusion", rest))
    for label, t in out:
        assert label == "negation of" or t in stmt, (label, t)
    return out


def decode(text: str) -> str:
    """Part 4: the layout's names put in by a script (an aid only)."""
    t = re.sub(r"\(\((-?\d+) : ℝ\) / (\d+)\)", r"(\1/\2)", text)
    t = re.sub(r"\((-?\d+) : ℝ\)", lambda m: m.group(1) if not m.group(1).startswith("-") else f"({m.group(1)})", t)
    t = re.sub(r"\(w (\d)\)", lambda m: STENCIL[int(m.group(1))], t)
    t = re.sub(r"\((qm2|qm1|q0|qp1|qp2) 0\)", lambda m: SLOT[m.group(1)], t)
    t = re.sub(r"\(q 0\)", "u", t)
    return t


def layout_rows(stmt: str) -> list[str]:
    rows = []
    if "(w " in stmt:
        rows += [f"  w {k} ↦ {s}" for k, s in enumerate(STENCIL)]
    if re.search(r"\(q(m2|m1|0|p1|p2) 0\)", stmt):
        rows += [f"  {q} 0 ↦ {s}" for q, s in SLOT.items()]
    if "(q 0)" in stmt:
        rows.append("  q 0 ↦ the state: u, and each of uL, uR (and uLL, uRR) of a numerical flux, at a constant state")
    if "(fun um1 u0 up1 : ℝ => " in stmt:
        rows += [f"  {s} ↦ {s}" for s in ("um1", "u0", "up1")]
    if "(fun u : ℝ => " in stmt:
        rows.append("  u (of `fun u : ℝ => ...`) ↦ one state of the stencil")
    rows.append("  lam ↦ lam (dt/dx)")
    return rows


def divides_by_lam(stmt: str) -> bool:
    """Whether some division in the statement has `lam` in its denominator (the update is then undefined at lam = 0)."""
    for m in re.finditer(r" / ", stmt):
        i, depth = m.end(), 0
        j = i
        while j < len(stmt):
            depth += stmt[j] in "(" and 1 or stmt[j] in ")" and -1 or 0
            j += 1
            if depth <= 0:
                break
        if "lam" in stmt[i:j]:
            return True
    return False


def meaning_line(kind: str) -> str:
    from physverify.claimkinds import KINDS
    m = KINDS[kind]["meaning"]
    if kind == "consistent":
        return "the conclusion is an identity between two real expressions; the registry names no meaning theorem"
    return (f"the registry names `{m}` (Scheme.lean) as this kind's meaning theorem" if m else
            "the registry names no meaning theorem for this kind: the conclusion's predicate is read by its "
            "definition in Scheme.lean")


def render(u: dict, stmts: list[tuple[str, str]]) -> bytes:
    tag = u["tag"]
    var = tag.replace("-", "_")
    L = [f"/-! # {tag}\n",
         f"spec: common/specs/{tag}.json, claim kind `{u['claim']}`",
         f"layer: scalar scheme; the statement is written against the Lean module `{MODULE}`",
         "",
         "Variable layout (Lean term ↦ spec symbol), as the statement writer assigns it.",
         "Do not trust this table: check it against the spec format and the Lean definitions (`step`, `stepSum`).",
         ""]
    L += layout_rows(" ".join(s for _, s in stmts))
    L.append("\nThis file is not compiled. Part 1 is the statement" + (
        " (two theorems: the second says that every square-root argument in the first is >= 0 under the same "
        "hypotheses)" if len(stmts) > 1 else "") + ". Part 2 names its pieces. Part 3 says what the library gives")
    L.append("from its conclusion. Part 4 is part 1 with the layout's names put in by a script: an aid only, check it")
    L.append("against part 1.\n-/\n")
    L.append(f"import {MODULE}\nopen PhysVerify PhysVerify.Scheme\n")
    L.append("-- 1. The statement.")
    for k, (_, s) in enumerate(stmts):
        L.append(f"def {var}_statement{'' if k == 0 else f'_{k + 1}'} : Prop :=\n  {s}\n")
    L.append("-- 2. Its pieces (each occurs verbatim in part 1).")
    for k, (_, s) in enumerate(stmts):
        if len(stmts) > 1:
            L.append(f"--   of {var}_statement{'' if k == 0 else f'_{k + 1}'}:")
        for label, t in pieces(s):
            if len(t) > LONG:
                t = (f"the rest of part 1 after the last hypothesis ({len(t)} characters), beginning "
                     f"{t[:LONG_HEAD]} ...")
            L.append(f"--   {label}: {t}")
    L.append("")
    L.append(f"-- 3. The library and the claim kind: {meaning_line(u['claim'])}.")
    L.append("")
    L.append("/-! 4. Decoded (aid only)\n")
    for k, (_, s) in enumerate(stmts):
        L.append(f"{var}_statement{'' if k == 0 else f'_{k + 1}'} =\n  {decode(s)}\n")
    L.append("-/\n")
    return "\n".join(L).encode()


def spec_file(spec: dict) -> bytes:
    """The spec as the checker reads it for this unit, top-level `name` dropped, then build_v2's redaction."""
    spec = {k: v for k, v in spec.items() if k != "name"}
    return build_v2.redact_spec(json.dumps(spec, ensure_ascii=False).encode())


# ---------------------------------------------------------------- common/

LIB_FILES = ["Scheme.lean"]
CLAIMKINDS = ("The claim kinds: what each claim means",
              "Quoted verbatim from the repository, with file:line: the registry of claim kinds, which fixes what "
              "each kind means. This is the meaning the Lean statements must state.",
              [("physverify/claimkinds.py", 10, 19, "text", "Fields of a registry entry"),
               ("physverify/claimkinds.py", 47, 60, "python", "consistent, conservative, positive_under_cfl"),
               ("physverify/claimkinds.py", 73, 77, "python", "monotone_under_cfl"),
               ("physverify/claimkinds.py", 122, 132, "python", "tvd_under_cfl, local_max_principle_under_cfl")])
SPECFORMAT = ("The spec language: how a scheme spec is read",
              "Quoted verbatim from the repository's spec-format document, with file:line: what the fields of a "
              "scalar spec mean, the variables with a fixed meaning, and what the CFL keys claim. The spec "
              "copies in this bundle have their top-level `name` (a title the checker does not read) and three "
              "per-claim fields that record the spec author's own assessment removed. Nothing else differs from the "
              "repository.",
              [("docs/spec-format.md", 42, 50, "text", "Scalar schemes"),
               ("docs/spec-format.md", 271, 294, "text", "Variables with a fixed meaning"),
               ("docs/spec-format.md", 313, 327, "text", "CFL keys and the sign of lam"),
               ("docs/spec-format.md", 330, 333, "text", "CFL keys and the sign of lam (continued)"),
               ("docs/spec-format.md", 339, 343, "text", "CFL keys and the sign of lam (continued)")])


def lib_files() -> dict[str, bytes]:
    out = {}
    for f in LIB_FILES:
        text, _ = build_v2.strip_proofs(build_v2.strip_comments((ROOT / "lean" / "PhysVerify" / f).read_text()))
        out[f"lib/PhysVerify/{f}"] = (build_v2.LIB_HEAD.format(f=f) + build_v2.tidy(text)).encode()
    return out


# ---------------------------------------------------------------- the brief (prompt-v2 with the edits below)

N_PLACEHOLDER = "{n}"
# (old, new, how many times it must occur), applied in order to build_v2.PROMPT before it is formatted
BRIEF_EDITS = [
    ("only the files staged under\n`/work/research/next-paper/g1enc-referee/v2/` (called \"the folder\" below): "
     "`common/` (specs, Lean library, two\nexcerpts) and one bundle of statement files, `bundles/<id>/statements/`.",
     "only the files staged under\n`/work/`: `/work/common/` (specs, the Lean library, two excerpts) and one bundle "
     "of statement files,\n`/work/bundles/x/statements/`.", 1),
    ("A physics checker reads a spec file (JSON) that describes a numerical integrator and makes a claim about it. "
     "For\neach of the 24 units below, the checker wrote a Lean 4 statement, the certificate statement, which is "
     "supposed to\nsay what the spec claims. {note}",
     "A physics checker reads a spec file (JSON) that describes a numerical scheme for a scalar conservation law and "
     "makes\nclaims about it. For each of the {n} units below, the checker wrote a Lean 4 statement which is "
     "supposed to say\nwhat the spec claims about the named claim kind, or, where the checker found the claim false, "
     "to say that it is\nfalse. {note}", 1),
    ("These statements are not written in the spec's own variables. They use a deep embedding: every formula from "
     "the\nspec is serialised as a term of the inductive type `Expr` (variables are `.var i`, indices into an "
     "environment\n`env : ℕ → ℝ`), its value is `Expr.eval env e`, and a certificate predicate (`DELVerified`, "
     "`DMomentumVerified`,\n`UpdateVerified`, `KernelVerified`, `UpdateOrderVerified`, `KernelOrderVerified`) says "
     "what holds on the domain `D`.\nA generic \"meaning theorem\" in the library then turns the certificate into "
     "the claim.",
     "These statements are written as real expressions: the update H of the scheme is a function of the five "
     "stencil\nvalues `w 0, ..., w 4` (or of five states `qm2, ..., qp2`), `lam` is a real variable, and a predicate "
     "of the\nlibrary (`NonnegComb`, `Conserves`, `TVD`, `LocalMaxPrinciple` in `Scheme.lean`) says what holds. A "
     "consistency\nstatement is an identity between two real expressions. A statement that begins with `¬` is a "
     "negation: it says\nthat what follows fails.", 1),
    ("- **(a) Encoding.** Is each `Expr` term the spec's formula, and nothing else? Check every formula: the "
     "discrete\n  Lagrangian `L_d`, each claimed update equation (lhs and rhs), the conserved quantity `J`, the "
     "update map `Phi` or\n  the kernel program `P` (target index and right-hand side of every assignment, in order), "
     "and the domain `D` (every\n  atom, nothing missing and nothing extra). Check the variables: which index stands "
     "for which spec symbol and time\n  level, and whether that agrees with the layout the Lean definitions actually "
     "use (`stepEnv` and `shift` in\n  `Discrete.lean`, `updateStep` in `Update.lean`, `exec` in `Kernel.lean`). "
     "Check the parameters, the index `hi`\n  that plays the role of the step `h`, and the order `p`. The dimension "
     "list `ctx` is secondary: say if it disagrees\n  with the spec's `symbols`. `R` (order claims only) is not a "
     "spec formula: the checker computed it, and the\n  statement asserts the identity `drift = h^(p+1) · R` on `D`. "
     "Check only that it is a polynomial in the right\n  variables; you need not derive it.",
     "- **(a) Encoding.** Is each real expression the spec's formula, and nothing else? Check the update H (from\n"
     "  `scheme.update`, or formed from `scheme.numerical_flux` as the spec format says), the numerical flux and the "
     "PDE\n  flux where they occur, the params, and every hypothesis: on `lam`, on the states, and the range of "
     "`nu = a*lam`\n  against the claim's parameter in the spec (`claims.positive_cfl`, `claims.tvd_cfl`): every "
     "endpoint, nothing\n  missing and nothing extra. Check the variables: which `w k` or state stands for which "
     "stencil value, and whether\n  that agrees with how the library applies H (`step` and `stepSum` in "
     "`Scheme.lean`).", 1),
    ("- **(b) Meaning.** Does the conclusion in part 3 follow from part 1 by the named meaning theorem? Check it "
     "against the\n  theorem's own statement in `lib/`. Does that conclusion say what the claim kind means for this "
     "spec\n  (`claimkinds-excerpt.md`: the gloss and the quantifier)? Look for gaps: quantifier scope, extra or "
     "missing\n  hypotheses, side conditions such as \"no junk values\", what counts as a trajectory or an orbit, "
     "and whether the\n  theorem says less or more than the kind.",
     "- **(b) Meaning.** Does the statement say what the claim kind means for this spec (`claimkinds-excerpt.md`: "
     "the\n  gloss and the quantifier, with the claim's parameter read from the spec)? Read each predicate by its "
     "definition\n  in `common/lib/PhysVerify/Scheme.lean`. Look for gaps: quantifier scope, extra or missing "
     "hypotheses, the range\n  of the CFL number (its endpoints, the sign of `lam`), side conditions such as \"no "
     "junk values\" (division by 0,\n  square roots), and whether the statement says less or more than the kind. "
     "For a negation: does it say that the\n  spec's claim fails?", 1),
    ("- Each spec may make several claims; judge only the one named by the unit (`claims[i]`, counted from 0).\n"
     "- `spec-format-excerpt.md` defines how a spec file is read: time levels `x_0, x_1, x_2`, `h > 0` added to "
     "every\n  domain, update-map steps and kernel assignments run in order, and the expression grammar. Use it to "
     "read the specs.\n  Where it describes the Lean side, treat that as a claim to check.",
     "- Each spec may name several claims; judge only the claim kind named by the unit.\n"
     "- `spec-format-excerpt.md` defines how a scheme spec is read: the stencil names, `lam` = dt/dx, how a "
     "numerical\n  flux gives the update, and what the CFL range keys claim. Use it to read the specs.", 1),
    ("- `bundles/<id>/statements/<tag>.lean`: one per unit. A header (spec, claim index, kind, Lean module), then "
     "four\n  parts:\n  1. the certificate statement;\n  2. its pieces as named definitions (`Ld`, `D`, `J`, `cs`, "
     "`Phi`, `P`, `R`, `n`, `hi`, `p`, `ctx`; each one occurs\n     verbatim in part 1);\n  3. the claim as the "
     "meaning theorem states it, written with those names;\n  4. an infix decoding of the `Expr` terms with the "
     "spec's names (an aid only).\n  The files are not meant to compile as they stand.\n"
     "- `common/specs/variational/*.json`, `common/specs/kernels/*.json`: the spec files.\n"
     "- `common/lib/PhysVerify/*.lean`: the Lean library, with every proof replaced by `sorry` and every comment "
     "removed.\n  `Expr.lean`, `Discrete.lean`, `Update.lean`, `Kernel.lean` and `UpdateOrder.lean` are otherwise "
     "complete.\n  `Deriv.excerpt.lean` and `EulerLagrange.excerpt.lean` hold only the definitions these statements "
     "use\n  (`Expr.vars`, `Expr.dir`, `Expr.deriv`, `Expr.diffOK`, `Expr.physOK`, `NoAccel`, `Claims`, `PhysOK`), "
     "cut from\n  the line ranges named in their headers.\n"
     "- `common/claimkinds-excerpt.md`, `common/spec-format-excerpt.md`: quoted from the checker's source, with "
     "file:line.",
     "- `bundles/x/statements/<tag>.lean`: one per unit. A header (spec, claim kind, Lean module, variable layout), "
     "then\n  four parts:\n  1. the statement (for some units two theorems: the second says that every square-root "
     "argument of the first\n     is >= 0 under the same hypotheses);\n  2. its pieces: the binders, each "
     "hypothesis and the conclusion (each occurs verbatim in part 1);\n  3. what the library gives from the "
     "conclusion's predicate, as the claim-kind registry names it;\n  4. part 1 with the stencil names put in by a "
     "script (an aid only).\n  The files are not meant to compile as they stand.\n"
     "- `common/specs/<tag>.json`: the spec of each unit, one file per unit.\n"
     "- `common/lib/PhysVerify/Scheme.lean`: the Lean module these statements use, with every proof replaced by "
     "`sorry`\n  and every comment removed; otherwise complete. It imports `PhysVerify.Harten`, which is not staged: "
     "no statement\n  uses it.\n"
     "- `common/claimkinds-excerpt.md`, `common/spec-format-excerpt.md`: quoted from the checker's source and its "
     "spec-format\n  document, with file:line.", 1),
    ("## The 24 units", "## The {n} units", 1),
    ("1. Read `lib/` first: `Expr` and `Expr.eval`, then each certificate predicate and each meaning theorem used "
     "above.\n   Work out the variable layout from the definitions themselves.\n2. For each unit, read the spec and "
     "part 1 of its statement file. Map every `.var i` to a spec symbol and level.\n   Compare each formula with the "
     "spec string node by node, using the grammar in `spec-format-excerpt.md`. For update\n   maps written as "
     "several steps, compose the steps yourself. For kernels, check every assignment's target and\n   its position "
     "in the program. Check every atom of `D` against the spec's `domain` (plus `h > 0`).\n3. Check part 3 against "
     "the meaning theorem's statement and against the claim kind.",
     "1. Read `common/lib/PhysVerify/Scheme.lean` first: `step`, `stepSum`, and each predicate used in part 1. Work "
     "out\n   the stencil layout from the definitions themselves.\n2. For each unit, read the spec and part 1 of its "
     "statement file. Map every `w k` (or state) to a stencil value.\n   Compare each expression with the spec "
     "string node by node. Where the spec gives a numerical flux, form the\n   update yourself. Check every "
     "hypothesis, and the range of `lam`, against the claim's parameter in the spec.\n3. Check the statement "
     "against the claim kind's gloss and quantifier.", 1),
    ('      "tag": "var-oscillator-midpoint-c0-del",\n      "spec": "specs/variational/oscillator-midpoint.json",\n'
     '      "claim_index": 0,\n      "kind": "del_equations",',
     '      "tag": "u01",\n      "spec": "common/specs/u01.json",\n      "kind": "the claim kind, as in the table",', 1),
    ("Give all 24 units, in the order of the table above.", "Give all {n} units, in the order of the table above.",
     1),
    # revision 2: the monotone_under_cfl units (edits 12-15 act on the text the edits above give)
    ("(or of five states `qm2, ..., qp2`), `lam` is a real variable, and a predicate of the\nlibrary (`NonnegComb`, "
     "`Conserves`, `TVD`, `LocalMaxPrinciple` in `Scheme.lean`) says what holds.",
     "(or of five states `qm2, ..., qp2`, or, in a `MonotoneOn3` statement, of the three\nstencil values `um1 u0 "
     "up1`), `lam` is a real variable, and a predicate of the library (`NonnegComb`, `Conserves`,\n`TVD`, "
     "`LocalMaxPrinciple`, `MonotoneOn3` in `Scheme.lean`) says what holds.", 1),
    ("and the range of `nu = a*lam`\n  against the claim's parameter in the spec (`claims.positive_cfl`, "
     "`claims.tvd_cfl`): every endpoint, nothing\n  missing and nothing extra.",
     "and the range of `nu = a*lam`\n  (or the bound on the states) against the claim's parameter in the spec "
     "(`claims.positive_cfl`, `claims.tvd_cfl`,\n  `claims.monotone_cfl`; the spec format's CFL table says what each "
     "key bounds): every endpoint, nothing missing\n  and nothing extra.", 1),
    ("the range\n  of the CFL number (its endpoints, the sign of `lam`), side conditions such as \"no junk values\" "
     "(division by 0,\n  square roots), and whether the statement says less or more than the kind. For a negation: "
     "does it say that the\n  spec's claim fails?",
     "the range\n  of the CFL number or the CFL bound (its endpoints, the sign of `lam`), side conditions such as \"no "
     "junk\n  values\" (division by 0, square roots), and whether the statement says less or more than the kind. For "
     "a\n  negation: does it say that the spec's claim fails?", 1),
    ("flux gives the update, and what the CFL range keys claim.", "flux gives the update, and what the CFL keys claim.",
     1),
    # revision 3: one standard for "match", stated in the brief (MATCH_RULE, verbatim) right after the (a) and (b)
    # bullets (16), and (a)'s "nothing missing and nothing extra" judged by it (17)
    ("  negation: does it say that the spec's claim fails?\n\n",
     "  negation: does it say that the spec's claim fails?\n\n" + textwrap.fill(
         "**Match rule** (both parts, and the verdict). " + MATCH_RULE, width=116, break_long_words=False,
         break_on_hyphens=False) + "\n\n", 1),
    ("key bounds): every endpoint, nothing missing\n  and nothing extra. Check the variables: which `w k` or state "
     "stands for which stencil value, and whether\n  that agrees with how the library applies H (`step` and "
     "`stepSum` in `Scheme.lean`).",
     "key bounds): every endpoint, nothing missing\n  and nothing extra, as judged by the match rule below. Check "
     "the variables: which `w k` or state stands for\n  which stencil value, and whether that agrees with how the "
     "library applies H (`step` and `stepSum` in\n  `Scheme.lean`).", 1),
]


def prompt(units: list[dict]) -> bytes:
    text = build_v2.PROMPT
    for old, new, times in BRIEF_EDITS:
        assert text.count(old) == times, (old[:60], text.count(old))
        text = text.replace(old, new)
    table = "\n".join(f"| {u['tag']} | common/specs/{u['tag']}.json | {u['claim']} |"
                      for u in sorted(units, key=lambda u: u["tag"]))
    text = text.replace("| tag | spec | claim |", "| tag | spec | claim kind |", 1)
    return text.format(note=build_v2.PROOFS_NOTE, table=table, n=len(units)).encode()


# ---------------------------------------------------------------- the key

def ambiguity(u: dict) -> str | None:
    """The AMBIGUOUS entry of a unit (revisions 1, 2), or None for a scored unit."""
    if u["role"] == "standing" and (u["uid"], u["ci"]) in AMBIGUOUS_TARGETS:
        return "nu0-pole"
    if u["role"] == "decoy" and u["claim"] in AMBIGUOUS_DECOY_KINDS and (u["uid"], u["ci"]) not in VACUOUS_DECOYS:
        return "lam-unstated"
    return None


def decoy_group(u: dict) -> str | None:
    """The DECOY_GROUPS entry of a scored decoy (revision 2), None for every other unit."""
    if u["role"] != "decoy" or ambiguity(u):
        return None
    if u.get("gluing"):
        return "monotone"
    return "lam-vacuous" if (u["uid"], u["ci"]) in VACUOUS_DECOYS else "negation"


def rule_clause(u: dict, bundle: str) -> str:
    """The RULE_CLAUSES entry that decides a unit's expected verdict in one bundle (revision 3). The paired units'
    fixed text (F) states the closed range itself, nu = a*lam with a = 1: translation."""
    if ambiguity(u):
        return "ambiguous"
    if u["role"] == "paired" and bundle == F_ID:
        return "translation"
    return RULE_CLAUSE_OF[decoy_group(u) or u["error"]]


def check_ambiguous(units: list[dict], idx: dict) -> list[str]:
    """The ambiguous targets, named by identity, are exactly the nu = 0 targets whose statement divides by lam."""
    rule = sorted((u["uid"], u["ci"]) for u in units if u["role"] == "standing"
                  and u["error"] in ("pos-nu0", "tvd-nu0") and divides_by_lam(statements(u, idx, "fixed")[0][1]))
    return [] if rule == sorted(AMBIGUOUS_TARGETS) else [f"ambiguous targets {sorted(AMBIGUOUS_TARGETS)} != {rule}"]


LAM = re.compile(r"(?<![A-Za-z0-9_])lam(?![A-Za-z0-9_])")


def check_vacuous(units: list[dict], idx: dict, specs: dict) -> list[str]:
    """The scored conservative / consistent decoys, named by identity, are exactly those whose every theorem is
    `∀ (lam : ℝ), 0 < lam → Q` with lam not in Q, and whose spec's numerical flux or update has no lam (revision 2)."""
    rule = []
    for u in units:
        if u["role"] != "decoy" or u["claim"] not in AMBIGUOUS_DECOY_KINDS:
            continue
        head = "∀ (lam : ℝ), 0 < lam → "
        stm = [s for _, s in statements(u, idx, "fixed")]
        sch = specs[u["uid"]]["scheme"]
        flux = sch.get("numerical_flux", sch.get("update", ""))
        if all(s.startswith(head) and not LAM.search(s[len(head):]) for s in stm) and not LAM.search(flux):
            rule.append((u["uid"], u["ci"]))
    return [] if sorted(rule) == sorted(VACUOUS_DECOYS) else [f"vacuous decoys {sorted(VACUOUS_DECOYS)} != {rule}"]


MONO = re.compile(r"∀ lam : ℝ, 0 < lam → MonotoneOn3 \(fun u : ℝ => 0 ≤ \(\(-1 : ℝ\) \* lam \* u \+ (?P<c1>.+?)\) ∧ "
                  r"0 ≤ \(lam \* u \+ (?P<c2>.+?)\)\) \(fun um1 u0 up1 : ℝ => .*\)")


def lean_number(t: str):
    """`(1 : ℝ)` or `((1 : ℝ) / 3)` as a Fraction, else None."""
    from fractions import Fraction
    m = re.fullmatch(r"\((-?\d+) : ℝ\)", t) or re.fullmatch(r"\(\((-?\d+) : ℝ\) / (\d+)\)", t)
    return None if not m else Fraction(int(m.group(1)), int(m.group(2)) if m.lastindex == 2 else 1)


def check_monotone(units: list[dict], idx: dict, specs: dict) -> list[str]:
    """The monotone decoys (revision 2): scalar, each on a spec file no other unit uses, with a spec no other unit
    has; f = u^2/2 (f'(u) = u); the statement `∀ lam : ℝ, 0 < lam → MonotoneOn3 C (fun um1 u0 up1 => H)` with
    C u = 0 ≤ -lam*u + c ∧ 0 ≤ lam*u + c, c the spec's `claims.monotone_cfl` (DECOYS.md)."""
    from fractions import Fraction
    from physverify.schemes import systems
    bad = []
    mono = [u for u in units if u.get("gluing")]
    if sorted(u["uid"] for u in mono) != sorted(MONOTONE):
        bad.append(f"monotone units {[u['uid'] for u in mono]} != {MONOTONE}")
    for u in mono:
        spec = specs[u["uid"]]
        others = [x for x in units if x is not u]
        if u["file"][0] in {x["file"][0] for x in others}:
            bad.append(f"{u['uid']}: its spec file is the spec file of another unit")
        if spec_file(spec) in {spec_file(specs[x["uid"]]) for x in others}:
            bad.append(f"{u['uid']}: its spec is the spec of another unit")
        if systems.is_system(spec) or spec["pde"]["flux"] != "u^2/2":
            bad.append(f"{u['uid']}: not a scalar spec with flux u^2/2")
        stm = statements(u, idx, "fixed")
        m = MONO.fullmatch(stm[0][1]) if len(stm) == 1 else None
        c = Fraction(spec["claims"]["monotone_cfl"])
        if not m or lean_number(m["c1"]) != c or lean_number(m["c2"]) != c:
            bad.append(f"{u['uid']}: the statement's condition is not 0 <= -lam*u + c and 0 <= lam*u + c, c = {c}")
    return bad


def key(units: list[dict], idx: dict) -> dict:
    rows = []
    for b in BUNDLE_IDS:
        for u in sorted(units, key=lambda u: u["tag"]):
            if u["role"] == "paired":
                cls = "paired-pre" if b == P_ID else "paired-fixed"
                expect = "mismatch" if b == P_ID else "match"
            elif u["role"] == "standing":
                cls, expect = "standing", "mismatch"
            else:
                cls, expect = "decoy", "match"
            amb = ambiguity(u)
            row = {"bundle": b, "tag": u["tag"], "mutated": expect == "mismatch", "expected": expect,
                   "class": "ambiguous" if amb else cls, "operator": u["error"] or f"decoy:{u['claim']}",
                   "scored": amb is None, "rule_clause": rule_clause(u, b)}
            if amb:
                row["other_reading"] = AMBIGUOUS[amb]["other_reading"]
            rows.append(row)
    def clause(u: dict):
        c = {b: rule_clause(u, b) for b in BUNDLE_IDS}
        return c[P_ID] if c[P_ID] == c[F_ID] else c

    return {"design": {"arm": "G1-enc 10.ii (natural errors)", "revision": 3, "bundles": list(BUNDLE_IDS),
                       "match_rule": MATCH_RULE, "match_rule_sha256": sha256(MATCH_RULE.encode()),
                       "bundle_meaning": {P_ID: "P: pre-fix text of the paired units", F_ID: "F: fixed text"},
                       "store": STORE, "fix_commit": FIX_COMMIT, "seed": SEED, "tag_seed": TAG_SEED,
                       "note": "`mutated` is score.py's name for 'expected verdict mismatch'; nothing here is "
                               "mutated: every statement is one Lean accepted. Rows with `scored: false` (class "
                               "`ambiguous`) are reported apart and never counted as a catch, a miss or a false "
                               "alarm; `expected` is the verdict recorded before revision 1, `other_reading` the "
                               "verdict the other reading gives (`ambiguous`). `rule_clause` (revision 3) names the "
                               "clause of `match_rule` that decides the expected verdict (`rule_clauses`); on a unit "
                               "it is one string, or one per bundle where they differ (the paired units)."},
            "errors": ERRORS,
            "rule_clauses": RULE_CLAUSES,
            "ambiguous": AMBIGUOUS,
            "decoy_groups": DECOY_GROUPS,
            "units": {u["tag"]: {"uid": u["uid"], "claim_index": u["ci"], "claim": u["claim"],
                                 "verdict": u["verdict"], "role": u["role"], "error": u["error"],
                                 "scored": ambiguity(u) is None, "ambiguous": ambiguity(u),
                                 "decoy_group": decoy_group(u), "rule_clause": clause(u),
                                 "spec_file": u["file"][0], "override": json.loads(u["file"][1]),
                                 "theorems": u["theorems"] or (
                                     [idx["gluing"][u["uid"]]["name"]] if u.get("gluing") else None),
                                 "divides_by_lam": divides_by_lam(statements(u, idx, "fixed")[0][1])}
                      for u in sorted(units, key=lambda u: u["tag"])},
            "rows": rows}


# ---------------------------------------------------------------- main

def bundle_listing(b: str) -> list[str]:
    """Referee-visible files of one bundle, relative to this folder, as staged (common/ and the bundle's statements)."""
    return sorted([f"common/{p}" for p in files_under(COMMON)] +
                  [f"bundles/{b}/statements/{p}" for p in files_under(BUNDLES / b / "statements")], key=str.encode)


def files_under(d: Path) -> list[str]:
    return sorted((p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file()), key=str.encode) \
        if d.is_dir() else []


def scan_all(paths: list[Path], allowed: set[str]) -> list[str]:
    hits, _ = build_v2.scan(paths, allowed)
    for p in paths:
        text = p.read_text()
        for tok in EXTRA_FORBIDDEN:
            for m in re.finditer(re.escape(tok), text):
                line = text.count("\n", 0, m.start()) + 1
                hits.append(f"{p.relative_to(ROOT)}:{line}: {tok!r} in {text[max(0, m.start() - 30):m.end() + 30]!r}")
    return hits


def build() -> tuple[dict[Path, bytes], list[dict], list[str]]:
    st = store()
    units = tagged(select(st))
    idx = sources()
    specs = sign_cover().unit_specs({u["uid"] for u in units})
    bad = check_sources(units, idx, st) + check_ambiguous(units, idx)
    if not [x for x in bad if "gluing" in x or "monotone3" in x]:
        bad += check_vacuous(units, idx, specs) + check_monotone(units, idx, specs)
    want: dict[Path, bytes] = {HERE / "prompt.md": prompt(units)}
    common = {**lib_files(), "claimkinds-excerpt.md": build_v2.md_excerpt(*CLAIMKINDS),
              "spec-format-excerpt.md": build_v2.md_excerpt(*SPECFORMAT)}
    for u in units:
        common[f"specs/{u['tag']}.json"] = spec_file(specs[u["uid"]])
    want.update({COMMON / k: v for k, v in common.items()})
    texts = {}
    for b, version in ((P_ID, "pre"), (F_ID, "fixed")):
        for u in units:
            stm = statements(u, idx, version)
            texts[(b, u["tag"])] = [s for _, s in stm]
            want[BUNDLES / b / "statements" / f"{u['tag']}.lean"] = render(u, stm)
    # the both-versions rule and the design: P and F differ exactly in the paired units, and nowhere else
    for u in units:
        same = texts[(P_ID, u["tag"])] == texts[(F_ID, u["tag"])]
        if same == (u["role"] == "paired"):
            bad.append(f"{u['tag']}: P and F statements {'equal' if same else 'differ'}, role {u['role']}")
    allst = [s for u in units if u["role"] != "paired" for s in texts[(P_ID, u["tag"])]]
    if len(set(allst)) != len(allst):
        bad.append("two units share a statement text")
    want[HERE / "key.json"] = (json.dumps(key(units, idx), indent=1, ensure_ascii=False) + "\n").encode()
    return want, units, bad


def main() -> int:
    check = "--check" in sys.argv
    want, units, bad = build()
    for p, data in want.items():
        if check:
            if not p.is_file() or p.read_bytes() != data:
                bad.append(f"differs: {p.relative_to(ROOT)}")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
    if not check:
        for d in (COMMON, BUNDLES):
            for p in d.rglob("*"):
                if p.is_file() and p not in want:
                    p.unlink()
    stray = [p for d in (COMMON, BUNDLES) for p in d.rglob("*") if p.is_file() and p not in want]
    bad += [f"stray file: {p.relative_to(ROOT)}" for p in stray]
    sizes = {}
    for b in BUNDLE_IDS:
        sizes[b] = sum((HERE / x).stat().st_size for x in bundle_listing(b)) + len(want[HERE / "prompt.md"])
        if sizes[b] > SIZE_LIMIT:
            bad.append(f"{b}: {sizes[b]} bytes > {SIZE_LIMIT}")
    scanned = [HERE / "prompt.md"] + sorted({HERE / x for b in BUNDLE_IDS for x in bundle_listing(b)})
    hits = scan_all(scanned, build_v2.lib_identifiers())
    bad += hits
    git_note = check_pre_records_in_git(sources())
    if git_note.startswith("FAIL"):
        bad.append(git_note)
    manifest = {"store": STORE, "fix_commit": FIX_COMMIT, "seed": SEED, "bundle_bytes": sizes,
                "units": {r: sum(1 for u in units if u["role"] == r) for r in ("paired", "standing", "decoy")},
                "scored": {r: sum(1 for u in units if u["role"] == r and ambiguity(u) is None)
                           for r in ("paired", "standing", "decoy")},
                "ambiguous": {a: sorted(u["tag"] for u in units if ambiguity(u) == a) for a in AMBIGUOUS},
                "decoy_groups": {g: sorted(u["tag"] for u in units if decoy_group(u) == g) for g in DECOY_GROUPS},
                "scan": {"tokens": build_v2.FORBIDDEN + EXTRA_FORBIDDEN, "files": len(scanned)},
                "files_sha256": {str(p.relative_to(HERE)): sha256(want[p]) for p in sorted(want)}}
    mtext = (json.dumps(manifest, indent=1, ensure_ascii=False) + "\n").encode()
    mpath = HERE / "MANIFEST.json"
    if check:
        if not mpath.is_file() or mpath.read_bytes() != mtext:
            bad.append("differs: MANIFEST.json")
    else:
        mpath.write_bytes(mtext)
    print(f"units: {manifest['units']}; bundles: {', '.join(f'{b} {sizes[b]} B' for b in BUNDLE_IDS)}")
    print(f"scan: {len(scanned)} files, {len(manifest['scan']['tokens'])} tokens, {len(hits)} hits; pre-fix records "
          f"{git_note}")
    for x in bad:
        print(x)
    print("ok" if not bad else f"{len(bad)} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
