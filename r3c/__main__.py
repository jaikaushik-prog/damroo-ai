"""Read private derived columns, freeze choices, then read the original labels."""
from pathlib import Path
import sys
import traceback

from .decisions import freeze
from .measures import evaluate
from .replay import archive, read
from .tables import render


def run():
    a, frames = archive()
    extras, totals, adverse = read(a)
    plans = freeze(frames, extras)
    series = evaluate(plans, extras, a.read("labels"), adverse)
    return render(series, totals)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(run())
    except Exception as err:
        trace = traceback.extract_tb(err.__traceback__)
        where = [(f.name, f.lineno) for f in trace if Path(f.filename).parent.name=="r3c"]
        raise SystemExit(f"R3C stopped ({type(err).__name__}) at {where}") from None
