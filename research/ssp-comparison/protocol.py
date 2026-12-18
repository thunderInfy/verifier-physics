"""Lossless wire format shared by the driver and isolated children."""

from fractions import Fraction as Q
from hashlib import sha256
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".scratch"
ARCHIVE = SCRATCH / "numspec.zip"
PIN = "d95dd93238ca7dce9dbd975f4f0ad31a95df5534"
THREADS = dict(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
LIMIT = 120
TOLS = (3e-16, 1e-9)
ACCS = (1e-10, 1e-13)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def encode(obj):
    def exact(x):
        if isinstance(x, Q):
            return str(x)
        raise TypeError(type(x).__name__)
    return json.dumps(obj, allow_nan=False, sort_keys=True, separators=(",", ":"),
                      default=exact).encode()


def decode(data):
    def unique(items):
        obj = dict(items)
        require(len(obj) == len(items), "duplicate field")
        return obj

    def finite(value):
        number = float(value)
        require(math.isfinite(number), "nonfinite JSON")
        return number

    return json.loads(data, object_pairs_hook=unique, parse_constant=finite, parse_float=finite)


def inputs():
    data = (HERE / "known-pilot.json").read_bytes()
    require(digest(data) == "91e2a57a3da22d7685ebc9b994720aba5feced697cb08e41b1d9ffc3ea1be272",
            "input hash")
    return decode(data)


def estimate(raw, cap):
    value = float(raw)
    if value == math.inf:
        status = "cap-censored"
    elif not math.isfinite(value):
        status = "nonfinite"
    elif not 0 <= value <= cap:
        status = "invalid"
    else:
        status = "estimate"
    return dict(status=status, raw=repr(raw) if type(raw) is int else repr(value), bits=struct.pack(">d", value).hex(),
                binary=Q.from_float(value) if math.isfinite(value) else None,
                integer=type(raw) is int)
