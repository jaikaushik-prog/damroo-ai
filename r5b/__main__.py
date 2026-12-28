"""One synthetic aggregate or explicitly requested C4C receipt envelope on stdin."""
import json
import os
import sys

from . import analyze, analyze_authorized
from .guarded import BLOCKS


def distinct(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate field")
    return data


def invalid_constant(_):
    raise ValueError("non-finite JSON constant")


def main():
    args = sys.argv[1:]
    if args and (len(args) != 2 or args[0] != "--block" or args[1] not in BLOCKS):
        sys.exit("Usage: python -m r5b [--block validation|reserved]")
    try:
        if args:
            from fortitude.c4c import approvals
            from submission.evaluation import parse

            pin = os.environ.get("FORTITUDE_R5D_REVIEW_SHA256")
            if not pin or set(approvals.APPROVED) != {args[1]}:
                raise ValueError("missing calendar sign-off or owner approval")
            envelope = parse(sys.stdin.read())
            if type(envelope) is not dict or set(envelope) != {"aggregate", "receipt", "review"}:
                raise ValueError("aggregate, receipt and calendar review required")
            result = analyze_authorized(**envelope, block=args[1], review_sha256=pin)
        else:
            source = json.load(sys.stdin, object_pairs_hook=distinct, parse_constant=invalid_constant)
            result = analyze(source)
        print(json.dumps(result, allow_nan=False, sort_keys=True, separators=(",", ":")))
    except (ValueError, OverflowError, RecursionError, OSError, ImportError):
        # Do not echo the document, values or file locations.
        if args:
            sys.exit("C4C authorization or verification failed.")
        sys.exit("R5B requires one consistent synthetic C4C v1 aggregate (alpha or beta).")


if __name__ == "__main__":
    main()
