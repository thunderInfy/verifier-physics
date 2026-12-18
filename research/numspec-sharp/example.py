"""Prepare isolated inputs. The optimizer never sees the source claims."""

import argparse
import json

from fragment import ROOT, read


def example(name):
    spec = read(ROOT / "papers/sclit-2027/local.json")
    del spec["claims"]["monotone_cfl"]
    if name != "local":
        source = read(ROOT / f"specs/generated/burgers/{name}.json")
        for key in ("name", "pde", "scheme"):
            spec[key] = source[key]
    return spec


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=["local", "godunov", "engquist-osher"])
    print(json.dumps(example(parser.parse_args().name)))
