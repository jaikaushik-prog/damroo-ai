"""Replay features in order, independent of portfolios, labels or later partitions."""
from array import array
from collections import Counter
from math import isfinite

from c1b.coverage import intervals
from c1b.observe import FIRST
from examples.c3a.fixture import NAMES, session
from fortitude.c3b.common import TrueRange
from fortitude.c3c.choices import admitted, verify
from fortitude.factors import events
from r2.support import daily_reference, panel_reference
from r3a.features import Day, realized_variance, simple_history
from r3a.policy import simple_gate
from r3b.choices import ARMS, RULES, pick, rank_columns, shortlist
from r3b.factors import Stock

from .contract import check


class Fiction:
    """Only built-in input. Construct OHLC extrema and recompute ATR from bars."""
    def __init__(self):
        self.prior = {}

    def __call__(self, i, clock):
        quotes = session(i, True, self.prior)
        rows = {}
        for key, tape in quotes.items():
            op = tape.opening
            row = {}
            for k, px, volume in zip(clock.slots, tape.closes, tape.volume):
                row[k] = (op, max(op, px)*1.0005, min(op, px)*0.9995, px, volume)
                op = px
            self.prior[key] = op
            rows[key] = row
        return clock.day, rows


class Series:
    """R3B stock inputs and C3C traded closes/lows, aligned to global live indices."""
    def __init__(self):
        self.positive, self.whole = [], bytearray()
        self.prices, self.close = array("d"), array("d")
        self.atr, self.bars, self.resets = {}, {}, set()
        self.tr = TrueRange()

    def quote(self, i, k):
        row = self.bars.get(i)
        off = 2*(k-FIRST)
        if row is None or off < 0 or off >= len(row):
            return 0., 0.
        return row[off], row[off+1]

    def append(self, i, clock, row, keep, reset):
        if reset:
            self.resets.add(i)
            self.tr = TrueRange()
        check(len(self.close) == i and row.keys() <= set(clock.slots), "off_grid")
        grid = [0.]*76
        path = array("d", [0.]) * (2*(clock.slots[-1]-FIRST+1))
        mask = 0
        high = low = final = None
        for k, (op, hi, lo, px, volume) in row.items():
            check(all(type(x) in (float, int) and isfinite(x) for x in (op, hi, lo, px, volume))
                  and 0 < lo <= min(op, px) <= max(op, px) <= hi and volume >= 0, "bar")
            if volume == 0:
                continue
            if k == clock.slots[-1]:
                final = px
            if not clock.resolved:
                continue
            high, low = max(high or hi, hi), min(low or lo, lo)
            b = k-FIRST
            path[2*b], path[2*b+1] = px, lo
            if clock.regular:
                mask |= 1 << b
                if b == 0:
                    grid[0] = op
                grid[b+1] = px
        if keep and clock.resolved and row:
            self.bars[i] = path
        full = len(row) == len(clock.slots)
        if not (full and path[2*(clock.slots[0]-FIRST)] and final):
            high = low = None
        self.close.append(final or 0.)
        self.atr[i] = self.tr.advance(high, low, final)
        self.prices.extend(grid)
        self.whole.append(int(full and clock.regular))
        self.positive.append(mask)


def select(records, q):
    scores = {j: row for j, n, *row in records if n >= int(q)}
    if len(scores) < 60:
        return None
    # Same non-placebo picks as R3B, checked again against the C2B exact ranks.
    f, m = shortlist(scores, 1), shortlist(scores, 0)
    votes = rank_columns(scores, f, (1, 2, 3, 4))
    picks = {a: pick(f, [votes[k] for k in cols]) for a, cols in ARMS.items()}
    picks.update(B=f[:10], M=m[:10])
    return verify(scores, dict(mask=sorted(scores), short=f, raw_short=m, picks=picks))


def form(block, source):
    """The only reads are successive requests from index zero through stop-1."""
    panel = [Series() for _ in NAMES]
    stocks = [Stock() for _ in NAMES]
    shock = events.ShockClock()
    rv, frames = [], {}
    plans = {q: {} for q in RULES}
    passive = set()
    signals = set(block.signals)
    for i, clock in enumerate(block.sessions):
        members = {j for j, stock in enumerate(stocks) if stock.h.member()}
        day, rows = source(i, clock)
        check(day == clock.day, "partition_or_clock_mismatch")
        check(rows.keys() <= set(NAMES), "unknown_key")
        seen = [bool(rows.get(key)) for key in NAMES]
        for j, series in enumerate(panel):
            h = stocks[j].h
            series.append(i, clock, rows.get(NAMES[j], {}), i >= block.lo,
                          seen[j] and h.age and h.gap >= 20)
        daily = [s.close[i]/s.close[i-1]-1 if i and s.close[i] and s.close[i-1]
                 else None for s in panel]
        covered, pairs = daily_reference(members, daily)
        if clock.regular:
            masks = [intervals(s.positive[i]) for s in panel]
            ref = panel_reference(panel, members, masks, 76*i)
            path, common, removed = ref[:3]
            f3 = shock.advance(path)[0]
            f4 = events.excursion(events.log_levels(path))
        records, counts = [], Counter()
        for j, stock in enumerate(stocks):
            if not stock.h.age and not seen[j]:
                continue
            s = panel[j]
            beta = stock.advance(seen[j], s.close[i], daily[j], pairs[j])
            if clock.regular:
                member = j in members
                valid = masks[j] & (removed if member else common)
                good, usable = stock.regular(s, i, beta, member, valid, ref, f3, f4)
                if i in signals and member:
                    row = stock.snapshot(j, s, i, beta, good, usable, counts)
                    if row:
                        records.append(row)
        if i in signals:
            gate = "MISSING_CURRENT_MARKET"
            if clock.regular:
                market = Day(True, path, covered).market(
                    {j: panel[j].close for j in members}, at=i)
                outcome = simple_gate(market, simple_history(rv))
                gate = outcome.missing_reason or outcome.decision
            frames[i] = dict(gate=gate, pool=len(members), stocks=records)
            for q in RULES:
                picks = select(records, q)
                if picks is None:
                    continue
                if block.owns(i) and q not in passive and admitted("BH10", gate):
                    picks["BH10"] = tuple(row[0] for row in records if row[1] >= int(q))[:10]
                    passive.add(q)
                plans[q][i] = picks
        if clock.regular:
            rv.append(realized_variance(path))
    return panel, frames, plans
