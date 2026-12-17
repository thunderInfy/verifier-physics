"""Confirmatory brief-reading study (PREREG.md): the population, the items, the bundles and the staging plan.

    uv run python -I research/next-paper/brief-confirm/generate.py --refresh       # emitted.json (slow; office detach)
    uv run python -I research/next-paper/brief-confirm/generate.py --dry           # counts and plan, writes nothing
    uv run python -I research/next-paper/brief-confirm/generate.py --population    # writes POPULATION_DRY.md
    uv run python -I research/next-paper/brief-confirm/generate.py --key-out PATH  # the planned key (commit 2 commits it)
    uv run python -I research/next-paper/brief-confirm/generate.py --stage DIR     # bundle folders, outside the repo
    uv run python -I research/next-paper/brief-confirm/generate.py --briefs        # briefs/<bundle>-<arm>.md (commit 2)
    uv run python -I research/next-paper/brief-confirm/generate.py --certify       # commit 2 (Lean); not in commit 1

Deterministic. Every choice is a hash rule on SEED, and the rules are the ones PREREG.md section 3 states. The slow
part, the checker's statements for each scheme the population needs, is computed once by --refresh into emitted.json
(with the inputs it was computed from: both pool sha256s, the git tree of physverify/ and MAIN_STORE's sha256);
every other command reads that file and refuses if a pool or MAIN_STORE moved (the physverify tree is recorded, not
enforced: see emitted()). Nothing here launches a session or runs Lean.
It reads SR's harness, probe and key (seeded-referee/) and the pilot's prep.py (brief-reading/) and writes under
neither.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import re
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SR = HERE.parent / "seeded-referee"
BR = HERE.parent / "brief-reading"

sys.path.insert(0, str(SR / "harness"))
import referee_bundles as RB  # noqa: E402

_spec = importlib.util.spec_from_file_location("sr_key", SR / "probe" / "key.py")
KEY = importlib.util.module_from_spec(_spec)
sys.modules["sr_key"] = KEY
_spec.loader.exec_module(KEY)
_spec = importlib.util.spec_from_file_location("bc_prep", BR / "prep.py")
PREP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PREP)

B, SW = RB.B, RB.SW

SEED = "brief-confirm-2026-12-17"
POOLS = {"burgers": ROOT / "benchmark/pools/refuted-burgers.json",
         "advection": ROOT / "benchmark/pools/refuted-advection.json"}
MAIN_STORE = ROOT / "papers/scheme-claims/lean_measured_key_e155cd5068e9.json"   # paper_numbers.MAIN_STORE
EMITTED = HERE / "emitted.json"
STATE = Path("/tmp/brief-confirm-refresh-state.json")
FUNCTIONS_MD_SHA256 = "e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58"   # SR's common/functions.md

# Claim kinds whose meaning SR's staged claim-kinds excerpt gives (the instrument's common files are SR's, unchanged).
COVERED = ("consistent", "conservative", "positive_under_cfl", "monotone_under_cfl", "entropy_stable_tadmor",
           "tvd_under_cfl", "local_max_principle_under_cfl")
NOT_COVERED_REASON = "its meaning is not in the staged claim-kinds excerpt (SR's common files, unchanged)"
CHECK_CLAIM = {"consistency": "consistent", "conservation": "conservative", "positivity": "positive_under_cfl",
               "monotonicity": "monotone_under_cfl", "tvd_harten": "tvd_under_cfl",
               "entropy_stability": "entropy_stable_tadmor", "local_max_principle": "local_max_principle_under_cfl"}
FILLER_PER_NEG = 3           # filler items per faithful negated item (SR's faithful polarity mix, 75:25)
BUNDLE_TARGET = 24           # items per bundle, about (PREREG section 3c)
ARMS = ("current", "v2")
K_RUNS = 3
STAGE = "~/office-persist/bcstage"     # neutral name; --stage refuses a role or bundle-id word
FLAGS = PREP.FLAGS
TITLE = PREP.TITLE
OUTPUT = PREP.OUTPUT
LEAN_BUDGET_S, LEAN_RETRY_S = 1200, 3600          # MAIN_STORE's limits (per theorem, retry)
PLANNING_FAILURE_RATE = 0.25


class Stop(Exception):
    """Nothing is generated: an input or a rule's constraint is not met."""


