"""Print the aggregate evidence from the completed private trace."""
import sys

from .replay import read, stop
from .report import render


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(render(read()))
    except Exception as exc:
        stop(exc)
