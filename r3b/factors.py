"""Single chronological pass. Return no outcomes to the formation code."""
from collections import Counter, deque
from math import fsum, isfinite, log, log1p
from statistics import stdev

from c1b.coverage import intervals
from c1b.custody import require
from fortitude.factors import events as ev
from fortitude.factors.formation import burst, risk
from r2.clock import DAYS, LIVE, REG_SET, SIGNALS, start
from r2.support import History, daily_reference, panel_reference, stock_day
from r3a.features import Day, realized_variance, simple_history
from r3a.policy import simple_gate

FIRST = start(126)
DATES = tuple(i for i in sorted(SIGNALS) if i >= FIRST)
RULES = (60, 58, 54)


def residuals(prices, base, mask, beta, member, ref):
    path, _, _, totals, counts = ref
    out = [None] * 75
    for k in range(75):
        if (mask >> k) & 1:
            own = prices[base+k+1] / prices[base+k] - 1
            market = log1p((totals[k] - own) / (counts[k] - 1)) if member else path[k]
            out[k] = log1p(own) - beta * market
    return out


class Stock:
    def __init__(self):
        self.h = History()
        self.daily = deque(maxlen=60)
        self.days = deque(maxlen=60)
        self.shocks = deque(maxlen=126)
        self.trips = deque(maxlen=126)

    def advance(self, seen, close, raw, pair):
        if self.h.begin(seen):
            for window in (self.daily, self.days, self.shocks, self.trips):
                window.clear()
        beta = self.h.slope.prior()
        self.h.live(close, raw is not None, pair, beta)
        x = (pair[1], pair[1] - beta * pair[0]) if pair is not None and beta is not None else None
        self.daily.append(x)
        return beta

    def regular(self, data, i, beta, member, mask, ref, f3, f4):
        good = stock_day(data.positive[i])
        moves = (residuals(data.prices, 76*i, mask, beta, member, ref)
                 if good and beta is not None else [None]*75)
        scale = risk(self.days).scale if f3.status == "completed" and good else None
        self.shocks.append(ev.defence(f3, moves, scale, good).value)
        self.trips.append(ev.recovery(f4, moves, good).value)
        day = burst(i, moves, good and beta is not None)
        self.days.append(day)
        self.h.advance_regular(data.whole[i], good, bool(day.candidates), day.squares > 0)
        return good, bool(day.candidates)

    def snapshot(self, j, data, i, beta, good, usable, counts):
        f3 = ev.event_score(self.shocks, 12)["value"]
        f4 = ev.event_score(self.trips, 8)["value"]
        counts["A3"] += f3 is not None
        counts["A4"] += f4 is not None
        counts["both"] += f3 is not None and f4 is not None
        if not good:
            return
        counts["today"] += f3 is not None and f4 is not None
        f2 = risk(self.days).f2 if usable else None
        counts["F2"] += f2 is not None
        if self.h.age < 186 or not self.daily[-1]:
            return
        xs = [p for p in self.daily if p is not None]
        for minimum in RULES:
            counts[f"F1_{minimum}"] += len(xs) >= minimum
        if len(xs) < 54 or None in (f2, f3, f4):
            return
        raw, adjusted = map(fsum, zip(*xs))
        require(all(map(isfinite, (raw, adjusted, f2, f3, f4, beta))))
        closes = data.close[i-20:i+1]
        vol = stdev(log(b/a) for a, b in zip(closes, closes[1:])) if all(closes) else None
        return [j, len(xs), raw, adjusted, f2, f3, f4, beta, vol]


def pass_one(panel, progress=lambda _: None):
    stocks = [Stock() for _ in panel]
    clock, market_rv = ev.ShockClock(), []
    audit, frames, daily_rv = Counter(), [], {}
    for i in LIVE:
        if i and i % 400 == 0:
            progress(f"{i} elapsed live steps")
        members = {j for j, s in enumerate(stocks) if s.h.member()}
        daily = [d.close[i] / d.close[i-1] - 1 if i and d.close[i] and d.close[i-1]
                 else None for d in panel]
        covered, pairs = daily_reference(members, daily)
        regular, signal = i in REG_SET, i in SIGNALS and i >= FIRST
        counts, records = Counter(), []
        if regular:
            masks = [intervals(d.positive[i]) for d in panel]
            ref = panel_reference(panel, members, masks, 76*i)
            path, common, removed = ref[:3]
            f3 = clock.advance(path)[0]
            f4 = ev.excursion(ev.log_levels(path))
            audit["F3_" + f3.status] += 1
            audit["F4_" + f4.status] += 1
            audit["intervals"] += common.bit_count()
            audit["lost_removal"] += (common ^ removed).bit_count()
            value = realized_variance(path)
            audit["grids"] += value is not None
            daily_rv[i] = None if value is None else float(value)
        for j, (s, d) in enumerate(zip(stocks, panel)):
            if not s.h.age and not d.seen[i]:
                continue
            beta = s.advance(d.seen[i], d.close[i], daily[j], pairs[j])
            if not regular:
                continue
            member = j in members
            valid = masks[j] & (removed if member else common)
            good, usable = s.regular(d, i, beta, member, valid, ref, f3, f4)
            if signal and member:
                row = s.snapshot(j, d, i, beta, good, usable, counts)
                if row:
                    records.append(row)
        if signal:
            gate, cutoff = "MISSING_CURRENT_MARKET", None
            if regular:
                m = Day(True, path, covered).market({j: panel[j].close for j in members}, at=i)
                hist = simple_history(market_rv)
                result = simple_gate(m, hist)
                gate = result.missing_reason or result.decision
                if hist.threshold is not None:
                    cutoff = float(hist.threshold)
            frames.append(dict(i=i, pool=len(members), counts=dict(counts),
                               stocks=records, gate=gate, cutoff=cutoff))
        if regular:
            market_rv.append(value)
    require(tuple(f["i"] for f in frames) == DATES and len(frames) == 267)
    return frames, dict(audit), daily_rv
