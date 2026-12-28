"""A4C: expected behaviour of an evaluation block, written without C4A, C4B or C4C code.

The ledger is the A3E exact-fraction replay, restarted per block. The rank rule is pairwise
counting from P03 section 14. Statistics are recomputed from published rows only.
"""
from datetime import date
from fractions import Fraction as Fr
from math import sqrt
from statistics import fmean, stdev

import test_a3e_execution as base
from test_a3e_inputs import expected_arms, percentiles

WG = (2, 2, 1, 1)
UNGATED = ("M", "U", "O5", "BH10")


def rebalance(lo, stop, first):
    """Every fifth live session on the original clock, from the last prior close onward."""
    return tuple(i for i in range(max(lo-1, first), stop) if i % 5 == 4)


def owned(t, lo, stop):
    """A cohort belongs to a block only if it enters and is due to exit inside it."""
    return t+1 in range(lo, stop) and t+6 in range(lo, stop)


class BlockLedger(base.Ledger):
    """One fresh book over sessions [lo, stop) with 100 in cash and no memory."""
    def __init__(self, lo, stop, *args, **kw):
        super().__init__(*args, digits=60, **kw)
        self.lo, self.stop = lo, stop

    def decide(self, i, nav):
        if owned(i, self.lo, self.stop):
            super().decide(i, nav)

    def run(self):
        if self.lo-1 in self.frames:
            self.decide(self.lo-1, Fr(100))
        for i in range(self.lo, self.stop):
            if self.pos or self.plan:
                self.trade(i)
            nav = self.mark(i)
            if i in self.frames:
                self.decide(i, nav)
        return self


def vote(scores, weights=WG):
    """Weighted average-tie percentiles inside the positive F1 shortlist, stable key last."""
    ids = sorted(scores, key=lambda j: (-scores[j][1], j))
    ids = [j for j in ids[:-(-3*len(ids)//10)] if scores[j][1] > 0]
    ranks = [percentiles({j: scores[j][c] for j in ids}) for c in (1, 2, 3, 4)]
    total = {j: sum(w*r[j] for w, r in zip(weights, ranks)) for j in ids}
    return tuple(sorted(ids, key=lambda j: (-total[j], j))[:10])


def arms(rows, minimum):
    """Expected picks of every arm from one frame's stock rows, or None below 60 names."""
    scores = {r[0]: r[2:7] for r in rows if r[1] >= minimum}
    return dict(expected_arms(scores), WG=vote(scores)) if len(scores) >= 60 else None


def statistics(nav, days, fee_bp):
    """Published metrics from a published NAV path. `nav` holds None where unconfirmed."""
    moves = [b/a-1 for a, b in zip(nav, nav[1:]) if None not in (a, b)]
    peak, worst = 100.0, 0.0
    for x in nav:
        if x is not None:
            peak = max(peak, x)
            worst = min(worst, x/peak-1)
    sd = stdev(moves) if len(moves) > 1 else None
    ends = {d[:7]: k for k, d in enumerate(days)}
    marks = [100.0]+[nav[k] for k in ends.values()]
    monthly = [b/a-1 if None not in (a, b) else None for a, b in zip(marks, marks[1:])]
    known = [m for m in monthly if m is not None]
    span = (date.fromisoformat(days[-1])-date.fromisoformat(days[0])).days
    return dict(end_nav=nav[-1], net_return=nav[-1]/100-1 if nav[-1] is not None else None,
                max_drawdown=worst, daily_pairs=len(moves), stale_days=nav.count(None),
                volatility=sd*sqrt(252) if sd is not None else None,
                sharpe=fmean(moves)*sqrt(252)/sd if sd else None,
                cagr=(nav[-1]/100)**(365.25/span)-1 if nav[-1] is not None and span else None,
                target_months=sum(m >= .01 for m in known), measured_months=len(known),
                target_rate=sum(m >= .01 for m in known)/len(known) if known else None), monthly
