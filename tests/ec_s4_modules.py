"""One way for the EC s4 tests to import a reader tree.

The trees under benchmark/ec_s4 (reader, a3prime, v4, v5) reuse module names (ec_reader, ec_jl, tripwire, ...), so a
test file that wants one tree must first take every module of the others out of sys.modules. Each file used to keep its
own list of names. The lists lacked the modules added later: `a7_allowlist` stayed loaded, kept the previous file's
`ec_reader` (it binds it at import) and hooked an evaluator nobody ran, so A7 saw no call and refused nothing. The
verdict of a toy then depended on which file ran before.

`ec_s4_modules` therefore goes by where a module's file lies, not by its name, and checks A7's binding after import."""
import importlib
import sys
from contextlib import contextmanager
from pathlib import Path

EC = Path(__file__).resolve().parents[1] / "benchmark" / "ec_s4"
# a7_allowlist's names for the reader modules it hooks and reads
A7_BINDS = {"J": "ec_jl", "PM": "ec_pm", "R": "ec_reader"}


def _under_ec(path):
    try:
        return Path(path).resolve().is_relative_to(EC)
    except (OSError, TypeError, ValueError):
        return False


def loaded():
    """The names in sys.modules whose file lies under benchmark/ec_s4."""
    return [n for n, m in list(sys.modules.items()) if getattr(m, "__file__", None) and _under_ec(m.__file__)]


def take_out():
    """Remove every module of benchmark/ec_s4 from sys.modules and return them by name."""
    return {n: sys.modules.pop(n) for n in loaded()}


def check_a7_binding():
    """A7 hooks the evaluator in use: `a7_allowlist` holds the very ec_jl, ec_pm and ec_reader that are loaded, and
    `svector_ctor` (which installs A7) holds that `a7_allowlist`. Fails if a stale module is left."""
    a7, a2 = sys.modules.get("a7_allowlist"), sys.modules.get("svector_ctor")
    if a2 is not None and _under_ec(a2.__file__):
        assert a7 is not None and a2.A7 is a7, "svector_ctor holds an a7_allowlist that is not the loaded one"
    if a7 is not None:
        stale = [name for attr, name in A7_BINDS.items() if getattr(a7, attr) is not sys.modules.get(name)]
        assert not stale, f"a7_allowlist holds a stale copy of {', '.join(stale)}"


def load(name):
    """Import one more module inside an open `ec_s4_modules` block, with the same check."""
    mod = importlib.import_module(name)
    check_a7_binding()
    return mod


@contextmanager
def ec_s4_modules(path, *names):
    """Import `names`, in order, afresh with `path` first on sys.path, and yield the modules (one module if one name).
    Nothing of benchmark/ec_s4 loaded before is visible inside, and what was loaded before is back afterwards, also
    when used inside another `ec_s4_modules`. Some modules import late (a7_allowlist imports dispatch_unique when it
    first needs it): run a reader inside its own block, and never from within an inner one."""
    saved, saved_path = take_out(), list(sys.path)
    sys.path[:] = [str(path)] + [p for p in saved_path if not (p and _under_ec(p))]
    try:
        mods = tuple(load(n) for n in names)
        yield mods[0] if len(mods) == 1 else mods
    finally:
        take_out()
        sys.modules.update(saved)
        sys.path[:] = saved_path
