"""A4A: two ledgers driven by the same recovery machine, and invented comparisons.

`ReviewBook` extends the exact-fraction ledger written for A3E.
`AdapterBook` subclasses the unchanged C3C engine, as a pattern for a later replay.
Run `python -B review_tests/a4a_books.py` for the synthetic comparison table.
"""
from dataclasses import replace
from decimal import Decimal as D
from fractions import Fraction as Fr
from pathlib import Path
from random import Random
from statistics import NormalDist, median
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import a4a_recovery as a4a
import test_a3e_execution as base
from fortitude.c3c import engine

T, FLOOR, OPEN = base.T, base.FLOOR, base.OPEN


class ReviewBook(base.Ledger):
    """The A3E ledger with its permanent halt replaced by the recovery machine."""
    def __init__(self, *args, policy=a4a.Policy(), **kw):
        super().__init__(*args, **kw)
        self.ctl = a4a.Recovery(policy, self.c, self.s)
        self.blocked = 0

    def mark(self, i):
        keep, self.halt = self.halt, -1          # suppress the original trigger only
        nav = super().mark(i)
        self.halt = keep
        due = sum(bool(p["due"]) or p["broken"] for p in self.pos.values())
        state = self.ctl.close(i, nav, len(self.pos), due)
        self.halt = i if state in a4a.NO_ENTRY and keep is None else (
            keep if state in a4a.NO_ENTRY else None)
        return nav

    def decide(self, i, nav):
        super().decide(i, nav)
        if not self.plan:
            return
        orders = [a4a.Order(j, o["q"], o["L"], o["D"]) for j, o in self.plan.items()]
        held = {j: a4a.Holding(p["q"], base.fr(self.t[j].close[i]), p["stop"], bool(p["due"]))
                for j, p in self.pos.items()}
        ok = self.ctl.admit(i, nav, orders, held)
        self.blocked += len(orders)-len(ok)
        self.plan = {j: dict(self.plan[j], q=o.units) for j, o in ok.items()}


class AdapterBook(engine.Book):
    """C3C's Book, unmodified, with its halt latch owned by the recovery machine."""
    def __init__(self, arm, method, when, fee_bp, slip_bp, policy=a4a.Policy()):
        super().__init__(arm, method, when, fee_bp, slip_bp)
        self.ctl = a4a.Recovery(policy, self.fee, self.slip)

    def close(self, i, panel):
        keep, self.halt = self.halt, -1
        nav = super().close(i, panel)
        self.halt = keep
        due = sum(bool(p.pending) or p.broken for p in self.held.values())
        if self.ctl.close(i, nav, len(self.held), due) in a4a.NO_ENTRY:
            self.halt = i if keep is None else keep
        else:
            self.halt = None
        return nav

    def freeze(self, i, frame, choices, panel, nav):
        super().freeze(i, frame, choices, panel, nav)
        if not self.plan:
            return
        orders = [a4a.Order(j, Fr(o.target), Fr(o.limit), Fr(o.distance))
                  for j, o in self.plan.items()]
        held = {j: a4a.Holding(Fr(p.units), Fr(p.mark), Fr(p.stop), bool(p.pending))
                for j, p in self.held.items()}
        ok, factor = self.ctl.admit(i, nav, orders, held), self.ctl.size
        dropped = len(self.plan)-len(ok)
        scale = D(factor.numerator)/factor.denominator
        self.plan = {j: replace(o, target=o.target*scale, budget=o.budget*scale)
                     for j, o in self.plan.items() if j in ok}
        self.c["risk_blocked"] += dropped
        self.c["orders"] -= dropped
        self.c["ordered_cohorts"] -= not self.plan


# ---------------------------------------------------------------- invented markets
def world(path, names=10, atr=2.0, horizon=70, drop=()):
    """Every name trades at one price all day. `path[n]` is the price n sessions after T.

    drop: (session, first slot number kept) removes earlier bars; None removes the session.
    """
    slots = [base.GRID[T][n] for n in (0, 1, 2, 40, 74)]
    levels = [path[min(n, len(path)-1)] for n in range(horizon)]
    tapes = []
    for j in range(names):
        t = base.Tape()
        for n, x in enumerate(levels):
            t.close[T+n] = x
            t.bars[T+n] = {k: (x, x) for k in slots}
        for n, keep, who in drop:
            if j in who:
                t.bars[T+n] = {} if keep is None else {k: t.bars[T+n][k] for k in slots[keep:]}
                if keep is None:
                    t.close[T+n] = 0
        a = atr if callable(atr) else (lambda n: atr)
        t.atr = {d: a(d-T) for d in base.DATES}
        tapes.append(t)
    signals = [T+n for n in range(0, horizon-8, 5)]
    frames = {d: base.ADMIT for d in signals}
    picks = {d: {"F": tuple(range(names))} for d in signals}
    return tapes, frames, picks


