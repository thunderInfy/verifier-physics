"""PREREG-S sections 6, 8, 16: claimed range, a and lam_pole of every range-keyed unit of arm S's population (positivity,
tvd_harten, lmp_claim, tv_increase / max_principle_violation refutations). Run from the repository root."""
import importlib.util
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
s = importlib.util.spec_from_file_location("sc", ROOT / "tools/sign_cover.py")
sc = importlib.util.module_from_spec(s)
s.loader.exec_module(sc)
from physverify import schemes  # noqa: E402
from physverify.schemes import checks, limiters  # noqa: E402

pop = ROOT / "research/next-paper/fresh-writer/population.txt"
rows = [line.split(" | ") for line in pop.read_text().splitlines() if not line.startswith("#")]
want = [r for r in rows if r[1] in ("positivity", "tvd_harten", "lmp_claim")
        or " :: tv_increase :: " in r[0] or " :: max_principle_violation :: " in r[0]]
specs = sc.unit_specs({r[0].split(" :: ")[0] for r in want})
for r in want:
    uid = r[0].split(" :: ")[0]
    sp = schemes.exact_numbers(specs[uid])
    key = "positive_cfl" if r[1] == "positivity" else "tvd_cfl"
    lo, hi = (Fraction(x) for x in sp["claims"][key])
    a = checks.linear_coefficients(sp)[0] if key == "positive_cfl" else limiters._advection(sp)
    status = r[0].split(" :: ")[-1]
    print(f"{r[1]:10s} {status:8s} {key} [{lo}, {hi}] a={a} nu0_in={lo <= 0 <= hi} neg_nu_in={lo < 0} "
          f"lam_pole={r[5]} 10ii={r[4]}/{r[6]} | {uid}")
