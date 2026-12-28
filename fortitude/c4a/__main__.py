"""Rehearse fixed synthetic blocks. Historical release is intentionally absent."""
import argparse
from hashlib import sha256
import json
import platform
import sys


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    commands = parser.add_subparsers(required=True, dest="command")
    commands.add_parser("preflight", allow_abbrev=False)
    demo = commands.add_parser("synthetic", allow_abbrev=False)
    demo.add_argument("--block", choices=("alpha", "beta"), required=True)
    demo.add_argument("--check", action="store_true")
    locked = commands.add_parser("run", allow_abbrev=False)
    locked.add_argument("--block", choices=("validation", "reserved"), required=True)
    args = parser.parse_args()
    if args.command == "run":
        print("SEALED: separate owner release and reviewed custody adapter required", file=sys.stderr)
        return 3

    from .contract import CODE, PIN, check, fingerprint, preflight, read
    cfg, grid = preflight()
    expected = json.loads(read("examples/c4a/reference.json"))
    check(expected["schema"] == "fortitude.c4a.reference.v1"
          and expected["code_sha256"] == fingerprint(CODE), "engine_drift")
    if args.command == "preflight":
        print(encode(dict(schema="fortitude.c4a.preflight.v1", historical="SEALED",
                          python=platform.python_version(), baseline=cfg["baseline"],
                          protocol_sha256=PIN, code_sha256=expected["code_sha256"])))
        return 0

    from .report import synthetic
    payload = encode(synthetic(cfg, grid, args.block))
    digest = sha256(payload.encode()).hexdigest()
    if args.check:
        check(digest == expected["reports"][args.block], "aggregate_drift")
        print(encode(dict(source="synthetic", block=args.block, sha256=digest, matched=True)))
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        reason = str(error) if type(error) is ValueError and str(error).isidentifier() else "failed"
        sys.exit(f"C4A stopped ({type(error).__name__}, {reason})")