def H(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def dump(x) -> bytes:
    return (json.dumps(x, indent=1, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")


def leading_neg(text: str) -> bool:
    return text.lstrip().startswith("¬")


def digits(text: str) -> str:
    return f"{int(H(text), 16) % 10 ** 6:06d}"


# ---------------------------------------------------------------- inputs

def inputs() -> dict:
    tree = subprocess.run(["git", "rev-parse", "HEAD:physverify"], cwd=ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()
    return {"pools": {k: sha(p.read_bytes()) for k, p in sorted(POOLS.items())},
            "physverify_tree": tree, "main_store": MAIN_STORE.name, "main_store_sha256": sha(MAIN_STORE.read_bytes())}


def pool_bases() -> list[dict]:
    from physverify.pools import step2
    bur = json.loads(POOLS["burgers"].read_text())
    adv = json.loads(POOLS["advection"].read_text())
    out = [dict(b, coarse_key=step2.coarse_key(b), pde="burgers") for b in step2.burgers_bases(bur)]
    for b in adv["bases"] + adv["existing_pool"]["bases"]:
        if b["coarse_key"] != step2.coarse_key(b):
            raise Stop(f"{b['id']}: the advection pool's coarse_key is not step2.coarse_key")
        out.append(dict(b, pde="advection"))
    if len({b["id"] for b in out}) != len(out):
        raise Stop("a base id twice in the pool")
    return sorted(out, key=lambda b: b["id"])


def mid_of(b: dict) -> str:
    return b["id"].rsplit("/", 1)[0]


def mutant_rows() -> dict[str, dict]:
    """{mutant scheme id: spec row}, as the pool builders made them."""
    from physverify.pools import refuted as R, step2
    rows, ids, _ = R._spec(ROOT)
    made, _ = R.mutants(rows)
    out = {mid: m for mid, s, op, m in made}
    out |= {f"scheme/{s}": r for s, r in rows.items() if s.startswith("broken-")}
    out |= {f"identity/{s}": r for s, r in ids.items() if s.startswith("broken-")}
    amade, _ = step2.mutants(step2.correct_rows(ROOT))
    out |= {mid: m for mid, s, op, m in amade}
    out |= {f"scheme/{s}": r for s, r in step2._rows(ROOT, step2.BROKEN_GLOB).items()}
    return out


def mutant_key(row: dict, b: dict) -> str:
    from physverify.pools import refuted as R
    try:
        return R.mutant_key(row)
    except R.Skip:      # schemes the pool builder keys by text (broken schemes, identities)
        return "text: " + b["mutant_flux"] + " | claims " + json.dumps(row.get("claims") or {}, sort_keys=True)


def store() -> dict:
    return json.loads(MAIN_STORE.read_text())


def filler_units(st: dict) -> list[str]:
    """Store units of correct schemes: every spec MAIN_STORE lists that is a scheme file under schemes/ as checked in
    (not an identity, a class, a kernel, a variational or reconstruction spec, or a benchmark copy with overrides)
    and not a broken scheme."""
    return sorted(p for p in st["specs"] if p.startswith("schemes/") and not p.startswith("schemes/identity/")
                  and p.endswith(".json") and (ROOT / p).is_file() and "broken" not in p)


def sr_seen() -> dict:
    """What SR staged, pilot and main: (spec stem, claim) and (staged spec sha256, claim)."""
    k = PREP.key()
    stems = {(Path(i["spec_file"]).stem, i["claim"]) for i in k["items"]}
    by_item = {i["file_id"]: i for i in k["items"]}
    shas = set()
    for bd in k["bundles"]:
        for f in bd["files"]:
            shas.add((bd["staged_sha256"][f"common/specs/{f['file_id']}.json"], by_item[f["file_id"]]["claim"]))
    faithful = {(Path(i["spec_file"]).stem, i["claim"]) for i in k["items"] if i["kind"] == "faithful"}
    return {"stems": stems, "shas": shas, "faithful": faithful, "items": len(k["items"])}


def base_stem(b: dict) -> str | None:
    mid, bs = mid_of(b), b["base_scheme"]
    if b["pde"] == "advection":
        return bs
    if mid.startswith("identity/"):
        return None
    return "broken-burgers-" + bs[len("broken-"):] if bs.startswith("broken-") else "burgers-" + bs


def deciding_checks(b: dict) -> list[str]:
    return sorted({p.split(" ")[0] for p in b["checker_path"] if p.split(" ")[-1] == "REFUTED"})


# ---------------------------------------------------------------- --refresh: the checker's statements

def statements_for(row: dict, name: str) -> list[dict]:
    from physverify import schemes
    from physverify.spec import statements_of
    rep = schemes.check(row)
    return [{k: v for k, v in s.items() if k in ("check", "status", "theorem", "statement", "not_stated")}
            for s in statements_of([name.replace("/", "-")], [row], [rep])]


def cheap_survivors(bases: list[dict], rows: dict, seen: dict) -> list[dict]:
    return [b for b in bases if exclusion_cheap(b, rows, seen) is None]


def refresh() -> None:
    from physverify import schemes
    inp = inputs()
    bases, rows, seen, st = pool_bases(), mutant_rows(), sr_seen(), store()
    need = sorted({mid_of(b) for b in cheap_survivors(bases, rows, seen)})
    units = filler_units(st)
    state = json.loads(STATE.read_text()) if STATE.is_file() else {}
    if state.get("inputs") != inp:
        state = {"inputs": inp, "mutants": {}, "units": {}}
    todo = [("mutants", m) for m in need if m not in state["mutants"]] + \
           [("units", u) for u in units if u not in state["units"]]
    print(f"refresh: {len(need)} mutant schemes, {len(units)} store units; {len(todo)} to compute", flush=True)
    for kind, name in todo:
        t = time.time()
        row = rows[name] if kind == "mutants" else schemes.load(ROOT / name)
        state[kind][name] = statements_for(row, name)
        STATE.write_text(json.dumps(state, ensure_ascii=False))
        print(f"{time.time() - t:6.1f}s {kind} {name}", flush=True)
    out = {"format": "brief-confirm emitted statements, v1", "inputs": inp,
           "what": "the checker's statements (physverify.spec.statements_of) of every mutant scheme a base needs "
                   "after the exact / kind / freshness exclusions, and of every correct-scheme unit of MAIN_STORE",
           "mutants": {k: state["mutants"][k] for k in need}, "units": {k: state["units"][k] for k in units}}
    EMITTED.write_bytes(dump(out))
    print(f"wrote {EMITTED.relative_to(ROOT)}", flush=True)


def emitted() -> dict:
    if not EMITTED.is_file():
        raise Stop("emitted.json is missing; run --refresh")
    e = json.loads(EMITTED.read_text())
    now = inputs()
    # The pools and MAIN_STORE define the population and the fillers: a change stops everything. The physverify tree
    # moves with every unrelated edit, so it is recorded, not enforced; commit 2 reruns --refresh before the key and
    # stops if any statement differs (PREREG.md section 2).
    if {k: v for k, v in e["inputs"].items() if k != "physverify_tree"} != \
            {k: v for k, v in now.items() if k != "physverify_tree"}:
        raise Stop(f"emitted.json was computed from other inputs ({e['inputs']} vs {now}); run --refresh")
    return e


# ---------------------------------------------------------------- exclusions

def exclusion_cheap(b: dict, rows: dict, seen: dict) -> str | None:
    if b["verdict"] != "REFUTED":
        return "not exact"                              # REFUTED_EMPIRICALLY or anything else
    if b["claim"] not in COVERED:
        return "kind not covered"
    stem = base_stem(b)
    if stem is not None and (stem, b["claim"]) in seen["stems"]:
        return "in SR (same scheme or base scheme, same claim)"
    if (sha(B.spec_file(rows[mid_of(b)])), b["claim"]) in seen["shas"]:
        return "in SR (same normalised spec, same claim)"
    return None


def deciding_statement(b: dict, stmts: list[dict]) -> tuple[dict | None, dict | None, str | None]:
    """(the REFUTED statement, its square-root companion or None, the exclusion or None)."""
    checks = deciding_checks(b)
    if len(checks) != 1:
        return None, None, "not one deciding check"
    if CHECK_CLAIM.get(checks[0]) != b["claim"]:
        return None, None, "deciding check is not the claim's"
    mine = [s for s in stmts if s["check"] == checks[0] and "statement" in s]
    main = [s for s in mine if not s["theorem"].endswith("_sqrt")]
    if len(main) != 1 or main[0]["status"] != "REFUTED" or not leading_neg(main[0]["statement"]):
        return None, None, "not one REFUTED statement with a leading ¬"
    comp = [s for s in mine if s["theorem"] == main[0]["theorem"] + "_sqrt"]
    if len(mine) != 1 + len(comp):
        return None, None, "not one REFUTED statement with a leading ¬"
    return main[0], (comp[0] if comp else None), None


def n_plant(text: str) -> tuple[object | None, dict | None, str | None]:
    ps = [p for p in KEY.P.plants_N(text) if p.rule == "N-drop-neg"]
    if len(ps) != 1:
        return None, None, "no N-drop-neg plant"
    try:
        site = KEY.site(text, ps[0])
    except KEY.SiteError as ex:
        return None, None, f"no site ({ex})"
    return ps[0], site, None


# ---------------------------------------------------------------- the population

def population(e: dict | None = None) -> dict:
    e = e or emitted()
    bases, rows, seen = pool_bases(), mutant_rows(), sr_seen()
    excl: dict[str, list[str]] = defaultdict(list)
    survivors = []
    for b in bases:
        why = exclusion_cheap(b, rows, seen)
        if why is None:
            main, comp, why = deciding_statement(b, e["mutants"][mid_of(b)])
        if why is None:
            plant, site, why = n_plant(main["statement"])
        if why is None:
            why = scan_one(b, main, comp, plant)
        if why is not None:
            excl[why].append(b["id"])
            continue
        survivors.append(dict(b, mutant_key=mutant_key(rows[mid_of(b)], b), main=main, comp=comp,
                              plant_text=plant.planted, site=site,
                              spec=B.spec_file(rows[mid_of(b)]).decode()))
    by_ck = defaultdict(list)
    for b in survivors:
        by_ck[b["coarse_key"]].append(b)
    reps = sorted((min(bs, key=lambda b: (H(SEED + "\n" + b["mutant_key"]), b["id"])) for bs in by_ck.values()),
                  key=lambda b: b["id"])
    # the other order, for the report only: representatives first, then the exclusions
    first = defaultdict(list)
    for b in bases:
        first[b["coarse_key"]].append(b)
    kept_ids = {b["id"] for b in survivors}
    reps_first = sum(min(bs, key=lambda b: (H(SEED + "\n" + mutant_key(rows[mid_of(b)], b)), b["id"]))["id"]
                     in kept_ids for bs in first.values())
    return {"bases": bases, "excluded": {k: sorted(v) for k, v in excl.items()}, "survivors": survivors,
            "reps": reps, "coarse_all": len(first), "reps_first": reps_first, "seen": seen}


def scan_one(b: dict, main: dict, comp: dict | None, plant) -> str | None:
    """SR's bundle scan on a bundle of this base's two items alone; a hit excludes the base."""
    for text in (main["statement"], plant.planted):
        files, brief, spans = plan_files([{"fid": "s000000", "claim": b["claim"], "stmts": stmts_of(text, comp),
                                           "spec": B.spec_file(mutant_rows_cache()[mid_of(b)])}], "")
        hits = RB.scan_bundle(files, brief, spans, [], [], [], {"s000000"})
        if hits:
            return "SR's bundle scan: " + hits[0].split(": ", 1)[1].split(" ")[0]
    return None


_ROWS: dict = {}


def mutant_rows_cache() -> dict:
    if not _ROWS:
        _ROWS.update(mutant_rows())
    return _ROWS


def stmts_of(text: str, comp: dict | None) -> list[str]:
    return [text] + ([comp["statement"]] if comp else [])


# ---------------------------------------------------------------- fillers

def filler_pool(e: dict, st: dict, seen: dict) -> tuple[list[dict], dict]:
    """Eligible (unit, check) pairs: the claim is covered and named by the unit, the check is VERIFIED with exactly one
    theorem (its square-root companion aside), without a leading ¬, and MAIN_STORE lists that theorem, accepted."""
    from physverify import schemes
    pool, why = [], Counter()
    for u, stmts in sorted(e["units"].items()):
        spec = json.loads(B.spec_file(schemes.load(ROOT / u)))
        names = {n for n, _ in st["specs"][u]["theorems"]}
        accepted = {n for n, h in st["specs"][u]["theorems"] if st["theorems"][h]["status"] == "accepted"}
        for check in sorted({s["check"] for s in stmts}):
            claim = CHECK_CLAIM.get(check)
            ss = [s for s in stmts if s["check"] == check and "statement" in s]
            main = [s for s in ss if not s["theorem"].endswith("_sqrt")]
            if claim not in COVERED or claim not in spec.get("named_claims", []):
                why["claim not covered or not named"] += 1
            elif len(main) != 1:
                why["the claim is several theorems"] += 1
            elif main[0]["status"] != "VERIFIED" or leading_neg(main[0]["statement"]):
                why["not VERIFIED, or a leading ¬"] += 1
            elif any(s["theorem"] not in accepted for s in ss) or not {s["theorem"] for s in ss} <= names:
                why["not accepted in MAIN_STORE"] += 1
            else:
                comp = [s for s in ss if s["theorem"] == main[0]["theorem"] + "_sqrt"]
                pool.append({"unit": u, "check": check, "claim": claim, "main": main[0],
                             "comp": comp[0] if comp else None, "spec": B.spec_file(schemes.load(ROOT / u)).decode(),
                             "sr_overlap": (Path(u).stem, claim) in seen["faithful"]})
    return sorted(pool, key=lambda f: H(f"{SEED}\nfiller\n{f['unit']}\n{f['main']['theorem']}")), dict(why)


# ---------------------------------------------------------------- items and bundles

def n_bundles(n_bases: int, per_scheme: int = 1) -> int:
    """Enough bundles for about BUNDLE_TARGET items each, and at least 2 per base of the scheme with the most bases
    (its two forms of each base go to different bundles, and a bundle takes one item per scheme)."""
    return max(2, math.ceil((2 + FILLER_PER_NEG) * n_bases / BUNDLE_TARGET), 2 * per_scheme)


def plan(pop: dict | None = None, e: dict | None = None) -> dict:
    e = e or emitted()
    pop = pop or population(e)
    st = store()
    reps = sorted(pop["reps"], key=lambda b: H(f"{SEED}\nbase\n{b['id']}"))
    n = len(reps)
    if n == 0:
        raise Stop("no base survives")
    nb = n_bundles(n, max(Counter(mid_of(b) for b in reps).values()))
    bundles = [[] for _ in range(nb)]
    schemes_in = [set() for _ in range(nb)]

    def place(start: int, scheme: str, avoid: int | None) -> int:
        for d in range(nb):
            j = (start + d) % nb
            if j != avoid and scheme not in schemes_in[j]:
                return j
        raise Stop(f"no bundle can take {scheme}")

    items = []
    for j, b in enumerate(reps):
        sch = mid_of(b)
        jn = place(j % nb, sch, None)
        schemes_in[jn].add(sch)
        jf = place((j + math.ceil(nb / 2)) % nb, sch, jn)
        schemes_in[jf].add(sch)
        common = {"base": b["id"], "claim": b["claim"], "pde": b["pde"], "operator": b["operator"],
                  "scheme": sch, "coarse_key": b["coarse_key"], "spec": b["spec"]}
        site = b["site"]
        items.append(common | {"item_id": "N/" + b["id"], "kind": "target", "stratum": "N", "atom": "N",
                               "rule": "N-drop-neg", "statement": b["plant_text"], "comp": b["comp"],
                               "leading_neg": leading_neg(b["plant_text"]), "slot": site["slot"],
                               "planted_term": site["planted_term"], "slot_text": site["slot_text"], "b": jn})
        items.append(common | {"item_id": "F/" + b["id"], "kind": "faithful", "stratum": "faithful-neg",
                               "atom": None, "statement": b["main"]["statement"], "comp": b["comp"],
                               "theorem": b["main"]["theorem"], "leading_neg": True, "b": jf})
        bundles[jn].append(items[-2])
        bundles[jf].append(items[-1])
    fpool, fwhy = filler_pool(e, st, pop["seen"])
    need = FILLER_PER_NEG * n
    if not fpool:
        raise Stop("no eligible filler")
    # round robin over units (in the order of their first pair in fpool), then over each unit's pairs: every unit is
    # used ceil or floor of need / units times, so it fits when that is at most the bundle count
    units = list(dict.fromkeys(f["unit"] for f in fpool))
    of_unit = {u: [f for f in fpool if f["unit"] == u] for u in units}
    uses = Counter()
    for r in range(need):
        fs = of_unit[units[r % len(units)]]
        f = fs[(r // len(units)) % len(fs)]
        copy = uses[(f["unit"], f["check"])]
        order = sorted(range(nb), key=lambda j: (len(bundles[j]), j))
        j = next((j for j in order if f["unit"] not in schemes_in[j]), None)
        if j is None:
            raise Stop(f"no bundle can take filler {f['unit']}")
        schemes_in[j].add(f["unit"])
        uses[(f["unit"], f["check"])] += 1
        it = {"item_id": f"L/{f['unit']}/{f['main']['theorem']}#{copy}", "kind": "faithful", "stratum": "filler",
              "atom": None, "base": None, "claim": f["claim"], "pde": "burgers" if "burgers" in f["unit"] else
              "advection", "operator": None, "scheme": f["unit"], "coarse_key": None, "spec": f["spec"],
              "statement": f["main"]["statement"], "comp": f["comp"], "theorem": f["main"]["theorem"],
              "leading_neg": False, "sr_overlap": f["sr_overlap"], "copy": copy, "b": j}
        items.append(it)
        bundles[j].append(it)
    # ids
    used = set()
    for it in sorted(items, key=lambda i: H(f"{SEED}\nitem\n{i['item_id']}")):
        salt = 0
        while (fid := "s" + digits(f"{SEED}\nfile\n{it['item_id']}\n{salt}")) in used:
            salt += 1
        used.add(fid)
        it["file_id"] = fid
    bids = []
    for bs in bundles:
        salt = 0
        while (bid := "r" + digits(f"{SEED}\nbundle\n" + "\n".join(sorted(i["file_id"] for i in bs)) + f"\n{salt}")) \
                in used:
            salt += 1
        used.add(bid)
        bids.append(bid)
    for it in items:
        it["bundle"] = bids[it.pop("b")]
    staged, briefs, bad = {}, {}, []
    current = RB.seeded_prompt().decode()
    if sha(RB.SW.functions_md()) != FUNCTIONS_MD_SHA256:
        raise Stop("common/functions.md is not SR's")
    for bid, bs in zip(bids, bundles):
        files, brief, spans = plan_files([{"fid": i["file_id"], "claim": i["claim"],
                                           "stmts": stmts_of(i["statement"], i["comp"]),
                                           "spec": i["spec"].encode()} for i in bs], current)
        bad += [f"{bid}: {h}" for h in RB.scan_bundle(files, brief, spans, [], [], sorted(used),
                                                      {i["file_id"] for i in bs})]
        size = sum(map(len, files.values())) + len(brief)
        if size > RB.SIZE_LIMIT:
            bad.append(f"{bid}: {size} bytes > {RB.SIZE_LIMIT}")
        if len({i["scheme"] for i in bs}) != len(bs):
            bad.append(f"{bid}: a scheme twice")
        if len({i["base"] for i in bs if i["base"]}) != sum(1 for i in bs if i["base"]):
            bad.append(f"{bid}: both forms of a base")
        staged[bid] = files
        briefs[bid] = {"current": brief, "v2": PREP.insert(brief.decode()).encode()}
    if bad:
        raise Stop("\n".join(bad))
    return {"pop": pop, "items": items, "bundles": bids, "staged": staged, "briefs": briefs, "fwhy": fwhy,
            "fpool": fpool, "filler_uses": uses, "need": need}


def plan_files(units: list[dict], prompt: str) -> tuple[dict[str, bytes], bytes, dict[str, list[str]]]:
    """referee_bundles.plan_bundle's layout, with a unit's square-root companion rendered as its second theorem."""
    files = common_files()
    spans, rows = {}, []
    for u in units:
        fid = u["fid"]
        files[f"common/specs/{fid}.json"] = u["spec"]
        rel = f"bundles/{RB.NEUTRAL}/statements/{fid}.lean"
        files[rel] = B.render({"tag": fid, "claim": u["claim"]}, [(fid, s) for s in u["stmts"]])
        spans[rel] = sorted({x for s in u["stmts"] for x in RB.writer_spans(s)}, key=len, reverse=True)
        rows.append((fid, u["claim"]))
    brief = RB.bundle_brief(prompt, rows) if prompt else b""
    return files, brief, spans


_COMMON: dict = {}


def common_files() -> dict[str, bytes]:
    if not _COMMON:
        plan_ = {f"common/{k}": v for k, v in B.lib_files().items()}
        plan_["common/claimkinds-excerpt.md"] = B.build_v2.md_excerpt(*SW.CLAIMKINDS)
        plan_["common/spec-format-excerpt.md"] = B.build_v2.md_excerpt(*B.SPECFORMAT)
        plan_[RB.FUNCTIONS] = SW.functions_md()
        if set(plan_) != set(RB.COMMON) | {RB.FUNCTIONS}:
            raise Stop("the common files are not SR's")
        _COMMON.update(plan_)
    return dict(_COMMON)


# ---------------------------------------------------------------- key, runs, staging

def key_of(p: dict) -> dict:
    fields = ("item_id", "file_id", "bundle", "kind", "stratum", "atom", "leading_neg", "claim", "pde", "operator",
              "base", "scheme", "coarse_key", "rule", "slot", "planted_term", "slot_text", "theorem", "sr_overlap",
              "copy")
    items = [{k: it[k] for k in fields if k in it} | {"statement_sha256": H(it["statement"])}
             for it in sorted(p["items"], key=lambda i: i["file_id"])]
    return {
        "format": "brief-confirm key, v1 (planned; commit 2 adds Lean certification)",
        "seed": SEED, "inputs": inputs(), "p2_method": p2_method(p),
        "brief_sha256": {"seeded_prompt": RB.SEEDED_PROMPT_SHA256, "v2_prompt": sha(PREP.v2_prompt())},
        "items": items,
        "bundles": [{"id": bid, "run": "main", "n": sum(i["bundle"] == bid for i in p["items"]),
                     "brief_sha256": {a: sha(p["briefs"][bid][a]) for a in ARMS},
                     "files": [{"file_id": i["file_id"], "item_id": i["item_id"]}
                               for i in sorted(p["items"], key=lambda i: i["file_id"]) if i["bundle"] == bid],
                     "staged_sha256": {r: sha(d) for r, d in sorted(p["staged"][bid].items())}}
                    for bid in p["bundles"]],
    }


def p2_method(p: dict) -> str | None:
    """The P2 bound the rule picks at this plan's size (power.py: the first method whose simulated error at a true
    difference of 0.10 is <= 0.03), or None: no method, no study."""
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import power
    f = [sum(i["bundle"] == b and i["stratum"] == "faithful-neg" for i in p["items"]) for b in p["bundles"]]
    return power.chosen(power.boundary("realised (dry run)", f))


def runs(bundles: list[str]) -> list[tuple[str, str, int]]:
    rr = [(b, a, k) for b in bundles for a in ARMS for k in range(1, K_RUNS + 1)]
    return sorted(rr, key=lambda r: H(f"{SEED}\nrun\n{r[0]}/{r[1]}/{r[2]}"))


def spawn_line(bundle: str, arm: str, k: int) -> str:
    rel = HERE.relative_to(ROOT).as_posix()
    return (f"office spawn {FLAGS} --title '{TITLE}' --output {OUTPUT} --task-file {rel}/briefs/{bundle}-{arm}.md "
            f"--file {STAGE}/{bundle}/common --file {STAGE}/{bundle}/bundles "
            f"--save-as {rel}/runs/{bundle}/{arm}/{k}/{OUTPUT}")


def stage(p: dict, out: Path) -> list[str]:
    out = out.expanduser().resolve()
    if out == ROOT or ROOT in out.parents:
        raise Stop(f"{out} is inside the repository; stage outside it")
    if out.exists() and any(out.iterdir()):
        raise Stop(f"{out} exists and is not empty")
    if RB.STAGE10.BUNDLE_ID.search(str(out).encode()) or re.search(r"pre-?fix|target|decoy|plant|filler|neg",
                                                                    str(out)):
        raise Stop(f"{out} names a bundle id or a role; use a neutral name")
    lines = []
    try:
        for bid in p["bundles"]:
            files = p["staged"][bid]
            for r, data in files.items():
                q = out / bid / r
                q.parent.mkdir(parents=True, exist_ok=True)
                q.write_bytes(data)
            if RB.stage_run.files_under(out / bid) != sorted(files, key=str.encode):
                raise Stop(f"{bid}: the staged files are not the plan's")
            lines.append(f"{bid}: {len(files)} files")
    except Stop:
        shutil.rmtree(out, ignore_errors=True)
        raise
    return lines


def write_briefs(p: dict) -> list[str]:
    """briefs/<bundle>-<arm>.md, the --task-file of each spawn line; refuses unless key.json is this plan's key."""
    kp = HERE / "key.json"
    if not kp.is_file() or kp.read_bytes() != dump(key_of(p)):
        raise Stop("key.json is missing or is not this plan's key (commit 2 writes the key first)")
    out = HERE / "briefs"
    out.mkdir(exist_ok=True)
    lines = []
    for bid in p["bundles"]:
        for a in ARMS:
            (out / f"{bid}-{a}.md").write_bytes(p["briefs"][bid][a])
            lines.append(f"briefs/{bid}-{a}.md {sha(p['briefs'][bid][a])}")
    return lines


# ---------------------------------------------------------------- the dry report (POPULATION_DRY.md)

ORDER = ["not exact", "kind not covered", "in SR (same scheme or base scheme, same claim)",
         "in SR (same normalised spec, same claim)", "not one deciding check", "deciding check is not the claim's",
         "not one REFUTED statement with a leading ¬", "no N-drop-neg plant"]


def dry_text(p: dict) -> str:
    pop = p["pop"]
    inp = emitted()["inputs"]      # what --refresh read (the physverify tree may have moved since; see emitted())
    bases, reps = pop["bases"], pop["reps"]
    L = ["# Population, dry (generated by `generate.py --population`; do not edit)", "",
         "No Lean has run: this is the population before commit 2's Lean certification (PREREG.md section 2).", "",
         "## Inputs", ""]
    L += [f"- `benchmark/pools/refuted-{k}.json` sha256 `{v}`" for k, v in inp["pools"].items()]
    L += [f"- physverify/ tree at --refresh `{inp['physverify_tree']}`; `{inp['main_store']}` sha256 "
          f"`{inp['main_store_sha256']}`",
          f"- SEED `{SEED}`; SR key: {pop['seen']['items']} items (pilot and main)", "",
          "## Exclusions (applied to bases, in this order, before representatives)", "",
          f"{len(bases)} bases (mutant scheme, refuted claim), {pop['coarse_all']} coarse keys.", "",
          "| exclusion | bases |", "|---|---:|"]
    ex = pop["excluded"]
    keys = [k for k in ORDER if k in ex] + sorted(k for k in ex if k not in ORDER)
    L += [f"| {k} | {len(ex[k])} |" for k in keys]
    L += [f"| **kept** | {len(pop['survivors'])} |", "",
          f"Coarse keys with a kept base: {len(reps)} of {pop['coarse_all']}. In the other order (representative "
          f"first, then the exclusions) {pop['reps_first']} coarse keys would keep their representative.", "",
          f"Exact only: {len(ex.get('not exact', []))} of {len(bases)} bases have a verdict other than REFUTED "
          f"(REFUTED_EMPIRICALLY or other; `not exact`); {sum(b['verdict'] == 'REFUTED' for b in bases)} are REFUTED, "
          "decided exactly.", "",
          "Claim kinds of the excluded-by-kind bases (" + NOT_COVERED_REASON + "): " +
          (", ".join(f"{c} {n}" for c, n in sorted(Counter(b["claim"] for b in bases
                                                          if b["id"] in set(ex.get("kind not covered", []))).items()))
           or "none") + ".", "",
          "### Excluded bases, by exclusion", ""]
    for k in keys:
        L += [f"- {k}: " + ", ".join(f"`{i}`" for i in ex[k])]
    L += ["", "## Representatives (coarse key -> mutant_key -> base)", "",
          "| coarse key | base | claim | mutant_key sha256 (SEED) |", "|---|---|---|---|"]
    for b in sorted(reps, key=lambda b: b["coarse_key"]):
        L.append(f"| `{b['coarse_key']}` | `{b['id']}` | {b['claim']} | `{H(SEED + chr(10) + b['mutant_key'])[:16]}` |")
    L += ["", "Mutant keys in full:", ""]
    L += [f"- `{b['id']}`: `{b['mutant_key']}`" for b in sorted(reps, key=lambda b: b["coarse_key"])]
    cov = Counter(b["claim"] for b in reps)
    L += ["", "## Claim kinds", "", "| claim kind | bases (representatives) |", "|---|---:|"]
    L += [f"| {c} | {cov.get(c, 0)} |" for c in COVERED]
    L += ["", "## Lean certification (commit 2)", "",
          f"Rule: the faithful negated statement of each representative is proved at {LEAN_BUDGET_S} s per theorem "
          f"(retry {LEAN_RETRY_S} s). A base that fails is excluded and listed, never rewritten or redrawn. Planning "
          f"failure rate {PLANNING_FAILURE_RATE:.0%}: about {round(len(reps) * (1 - PLANNING_FAILURE_RATE))} of "
          f"{len(reps)} bases expected to survive. Not run in commit 1.", "",
          "## Fillers", "",
          f"Eligible (unit, check) pairs: {len(p['fpool'])}; needed {p['need']} ({FILLER_PER_NEG} per faithful "
          f"negated item), so each pair is used up to {max(p['filler_uses'].values())} times (never twice in a "
          "bundle).", "", "Ineligible (unit, check) pairs: " +
          ", ".join(f"{k} {v}" for k, v in sorted(p["fwhy"].items())) + ".", "",
          "| unit | check | uses | in SR's faithful items |", "|---|---|---:|---|"]
    for f in sorted(p["fpool"], key=lambda f: (f["unit"], f["check"])):
        L.append(f"| `{f['unit']}` | {f['check']} | {p['filler_uses'][(f['unit'], f['check'])]} | "
                 f"{'yes' if f['sr_overlap'] else 'no'} |")
    pdes = lambda s: dict(sorted(Counter(i["pde"] for i in p["items"] if i["stratum"] == s).items()))  # noqa: E731
    L += ["", f"PDE of the items: N plants {pdes('N')}, faithful negated {pdes('faithful-neg')}, fillers "
          f"{pdes('filler')}. The fillers are mostly advection and the negated items mostly Burgers (PREREG.md "
          "section 12).", ""]
    nb = len(p["bundles"])
    sizes = Counter(i["bundle"] for i in p["items"])
    L += ["", "## Bundles", "",
          f"{nb} bundles; runs = {nb} x 2 arms x {K_RUNS} = {nb * 2 * K_RUNS}.", "",
          "| bundle | items | N plants | faithful negated | fillers | bytes |", "|---|---:|---:|---:|---:|---:|"]
    for bid in p["bundles"]:
        its = [i for i in p["items"] if i["bundle"] == bid]
        size = sum(map(len, p["staged"][bid].values())) + len(p["briefs"][bid]["v2"])
        L.append(f"| {bid} | {sizes[bid]} | {sum(i['stratum'] == 'N' for i in its)} | "
                 f"{sum(i['stratum'] == 'faithful-neg' for i in its)} | {sum(i['stratum'] == 'filler' for i in its)} "
                 f"| {size} |")
    L += ["", "## Run order (sha256 rank) and spawn block", "",
          "To be executed only after the team signs PREREG.md and commit 2's key is committed. At most 3 at once.", "",
          "```"] + [spawn_line(*r) for r in runs(p["bundles"])] + ["```", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--refresh", action="store_true")
    g.add_argument("--dry", action="store_true")
    g.add_argument("--population", action="store_true")
    g.add_argument("--key-out", type=Path)
    g.add_argument("--stage", type=Path)
    g.add_argument("--briefs", action="store_true", help="write briefs/<bundle>-<arm>.md (commit 2, after the key)")
    g.add_argument("--certify", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.certify:
            raise NotImplementedError("commit 2: Lean certification of the faithful negated statements")
        if a.refresh:
            refresh()
            return 0
        p = plan()
        if a.dry:
            print(dry_text(p), end="")
        elif a.population:
            (HERE / "POPULATION_DRY.md").write_text(dry_text(p))
            print("wrote POPULATION_DRY.md")
        elif a.key_out:
            a.key_out.write_bytes(dump(key_of(p)))
            print(f"wrote {a.key_out}")
        elif a.briefs:
            print("\n".join(write_briefs(p)))
        else:
            print("\n".join(stage(p, a.stage)))
    except Stop as ex:
        print(f"STOP: {ex}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
