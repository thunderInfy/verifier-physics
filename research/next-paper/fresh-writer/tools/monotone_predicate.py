"""PREREG-S section 3: which monotonicity refutation units of arm S's population are stated with MonotoneVec
(five-point stencil) and which with MonotoneOn3. Run from the repository root."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
s = importlib.util.spec_from_file_location("sc", ROOT / "tools/sign_cover.py")
sc = importlib.util.module_from_spec(s)
s.loader.exec_module(sc)
from physverify import schemes  # noqa: E402
from physverify.expr import variables  # noqa: E402
from physverify.schemes import checks  # noqa: E402

pop = ROOT / "research/next-paper/fresh-writer/population.txt"
rows = [line.split(" | ") for line in pop.read_text().splitlines() if not line.startswith("#")]
want = [r for r in rows if " :: monotonicity :: " in r[0]]
specs = sc.unit_specs({r[0].split(" :: ")[0] for r in want})
for r in want:
    uid = r[0].split(" :: ")[0]
    e = checks.update(schemes.exact_numbers(specs[uid]))
    wide = checks.stencil_of(variables(e)) != checks.STENCIL
    print("MonotoneVec" if wide else "MonotoneOn3", "|", uid)
