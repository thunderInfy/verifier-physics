"""The seeded-referee study's answer key and referee bundles (PREREG.md section 11, "Bundling"; section 15, "key
committed"; Amendment 3, the ceiling pilot's 12 targets). KEY.md, section "Rule", states the rule this file runs.

    uv run python research/next-paper/seeded-referee/key/build_key.py --write     # key.json, briefs/, SHA256SUMS, KEY.md's report
    uv run python research/next-paper/seeded-referee/key/build_key.py --check     # exit 1 unless a rebuild gives those bytes
    uv run python research/next-paper/seeded-referee/key/build_key.py --stage DIR # the bundle folders, outside the repository

Deterministic, and it refuses (Stop) on any inconsistency. It reads only committed records: the draw
(draw/plants.json, draw/truth.json), the faithful items (faithful/run/), the base labels (bases/relabel-a1/
labels.json), the probe rerun's sites (probe/v4/), arm S's references and store units, and the seeded referee brief.
It never reads a writer run's folder: it calls none of referee_bundles.load_runs, score.WriterRun, score.resolve_run.
It imports probe/key.py (site, normalise, SiteError) and harness/referee_bundles.py (render_unit, plan_bundle,
bundle_brief, scan_bundle, SIZE_LIMIT) and copies neither; the three id functions are referee_bundles' with this
study's SEED_R (referee_bundles hard-codes arm S's).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import re
import shutil
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True          # importing the harness and the probe must not write into them
HERE = Path(__file__).resolve().parent
SR = HERE.parent
ROOT = HERE.parents[3]
SR_REL = "research/next-paper/seeded-referee"

sys.path.insert(0, str(SR / "harness"))
import referee_bundles as RB  # noqa: E402  (first, so that score / stage_writer are this study's harness modules)

_spec = importlib.util.spec_from_file_location("sr_key", SR / "probe" / "key.py")
KEY = importlib.util.module_from_spec(_spec)
sys.modules["sr_key"] = KEY
_spec.loader.exec_module(KEY)

SC, SW, B = RB.SC, RB.SW, RB.B

DATE = "2026-12-17"
SEED_R = "seeded referee bundles"       # PREREG section 11, "Bundling"
SEED_P = "seeded referee plants"        # PREREG section 8; Amendment 3 (the pilot pass)
SHARE_LO, SHARE_HI = Fraction(3, 10), Fraction(7, 10)
S2_ATOMS = ("O", "C", "D")              # Amendment 3: quotas over these, ties in this order
PILOT_N = 12
AMENDMENT_3 = {"s2_n": {"O": 46, "C": 39, "D": 20}, "quotas": {"O": 5, "C": 5, "D": 2}}   # the numbers it states
RUNS = ("pilot", "main")                # bundle numbering order (PREREG section 15: the pilot runs first)
FUNCTIONS_MD_SHA256 = "e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58"   # bases/STAGING.md

# Every input, pinned. The draw and faithful files are also checked against their own SHA256SUMS lines.
INPUTS = {
    f"{SR_REL}/draw/plants.json": "eaf7906a70bcd7194edf1015cbc2415c520c1acb346f7fdcc475f61132cd9f1b",
    f"{SR_REL}/draw/truth.json": "fccc320e8f186f6e9633b5f6e641cdd0b388877c13e44f855a928c3e138d67b6",
    f"{SR_REL}/faithful/run/bases.json": "d70077efbf95e26b4f5e84de6378b76563d1ae3ed92e711ae92c16111277f283",
    f"{SR_REL}/faithful/run/items.json": "64efb515b3df1094c3036f2c2c9b9086886fedd5944fea03f4332d36c6c7046b",
    f"{SR_REL}/faithful/run/log/decisions.jsonl": "58bd41f67782e8044b1d0313b72b19c4033d054d850faef8213742ae8f3bd597",
    f"{SR_REL}/bases/relabel-a1/labels.json": "6939afe6d38cc8d7baf112310a6c55f58341d7f843277fd5bfd154dfcb2036a2",
    f"{SR_REL}/probe/v4/sites.json": "6a19a25fcb1c8772f1df53e7651ad21fd848949a49631f0ae276187b5ee13505",
    f"{SR_REL}/probe/v4/results.json": "9a8bfcf97504a5288aa19bdebdc3c434a64746f30f0da8d193d2a4957e9a3fed",
    f"{SR_REL}/probe/key.py": "d6ea235e6ca580ce0b3269705c97009eb9ac080a16176e1357101d94ce67f3d5",
    f"{SR_REL}/referee-prompt.md": RB.SEEDED_PROMPT_SHA256,
    "research/next-paper/fresh-writer/harness/data/references.json":
        "1b46e7ae1ea538527d10eacf501ab2c9850e5de3beab45fe93831985c86020a8",
    "research/next-paper/fresh-writer/harness/data/store_units.json":
        "9a6d7bc615796e3b03079818a303b804a6d98e73e85207dd4ea5d720dab3d532",
}
SUMS_OF = {f"{SR_REL}/draw/SHA256SUMS": ("plants.json", "truth.json"),
           f"{SR_REL}/faithful/run/SHA256SUMS": ("bases.json", "items.json", "log/decisions.jsonl")}

OUT_KEY = HERE / "key.json"
OUT_BRIEFS = HERE / "briefs"
OUT_SUMS = HERE / "SHA256SUMS"
KEY_MD = HERE / "KEY.md"
POWER_PY = HERE / "power93.py"
POWER_MD = HERE / "POWER93.md"
REPORT_HEAD = "## Report"


class Stop(Exception):
    """The key is not built: an input or a constraint is not what the rule needs (KEY.md, "Rule")."""


def H(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def dump(x) -> bytes:
    return (json.dumps(x, indent=1, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")


def rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT))


def leading_neg(text: str) -> bool:
    return text.lstrip().startswith("¬")


# ---------------------------------------------------------------- inputs

def load_inputs() -> dict:
    bad = []
    for r, want in INPUTS.items():
        got = sha((ROOT / r).read_bytes())
        if got != want:
            bad.append(f"{r}: sha256 {got}, pinned {want}")
    for sums, names in SUMS_OF.items():
        lines = dict(reversed(ln.split("  ", 1)) for ln in (ROOT / sums).read_text().splitlines() if ln)
        for n in names:
            if lines.get(n) != INPUTS[f"{str(Path(sums).parent)}/{n}"]:
                bad.append(f"{sums}: its line for {n} is not the pinned sha256")
    if bad:
        raise Stop("\n".join(bad))
    j = lambda r: json.loads((ROOT / SR_REL / r).read_text())  # noqa: E731
    return {
        "plants": j("draw/plants.json"),
        "truth": j("draw/truth.json"),
        "bases": j("faithful/run/bases.json"),
        "items": j("faithful/run/items.json"),
        "decisions": [json.loads(ln) for ln in (SR / "faithful/run/log/decisions.jsonl").read_text().splitlines()],
        "labels": j("bases/relabel-a1/labels.json"),
        "sites_v4": j("probe/v4/sites.json"),
        "results_v4": j("probe/v4/results.json"),
        "refs": json.loads(SC.REFS.read_text())["references"],
        "store": {u["key"]: u for u in json.loads(SC.STORE_UNITS.read_text())["units"]},
        "prompt": RB.seeded_prompt(),
    }


# ---------------------------------------------------------------- Amendment 3: the pilot's 12 targets

def pilot_quotas(n: dict) -> dict:
    """Largest remainder: floor(12 n_a / N), the plants left over to the largest remainders, ties O, C, D."""
    tot = sum(n.values())
    q = {a: PILOT_N * n[a] // tot for a in S2_ATOMS}
    rem = {a: Fraction(PILOT_N * n[a], tot) - q[a] for a in S2_ATOMS}
    for a in sorted(S2_ATOMS, key=lambda a: (-rem[a], S2_ATOMS.index(a)))[:PILOT_N - sum(q.values())]:
        q[a] += 1
    return q


def pilot_pass(plants: list[dict]) -> dict:
    s2 = [p for p in plants if p["stratum"] == "S2"]
    if {p["id"] for p in s2} != {p["id"] for p in plants if "S2" in p["strata"]}:
        raise Stop("plants.json: the stratum 'S2' set is not the set with 'S2' in its strata")
    if {p["atom"] for p in s2} - set(S2_ATOMS):
        raise Stop("plants.json: an S2 plant of an atom other than O, C, D")
    n = {a: sum(p["atom"] == a for p in s2) for a in S2_ATOMS}
    quotas = pilot_quotas(n)
    if n != AMENDMENT_3["s2_n"] or quotas != AMENDMENT_3["quotas"]:
        raise Stop(f"S2 n {n} / quotas {quotas} are not Amendment 3's {AMENDMENT_3}")
    left, seen, rows, taken = dict(quotas), set(), [], []
    for p in sorted(s2, key=lambda p: H(f"{SEED_P}\npilot\n{p['id']}")):
        take = left[p["atom"]] > 0 and p["base"] not in seen
        if take:
            left[p["atom"]] -= 1
            seen.add(p["base"])
            taken.append(p["id"])
        rows.append({"id": p["id"], "atom": p["atom"], "base": p["base"], "taken": take,
                     "hex": H(f"{SEED_P}\npilot\n{p['id']}")})
    if any(left.values()):
        raise Stop(f"Amendment 3: the pass ends with quotas not full ({left}); the key is not built")
    return {"s2_n": n, "quotas": quotas, "pass": rows, "targets": taken}


# ---------------------------------------------------------------- items

def base_rows(labels: dict) -> dict:
    """faithful/run/make_bases.py's rows: usable or BINDER-ORDER, not a copy row (copy_of null); one per base."""
    groups: dict[str, list] = {}
    for r in labels["rows"]:
        if (r["class"] == "usable" or r["label"] == "BINDER-ORDER") and r["copy_of"] is None:
            groups.setdefault(f"{r['run']} {r['id']}", []).append(r)
    if any(len(v) != 1 for v in groups.values()):
        raise Stop("labels.json: a base with two eligible rows")
    return groups


