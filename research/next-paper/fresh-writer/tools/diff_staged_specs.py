"""PREREG-S section 3: unified diff of the staged spec bytes of two store unit ids.
Usage: uv run python research/next-paper/fresh-writer/tools/diff_staged_specs.py . '<unit id>' '<unit id>'"""
import difflib, importlib.util, json, sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT))


def load(name, p):
    s = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


bv2 = load("bv2", ROOT / "research/next-paper/g1enc-referee/build_v2.py")
sc = load("sc", ROOT / "tools/sign_cover.py")
a, b = sys.argv[2], sys.argv[3]
specs = sc.unit_specs({a, b})


def staged(s):
    s = {k: v for k, v in s.items() if k != "name"}
    return bv2.redact_spec(json.dumps(s, ensure_ascii=False).encode()).decode()


print("".join(difflib.unified_diff(staged(specs[a]).splitlines(True), staged(specs[b]).splitlines(True), a, b, n=1)))
