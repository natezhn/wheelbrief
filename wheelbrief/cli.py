import argparse
import json

from .core import DATA, assess, compare, coverage


def main():
    p = argparse.ArgumentParser(description="Compare exact Python wheel pins offline.")
    commands = p.add_subparsers(dest="action", required=True)
    commands.add_parser("coverage")
    for name in ("check", "compare"):
        a = commands.add_parser(name)
        a.add_argument(
            "--system", action="append", choices=DATA["systems"], required=True
        )
        a.add_argument("--through", required=True)
        if name == "check":
            a.add_argument("--proof", action="store_true")
            a.add_argument("pins", nargs="+")
        else:
            a.add_argument("--before", nargs="+", required=True)
            a.add_argument("--after", nargs="+", required=True)
    args = p.parse_args()
    try:
        if args.action == "coverage":
            result = coverage()
        elif args.action == "check":
            result = assess(args.pins, args.system, args.through, args.proof)
        else:
            result = compare(args.before, args.after, args.system, args.through)
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