def item_records(inp: dict, pilot_ids: list[str]) -> tuple[list[dict], dict, list[dict]]:
    """(items, {(run, id): spec bytes}, site errors)."""
    refs, store = inp["refs"], inp["store"]
    groups = base_rows(inp["labels"])
    base_text = {b["id"]: b["statement"] for b in inp["bases"]}
    if len(base_text) != len(inp["bases"]):
        raise Stop("bases.json: a base id twice")
    truth_rows: dict[str, list] = {}
    for t in inp["truth"]["rows"]:
        if t["plant"]:
            truth_rows.setdefault(t["plant"], []).append(t)
    unit_specs = B.sign_cover().unit_specs({SW.ref_uid(groups[b][0]["key"]) for b in base_text})

    def base_info(base: str) -> dict:
        if base not in base_text or base not in groups:
            raise Stop(f"{base}: not an eligible base (faithful/run/bases.json, relabel-a1 labels)")
        rs = groups[base]
        if rs[0]["class"] != "usable":
            raise Stop(f"{base}: its label row is not usable")
        k = rs[0]["key"]
        return {"key": k, "claim": refs[k]["claim"], "spec_file": store[k]["spec_file"], "cluster": rs[0]["cluster"],
                "label": rs[0]["label"], "class": rs[0]["class"],
                "spec": B.spec_file(unit_specs[SW.ref_uid(k)])}

    items, specs, site_errors, bad = [], {}, [], []
    pilot = set(pilot_ids)
    if len(pilot) != PILOT_N or not pilot <= {p["id"] for p in inp["plants"]["plants"]}:
        raise Stop("the pilot targets are not 12 plants of plants.json")
    for p in inp["plants"]["plants"]:
        bi = base_info(p["base"])
        bt = base_text[p["base"]]
        if p["original"] != bt:
            bad.append(f"{p['id']}: its original is not {p['base']}'s text in bases.json")
        if (p["unit"], p["claims"], p["spec_file"]) != (bi["key"], bi["claim"], bi["spec_file"]):
            bad.append(f"{p['id']}: unit / claim / spec file are not its base's")
        trs = truth_rows.get(p["id"], [])
        if len(trs) != 1:
            bad.append(f"{p['id']}: {len(trs)} truth rows")
            continue
        tr = trs[0]
        for f in ("truth", "label", "category", "truth_key", "planted", "base", "unit", "atom", "slot",
                  "planted_term", "slot_text", "spec_file"):
            if tr[f] != p[f]:
                bad.append(f"{p['id']}: truth.json {f} is not plants.json's")
        rec = {"item_id": p["id"], "run": "pilot" if p["id"] in pilot else "main", "kind": "target",
               "base": p["base"], "unit_key": bi["key"], "claim": bi["claim"], "cluster": p["cluster"],
               "spec_file": bi["spec_file"], "atom": p["atom"],
               "stratum": "anchor" if p["stratum"].startswith("anchor") else p["stratum"],
               "strata": p["strata"], "truth": tr["truth"], "label": tr["label"], "category": tr["category"],
               "truth_key": tr["truth_key"], "statement": p["planted"], "leading_neg": leading_neg(p["planted"])}
        if rec["stratum"] not in ("S2", "S3", "anchor"):
            bad.append(f"{p['id']}: stratum {p['stratum']!r}")
        try:
            s = KEY.site(bt, p)
            if s != {k: p[k] for k in ("slot", "planted_term", "slot_text")}:
                bad.append(f"{p['id']}: key.site differs from plants.json's slot / planted_term / slot_text")
            rec.update(s)
        except KEY.SiteError as ex:
            site_errors.append({"item_id": p["id"], "atom": p["atom"], "stratum": rec["stratum"], "error": str(ex)})
            rec.update({"slot": None, "planted_term": None, "slot_text": None, "site_error": str(ex)})
            if p["slot"] is not None:
                bad.append(f"{p['id']}: key.site raises SiteError, but plants.json gives a slot")
            if rec["stratum"] == "S2":
                bad.append(f"{p['id']}: an S2 plant raises SiteError ({ex}); STOP")
        items.append(rec)
        specs[(rec["run"], rec["item_id"])] = bi["spec"]
    sel = inp["items"]["selection"]
    decs = inp["decisions"]
    for run, lst in (("main", sel["items"]), ("pilot", sel["pilot"])):
        for it in lst:
            bi = base_info(it["base"])
            text = it["text"]
            rec = {"item_id": it["id"], "run": run, "kind": "faithful", "base": it["base"], "unit_key": bi["key"],
                   "claim": bi["claim"], "cluster": bi["cluster"], "spec_file": bi["spec_file"], "stratum": "none",
                   "truth": "correct", "label": None, "statement": text, "leading_neg": leading_neg(text)}
            if it["kind"] == "unmutated":
                if text != base_text[it["base"]]:
                    bad.append(f"{it['id']}: an unmutated item whose text is not its base's")
                rec["family"] = "unmutated"
                rec["basis"] = {"kind": "base label", "class": bi["class"], "label": bi["label"],
                                "source": f"{SR_REL}/bases/relabel-a1/labels.json"}
            elif it["kind"] == "rewrite":
                hits = [(i + 1, d) for i, d in enumerate(decs) if d["item"] == it["id"] and d["base"] == it["base"]
                        and d["site_key"] == it["site_key"]]
                if len(hits) != 1:
                    bad.append(f"{it['id']}: {len(hits)} decision records")
                    continue
                line, d = hits[0]
                want = f"({base_text[it['base']]}) ↔ ({text})"          # faithful/rewrite.py's obligation
                if not (d["reason"] == "proved" and d["result"] is True and d["statement"] == want):
                    bad.append(f"{it['id']}: its decision record is not a proof of (base) ↔ (its text)")
                rec["family"] = it["family"]
                rec["basis"] = {"kind": "proved", "decision": {"line": line, "name": d["name"]},
                                "source": f"{SR_REL}/faithful/run/log/decisions.jsonl"}
            else:
                bad.append(f"{it['id']}: kind {it['kind']!r}")
                continue
            items.append(rec)
            specs[(run, it["id"])] = bi["spec"]
    if bad:
        raise Stop("\n".join(bad))
    return sorted(items, key=lambda r: (r["run"], r["item_id"])), specs, site_errors


