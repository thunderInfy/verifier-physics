"""Replay the two reviewed routes offline, then check the displayed rays."""

import os
import re
import subprocess
import sys
from ast import literal_eval
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
PILOT = Path("research/rusanov-pilot")
MANIFEST = "f836b523811a865ab36c1449a95422549cf3cc21893680d1a52a76ed082196a5"
ASSEMBLY = "58b925f2018e50f87da6612c8d1e37cf002279718478ef51a5e657824451f19c"
ROUTES = {
    "Goals.lean": "f39f2e53585232418204c44e2295a40fb6fb2b589e1b2c1be40b5c314da4427a",
    "Direct.lean": "7f7f560bb783f2f80b38f960c5f79b07fa83f5cb658a170d33987058c2bdc7b0",
    "Certificate.lean": "a33d5061a777b40c9863bdc10c792aa82ea9e72339c311ef0d0d937cc257f609",
    "replay.sh": "d79153383862e97c2ee149adcbd35a1326bc57b7cad90c02750d2186e19718fe",
    "certificate.py": "36b67cc1a943cf75efd179d8ab6b1abe027c5c9eef1003ba29583544ea5f5174",
}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def verify(data, digest, name):
    require(sha256(data).hexdigest() == digest, f"SHA256 mismatch for {name}")


def snapshot(root, dest):
    manifest = (root / PILOT / "upstream.sha256").read_bytes()
    verify(manifest, MANIFEST, "upstream.sha256")
    pins = {}
    for line in manifest.decode("ascii").splitlines():
        digest, name = line.split("  ")
        pins[Path(name)] = digest
    require(len(pins) == 36, "Expected 36 upstream files")
    pins.update({PILOT / name: digest for name, digest in ROUTES.items()})
    # Import and replay only these bytes, without any checkout bytecode caches.
    for path, digest in pins.items():
        data = (root / path).read_bytes()
        verify(data, digest, path)
        (dest / path).parent.mkdir(parents=True, exist_ok=True)
        (dest / path).write_bytes(data)


def environment(lean):
    paths = os.environ.get("LEAN_PATH")
    if not paths:
        packages = ROOT / "lean/.lake/packages"
        paths = os.pathsep.join(map(str, sorted(packages.glob("*/.lake/build/lib/lean"))))
    require(all(Path(p).is_absolute() and Path(p).is_dir() for p in paths.split(os.pathsep)),
            "Expected absolute prebuilt library directories on LEAN_PATH")
    pin = (lean / "lean-toolchain").read_text().strip()
    env = dict(os.environ, LEAN_PATH=paths, ELAN_TOOLCHAIN=pin)
    version = subprocess.check_output(["elan", "run", pin, "lean", "--version"], env=env)
    expected = pin.removeprefix("leanprover/lean4:v")
    require(version.startswith(f"Lean (version {expected},".encode()), "Wrong Elan toolchain")
    require(version == subprocess.check_output(["lean", "--version"], env=env),
            "Lean version mismatch between routes")
    return env


def flux(p, q, speed=None):
    m = max(abs(p), abs(q)) if speed is None else speed
    return (p * p + q * q) / 4 - m * (q - p) / 2


def update(point, speed=None):
    a, b, d = point
    return b - (flux(b, d, speed) - flux(a, b, speed))  # λ = 1


def controls(result):
    # certificate.py has already checked this exact line against its expected result.
    match = re.fullmatch(r"certified radius=(\S+) z=(.+) l=(.+) r=(.+) proposal=1/2 refuted", result)
    require(match, "Missing displayed rays")
    radius = Q(match[1])
    require(Q(1, 4) < radius == Q(1, 3), "Expected Positive above the proposed 1/4 cutoff")

    def triple(text):
        a, (b, d) = literal_eval(text)
        return a, b, d

    z, left, right = map(triple, match.groups()[1:])
    t, c, x = Q(1, 5), Q(1, 2), Q(2, 5)

    def point(end):
        return tuple(c * ((1 - t) * a + t * b) for a, b in zip(z, end))

    def reflect(p):
        return tuple(-a for a in reversed(p))

    u, v = point(left), point(right)
    require((u, v) == ((x, -c, x), (x, -x, x)), "Unexpected interpolation")
    require((update(u), update(v)) == (-Q(1, 20), -Q(2, 25)), "Unexpected ray outputs")
    for p in (u, v):
        for a, b in zip(p, p[1:]):
            require(flux(-b, -a) == flux(a, b), "Flux reflection failed")
        require(update(reflect(p)) == -update(p), "Update reflection failed")

    lo, hi = reflect(v), reflect(u)
    require((lo, hi) == ((-x, x, -x), (-x, c, -x)), "Unexpected fixed pair")
    for a, b in ((u, v), (lo, hi)):
        require(all(-c <= i <= j <= c for i, j in zip(a, b)) and update(b) < update(a),
                "Expected an ordered counterexample at 1/2")
    require((update(lo), update(hi)) == (Q(2, 25), Q(1, 20)), "Unexpected pair outputs")
    require(update(lo, x) == Q(2, 25) <= update(hi, x) == Q(7, 50), "Frozen speed control failed")
    print(f"Supplied t={t} gives H(u)={update(u)}, H(v)={update(v)}.")
    print(f"At c={c}, H(Sv)={update(lo)} > H(Su)={update(hi)}.")
    print(f"Positive at {radius} rules out a sharp cutoff at 1/4.")
    print(f"Speed frozen at {x} gives {update(lo, x)} <= {update(hi, x)}.")


def main():
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        snapshot(ROOT, root)
        sys.path.insert(0, str(root / "research/numspec-semantics/pipeline"))
        import check

        base = check.source(check.PAPER.read_bytes(), True)
        verify(base.encode("utf-8"), ASSEMBLY, "pipeline assembly")
        print("Source pins match for 36 upstream files, both routes and the pipeline assembly.", flush=True)
        lean = root / "lean"
        env = environment(lean)
        subprocess.run(["sh", root / PILOT / "replay.sh"], cwd=lean, env=env, check=True)
        output = subprocess.check_output(
            [sys.executable, "-I", "-B", "-S", root / PILOT / "certificate.py"],
            cwd=lean, env=env, encoding="utf-8")
        print(output, end="")
        controls(output.splitlines()[0])


if __name__ == "__main__":
    main()
