"""CLI for discovery, solver-free certificate replay and concrete witnesses."""

import argparse
import json

from fragment import read
from verify import rational, replay_pair, verify, witness


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("infer", "check", "witness", "replay"):
        sub = commands.add_parser(command)
        sub.add_argument("spec")
        if command == "infer":
            sub.add_argument("--json", action="store_true", help="emit certificate instead of summary")
        else:
            sub.add_argument("evidence", help="pair JSON" if command == "replay" else "certificate JSON")
        if command in ("witness", "replay"):
            sub.add_argument("c", type=rational)
            sub.add_argument("lam", type=rational)

    args = parser.parse_args()
    try:
        spec = read(args.spec)
        if args.command == "infer":
            from infer import infer

            cert = infer(spec)
            result = verify(spec, cert)
            output = cert if args.json else result.summary()
        else:
            evidence = read(args.evidence)
            if args.command == "check":
                output = verify(spec, evidence).summary()
            elif args.command == "witness":
                output = witness(spec, evidence, args.c, args.lam)
            else:
                replay_pair(spec, evidence, args.c, args.lam)
                output = {"strict_drop": True}
        print(json.dumps(output, separators=(",", ":")))
    except (OSError, ValueError, RecursionError, ArithmeticError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
