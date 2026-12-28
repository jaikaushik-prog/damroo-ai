"""A4B: the A4A ledgers driven by the revised machine, and invented comparisons.

Only the controller changes. Fills, fees, stops and accounting come from the A3E review
ledger and from the unmodified C3C engine, exactly as in a4a_books.py.
Run `python -B review_tests/a4b_books.py` for the synthetic comparison table.
"""
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import a4a_books
import a4b_recovery as a4b
from a4a_books import FALL, T, FLOOR, base, flat, world


class ReviewBook(a4a_books.ReviewBook):
    def __init__(self, *args, policy=a4b.Policy(), **kw):
        super().__init__(*args, **kw)
        self.ctl = a4b.Recovery(policy, self.c, self.s)

    def decide(self, i, nav):
        super().decide(i, nav)
        if self.ctl.stopped == i:        # a stalled trial stops at the signal, not the close
            self.halt = i


class AdapterBook(a4a_books.AdapterBook):
    def __init__(self, *args, policy=a4b.Policy(), **kw):
        super().__init__(*args, **kw)
        self.ctl = a4b.Recovery(policy, self.fee, self.slip)

    def freeze(self, i, frame, choices, panel, nav):
        super().freeze(i, frame, choices, panel, nav)
        if self.ctl.stopped == i:
            self.halt = i


SCENARIOS = dict(a4a_books.SCENARIOS)
SCENARIOS["Falls, then climbs 2% a day for 60 sessions"] = FALL+[92*1.02**k for k in range(1, 60)]
SCENARIOS["Falls, recovers fully, then falls again"] = (
    FALL+[92*1.02**k for k in range(1, 41)]+[92*1.02**40*.97**k for k in range(1, 20)])


def compare(name, **kw):
    path = [round(x, 2) for x in SCENARIOS[name]]
    args = world(path, horizon=len(path))
    return (base.Ledger(*args, **kw).run(), a4a_books.ReviewBook(*args, **kw).run(),
            ReviewBook(*args, **kw).run())


def main():
    print("| Invented market | Permanent halt | A4A | A4B | A4B final state | Largest allowance "
          "used | Over allowance | Below floor | Beyond plan |\n|---|---:|---:|---:|---|---:|---:|---:|---:|")
    for name in SCENARIOS:
        old, first, new = compare(name)
        c = new.ctl
        print(f"| {name} | {float(old.nav[-1]):.2f} | {float(first.nav[-1]):.2f} | "
              f"{float(new.nav[-1]):.2f} | {c.state}"
              f"{' (' + ', '.join(c.reasons) + ')' if c.reasons else ''} | {float(c.max_used):.2f}"
              f" | {float(c.allowance_overshoot):.2f} | {float(c.floor_overshoot):.2f} | "
              f"{float(c.gap_breach):.2f} |")


if __name__ == "__main__":
    main()
