"""Reconcile W0 first, then run the single authorized alternative."""
from decimal import Decimal
from itertools import product
import json

from c1b.custody import require
from fortitude.c3c.__main__ import REVIEWED
from fortitude.c3c.engine import Book, START
from fortitude.c3c.report import number, summarize
from r4a.trace import reference

CLOCKS = ("09:20", "09:25")
FEES = (20, 40)
SLIP = (0, 5, 10)
GRID = tuple(product(CLOCKS, FEES, SLIP))
CONTROL = ("F", "B", "M", "MG")
TRADE = ("buys", "over_limit", "no_slot", "unfunded")
CANCEL = ("forced_cancel", "missing_entry")


def count(c, fields):
    return sum(c[k] for k in fields)


class Checked(Book):
    """Observe unchanged C3C execution, including trims that pass through buy()."""

    def sell(self, j, quantity, ref, reason):
        if reason == "trim":
            require(j in self.plan and j not in self.trimmed)
            self.trimmed.add(j)
        return super().sell(j, quantity, ref, reason)

    def buy(self, j, order, ref, power):
        require(j not in self.visited)
        self.visited.add(j)
        before = count(self.c, TRADE)
        flat_roll = j in self.held and self.held[j].units == order.target
        power = super().buy(j, order, ref, power)
        outcomes = count(self.c, TRADE) - before
        if j in self.trimmed:
            # A3E-1. A trimmed order must not also buy or suffer a buy rejection.
            require(outcomes == 0)
        elif flat_roll:
            self.c["exact_roll"] += 1
            require(outcomes == 0)
        else:
            require(outcomes == 1)
        return power

    def execute(self, i, panel):
        self.trimmed, self.visited = set(), set()
        before = count(self.c, CANCEL)
        orders = set(self.plan)
        super().execute(i, panel)
        require(self.trimmed <= self.visited <= orders)
        require(len(orders - self.visited) == count(self.c, CANCEL) - before)

    def result(self):
        m, months = summarize(self)
        c = self.c
        require(c["orders"] == c["selected"] - c["no_atr"] - c["pending_skip"])
        require(c["orders"] == count(c, TRADE + CANCEL + ("trim", "exact_roll")))
        require(m["end_nav"] is not None and not m["unresolved"] and not self.held)
        gross = self.sold - self.bought
        require(abs(self.cash - START - gross + self.fees + self.slippage) < Decimal("1e-18"))
        return dict(m=m, months=months, orders=c["orders"], exact=c["exact_roll"],
                    gross=float(gross), nav=[float(v) if v is not None else None
                                             for v, _, _ in self.history],
                    exposure=[e for _, e, _ in self.history])


def verify(base, args, arm, data):
    n, row = next((n, r) for n, r in enumerate(base["books"]) if r[:6] == [*args, "ATR", arm])
    fields = dict(zip(base["columns"], row, strict=True))
    require(all(fields[k] == v for k, v in data["m"].items()))
    require(base["monthly"][n] == data["months"])
    if str(n) in base["primary_nav"]:
        require([number(x) for x in data["nav"]] == base["primary_nav"][str(n)])


def books(panel, frames, policies, progress):
    base = json.loads(REVIEWED.read_text(encoding="ascii"))
    results = {q: [{} for _ in GRID] for q in policies}
    for arm in (*CONTROL, "WG"):
        for q, plans in policies.items():
            for row, (when, fee, slip) in zip(results[q], GRID, strict=True):
                b = Checked(arm, "ATR", when, fee, slip)
                data = b.run(panel, frames, plans).result()
                if arm != "WG":
                    verify(base, (int(q), when, fee, slip), arm, data)
                row[arm] = data
        progress(f"{arm} 24 books checked")
    market, _ = reference(panel, frames)
    return results, market
