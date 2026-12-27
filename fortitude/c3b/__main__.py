"""Synthetic integration CLI. The guarded historical entry point accepts no inputs."""
import argparse
import json
import sys

from ..c2a import unique
from .synthetic import DEFAULT, example


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--stdin", action="store_true", help="read a synthetic v1 recipe from stdin")
    parser.add_argument("--trace", action="store_true", help="include synthetic panels and books")
    parser.add_argument("--delayed", action="store_true", help="09:20 sensitivity")
    parser.add_argument("--minimum", choices=(60, 58), type=int, default=60)
    parser.add_argument("--fee-bps", choices=(20, 40), type=int, default=20)
    parser.add_argument("--all", action="store_true", help="all four coverage and fee combinations")
    opts = parser.parse_args()
    try:
        recipe = json.load(sys.stdin, object_pairs_hook=unique) if opts.stdin else DEFAULT
        variants = None if opts.all else [(opts.minimum, opts.fee_bps)]
        result = example(recipe, runs=variants, trace=opts.trace, delayed=opts.delayed)
        print(json.dumps(result, sort_keys=True, allow_nan=False, default=str))
    except (ValueError, TypeError, KeyError, ArithmeticError) as exc:
        parser.error(f"invalid scenario or invariant failure ({type(exc).__name__})")


if __name__ == "__main__":
    main()
