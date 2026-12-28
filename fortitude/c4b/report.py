"""C3C-compatible aggregate tables with explicit block provenance and decisions."""
from collections import Counter
from itertools import product
from math import sqrt
from statistics import fmean, stdev

from c1b.custody import require
from fortitude.c3c.choices import GATES, settings
from fortitude.c3c.engine import START
from fortitude.c3c.report import COUNTS, comparison, number
from fortitude.c4a.report import endpoints, summarize
from .engine import Portfolio, REASONS

KEYS = ["minimum", "execution", "fee_bp", "slippage_bp", "sizing"]
METRICS = ("end_nav net_return cagr volatility sharpe max_drawdown mean_exposure turnover "
           "fees slippage stop_shortfall sell_win_rate target_months measured_months "
           "target_rate daily_pairs stale_days halt end_cash end_positions unresolved "
           "broken").split() + list(COUNTS) + ["passive_max_end_weight"]


def unobserved_sessions(block, panel, provenance):
    """Record presence is independent of supported prices, volume and trade hours."""
    masks = [getattr(s, "seen", None) for s in panel]
    if all(m is None or len(m) == 0 for m in masks):
        # Legacy quote-only fixtures have no presence evidence. Never infer
        # outages from their sparse marks or accept missing masks on real data.
        require(block.name in ("alpha", "beta", "invented")
                and provenance.get("source") in (None, "synthetic"))
        return dict(target_unobserved=None, history_unobserved=None)
    require(all(m is not None and len(m) == block.stop for m in masks))
    target, history = [], []
    for i, session in enumerate(block.sessions):
        if not any(m[i] for m in masks):
            (history if i < block.lo else target).append(session.day.isoformat())
    return dict(target_unobserved=target, history_unobserved=history)


def measure(book, ends, days):
    m, rates = summarize(book, ends)
    nav = [x[0] for x in book.history]
    # Match C3C published daily statistics, which use adjacent closing marks.
    daily = [float(b/a-1) for a, b in zip(nav, nav[1:]) if None not in (a, b)]
    sd = stdev(daily) if len(daily) >= 2 else None
    m["daily_pairs"] = len(daily)
    m["volatility"] = number(sd*sqrt(252)) if sd is not None else None
    m["sharpe"] = number(fmean(daily)*sqrt(252)/sd) if sd else None
    m["cagr"] = (number(float(nav[-1]/START)**(365.25/days)-1)
                 if days and m["net_return"] is not None else None)
    m["target_rate"] = (number(m["target_months"]/m["measured_months"])
                        if m["measured_months"] else None)
    m["passive_max_end_weight"] = None
    if book.passive and nav[-1] is not None:
        largest = max((p.units*p.mark for p in book.held.values()), default=0)
        m["passive_max_end_weight"] = number(largest/nav[-1])
    marks = [START, *(nav[k] for k in ends)]
    pnl = [number(y-x) if None not in (x, y) else None for x, y in zip(marks, marks[1:])]
    return m, rates, pnl


def build(block, panel, frames, policies, provenance, compare=None):
    require(tuple(frames) == block.signals and set(policies) == {"60", "58"})
    grid = settings()
    dates = [s.day for s in block.sessions[block.lo:]]
    ends = {d.isoformat()[:7]: k for k, d in enumerate(dates)}
    days = (dates[-1]-dates[0]).days
    coverage = {}
    for q, plans in policies.items():
        require(plans.keys() <= frames.keys())
        counts = Counter(frames[i]["gate"] for i in plans if block.owns(i))
        coverage[q] = dict(panels=len(plans), in_bounds=sum(counts.values()),
                           gates={k: counts[k] for k in GATES})
    books, monthly, pnl, paths, labels, diffs, reasons = [], [], [], {}, [], [], []
    for q, when, fee, slip, method in product(*(grid[k] for k in KEYS)):
        args = [q, when, fee, slip, method]
        plans = policies[str(q)]
        net, paired = {}, {}
        for arm in grid["arms"] + ([grid["context"]] if method == "EW" else []):
            b = Portfolio(block, arm, method, when, fee, slip).run(panel, frames, plans)
            b.reconcile()
            if compare is not None:
                compare(b, panel, frames, plans)
            m, rates, amounts = measure(b, ends.values(), days)
            net[arm] = m["net_return"]
            paired[arm] = m, b.history, b.c
            if (when, fee, slip, method) == ("09:20", 20, 0, "ATR"):
                e = endpoints(b, frames, plans, panel)
                labels.append([q, arm, e["complete"]+e["missing"], e["complete"],
                               e["missing"], e["limit_rejects"], e["mean_net"]])
                if arm in ("F", "M", "B", "U"):
                    paths[str(len(books))] = [number(row[0]) for row in b.history]
            books.append([*args, arm, *(m[k] for k in METRICS)])
            monthly.append(rates)
            pnl.append(amounts)
            reasons.append(dict(status=m["status"], orders=b.c["orders"],
                                roll_at_target=b.c["roll_at_target"],
                                decisions={k: b.c[k] for k in REASONS}))
        require(paired["F"] == paired["R"] and paired["U"] == paired["O5"])
        diffs.append([*args, *comparison(net)])
    require(len(books) == 552 and len(diffs) == 48 and len(paths) == 8)
    rejected = [i for i in block.signals if not block.owns(i)]
    return dict(schema="fortitude.c4b.aggregate.v1", provenance=provenance,
                scope="Assumed fills on as-stored or invented bars. Investability unverified.",
                block=block.name, first_index=block.lo, signals=list(block.signals),
                rejected=rejected, calendar=list(map(str, dates)), starting_nav=100,
                audit=dict(scheduled=len(frames), rejected_boundary=len(rejected),
                           coverage=coverage, **unobserved_sessions(block, panel, provenance)),
                columns=KEYS+["arm"]+METRICS, books=books,
                months=list(ends), monthly=monthly, monthly_pnl=pnl, primary_nav=paths,
                reasons=reasons, comparison_columns=KEYS+["F-"+a+"_pp" for a in
                    ("B", "M", "U", "O1", "O2", "O3", "O4", "O5")], differences=diffs,
                endpoint_columns=["minimum", "arm", "eligible", "complete", "missing",
                                  "limit_rejects", "mean_net"], endpoints=labels)
