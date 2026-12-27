"""No path overrides, individual outputs or historical caches."""
import sys
from .engine import run
from .inputs import load
from .summaries import render


def main():
    if len(sys.argv) != 1:
        sys.exit("R2 takes no options.")
    try:
        rows, counts = run(load())
        result = render(rows, counts)
    except Exception as error:
        sys.exit(f"R2 stopped ({type(error).__name__}). No results released.")
    sys.stdout.buffer.write(result.encode("utf-8"))


if __name__ == "__main__":
    main()
