"""No input paths, dates, user-selected release files or model overrides."""
import argparse
import sys

from .approvals import APPROVED


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("preflight", "parity", "reader-parity"):
        commands.add_parser(name, allow_abbrev=False)
    for name, blocks in (("synthetic", ("alpha", "beta")), ("run", ("validation", "reserved"))):
        sub = commands.add_parser(name, allow_abbrev=False)
        sub.add_argument("--block", choices=blocks, required=True)
    args = parser.parse_args()
    if args.command == "run" and args.block not in APPROVED:
        print("SEALED: owner release absent", file=sys.stderr)
        return 3

    from fortitude.c4a.__main__ import encode
    if args.command in ("parity", "reader-parity"):
        from .parity import parity, reader_parity
        result = parity() if args.command == "parity" else reader_parity()
    else:
        from .adapter import preflight, historical
        info = preflight()
        if args.command == "preflight":
            result = info
        elif args.command == "synthetic":
            from .fixture import synthetic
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
        sys.exit(f"C4B stopped ({type(error).__name__}, {code})")
