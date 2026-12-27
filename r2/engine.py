"""One chronological pass, then a conditional longer event-history count."""
from collections import Counter
from dataclasses import dataclass, field

from c1b.coverage import intervals, spans
from c1b.observe import FULL
from .clock import CUTS, LIVE, REG_SET, start
from .events import Event, SlotBook, excursion
from .support import (History, LAST126, daily_reference, panel_reference,
                      risk_witness, stock_day)


@dataclass
class Row:
    # Local bit positions never leave this process.
    i: int
    pool: int
    reset: int = 0
    quality: int = 0
    daily: bool = False
    constituents: int = 0
    breadth: bool = False
    rv: bool = False
    simple: bool = False
    intervals: int = 0
    removal: int = 0
    f3: Event = Event("special")
    f4: Event = Event("special")
    valid3: int = 0
    valid4: int = 0
    stages: dict = field(default_factory=lambda: {q: Counter() for q in CUTS})
    rolling: dict = field(default_factory=dict)

    @property
    def vector(self):
        return self.rv and self.breadth and self.daily


def mark(row, bit, state, in_pool, good, market_day):
    if state.age < 186 or not state.stock & 1:
        return
    stock_n = state.stock.bit_count()
    aligned_n = state.aligned.bit_count() if state.aligned & 1 else 0
    base_ok = in_pool and good and state.regular >= 126 and state.good.bit_count() >= 54
    intraday = base_ok and market_day and state.has_scale()
    for q, stages in row.stages.items():
        if stock_n >= q:
            stages["raw"] |= bit
            if base_ok:
                stages["stock"] |= bit
        if aligned_n >= q:
            stages["beta"] |= bit
            if base_ok:
                stages["daily"] |= bit
            if intraday:
                stages["intra"] |= bit


def scan(panel):
    histories = [History() for _ in panel]
    slots = SlotBook()
    rv_days = reg_count = 0
    rows = []
    for i in LIVE:
        regular = i in REG_SET
        members = {j for j, h in enumerate(histories) if h.member()}
        row = Row(i, sum(1 << j for j in members))
        rows.append(row)
        returns = [s.close[i] / s.close[i-1] - 1
                   if i and s.close[i] and s.close[i-1] else None for s in panel]
        row.daily, aligned = daily_reference(members, returns)
        if regular:
            masks = [intervals(s.positive[i]) for s in panel]
            base = 76 * i
            ref = panel_reference(panel, members, masks, base)
            path, common, removed = ref[:3]
            row.intervals = common.bit_count()
            row.removal = removed.bit_count()
            row.rv = common == FULL
            row.f3, row.f4 = slots.advance(path), excursion(path)
        breadth = 0
        for j, (state, data) in enumerate(zip(histories, panel)):
            if not state.age and not data.seen[i]:
                continue
            bit = 1 << j
            if state.begin(data.seen[i]):
                row.reset |= bit
            member = j in members
            beta = state.slope.prior()
            state.live(data.close[i], returns[j] is not None, aligned[j], beta)
            if not regular:
                continue
            breadth += member and state.streak >= 50
            good = stock_day(data.positive[i])
            if good:
                row.quality |= bit
            valid = masks[j] & (removed if member else common)
            usable = good and beta is not None and bool(spans(valid, 6))
            # Event histories belong to the label. Prior-basket membership
            # selects which histories count on the decision date.
            if good and beta is not None:
                if row.f3.observable(valid) and state.has_scale():
                    row.valid3 |= bit
                if row.f4.observable(valid):
                    row.valid4 |= bit
            witness = usable and risk_witness(data.prices, base, valid, beta, member, ref)
            state.advance_regular(data.whole[i], good, usable, witness)
            mark(row, bit, state, member, good, usable)
        if regular:
            row.constituents = breadth
            row.breadth = breadth >= 60
            row.simple = row.vector and reg_count >= 126 and rv_days.bit_count() >= 100
            rv_days = ((rv_days << 1) | row.rv) & LAST126
            reg_count += 1
    return rows, slots.counts


def expire(counts, mask, delta):
    while mask:
        bit = mask & -mask
        k = bit.bit_length() - 1
        counts[k] += delta
        mask ^= bit


def rolling(rows, size, length):
    """Use expiry by regular date. Resets remove only earlier contributions."""
    n3, n4 = [0] * size, [0] * size
    window = []
    for row in rows:
        if row.reset:
            for pair in window:
                pair[0] &= ~row.reset
                pair[1] &= ~row.reset
            todo = row.reset
            while todo:
                bit = todo & -todo
                n3[bit.bit_length()-1] = n4[bit.bit_length()-1] = 0
                todo ^= bit
        if row.i not in REG_SET:
            continue
        window.append([row.valid3, row.valid4])
        expire(n3, row.valid3, 1)
        expire(n4, row.valid4, 1)
        if len(window) > length:
            old3, old4 = window.pop(0)
            expire(n3, old3, -1)
            expire(n4, old4, -1)
        a3 = a4 = 0
        if len(window) == length:
            for j in range(size):
                if n3[j] >= 12:
                    a3 |= 1 << j
                if n4[j] >= 8:
                    a4 |= 1 << j
        row.rolling[length] = (a3 & row.pool, a4 & row.pool)


def qualifies(rows, length):
    dates = [r for r in rows if r.i in REG_SET and r.i >= start(length)]
    passed = sum((a & b).bit_count() >= 60 for r in dates for a, b in [r.rolling[length]])
    return passed * 5 >= len(dates) * 4


def run(panel):
    rows, counts = scan(panel)
    rolling(rows, len(panel), 126)
    if not qualifies(rows, 126):
        rolling(rows, len(panel), 252)
    return rows, counts
