"""R3B chronological loop on an explicit prefix, with dynamic manifest positions."""
from collections import Counter

from c1b.coverage import intervals
from c1b.custody import require
from fortitude.c3c.choices import admitted
from fortitude.c4a.formation import select
from fortitude.factors import events
from r2.support import daily_reference, panel_reference
from r3a.features import Day, realized_variance, simple_history
from r3a.policy import simple_gate
from r3b.choices import RULES
from r3b.factors import Stock


def form(block, panel):
    """Only indexes up to i enter today's frame. No prior portfolios or labels."""
    require(panel and all(len(s.close) == len(s.seen) == block.stop for s in panel))
    stocks = [Stock() for _ in panel]
    shock = events.ShockClock()
    rv, frames = [], {}
    plans = {q: {} for q in RULES}
    passive = set()
    signals = set(block.signals)
    for i, clock in enumerate(block.sessions):
        members = {j for j, stock in enumerate(stocks) if stock.h.member()}
        seen = [s.seen[i] for s in panel]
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
            require((i in s.resets) == bool(seen[j] and stock.h.gap >= 20))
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
    return frames, plans
