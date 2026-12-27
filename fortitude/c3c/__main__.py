"""Run the frozen C3C grid. No caller-supplied path, date, or model switches."""
import argparse
import json
from pathlib import Path
import sys
import traceback

from .report import build
from .source import load

REVIEWED = Path(__file__).resolve().parents[2] / "examples/c3c/aggregate.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--check", action="store_true", help="compare with the reviewed JSON")
    args = parser.parse_args()

    def progress(message):
        print(message, file=sys.stderr, flush=True)

    report = build(*load(progress), progress=progress)
    payload = json.dumps(report, allow_nan=False, separators=(",", ":"))
    if args.check:
        if payload != REVIEWED.read_text(encoding="ascii").strip():
            raise SystemExit("C3C aggregate differs from the reviewed result")
        print("C3C aggregate reproduced")
    else:
        print(payload)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        frames = traceback.extract_tb(error.__traceback__)
        where = [(f.name, f.lineno) for f in frames if Path(f.filename).parent.name == "c3c"]
        sys.exit(f"Stopped ({type(error).__name__}) at {where}")
