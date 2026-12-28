"""One synthetic aggregate or explicitly requested C4C receipt envelope on stdin."""
import json
import sys

from . import analyze, analyze_authorized
from .guarded import BLOCKS, CalendarAuditPending, require_calendar_contract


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
            require_calendar_contract()  # Fail before reading a historical stream.
            from submission.evaluation import parse

            envelope = parse(sys.stdin.read())
            if type(envelope) is not dict or set(envelope) != {"aggregate", "receipt"}:
                raise ValueError("aggregate and receipt required")
            result = analyze_authorized(envelope["aggregate"], envelope["receipt"], block=args[1])
        else:
            source = json.load(sys.stdin, object_pairs_hook=distinct, parse_constant=invalid_constant)
            result = analyze(source)
        print(json.dumps(result, allow_nan=False, sort_keys=True, separators=(",", ":")))
    except CalendarAuditPending as error:
        sys.exit(str(error))
    except (ValueError, OverflowError, RecursionError, OSError, ImportError):
        # Do not echo the document, values or file locations.
        if args:
            sys.exit("C4C authorization or verification failed.")
        sys.exit("R5B requires one consistent synthetic C4C v1 aggregate (alpha or beta).")


if __name__ == "__main__":
    main()
