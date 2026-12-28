"""One synthetic C4C aggregate on stdin, one diagnostics object on stdout."""
import json
import sys

from . import analyze


def distinct(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate field")
    return data


def invalid_constant(_):
    raise ValueError("non-finite JSON constant")


def main():
    if len(sys.argv) != 1:
        sys.exit("Usage: python -m r5b < synthetic.json")
    try:
        source = json.load(sys.stdin, object_pairs_hook=distinct, parse_constant=invalid_constant)
        result = analyze(source)
        print(json.dumps(result, allow_nan=False, sort_keys=True, separators=(",", ":")))
    except (ValueError, OverflowError, RecursionError):
        # Do not echo the document, values or file locations.
        sys.exit("R5B requires one consistent synthetic C4C v1 aggregate (alpha or beta).")


if __name__ == "__main__":
    main()