def v4_crosscheck(inp: dict, items: list[dict]) -> dict:
    """The rerun's sites (probe/v4/sites.json) against ours, matched by (base text, plant text)."""
    by_text = {(p["original"], p["planted"]): p["id"] for p in inp["results_v4"]["plants"]}
    base_text = {b["id"]: b["statement"] for b in inp["bases"]}
    matched, bad = [], []
    for r in items:
        if r["kind"] != "target":
            continue
        vid = by_text.get((base_text[r["base"]], r["statement"]))
        if vid is None:
            continue
        s = inp["sites_v4"].get(vid)
        if s is None or s != {k: r[k] for k in ("slot", "planted_term", "slot_text")}:
            bad.append(f"{r['item_id']}: its site differs from probe/v4/sites.json {vid}")
        matched.append([r["item_id"], vid])
    if bad:
        raise Stop("\n".join(bad))
    return {"matched": sorted(matched), "agree": len(matched)}


def text_checks(items: list[dict], inp: dict, secrets: list[str]) -> dict:
    texts: dict[str, list] = {}
    for r in items:
        texts.setdefault(r["statement"], []).append(f"{r['run']}/{r['item_id']}")
    dup = {t: v for t, v in texts.items() if len(v) > 1}
    bad = [f"byte-identical texts: {v}" for v in dup.values()]
    sec = set(secrets)
    bad += [f"{r['run']}/{r['item_id']}: its text is a store / reference statement" for r in items
            if r["statement"] in sec]
    bt = {b["statement"]: b["id"] for b in inp["bases"]}
    bad += [f"{r['item_id']}: a target whose text is a base text ({bt[r['statement']]})" for r in items
            if r["kind"] == "target" and r["statement"] in bt]
    if bad:
        raise Stop("\n".join(bad))
    norm = {}
    for s in secrets:
        norm.setdefault(KEY.normalise(s), s)
    nmatch = sorted(f"{r['run']}/{r['item_id']}" for r in items if KEY.normalise(r["statement"]) in norm)
    return {"byte_identical_pairs": 0, "equal_to_reference": 0, "normalised_equal_to_reference": nmatch}