def flat(x, n):
    return [x]*n


# One cohort stopped out, a second held through the 8% trigger. The restart signal is T+30.
FALL = flat(100.0, 4)+flat(95.0, 3)+flat(92.0, 24)
SCENARIOS = {
    "Falls, then climbs 1% a day": FALL+[92*1.01**k for k in range(1, 45)],
    "Falls, then climbs 0.4% on average, with 1% setbacks": FALL
    + [92*1.004**k*(1 if k % 2 else .99) for k in range(1, 90)],
    "Falls, then keeps falling 1% a day": FALL+[92*.99**k for k in range(1, 45)],
    "Falls, then alternates +2% and -2%": FALL+[92*(1.02 if k % 2 else 1) for k in range(45)],
    "Rebounds during the cooldown only": flat(100.0, 4)+flat(95.0, 3)+flat(92.0, 2)
    + [92+k/2 for k in range(1, 17)]+flat(100.0, 45),
    "Falls, restarts, then gaps down 25%": FALL+flat(92.0, 2)+flat(69.0, 40),
    "First fall gaps straight past 10%": flat(100.0, 4)+flat(70.0, 70),
}


def compare(name, atr=2.0, **kw):
    path = [round(x, 2) for x in SCENARIOS[name]]
    args = world(path, atr=atr, horizon=len(path))
    old = base.Ledger(*args, **kw).run()
    new = ReviewBook(*args, **kw).run()
    return old, new


# ---------------------------------------------------------------- can the peak be regained?
def ratio_needed(start, peak, allowance=2.0):
    """Total gains over total losses, if exactly the allowance is lost on the way."""
    return (peak-start+allowance)/allowance


def sharpe_needed(ratio):
    """Annual Sharpe at which Gaussian daily changes have this gain/loss ratio."""
    n, lo, hi = NormalDist(), 0.0, 5.0
    for _ in range(80):
        z = (lo+hi)/2
        lo, hi = (z, hi) if (n.pdf(z)+z*n.cdf(z))/(n.pdf(z)-z*n.cdf(-z)) < ratio else (lo, z)
    return lo*252**.5


def odds(sharpe, start=92.0, vol=.029, paths=1500, seed=17, gross=True):
    """Invented Gaussian trials with continuous exposure. Share regaining 100, median length.
    gross=False charges only the net loss below the restart NAV, an alternative to RP10."""
    g, sd, won, days = Random(seed), vol/252**.5, 0, []
    for _ in range(paths):
        nav, used, d = start, 0.0, 0
        while used < 2 and 90 < nav < 100 and d < 1338:
            move = nav*(sharpe*vol/252+sd*g.gauss(0, 1))
            nav, d = nav+move, d+1
            used = used+max(0, -move) if gross else max(0, start-nav)
        won += nav >= 100
        days.append(d)
    return won/paths, median(days)


def main():
    print("| Invented market | Permanent halt | Recovery policy | Final state | Restarts | "
          "Allowance used | Beyond floor |\n|---|---:|---:|---|---:|---:|---:|")
    for name in SCENARIOS:
        old, new = compare(name)
        c = new.ctl
        print(f"| {name} | {float(old.nav[-1]):.2f} | {float(new.nav[-1]):.2f} | {c.state}"
              f"{' (' + ', '.join(c.reasons) + ')' if c.reasons else ''} | {c.restarts} | "
              f"{float(c.used):.2f} | {float(c.overshoot['floor']):.2f} |")
    print("\n| Annual Sharpe while invested | Regains peak | Median invested days | "
          "Regains peak if only net loss is charged |\n|---:|---:|---:|---:|")
    for s in (0, 1, 2, 3, 5, 8):
        (p, d), (q, _) = odds(s), odds(s, gross=False)
        print(f"| {s} | {100*p:.1f}% | {d:.0f} | {100*q:.1f}% |")


if __name__ == "__main__":
    main()
