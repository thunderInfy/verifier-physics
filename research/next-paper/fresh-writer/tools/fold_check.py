"""PREREG-S section 3: compare the store-sha fold of select_pilot.py with a fold by writer input (staged spec bytes +
task-line fields). Read-only. Usage: uv run python research/next-paper/fresh-writer/tools/fold_check.py ."""
import hashlib, importlib.util, json, sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT))
sp_path = ROOT / "research/next-paper/fresh-writer/select_pilot.py"
spec = importlib.util.spec_from_file_location("sp", sp_path)
sp = importlib.util.module_from_spec(spec); spec.loader.exec_module(sp)
bv2 = sp._load("build_v2_ro", ROOT / "research/next-paper/g1enc-referee/build_v2.py")
from physverify.schemes import systems

sc = sp._load("sign_cover_ro", ROOT / "tools" / "sign_cover.py")
st = json.loads((ROOT / sp.STORE).read_text())
by_check = {c: s for s, cs in sp.STRATA.items() for c in cs}
raw = {}
for uid, rec in sorted(st["specs"].items()):
    for v in rec.get("claims", []):
        g, lc = v.get("guarantee", ""), v.get("lean_check")
        if not g.startswith("proven (Lean") or rec.get("kind") in sp.DEEP_KINDS or g.startswith(sp.LEAN_CELLS) \
                or lc in sp.EXCLUDED_CHECKS:
            continue
        u = raw.setdefault((uid, lc, v["verdict"]), {"uid": uid, "check": lc, "status": v["verdict"],
                                                    "stratum": by_check[lc], "claims": [],
                                                    "theorems": sp.theorem_names(rec, lc)})
        u["claims"].append(v["claim"])
        u["shas"] = tuple(h for n, h in rec["theorems"] if n in u["theorems"])
raw = list(raw.values())
specs = sc.unit_specs({u["uid"] for u in raw})
raw = [u for u in raw if not systems.is_system(specs[u["uid"]])]


def staged(s):
    s = {k: v for k, v in s.items() if k != "name"}
    return bv2.redact_spec(json.dumps(s, ensure_ascii=False).encode())


for u in raw:
    b = staged(specs[u["uid"]])
    u["spec_sha"] = hashlib.sha256(b).hexdigest()
    u["input"] = (u["spec_sha"], u["stratum"], u["check"], u["status"], tuple(sorted(u["claims"])))
by_sha, by_in = {}, {}
for u in raw:
    by_sha.setdefault(u["shas"], []).append(u)
    by_in.setdefault(u["input"], []).append(u)
print("raw scalar units", len(raw), "| groups by store sha", len(by_sha), "| groups by writer input", len(by_in))
# groups that differ
for k, us in by_sha.items():
    ins = {u["input"] for u in us}
    if len(ins) > 1:
        print("SHA GROUP SPLIT BY INPUT:", [(u["uid"], u["check"], u["status"], u["spec_sha"][:12]) for u in us])
for k, us in by_in.items():
    shas = {u["shas"] for u in us}
    if len(shas) > 1:
        print("INPUT GROUP SPLIT BY SHA:", [(u["uid"], u["check"], u["shas"]) for u in us])
# same input across different uids: list them (folds under the input rule)
n = 0
for k, us in by_in.items():
    if len(us) > 1:
        n += 1
        print("INPUT FOLD:", k[1], k[2], k[3], "|", " ; ".join(u["uid"] for u in us))
print("input folds with >1 member:", n)
