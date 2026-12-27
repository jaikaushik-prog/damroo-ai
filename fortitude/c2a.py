"""Run one synthetic scenario through the C2A ledger."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import sys

from .ledger import require, simulate


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def main(args=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("scenario", help="UTF-8 scenario JSON or - for stdin")
    cli.add_argument("-o", "--output", type=Path, help="create a new trace file (default stdout)")
    options = cli.parse_args(args)
    try:
        raw = sys.stdin.read() if options.scenario == "-" else Path(options.scenario).read_text(
            encoding="utf-8-sig")
        scenario = json.loads(raw, parse_float=Decimal, object_pairs_hook=unique)
        trace = json.dumps(simulate(scenario), indent=2, sort_keys=True, allow_nan=False) + "\n"
        if options.output:
            with options.output.open("x", encoding="utf-8", newline="\n") as f:
                f.write(trace)
        else:
            sys.stdout.write(trace)
    except FileExistsError:
        cli.error("output already exists")
    except OSError:
        cli.error("could not read scenario or write trace")
    except (KeyError, TypeError, ArithmeticError, RecursionError):
        cli.error("missing or malformed scenario field")
    except ValueError as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