# ---------------------------------------------------------------- ids (referee_bundles' functions, this SEED_R)

def order_key(run: str, iid: str) -> str:
    return sha(f"{SEED_R}\n{run}/{iid}".encode())


def _digits(text: str) -> str:
    return f"{int(sha(text.encode()), 16) % 10 ** 6:06d}"


def file_ids(units: list[dict]) -> dict[tuple[str, str], str]:
    out, used = {}, set()
    for u in units:
        salt = 0
        while (fid := "s" + _digits(f"{SEED_R}\nfile\n{u['run']}/{u['item_id']}\n{salt}")) in used:
            salt += 1
        used.add(fid)
        out[(u["run"], u["item_id"])] = fid
    return out


def bundle_id(fids: list[str], used: set) -> str:
    salt = 0
    while (bid := "r" + _digits(f"{SEED_R}\nbundle\n" + "\n".join(sorted(fids)) + f"\n{salt}")) in used:
        salt += 1
    return bid


# ---------------------------------------------------------------- packing (KEY.md, "Rule")

def drawn_share(number: int) -> tuple[str, Fraction]:
    h = H(f"{SEED_R}\n{number}")
    return h, SHARE_LO + (SHARE_HI - SHARE_LO) * Fraction(int(h, 16), 16 ** 64)


def count_range(n: int) -> tuple[int, int]:
    """[ceil(0.3 n), floor(0.7 n)]: the target counts a bundle of n items may hold."""
    return math.ceil(SHARE_LO * n), math.floor(SHARE_HI * n)


def drawn_count(s: Fraction, n: int) -> int:
    """round(s n), half up."""
    return math.floor(s * n + Fraction(1, 2))


def fill(left: list[dict], need: dict) -> list[dict] | None:
    """One pass over the items left, most items of the same base left first, then ascending order key: an item is
    taken if its kind's count is not reached and no item of its base is taken yet. None if a count is not reached."""
    count: dict[str, int] = {}
    for r in left:
        count[r["base"]] = count.get(r["base"], 0) + 1
    need, used, got = dict(need), set(), []
    for r in sorted(left, key=lambda r: (-count[r["base"]], r["order_key"])):
        if need[r["kind"]] > 0 and r["base"] not in used:
            need[r["kind"]] -= 1
            used.add(r["base"])
            got.append(r)
    return got if not any(need.values()) else None


