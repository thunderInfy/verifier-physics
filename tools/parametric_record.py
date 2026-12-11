"""Usage: uv run python tools/parametric_record.py parametric/NAME.json [--check]

Runs the parametric claim of NAME.json (physverify.schemes.check_parametric), kernel-checks its row with Lean
(lean_cert.certify, as `python -m physverify.schemes --lean` does) and writes parametric/NAME.record.json: the
row as the checker gives it, the Lean theorems with their statements and proofs, and Lean's answer for each
(accepted, axioms). Without Lean the row keeps its exact-Python label and the record says so; it is not written
over a record whose theorems Lean accepted unless Lean accepts them again.

--check: recompute the row and the statements without Lean and compare them with the record (exit 1 if they
differ). tests/test_monotone_sharp.py does the same."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from physverify.schemes import check_parametric, lean_cert  # noqa: E402

DROP = ("guarantee", "lean")          # the fields Lean sets; the rest of the row is Python's


def build(path: Path, lean: bool) -> dict:
    record = json.loads(path.read_text())
    spec, report = check_parametric(record)
    row = report["checks"][0]
    theorems = lean_cert.sharp_obligations(spec, row, "s0") if row["status"] == "VERIFIED" else []
    out = {"claim file": str(path.relative_to(ROOT)), "theorems": [
        {"name": n, "statement": s, "proof": p} for n, s, p in theorems]}
    if lean:
        results = lean_cert.certify([(spec, report)])
        for t in out["theorems"]:
            res = results.get(t["name"])
            t["lean"] = {"accepted": bool(res and res.ok), "axioms": sorted(res.axioms) if res else []}
    out["row"] = report["checks"][0]
    return out


def same_but_lean(a: dict, b: dict) -> bool:
    strip = lambda r: {**{k: v for k, v in r.items() if k != "theorems"},
                       "row": {k: v for k, v in r["row"].items() if k not in DROP},
                       "theorems": [{k: v for k, v in t.items() if k != "lean"} for t in r["theorems"]]}
    return strip(a) == strip(b)


def main(argv: list[str]) -> int:
    path = (ROOT / next(a for a in argv if not a.startswith("--"))).resolve()
    target = path.with_suffix(".record.json")
    if "--check" in argv:
        ok = same_but_lean(build(path, lean=False), json.loads(target.read_text()))
        print("record matches" if ok else "record differs from the checker at hand")
        return 0 if ok else 1
    new = build(path, lean=True)
    accepted = all(t.get("lean", {}).get("accepted") for t in new["theorems"]) and new["theorems"]
    if target.exists() and not accepted:
        old = json.loads(target.read_text())
        if all(t.get("lean", {}).get("accepted") for t in old["theorems"]):
            print(f"Lean did not accept the theorems now (or is absent); {target.name} not written")
            return 1
    target.write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {target.relative_to(ROOT)}: {new['row']['status']}, {new['row']['guarantee']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
