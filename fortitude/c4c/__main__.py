"""Fixed WG comparison CLI. No user-supplied data paths, dates, weights or pins."""
import argparse
import sys

from .approvals import APPROVED


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("preflight", "parity"):
        commands.add_parser(name, allow_abbrev=False)
    for name, blocks in (("synthetic", ("alpha", "beta")), ("run", ("validation", "reserved"))):
        sub = commands.add_parser(name, allow_abbrev=False)
        sub.add_argument("--block", choices=blocks, required=True)
    args = parser.parse_args()
    if args.command == "run" and args.block not in APPROVED:
        print("SEALED: no C4C owner approval", file=sys.stderr)
        return 3
    from fortitude.c4a.__main__ import encode
    if args.command == "parity":
        from .parity import replay
        result = replay()
    else:
        from .adapter import historical, preflight, synthetic
        if args.command == "preflight":
            result = preflight()
        elif args.command == "synthetic":
            result = synthetic(args.block)
        else:
            result = historical(args.block)
    print(encode(result))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        code = str(error) if type(error) is ValueError and str(error).isidentifier() else "failed"
        sys.exit(f"C4C stopped ({type(error).__name__}, {code})")