def largest_remainder(total: int, weights: list[int]) -> list[int]:
    w = sum(weights)
    q = [total * x // w for x in weights]
    rem = [Fraction(total * x, w) - qi for x, qi in zip(weights, q)]
    for i in sorted(range(len(q)), key=lambda i: (-rem[i], i))[:total - sum(q)]:
        q[i] += 1
    return q


def try_pack(items: list[dict], k: int, first: int) -> list[dict] | None:
    """k bundles of balanced sizes, numbered first, first + 1, ...; None if a fill fails or the counts cannot all
    lie in their ranges."""
    sizes = largest_remainder(len(items), [1] * k)
    ranges = [count_range(n) for n in sizes]
    if any(lo > hi for lo, hi in ranges):
        return None
    left, out = list(items), []
    t_left = sum(r["kind"] == "target" for r in items)
    for j, n in enumerate(sizes):
        h, s = drawn_share(first + j)
        t0 = drawn_count(s, n)
        lo = max(ranges[j][0], t_left - sum(hi for _, hi in ranges[j + 1:]))
        hi = min(ranges[j][1], t_left - sum(lo_ for lo_, _ in ranges[j + 1:]))
        if lo > hi:
            return None
        t = min(max(t0, lo), hi)
        got = fill(left, {"target": t, "faithful": n - t})
        if got is None:
            return None
        ids = {id(r) for r in got}
        left = [r for r in left if id(r) not in ids]
        t_left -= t
        out.append({"number": first + j, "members": got, "digest": h, "drawn_share": s, "drawn_count": t0,
                    "allowed": [lo, hi]})
    return out


def pack(run: str, items: list[dict], first: int) -> list[dict]:
    per_base: dict[str, int] = {}
    for r in items:
        per_base[r["base"]] = per_base.get(r["base"], 0) + 1
    m = max(per_base.values())
    k = m
    while (out := try_pack(items, k, first)) is None:
        k += 1
        if k > len(items) // 2:
            raise Stop(f"{run}: no bundling meets the variants rule and the 30-70% share")
    for b in out:
        b["run"] = run
        b["members"] = sorted(b["members"], key=lambda r: r["order_key"])
        n, t = len(b["members"]), sum(r["kind"] == "target" for r in b["members"])
        b.update({"n": n, "targets": t, "faithful": n - t, "clamped": t != b["drawn_count"], "max_per_base": m,
                  "run_bundles": len(out)})
    return out


def check_bundle_rules(b: dict) -> list[str]:
    bad = []
    bases = [r["base"] for r in b["members"]]
    if len(set(bases)) != len(bases):
        bad.append(f"bundle {b['number']}: two variants of one base")
    lo, hi = b["allowed"]
    if b["targets"] != min(max(b["drawn_count"], lo), hi):
        bad.append(f"bundle {b['number']}: {b['targets']} targets, not the drawn count clamped to [{lo}, {hi}]")
    if not SHARE_LO <= Fraction(b["targets"], b["n"]) <= SHARE_HI:
        bad.append(f"bundle {b['number']}: realised share outside 30-70%")
    return bad


# ---------------------------------------------------------------- the build

def common_files() -> dict[str, bytes]:
    plan = {f"common/{k}": v for k, v in B.lib_files().items()}
    plan["common/claimkinds-excerpt.md"] = B.build_v2.md_excerpt(*SW.CLAIMKINDS)
    plan["common/spec-format-excerpt.md"] = B.build_v2.md_excerpt(*B.SPECFORMAT)
    plan[RB.FUNCTIONS] = SW.functions_md()
    if set(plan) != set(RB.COMMON) | {RB.FUNCTIONS}:
        raise Stop(f"the common files {sorted(plan)} are not referee_bundles' COMMON + FUNCTIONS")
    if sha(plan[RB.FUNCTIONS]) != FUNCTIONS_MD_SHA256:
        raise Stop("common/functions.md is not the file the base writers were staged with (bases/STAGING.md)")
    return plan


def rule_text() -> str:
    """KEY.md from its "## Rule" line up to "## Report" (or the end), trailing whitespace dropped, plus one newline."""
    text = KEY_MD.read_text()
    i = text.index("\n## Rule\n") + 1
    j = text.find(f"\n{REPORT_HEAD}\n", i)
    return (text[i:] if j < 0 else text[i:j]).rstrip() + "\n"


def build() -> dict:
    inp = load_inputs()
    pilot = pilot_pass(inp["plants"]["plants"])
    items, specs, site_errors = item_records(inp, pilot["targets"])
    refs = inp["refs"]
    secrets = sorted({r[f] for r in refs.values() for f in ("statement", "source_statement") if r.get(f)})
    texts = text_checks(items, inp, secrets)
    cross = v4_crosscheck(inp, items)
    for r in items:
        r["order_key"] = order_key(r["run"], r["item_id"])
    if len({(r["run"], r["item_id"]) for r in items}) != len(items) or len({r["item_id"] for r in items}) != len(items):
        raise Stop("an item id twice")
    bundles, number = [], 1
    for run in RUNS:
        got = pack(run, [r for r in items if r["run"] == run], number)
        bundles += got
        number += len(got)
    bad = [x for b in bundles for x in check_bundle_rules(b)]
    placed = sorted((r["run"], r["item_id"]) for b in bundles for r in b["members"])
    if placed != sorted((r["run"], r["item_id"]) for r in items):
        bad.append("the bundles do not hold every item exactly once")
    if any(len({r["run"] for r in b["members"]}) != 1 for b in bundles):
        bad.append("a bundle holds both pilot and main items")
    if bad:
        raise Stop("\n".join(bad))
    fids = file_ids(sorted(items, key=lambda r: r["order_key"]))
    used: set = set(fids.values())
    for b in bundles:
        b["id"] = bundle_id([fids[(r["run"], r["item_id"])] for r in b["members"]], used)
        used.add(b["id"])
    all_ids = sorted(used)
    common = common_files()
    prompt = inp["prompt"].decode()
    names = sorted({r["run"] for r in inp["labels"]["rows"]})       # the writer run names
    staged, briefs, bad = {}, {}, []
    for b in bundles:
        members = [{"run": r["run"], "id": r["item_id"], "key": r["unit_key"], "statement": r["statement"]}
                   for r in b["members"]]
        files, brief, spans = RB.plan_bundle(members, {(r["run"], r["item_id"]): fids[(r["run"], r["item_id"])]
                                                       for r in b["members"]},
                                             common, specs, refs, prompt)
        own = {fids[(r["run"], r["item_id"])] for r in b["members"]}
        bad += [f"{b['id']}: {h}" for h in RB.scan_bundle(files, brief, spans, secrets, names, all_ids, own)]
        size = sum(map(len, files.values())) + len(brief)
        if size > RB.SIZE_LIMIT:
            bad.append(f"{b['id']}: {size} bytes > {RB.SIZE_LIMIT}")
        b["bytes"] = size
        staged[b["id"]] = files
        briefs[b["id"]] = brief
    if bad:
        raise Stop("\n".join(bad))
    for r in items:
        r["file_id"] = fids[(r["run"], r["item_id"])]
        r["bundle"] = next(b["id"] for b in bundles if any(m is r for m in b["members"]))
    key = {
        "format": "seeded-referee answer key, v1",
        "what": "the answer key and the referee bundles of the seeded-referee study (PREREG.md sections 11 and 15, "
                "Amendment 3), written by key/build_key.py; the rule is KEY.md, section Rule",
        "seeds": {"SEED_R": SEED_R, "SEED_P": SEED_P, "referee_bundles_SEED_R": RB.SEED_R},
        "rule": {
            "key_md_rule_sha256": sha(rule_text().encode()),
            "share": "drawn share of bundle number k = 0.30 + 0.40 * int(sha256(SEED_R + '\\n' + str(k)), 16) / 16**64",
            "count": "drawn count = round(share * n), half up; targets = the drawn count clamped to the bundle's "
                     "allowed range: within [ceil(0.3 n), floor(0.7 n)] and leaving the targets left placeable in "
                     "the later bundles of its run within their ranges",
            "bundles": "a run of N items whose base with the most items has M of them: K = M bundles of balanced "
                       "sizes (largest remainder of N / K), K + 1 if a fill fails or a range is empty",
            "numbering": "bundles numbered 1, 2, ... over the pilot's bundles, then the main run's",
            "order_key": "sha256(SEED_R + '\\n' + <run> + '/' + <item id>)",
            "file_id": "'s' + 6 digits of sha256(SEED_R + '\\nfile\\n' + <run>/<item id> + '\\n' + salt) mod 10**6",
            "bundle_id": "'r' + 6 digits of sha256(SEED_R + '\\nbundle\\n' + sorted file ids + '\\n' + salt) mod 10**6",
        },
        "size_limit": RB.SIZE_LIMIT,
        "inputs": dict(sorted(INPUTS.items())),
        "code": {rel(Path(__file__)): sha(Path(__file__).read_bytes()),
                 rel(Path(RB.__file__)): sha(Path(RB.__file__).read_bytes()),
                 rel(B.HERE / "build_10ii.py"): sha((B.HERE / "build_10ii.py").read_bytes())},
        "brief_prompt_sha256": sha(inp["prompt"]),
        "common": {k: sha(v) for k, v in sorted(common.items())},
        "pilot": pilot,
        "site_errors": site_errors,
        "site_crosscheck": {"plants_json": sum(r["kind"] == "target" for r in items), "probe_v4": cross},
        "text_checks": texts,
        "items": [{k: v for k, v in r.items() if k != "order_key"} | {"order_key": r["order_key"]} for r in items],
        "bundles": [{
            "number": b["number"], "id": b["id"], "run": b["run"], "n": b["n"],
            "targets": b["targets"], "faithful": b["faithful"], "drawn_digest": b["digest"],
            "drawn_share": f"{float(b['drawn_share']):.6f}", "drawn_count": b["drawn_count"],
            "allowed": b["allowed"], "clamped": b["clamped"], "realised_share": f"{b['targets'] / b['n']:.6f}",
            "run_bundles": b["run_bundles"], "max_per_base": b["max_per_base"], "bytes": b["bytes"],
            "brief_sha256": sha(briefs[b["id"]]),
            "files": [{"file_id": fids[(r["run"], r["item_id"])], "item_id": r["item_id"]} for r in b["members"]],
            "staged_sha256": {p: sha(d) for p, d in sorted(staged[b["id"]].items())},
        } for b in bundles],
        "counts": counts(items, bundles),
    }
    return {"key": key, "key_bytes": dump(key), "briefs": briefs, "staged": staged}


def counts(items: list[dict], bundles: list[dict]) -> dict:
    out = {}
    for run in RUNS:
        rs = [r for r in items if r["run"] == run]
        tg = [r for r in rs if r["kind"] == "target"]
        fa = [r for r in rs if r["kind"] == "faithful"]
        tally = lambda xs, f: dict(sorted({k: sum(x[f] == k for x in xs) for k in {x[f] for x in xs}}.items()))  # noqa: E731
        out[run] = {"items": len(rs), "targets": len(tg), "faithful": len(fa),
                    "targets_by_atom": tally(tg, "atom"), "targets_by_stratum": tally(tg, "stratum"),
                    "s2_by_atom": tally([r for r in tg if r["stratum"] == "S2"], "atom"),
                    "faithful_by_family": tally(fa, "family"),
                    "leading_neg": {"targets": sum(r["leading_neg"] for r in tg),
                                    "faithful": sum(r["leading_neg"] for r in fa)},
                    "bases": len({r["base"] for r in rs}), "bundles": sum(b["run"] == run for b in bundles)}
    return out


# ---------------------------------------------------------------- KEY.md's report and SHA256SUMS

def sums_text(briefs: dict[str, bytes], key_bytes: bytes) -> bytes:
    if not POWER_PY.is_file() or not POWER_MD.is_file():
        raise Stop("power93.py and POWER93.md must exist before --write (SHA256SUMS lists them)")
    files = {"key.json": key_bytes, "build_key.py": Path(__file__).read_bytes(),
             "power93.py": POWER_PY.read_bytes(), "POWER93.md": POWER_MD.read_bytes()}
    files |= {f"briefs/{bid}.md": b for bid, b in briefs.items()}
    return "".join(f"{sha(d)}  {p}\n" for p, d in sorted(files.items())).encode()


def report(key: dict, sums: bytes) -> str:
    c = key["counts"]
    L = [REPORT_HEAD, "",
         f"SHA256SUMS sha256: `{sha(sums)}`", "",
         f"Written by `build_key.py --write` ({DATE}); `--check` rebuilds it. Everything below is generated from "
         "`key.json`. SHA256SUMS lists every file of this folder but this one, whose report carries its sha256 above; "
         "`key.json` carries the sha256 of the Rule section (`rule.key_md_rule_sha256`).", "",
         "### Counts", "",
         "| | pilot | main |", "|---|---:|---:|"]
    rows = [("items", "items"), ("targets", "targets"), ("faithful items", "faithful"), ("bases", "bases"),
            ("bundles", "bundles")]
    L += [f"| {a} | {c['pilot'][k]} | {c['main'][k]} |" for a, k in rows]
    for f, lab in (("targets_by_atom", "targets, atom"), ("targets_by_stratum", "targets, stratum"),
                   ("s2_by_atom", "S2 targets, atom"), ("faithful_by_family", "faithful, family")):
        ks = sorted(set(c["pilot"][f]) | set(c["main"][f]))
        L += [f"| {lab} {k} | {c['pilot'][f].get(k, 0)} | {c['main'][f].get(k, 0)} |" for k in ks]
    L += [f"| leading `¬`, targets | {c['pilot']['leading_neg']['targets']} | {c['main']['leading_neg']['targets']} |",
          f"| leading `¬`, faithful | {c['pilot']['leading_neg']['faithful']} | "
          f"{c['main']['leading_neg']['faithful']} |", ""]
    p = key["pilot"]
    L += ["### The pilot's 12 targets (Amendment 3)", "",
          f"S2 n {p['s2_n']}; quotas {p['quotas']}. In pass order (ascending sha256(SEED_P + \"\\npilot\\n\" + id)):", "",
          "| plant | atom | base |", "|---|---|---|"]
    by = {r["id"]: r for r in p["pass"]}
    L += [f"| {i} | {by[i]['atom']} | {by[i]['base']} |" for i in p["targets"]]
    last = max(k for k, r in enumerate(p["pass"]) if r["taken"])
    skipped = sum(1 for r in p["pass"][:last + 1] if not r["taken"])
    L += ["", f"The pass took its 12th plant at position {last + 1} of {len(p['pass'])}; {skipped} plants before it "
          "were passed over (quota full or base already taken).", ""]
    L += ["### Bundles", "",
          "| # | id | run | units | targets | faithful | drawn share | drawn count | allowed | realised share | bytes |",
          "|---:|---|---|---:|---:|---:|---:|---:|---|---:|---:|"]
    for b in key["bundles"]:
        L.append(f"| {b['number']} | {b['id']} | {b['run']} | {b['n']} | {b['targets']} | {b['faithful']} | "
                 f"{float(b['drawn_share']):.3f} | {b['drawn_count']} | {b['allowed'][0]}-{b['allowed'][1]} | "
                 f"{float(b['realised_share']):.3f} | {b['bytes']} |")
    cl = [b for b in key["bundles"] if b["clamped"]]
    L += ["", f"Every bundle's realised share lies in 30-70%. {len(cl)} of {len(key['bundles'])} bundles hold a count "
          "other than the drawn one (clamped to the allowed range): "
          + (", ".join(f"{b['id']} ({b['drawn_count']} drawn, {b['targets']} held)" for b in cl) or "none") + ". "
          f"Largest bundle: {max(b['bytes'] for b in key['bundles'])} bytes (limit {key['size_limit']}).", ""]
    tg = [r for r in key["items"] if r["kind"] == "target"]
    L += ["### Sites (probe/key.py `site`)", "",
          "| atom | " + " | ".join(KEY.SLOTS) + " | none (SiteError) |", "|---|" + "---:|" * (len(KEY.SLOTS) + 1)]
    for a in sorted({r["atom"] for r in tg}):
        xs = [r for r in tg if r["atom"] == a]
        L.append(f"| {a} | " + " | ".join(str(sum(r["slot"] == s for r in xs)) for s in KEY.SLOTS)
                 + f" | {sum(r['slot'] is None for r in xs)} |")
    eq = sum(KEY.normalise(r["planted_term"]) == KEY.normalise(r["slot_text"]) for r in tg if r["slot"])
    L += ["", f"Every target's site equals plants.json's ({key['site_crosscheck']['plants_json']} of "
          f"{len(tg)}); {key['site_crosscheck']['probe_v4']['agree']} targets match a probe rerun plant by "
          "(base text, plant text), and every one of those agrees with `probe/v4/sites.json`. Targets whose "
          f"planted_term equals slot_text after normalisation (a referee's lean_term then matches only if it is that "
          f"text; `probe/key.py`'s `catch`): {eq}.", "",
          "### SiteErrors", ""]
    L += [f"- {e['item_id']} ({e['atom']}, {e['stratum']}): {e['error']}" for e in key["site_errors"]] or ["None."]
    t = key["text_checks"]
    L += ["", "### Text checks", "",
          "No two item texts are byte-identical, no item text is a store or reference statement, and no target text "
          "is a base text. Item texts equal to a reference statement after `key.normalise`: "
          + (", ".join(t["normalised_equal_to_reference"]) or "none") + ".", ""]
    return "\n".join(L)


def key_md_text(key: dict, sums: bytes) -> str:
    text = KEY_MD.read_text()
    j = text.find(f"\n{REPORT_HEAD}\n")
    head = (text if j < 0 else text[:j]).rstrip() + "\n\n"
    return head + report(key, sums)


def outputs(res: dict) -> dict[Path, bytes]:
    sums = sums_text(res["briefs"], res["key_bytes"])
    out = {OUT_KEY: res["key_bytes"], OUT_SUMS: sums, KEY_MD: key_md_text(res["key"], sums).encode()}
    out |= {OUT_BRIEFS / f"{bid}.md": b for bid, b in res["briefs"].items()}
    return out


def check(res: dict | None = None) -> list[str]:
    res = res or build()
    want = outputs(res)
    diffs = [rel(p) for p, d in want.items() if not p.is_file() or p.read_bytes() != d]
    have = {p.resolve() for p in OUT_BRIEFS.iterdir()} if OUT_BRIEFS.is_dir() else set()
    diffs += [rel(p) + " (extra)" for p in sorted(have - {p.resolve() for p in want})]
    return diffs


def write(res: dict) -> None:
    want = outputs(res)
    if OUT_BRIEFS.is_dir():
        for p in OUT_BRIEFS.iterdir():
            if p not in want:
                p.unlink()
    for p, d in want.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(d)


def stage(res: dict, out: Path) -> list[str]:
    """The bundle folders under out/<bundle id>/, refused unless the committed key reproduces (check) and out is a
    new or empty folder outside the repository with a neutral name (referee_bundles.write_bundles' rules)."""
    out = out.resolve()
    if out == ROOT or ROOT in out.parents:
        raise Stop(f"{out} is inside the repository; stage outside it")
    if out.exists() and any(out.iterdir()):
        raise Stop(f"{out} exists and is not empty")
    if RB.STAGE10.BUNDLE_ID.search(str(out).encode()) or re.search(r"pre-?fix|target|decoy", str(out)):
        raise Stop(f"{out} names a bundle id or a role; use a neutral name")
    diffs = check(res)
    if diffs:
        raise Stop("the committed key does not reproduce: " + ", ".join(diffs))
    lines = []
    try:
        for b in res["key"]["bundles"]:
            files = res["staged"][b["id"]]
            for r, data in files.items():
                p = out / b["id"] / r
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
            got = RB.stage_run.files_under(out / b["id"])
            if got != sorted(files, key=str.encode) or any(
                    sha((out / b["id"] / r).read_bytes()) != s for r, s in b["staged_sha256"].items()):
                raise Stop(f"{b['id']}: the staged files are not the key's")
            lines.append(f"{b['id']}: {len(files)} files, brief {rel(OUT_BRIEFS / (b['id'] + '.md'))}")
    except Stop:
        shutil.rmtree(out, ignore_errors=True)
        raise
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--stage", type=Path)
    a = ap.parse_args(argv)
    try:
        res = build()
        if a.write:
            write(res)
            print(f"wrote {rel(OUT_KEY)}, {len(res['briefs'])} briefs, {rel(OUT_SUMS)}, {rel(KEY_MD)}")
        elif a.check:
            diffs = check(res)
            print("\n".join(diffs) if diffs else "the key reproduces byte for byte")
            return 1 if diffs else 0
        else:
            print("\n".join(stage(res, a.stage)))
    except Stop as ex:
        print(f"STOP: {ex}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
