"""Observe the two R4C WG books. Never alter a position or order."""
from collections import Counter
from decimal import Decimal
from math import fsum

from c1b.custody import require
from fortitude.c3c.engine import START, dec
from fortitude.c3c.report import CALENDAR
from r3b.factors import FIRST
from r4c.ledger import Checked


def cutoff(data):
    dates = [str(d) for d in CALENDAR]
    a, b = (data["runs"][q][0]["WG"] for q in ("60", "58"))
    require(a["m"]["halt"] is None and b["m"]["halt"] is not None)
    trigger = dates.index(b["m"]["halt"])
    peak = max((v, k) for k, v in enumerate(b["nav"][:trigger+1]) if v is not None)[1]
    flat = next(k for k in range(trigger, len(dates)) if b["exposure"][k] == 0)
    require(peak < trigger <= flat)
    return tuple(t+FIRST for t in (peak, trigger, flat))


class Trace(Checked):
    def __init__(self, cuts):
        super().__init__("WG", "ATR", "09:20", 20, 0)
        self.cuts = set(cuts)
        self.owner = {}
        self.flow = []
        self.marks = {}
        self.stats = {}
        self.cash_change = Decimal(0)
        self.entered = set()

    def event(self, signal, j, reason, proceeds, fee=0, realized=0, shortfall=0):
        self.cash_change += proceeds-fee
        self.flow.append([self.now, signal, j, reason, float(proceeds), float(fee),
                          float(realized), float(shortfall)])

    def execute(self, i, panel):
        self.now = i
        before = self.c["invested_cohorts"]
        super().execute(i, panel)
        if self.c["invested_cohorts"] != before:
            self.entered.add(i-1)

    def sell(self, j, quantity, ref, reason):
        signal = self.owner[j]
        realized, fees, over = self.realized, self.fees, self.stop_shortfall
        super().sell(j, quantity, ref, reason)
        self.event(signal, j, reason, quantity*dec(ref), self.fees-fees,
                   self.realized-realized, self.stop_shortfall-over)
        if j not in self.held:
            del self.owner[j]

    def buy(self, j, order, ref, power):
        signal = order.expiry-6
        if j in self.held:
            # The engine has already sold any trim at ref. Transfer only carried units.
            carried = self.held[j].units*dec(ref)
            self.event(self.owner[j], j, "carry_out", carried)
            self.event(signal, j, "carry_in", -carried)
        fees, bought = self.fees, self.bought
        power = super().buy(j, order, ref, power)
        if self.bought > bought:
            self.event(signal, j, "buy", bought-self.bought, self.fees-fees)
        if j in self.held:
            self.owner[j] = signal
        return power

    def close(self, i, panel):
        nav = super().close(i, panel)
        require(abs(self.cash_change + START-self.cash) < Decimal("1e-18"))
        require(self.held.keys() == self.owner.keys())
        require(all(p.expiry-6 == self.owner[j] for j, p in self.held.items()))
        if i in self.cuts:
            self.stats[str(i)] = dict(self.c)
            if nav is None:
                self.marks[str(i)] = None
            else:
                self.marks[str(i)] = [[self.owner[j], j, float(p.units*p.mark),
                                       float(p.units*p.mark-p.basis)] for j, p in self.held.items()]
        return nav

    def finish(self, expected):
        require(self.result() == expected)
        require(not self.owner and len(self.entered) == self.c["invested_cohorts"])
        require(self.entered == {s for _, s, _, reason, *_ in self.flow if reason in ("buy", "carry_in")})
        for i in self.cuts:
            events = [f for f in self.flow if f[0] <= i]
            marks = self.marks[str(i)]
            if marks is None:
                continue
            value = fsum(f[4]-f[5] for f in events) + fsum(m[2] for m in marks)
            pooled = fsum(f[6] for f in events) + fsum(m[3] for m in marks)
            require(abs(value-pooled) < 1e-8)
            require(abs(100+value-expected["nav"][i-FIRST]) < 1e-8)
        return dict(flow=self.flow, marks=self.marks, stats=self.stats, entered=sorted(self.entered))
